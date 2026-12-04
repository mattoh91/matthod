# Run the checker locally

The shell launcher supports Node 22.18–22.x, Node 23.6 or later, Bun 1.1.5 or
later, or Deno 2 or later. It also needs Java 11 or later and TLC. Runtime code
uses the platform libraries. The package's npm dependencies support its tests.

Use an existing `TLA2TOOLS` path and `JAVA` executable when provided.
For the matt-matt Codex installation, check these cached files first.

```sh
runtime_dir="${XDG_CACHE_HOME:-$HOME/.cache}/matt-matt/statechart"
TLA2TOOLS="$runtime_dir/tla2tools.jar" JAVA="$runtime_dir/java" \
  <skill-dir>/scripts/statechart SPEC.tla --out NEW_OUTPUT_DIR
```

Use the absolute path of the installed skill in place of `<skill-dir>`.
The cache holds TLC 1.7.4 and a local Java runtime. Verify that both files
exist and that the Java executable runs before using this command.

If the cache is absent, use the project's installed Java and TLC via the
same environment variables. Give `TLA2TOOLS` an absolute path; `JAVA` must be
an absolute executable path or a command available on `PATH`, such as `java`.
The runner starts TLC in a temporary directory, so relative paths will fail.
With no `TLA2TOOLS` override, the upstream runner
uses `mise` to find or install Java Temurin 25 and TLC 1.7.4. That first
installation requires `mise`, network access and writable user tool storage.
The pinned TLC download and SHA-256 are in `scripts/run.ts`.

TLC opens a local Java RMI listener. If a host sandbox rejects that socket,
use the host's permission mechanism to run the local check. A socket or
process-permission failure is an unchecked result.

Keep the spec, config, optional view module and generated proof in an identified
scratch directory outside product files. Share the output paths and the exact
command so the model can be checked again. A static-only request can produce
an explicitly unchecked model or diagram within its artifact scope.

## Checking changes to this skill

The upstream tests live in `scripts/test/`. Run the unit and recorded-TLC
tests with Node from `scripts/`. On macOS, set `TMPDIR=/private/tmp` so the
relative-symlink fixture uses a canonical path. Signal-cleanup fixtures need
permission to inspect local child processes with `ps`.

```sh
node --disable-warning=ExperimentalWarning --test \
  test/chart.test.ts test/cli.test.ts test/corpus.test.ts \
  test/messages.test.ts test/pipeline.test.ts test/tlc-out.test.ts
```

The recorded tests exercise saved TLC output. Also check a small passing model
and a model with a known violation using real Java and TLC before claiming
the installed checker works. `test/plain-tlc.test.ts` compares real TLC with
the wrapper when `TLA2TOOLS` and `JAVA` are supplied. The larger fuzz suites
and rendering suite have extra development dependencies and runtime costs.
