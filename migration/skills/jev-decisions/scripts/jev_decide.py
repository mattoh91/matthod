#!/usr/bin/env python3
"""One bounded TypeSafe call; secrets and request state never enter output."""

import argparse
import json
import math
import os
from pathlib import Path
import stat
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://api.typesafe.ai/v1/systemone"
MAX_REQUEST = 64 * 1024
MAX_RESPONSE = 1024 * 1024


class DecisionError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def smoke_request():
    return {
        "state": "A synthetic calculator test expects 4 for 2 + 2 but gets 5.",
        "model": "jev-latest",
        "questions": {
            "next_skill": {
                "type": "choice",
                "instructions": "Which workflow best fits this reported situation?",
                "criteria": {
                    "debugging": "Reproduce and repair an existing wrong result.",
                    "planning": "Clarify requirements for a new feature.",
                },
            }
        },
    }


def validate_request(value):
    if not isinstance(value, dict) or not isinstance(value.get("state"), (str, dict, list)):
        raise DecisionError("Request needs a string, object, or array state.")
    if not isinstance(value.get("model"), str) or not value["model"]:
        raise DecisionError("Request needs a model name.")
    questions = value.get("questions")
    if not isinstance(questions, dict) or not questions:
        raise DecisionError("Request needs named questions.")
    for name, question in questions.items():
        if not isinstance(name, str) or not name or not isinstance(question, dict):
            raise DecisionError("Invalid question.")
        kind = question.get("type")
        if kind not in ("choice", "score", "noul"):
            raise DecisionError("Unsupported question type.")
        if not isinstance(question.get("instructions"), (str, dict, list)) or not question["instructions"]:
            raise DecisionError("Question needs instructions.")
        criteria = question.get("criteria")
        if kind == "choice" and (not isinstance(criteria, dict) or not 1 <= len(criteria) <= 255):
            raise DecisionError("Choice needs between 1 and 255 options.")
        if kind == "score" and (not isinstance(criteria, list) or not 2 <= len(criteria) <= 10):
            raise DecisionError("Score needs between 2 and 10 ordered levels.")
        if kind == "choice" and not all(
                isinstance(option, str) and (rubric is None or isinstance(rubric, (str, dict, list)))
                for option, rubric in criteria.items()):
            raise DecisionError("Choice criteria must be strings, objects, arrays, or null.")
        if kind == "score" and not all(isinstance(level, (str, dict, list)) for level in criteria):
            raise DecisionError("Score levels must be strings, objects, or arrays.")
        if kind == "noul" and "criteria" in question:
            if (not isinstance(criteria, dict) or not set(criteria) <= {"true", "false"}
                    or not all(isinstance(rubric, (str, dict, list)) for rubric in criteria.values())):
                raise DecisionError("Yes/no criteria must describe true and/or false.")
    try:
        encoded = json.dumps(value, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError):
        raise DecisionError("Request is not finite JSON.") from None
    if len(encoded) > MAX_REQUEST:
        raise DecisionError("Request exceeds the local 64 KiB limit.")
    return encoded


def load_key(path):
    value = os.environ.get("TYPESAFE_API_KEY", "").strip()
    if not value:
        try:
            key_path = Path(path).expanduser()
            if stat.S_IMODE(key_path.stat().st_mode) & 0o077:
                raise DecisionError("Restrict the key file permissions to 600 before use.")
            value = key_path.read_text(encoding="utf-8").strip()
        except OSError:
            raise DecisionError("Cannot read the configured key file.") from None
        # Accept a raw key or a single conventional assignment, never shell code.
        if value.startswith("export "):
            value = value[7:].strip()
        for prefix in ("TYPESAFE_API_KEY=", "JEV_API_KEY="):
            if value.startswith(prefix):
                value = value[len(prefix):].strip()
                break
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
    if not value or any(char.isspace() for char in value):
        raise DecisionError("Key must be a raw token or a single API-key assignment.")
    return value


def bounded_number(value, low, high):
    return type(value) in (int, float) and low <= value <= high and math.isfinite(value)


def redact_output(value, key):
    if isinstance(value, str):
        return value.replace(key, "[REDACTED]")
    if isinstance(value, dict):
        return {redact_output(k, key): redact_output(v, key) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_output(v, key) for v in value]
    return value


def validate_response(value, request):
    if not isinstance(value, dict) or not isinstance(value.get("model"), str):
        raise DecisionError("Invalid API response.")
    answers = value.get("answers")
    if not isinstance(answers, dict) or set(answers) != set(request["questions"]):
        raise DecisionError("API response does not match requested questions.")
    result = {}
    for name, question in request["questions"].items():
        answer = answers[name]
        kind = question["type"]
        if not isinstance(answer, dict) or answer.get("type") != kind:
            raise DecisionError("API answer has the wrong type.")
        selected = {"type": kind}
        if kind == "noul":
            if not bounded_number(answer.get("noul"), 0, 1):
                raise DecisionError("API yes/no value is invalid.")
            selected["noul"] = answer["noul"]
        else:
            if not bounded_number(answer.get("confidence"), 0, 1):
                raise DecisionError("API confidence is invalid.")
            selected["confidence"] = answer["confidence"]
            if kind == "choice":
                if not isinstance(answer.get("choice"), str) or answer["choice"] not in question["criteria"]:
                    raise DecisionError("API returned an unknown choice.")
                selected["choice"] = answer["choice"]
                expected = set(question["criteria"])
            else:
                if not bounded_number(answer.get("score"), 0, len(question["criteria"]) - 1):
                    raise DecisionError("API score is invalid.")
                selected["score"] = answer["score"]
                expected = {str(i) for i in range(len(question["criteria"]))}
            probabilities = answer.get("probabilities")
            if (not isinstance(probabilities, dict) or set(probabilities) != expected
                    or not all(bounded_number(p, 0, 1) for p in probabilities.values())
                    or not math.isclose(sum(probabilities.values()), 1, abs_tol=0.01)):
                raise DecisionError("API probabilities are invalid.")
            selected["probabilities"] = probabilities
        result[name] = selected
    usage = value.get("usage", {})
    if not isinstance(usage, dict):
        raise DecisionError("Invalid API usage.")
    safe_usage = {k: usage[k] for k in ("input_tokens", "output_tokens")
                  if type(usage.get(k)) is int and usage[k] >= 0}
    return {"model": value["model"], "answers": result, "usage": safe_usage}


def evaluate(request, encoded, key):
    transport = urllib.request.build_opener(NoRedirect())
    http_request = urllib.request.Request(
        ENDPOINT, data=encoded, method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    try:
        with transport.open(http_request, timeout=20) as response:
            raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise DecisionError("API response exceeds the local size limit.")
        return validate_response(json.loads(raw), request)
    except urllib.error.HTTPError as error:
        raise DecisionError("TypeSafe HTTP error (%d); no automatic retry." % error.code) from None
    except (OSError, ValueError):
        raise DecisionError("TypeSafe request failed or returned invalid JSON.") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="Send approved state to TypeSafe.")
    parser.add_argument("--smoke-test", action="store_true", help="Use only a built-in synthetic example.")
    parser.add_argument("--key-file", default=os.environ.get("TYPESAFE_API_KEY_FILE", "~/Downloads/.jev-key"))
    args = parser.parse_args(argv)
    key = None
    try:
        if args.smoke_test:
            request = smoke_request()
        else:
            raw = sys.stdin.buffer.read(MAX_REQUEST + 1)
            if len(raw) > MAX_REQUEST:
                raise DecisionError("Request exceeds the local 64 KiB limit.")
            request = json.loads(raw)
        encoded = validate_request(request)
        if not args.send:
            output = {"valid": True, "sent": False, "question_count": len(request["questions"])}
        else:
            key = load_key(args.key_file)
            output = evaluate(request, encoded, key)
        if key:
            output = redact_output(output, key)
        print(json.dumps(output, allow_nan=False))
        return 0
    except (DecisionError, ValueError):
        # Never print exception details: upstream errors or invalid input can echo secrets.
        print("Jev decision failed; check request shape, key permissions, connectivity, and API status.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
