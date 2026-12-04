# matt-matt Memory A/B Fixture

Run the offline benchmark:

```sh
node scripts/matt-matt-memory-ab.mjs --fixture tests/memory-ab/fixtures/project --memory-dir tests/memory-ab/fixtures/memory --queries tests/memory-ab/fixtures/queries.json --output /tmp/matt-matt-memory-ab-results
```

The runner invokes the real `hooks/session-start` as Arm A inside a disposable Git repository. Arm B uses only approved memory, `.matt-matt` plans/docs, `REPO_REVIEW.md`, tracked text files under approved source/test/docs roots, and a Git file-list repo map. It excludes raw sessions, secret-shaped files, binaries, `.git`, dependency, vendor, and build directories.

`memory-ab.json` is machine-readable. `memory-ab.md` is deliberately conservative: without `--trace trace.jsonl`, search reduction is explicitly a proxy, not a measured result. The optional trace schema is documented in the JSON output.
