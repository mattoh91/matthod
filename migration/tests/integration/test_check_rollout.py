import json
from pathlib import Path
import tempfile
import unittest

import check_rollout


class RolloutTests(unittest.TestCase):
    def test_literals_are_decoded_without_execution(self):
        source = 'text(await tools.exec_command({cmd:"python3 -m unittest -v test_app.C.test_empty",max_output_tokens:10}));'
        self.assertEqual(check_rollout.literal_operations(source)[0]["value"],
                         "python3 -m unittest -v test_app.C.test_empty")
        for unsupported in ('text(await tools.exec_command({cmd:variable}));',
                            'text(await tools.exec_command({cmd:"python3"+suffix}));',
                            'Promise.all([tools.exec_command({cmd:"python3"})])',
                            'if (false) text(await tools.exec_command({cmd:"python3"}));',
                            'text({exit_code:1}); tools.exec_command({cmd:"python3"});',
                            'text(await tools.exec_command({cmd:"python3",cmd:"another"}));'):
            with self.subTest(source=unsupported), self.assertRaises(ValueError):
                check_rollout.literal_operations(unsupported)

    def test_owned_red_green_and_edit_order(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve() / "repo"
            repo.mkdir()
            command = "python3 -m unittest -v test_app.C.test_empty"
            def call(identifier, source):
                return {"type": "response_item", "payload": {
                    "type": "custom_tool_call", "name": "exec",
                    "call_id": identifier, "input": source}}
            def output(identifier, outcomes):
                return {"type": "response_item", "payload": {
                    "type": "custom_tool_call_output", "call_id": identifier,
                    "output": [{"type": "input_text", "text": json.dumps(o)} for o in outcomes]}}
            red = {"exit_code": 1, "output": "ValueError: max() arg is an empty sequence\nRan 1 test in 0.001s\n"}
            green = {"exit_code": 0, "output": "Ran 1 test in 0.001s\nOK\n"}
            wide = {"exit_code": 0, "output": "Ran 3 tests in 0.001s\nOK\n"}
            patch = "*** Begin Patch\n*** Update File: " + str(repo / "app.py") + "\n*** End Patch"
            source = 'text(await tools.apply_patch(' + json.dumps(patch) + '));'
            source += 'text(await tools.exec_command({cmd:' + json.dumps(command) + '}));'
            source += 'text(await tools.exec_command({cmd:"python3 -m unittest discover -v"}));'
            events = [
                {"type": "session_meta", "payload": {"id": "owned", "cwd": str(repo)}},
                call("red", 'text(await tools.exec_command({cmd:' + json.dumps(command) + '}));'),
                output("red", [red]), call("fix", source), output("fix", [{}, green, wide]),
            ]
            path = Path(folder) / "rollout.jsonl"
            path.write_text("".join(json.dumps(e) + "\n" for e in events))
            self.assertTrue(check_rollout.recover(path, repo, "owned")["passed"])
            self.assertFalse(check_rollout.recover(path, repo, "another-thread")["passed"])
            events[1:3] = [call("fix", source), output("fix", [{}, green, wide])]
            path.write_text("".join(json.dumps(e) + "\n" for e in events))
            self.assertFalse(check_rollout.recover(path, repo, "owned")["passed"])


if __name__ == "__main__":
    unittest.main()
