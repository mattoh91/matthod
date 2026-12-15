import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import urllib.error

SCRIPT = Path(__file__).resolve().parents[1] / "skills/jev-decisions/scripts/jev_decide.py"
SPEC = importlib.util.spec_from_file_location("jev_decide", SCRIPT)
jev = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(jev)


def answer():
    return {"model": "jev-test", "answers": {"next_skill": {
        "type": "choice", "choice": "debugging", "confidence": 0.8,
        "probabilities": {"debugging": 0.9, "planning": 0.1}}},
        "usage": {"input_tokens": 50, "output_tokens": 10}}


class DecisionTests(unittest.TestCase):
    def test_dry_run_never_reads_key_or_sends(self):
        with mock.patch.object(jev, "load_key") as key, mock.patch.object(jev, "evaluate") as send:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(jev.main(["--smoke-test"]), 0)
            self.assertFalse(json.loads(out.getvalue())["sent"])
            key.assert_not_called()
            send.assert_not_called()

    def test_fixed_endpoint_timeout_and_header(self):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(answer()).encode()
        opener = mock.Mock()
        opener.open.return_value = response
        request = jev.smoke_request()
        with mock.patch.object(jev.urllib.request, "build_opener", return_value=opener):
            result = jev.evaluate(request, jev.validate_request(request), "fake-test-secret")
        call = opener.open.call_args
        self.assertEqual(call.args[0].full_url, jev.ENDPOINT)
        self.assertEqual(call.args[0].get_header("Authorization"), "Bearer fake-test-secret")
        self.assertEqual(call.kwargs["timeout"], 20)
        self.assertEqual(result["answers"]["next_skill"]["choice"], "debugging")

    def test_unknown_choice_rejected(self):
        value = answer()
        value["answers"]["next_skill"]["choice"] = "execute-production-migration"
        with self.assertRaises(jev.DecisionError):
            jev.validate_response(value, jev.smoke_request())

    def test_mismatched_question_rejected(self):
        value = answer()
        value["answers"] = {}
        with self.assertRaises(jev.DecisionError):
            jev.validate_response(value, jev.smoke_request())

    def test_malformed_choice_rejected_without_traceback(self):
        value = answer()
        value["answers"]["next_skill"]["choice"] = ["debugging"]
        with self.assertRaises(jev.DecisionError):
            jev.validate_response(value, jev.smoke_request())

    def test_noul_and_score(self):
        request = {"state": "synthetic", "model": "jev-latest", "questions": {
            "risk": {"type": "score", "instructions": "Rate risk", "criteria": ["low", "high"]},
            "ready": {"type": "noul", "instructions": "Is it ready?"}}}
        value = {"model": "jev-test", "answers": {
            "risk": {"type": "score", "score": 0.5, "confidence": 0.6,
                     "probabilities": {"0": 0.5, "1": 0.5}},
            "ready": {"type": "noul", "noul": 0.7}}}
        self.assertEqual(jev.validate_response(value, request)["answers"]["ready"]["noul"], 0.7)

    def test_nonfinite_and_oversized_requests_rejected(self):
        for state in ({"value": float("nan")}, "x" * jev.MAX_REQUEST):
            request = jev.smoke_request()
            request["state"] = state
            with self.assertRaises(jev.DecisionError):
                jev.validate_request(request)

    def test_invalid_criteria_rejected_before_send(self):
        cases = [
            {"type": "choice", "instructions": "Choose", "criteria": {"option": 42}},
            {"type": "score", "instructions": "Rate", "criteria": [None, 42]},
            {"type": "noul", "instructions": "Check", "criteria": ["yes", "no"]},
            {"type": "noul", "instructions": "Check", "criteria": {"true": None}},
        ]
        for question in cases:
            with self.subTest(question=question), self.assertRaises(jev.DecisionError):
                jev.validate_request({"state": "synthetic", "model": "jev-latest", "questions": {"q": question}})

    def test_valid_structured_criteria(self):
        request = {"state": "synthetic", "model": "jev-latest", "questions": {
            "choice": {"type": "choice", "instructions": "Choose", "criteria": {"a": None, "b": {"rule": 1}}},
            "score": {"type": "score", "instructions": "Rate", "criteria": ["low", {"rule": 1}, ["high"]]},
            "check": {"type": "noul", "instructions": "Check", "criteria": {"true": ["yes"], "false": "no"}},
        }}
        self.assertIsInstance(jev.validate_request(request), bytes)

    def test_huge_response_integer_rejected(self):
        value = answer()
        value["answers"]["next_skill"]["confidence"] = 10 ** 400
        with self.assertRaises(jev.DecisionError):
            jev.validate_response(value, jev.smoke_request())

    def test_key_file_permissions_and_assignments(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(jev.os.environ, {}, clear=True):
            path = Path(folder) / "test-key"
            path.write_text('export TYPESAFE_API_KEY="fake-test-secret"\n')
            path.chmod(0o600)
            self.assertEqual(jev.load_key(path), "fake-test-secret")
            path.chmod(0o644)
            with self.assertRaises(jev.DecisionError):
                jev.load_key(path)

    def test_http_error_body_and_key_not_logged(self):
        error = urllib.error.HTTPError(jev.ENDPOINT, 401, "fake-test-secret", {}, io.BytesIO(b"fake-test-secret"))
        opener = mock.Mock()
        opener.open.side_effect = error
        with mock.patch.object(jev, "load_key", return_value="fake-test-secret"):
            with mock.patch.object(jev.urllib.request, "build_opener", return_value=opener):
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(jev.main(["--smoke-test", "--send"]), 1)
        self.assertEqual(opener.open.call_count, 1)
        self.assertNotIn("fake-test-secret", out.getvalue() + err.getvalue())

    def test_returned_secret_is_redacted(self):
        for secret in ("fake-test-secret", 'fake-"quoted"-secret', "fake-\\escaped-secret", "fake-\u00e9-secret"):
            value = answer()
            value["model"] = secret
            with self.subTest(secret=secret), mock.patch.object(jev, "load_key", return_value=secret):
                with mock.patch.object(jev, "evaluate", return_value=value):
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        self.assertEqual(jev.main(["--smoke-test", "--send"]), 0)
                self.assertEqual(json.loads(out.getvalue())["model"], "[REDACTED]")

    def test_redirects_are_not_followed(self):
        self.assertIsNone(jev.NoRedirect().redirect_request(None, None, 307, "", {}, "https://evil.example"))


if __name__ == "__main__":
    unittest.main()
