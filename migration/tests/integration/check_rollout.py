#!/usr/bin/env python3
"""Recover observed TDD evidence from an owned test rollout without executing it."""

import argparse
import json
from pathlib import Path
import re

import run_integration as harness


def literal_operations(source):
    """Accept only literal, sequential tool calls; ambiguous scripts stay unverified."""
    decoder = json.JSONDecoder()
    operations = []
    position = 0

    def consume(token):
        nonlocal position
        match = re.match(r"\s*" + re.escape(token), source[position:])
        if not match:
            raise ValueError("Unsupported bridge syntax.")
        position += match.end()

    def literal():
        nonlocal position
        position += len(source[position:]) - len(source[position:].lstrip())
        value, end = decoder.raw_decode(source[position:])
        position += end
        if not isinstance(value, (str, int, float, bool, type(None))):
            raise ValueError("Only literal primitive arguments are supported.")
        return value

    while source[position:].strip():
        match = re.match(r"\s*text\s*\(\s*await\s+tools\.(\w+)\s*\(", source[position:])
        if not match:
            raise ValueError("Only awaited, printed tool calls supply execution evidence.")
        position += match.end()
        method = match.group(1)
        if method not in ("exec_command", "apply_patch"):
            raise ValueError("Unsupported bridge tool.")
        if method == "exec_command":
            consume("{")
            fields = {}
            while True:
                position += len(source[position:]) - len(source[position:].lstrip())
                if source[position:position + 1] == '"':
                    key = literal()
                else:
                    key_match = re.match(r"[A-Za-z_]\w*", source[position:])
                    if not key_match:
                        raise ValueError("Unsupported argument key.")
                    key = key_match.group()
                    position += key_match.end()
                if not isinstance(key, str) or key in fields:
                    raise ValueError("Duplicate or invalid argument key.")
                consume(":")
                fields[key] = literal()
                if source[position:].lstrip().startswith("}"):
                    consume("}")
                    break
                consume(",")
            value = fields.get("cmd")
        else:
            value = literal()
        if not isinstance(value, str):
            raise ValueError("A literal string command or patch is required.")
        consume(")")
        consume(")")
        if source[position:].lstrip().startswith(";"):
            consume(";")
        operations.append({"method": method, "value": value})
    return operations


def recover(rollout, repo, thread):
    rollout = Path(rollout).resolve()
    repo = Path(repo).resolve()
    calls, commands, production_orders = {}, [], []
    metadata_verified = False
    for number, line in enumerate(rollout.read_text(encoding="utf-8").splitlines(), 1):
        event = json.loads(line)
        item = event.get("payload", {})
        if event.get("type") == "session_meta":
            metadata_verified = (item.get("id", item.get("session_id")) == thread
                                 and Path(item.get("cwd", "")).resolve() == repo)
        if event.get("type") != "response_item":
            continue
        kind = item.get("type")
        if kind == "custom_tool_call" and item.get("name") == "exec":
            try:
                operations = literal_operations(item.get("input", ""))
            except ValueError:
                continue
            calls[item["call_id"]] = (number, operations)
        elif kind == "custom_tool_call_output" and item.get("call_id") in calls:
            call_line, operations = calls[item["call_id"]]
            outcomes = []
            for block in item.get("output", []):
                if block.get("type") != "input_text":
                    continue
                try:
                    outcome = json.loads(block.get("text", ""))
                except json.JSONDecodeError:
                    continue
                if isinstance(outcome, dict):
                    outcomes.append(outcome)
            if len(outcomes) != len(operations):
                continue
            for index, (operation, outcome) in enumerate(zip(operations, outcomes)):
                order = call_line + index / 1000
                if operation["method"] == "apply_patch":
                    target = "*** Update File: " + str(repo / "app.py")
                    if target + "\n" in operation["value"]:
                        production_orders.append(order)
                    continue
                command = operation["value"]
                run = harness.unittest_run(command)
                output = outcome.get("output")
                if not run or type(outcome.get("exit_code")) is not int or not isinstance(output, str):
                    continue
                counts = harness.TEST_COUNT.findall(output)
                commands.append({
                    "line": order, "command": command, "unittest": run,
                    "exit_code": outcome["exit_code"], "output": output,
                    "tests_run": int(counts[-1]) if counts else None,
                    "rollout_call_line": call_line, "rollout_result_line": number,
                })
    sequence = harness.bug_sequence({"commands": commands})
    red = sequence["focused_red_line"]
    before_edit = bool(red is not None and production_orders and red < min(production_orders))
    checks = {
        "owned_session_metadata": metadata_verified,
        "focused_red_same_green_one_widen": sequence["passed"],
        "observed_red_before_production_edit": before_edit,
    }
    return {
        "passed": all(checks.values()), "checks": checks, "sequence": sequence,
        "rollout": str(rollout), "thread": thread,
        "commands": [{"command": c["command"], "exit_code": c["exit_code"],
                      "tests_run": c["tests_run"], "call_line": c["rollout_call_line"],
                      "result_line": c["rollout_result_line"]} for c in commands],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--rollout", required=True, type=Path)
    args = parser.parse_args()
    report = json.loads((args.run / "report.json").read_text())
    events = harness.event_evidence(args.run / "artifacts/codex.stdout")
    if report["case"] != "bug" or len(events["threads"]) != 1:
        parser.error("Exactly one owned bug-case session is required.")
    result = recover(args.rollout, args.run / "repo", events["threads"][0])
    harness.write_json(args.run / "artifacts/native-test-evidence.json", result)
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
