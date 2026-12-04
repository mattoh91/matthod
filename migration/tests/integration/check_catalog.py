#!/usr/bin/env python3
"""Check effective skill routing through Codex's live catalog, without a model call."""

import argparse
import json
from pathlib import Path
import selectors
import shutil
import subprocess
import time


def rpc(process, selector, request, timeout=35):
    process.stdin.write(json.dumps(request) + "\n")
    process.stdin.flush()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not selector.select(max(0, deadline - time.monotonic())):
            break
        line = process.stdout.readline()
        if not line:
            raise RuntimeError("Codex app-server closed before the catalog response.")
        response = json.loads(line)
        if response.get("id") == request["id"]:
            if "error" in response:
                raise RuntimeError("Codex catalog RPC returned an error.")
            return response["result"]
    raise RuntimeError("Codex catalog RPC timed out.")


def catalog_checks(skills):
    home = Path.home() / ".codex/skills"
    personal = [s for s in skills if str(s.get("path", "")) == str(home / "pr/SKILL.md")]
    team = [s for s in skills if str(s.get("path", "")) == str(home / "pr-review/SKILL.md")]
    matt = [s for s in skills if "/mattpocock-skills/" in str(s.get("path", ""))
            and str(s.get("path", "")).endswith("/engineering/pr/SKILL.md")]
    recall = [s for s in skills if str(s.get("path", "")) == str(home / "recall-and-learn/SKILL.md")
              and s.get("name") == "recall-and-learn"]
    obsolete = [s for s in skills if str(s.get("path", "")) == str(home / "context-memory/SKILL.md")
                or str(s.get("name", "")).split(":")[-1] == "context-memory"]
    return {
        "personal_pr_disabled": not any(s.get("enabled") is True for s in personal),
        "team_pr_review_enabled": any(s.get("enabled") is True for s in team),
        "matt_pr_enabled": any(s.get("enabled") is True for s in matt),
        "recall_and_learn_enabled": any(s.get("enabled") is True for s in recall),
        "obsolete_memory_not_active": not any(s.get("enabled") is True for s in obsolete),
    }


def check(codex, cwd):
    process = subprocess.Popen(
        [codex, "-c", "mcp_servers.atlassian.enabled=false", "app-server"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, bufsize=1,
    )
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ)
    try:
        rpc(process, selector, {"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "skill-integration-check", "version": "1"},
            "capabilities": {"experimentalApi": False},
        }})
        process.stdin.write('{"method":"initialized"}\n')
        process.stdin.flush()
        catalog = rpc(process, selector, {"id": 2, "method": "skills/list", "params": {
            "cwds": [str(Path(cwd).resolve())], "forceReload": True,
        }})
        skills = [skill for row in catalog.get("data", []) for skill in row.get("skills", [])]
        results = catalog_checks(skills)
        return {"checks": results, "passed": all(results.values())}
    finally:
        selector.close()
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


if __name__ == "__main__":
    bundled = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", default=bundled if Path(bundled).is_file() else shutil.which("codex"))
    parser.add_argument("--cwd", default="/private/tmp")
    args = parser.parse_args()
    if not args.codex:
        parser.error("Codex executable not found; pass --codex.")
    report = check(args.codex, args.cwd)
    print(json.dumps(report, sort_keys=True))
    raise SystemExit(0 if report["passed"] else 1)
