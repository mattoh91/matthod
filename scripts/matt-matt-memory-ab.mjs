#!/usr/bin/env node
/** Offline deterministic A/B evaluation for the production matt-matt context engine. */
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { cpSync, existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";
import {
  DEFAULT_MAX_BYTES, DEFAULT_MAX_EXCERPT_BYTES, DEFAULT_MAX_RESULTS, bm25Rank, collectAllowedInputs,
  redactSensitiveText, retrieve, tokenize, validateRetrievalOptions,
} from "./matt-matt-context.mjs";

export { bm25Rank, collectAllowedInputs, redactSensitiveText, retrieve, tokenize };
const SCRIPT_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const sha256 = (value) => createHash("sha256").update(value).digest("hex");
const utf8Bytes = (value) => Buffer.byteLength(value, "utf8");

function prepareFixture(fixture, memoryFixture) {
  const temporary = mkdtempSync(join(tmpdir(), 'matt-matt-memory-ab-'));
  const project = join(temporary, 'project');
  const home = join(temporary, 'home');
  cpSync(fixture, project, { recursive: true });
  mkdirSync(home, { recursive: true });
  const slug = 'github.com-example-matt-matt-memory-fixture';
  const memory = join(home, '.matt-matt', 'memory', slug);
  if (memoryFixture && existsSync(memoryFixture)) cpSync(memoryFixture, memory, { recursive: true });
  execFileSync('git', ['init', '--quiet'], { cwd: project });
  execFileSync('git', ['config', 'user.email', 'benchmark@example.invalid'], { cwd: project });
  execFileSync('git', ['config', 'user.name', 'matt-matt benchmark'], { cwd: project });
  execFileSync('git', ['remote', 'add', 'origin', 'https://github.com/example/matt-matt-memory-fixture.git'], { cwd: project });
  execFileSync('git', ['add', '--force', '.'], { cwd: project });
  const fixedCommitTime = '2000-01-01T00:00:00Z';
  execFileSync('git', ['commit', '--quiet', '-m', 'fixture'], {
    cwd: project,
    env: { ...process.env, GIT_AUTHOR_DATE: fixedCommitTime, GIT_COMMITTER_DATE: fixedCommitTime },
  });
  return { temporary, project, home, memory };
}

function runEagerHook(project, home, timeoutMs) {
  const startedAt = process.hrtime.bigint();
  try {
    const output = execFileSync('bash', [join(SCRIPT_ROOT, 'hooks', 'session-start')], {
      cwd: project, encoding: 'utf8', env: { ...process.env, HOME: home, MATT_MATT_CONTEXT_MODE: "eager" }, maxBuffer: 16 * 1024 * 1024, timeout: timeoutMs,
    });
    const payload = JSON.parse(output);
    return { status: 'completed', context: payload.hookSpecificOutput.additionalContext, latency_ms: Number(process.hrtime.bigint() - startedAt) / 1_000_000 };
  } catch (error) {
    const latencyMs = Number(process.hrtime.bigint() - startedAt) / 1_000_000;
    const timedOut = error.code === 'ETIMEDOUT' || error.signal === 'SIGTERM';
    return { status: timedOut ? 'timeout' : 'error', latency_ms: latencyMs, timeout_ms: timeoutMs, error: timedOut ? 'Arm A hook exceeded timeout.' : String(error.message || error) };
  }
}

function injectedPrefix(file) {
  const text = readFileSync(file, 'utf8').split(/\r?\n/);
  const limit = file.includes('/.matt-matt/docs/PRD.md') ? 140
    : file.includes('/.matt-matt/docs/ARCHI.md') ? 160
      : file.includes('/.matt-matt/docs/') ? 120 : file.includes('/.matt-matt/plans/') ? 80 : 120;
  return text.slice(0, limit).join('\n');
}

function eagerMetrics(context, root, memoryDir, expectedPaths) {
  const inputs = collectAllowedInputs(root, memoryDir);
  const represented = new Set(inputs.filter((input) => context.includes(input.path) || context.includes(`memory/${basename(input.file)}`)).map((input) => input.path));
  const relevantBytesProxy = inputs.filter((input) => expectedPaths.includes(input.path))
    .reduce((sum, input) => sum + utf8Bytes(injectedPrefix(input.file)), 0);
  const recalled = expectedPaths.filter((path) => represented.has(path));
  return {
    total_context_bytes: utf8Bytes(context), estimated_tokens: Math.ceil(utf8Bytes(context) / 4),
    expected_path_recall: expectedPaths.length ? recalled.length / expectedPaths.length : 1,
    expected_paths_found: recalled, missing_expected_paths: expectedPaths.filter((path) => !recalled.includes(path)),
    relevant_context_bytes_proxy: relevantBytesProxy,
    irrelevant_context_bytes_proxy: Math.max(0, utf8Bytes(context) - relevantBytesProxy),
    note: 'Path recall and relevance bytes are artifact-level proxies over the actual eager hook payload; they are not agent behavior measurements.',
  };
}

function unavailableEagerMetrics(outcome) {
  return {
    status: outcome.status, latency_ms: outcome.latency_ms, timeout_ms: outcome.timeout_ms ?? null,
    error: outcome.error ?? null, total_context_bytes: null, estimated_tokens: null,
    expected_path_recall: null, expected_paths_found: [], missing_expected_paths: [],
    relevant_context_bytes_proxy: null, irrelevant_context_bytes_proxy: null,
    note: 'Arm A did not produce a payload, so it is excluded from context-size and recall comparisons.',
  };
}

function retrievalMetrics(pack, expectedPaths, latencyMs) {
  const represented = new Set(pack.results.map((result) => result.path));
  const recalled = expectedPaths.filter((path) => represented.has(path));
  const relevant = pack.results.filter((result) => expectedPaths.includes(result.path)).reduce((sum, result) => sum + result.excerpt_bytes, 0);
  return {
    latency_ms: latencyMs,
    total_context_bytes: pack.actual_pack_bytes, actual_excerpt_bytes: pack.actual_excerpt_bytes, estimated_tokens: pack.estimated_tokens,
    expected_path_recall: expectedPaths.length ? recalled.length / expectedPaths.length : 1,
    expected_paths_found: recalled, missing_expected_paths: expectedPaths.filter((path) => !recalled.includes(path)),
    relevant_context_bytes: relevant,
    irrelevant_context_bytes: pack.actual_excerpt_bytes - relevant,
    pack,
  };
}

export function staleFingerprintDetection(root, memoryDir, snapshot) {
  const current = collectAllowedInputs(root, memoryDir);
  const baseline = snapshot || current.map((input) => ({ path: input.path, hash: sha256(readFileSync(input.file)) }));
  const stale = baseline.filter((item) => {
    const candidate = current.find((input) => input.path === item.path);
    return !candidate || sha256(readFileSync(candidate.file)) !== item.hash;
  });
  return { snapshot: baseline, snapshot_count: baseline.length, stale_count: stale.length, stale_paths: stale.map((item) => item.path), detected: stale.length > 0 };
}

function parseTrace(traceFile, queries) {
  if (!traceFile) return { status: 'not_measured', claim: 'Repository-search reduction is a proxy only; no normalized live-agent trace was supplied.' };
  const rows = readFileSync(traceFile, 'utf8').split('\n').filter(Boolean).map((line) => JSON.parse(line));
  const expected = new Map(queries.map((query) => [query.id, new Set(query.expected_paths)]));
  const arms = {};
  for (const arm of ['A', 'B']) {
    const items = rows.filter((row) => row.arm === arm);
    const reads = items.filter((row) => row.event === 'read');
    const firstRelevant = reads.find((row) => expected.get(row.query_id)?.has(row.path));
    arms[arm] = {
      search_calls: items.filter((row) => row.event === 'search').length,
      read_calls: reads.length,
      first_relevant_file_discovery: firstRelevant ? { query_id: firstRelevant.query_id, path: firstRelevant.path, sequence: firstRelevant.sequence ?? null } : null,
      successes: items.filter((row) => row.event === 'success' && row.success === true).length,
    };
  }
  return { status: 'measured_from_supplied_trace', schema: 'JSONL: {arm, query_id, event: search|read|success, path?, sequence?, success?}', arms };
}

function markdownReport(result) {
  const lines = [
    '# matt-matt Memory A/B Evaluation', '',
    'This is an offline fixture evaluation. It measures context and expected-path coverage, not model quality or autonomous repository-search behavior.', '',
    '## Summary', '',
    '| Query | Arm A bytes | Arm B bytes | A latency ms | B latency ms | A recall | B recall | B context-size win |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |',
  ];
  for (const row of result.queries) {
    const aFinished = !["timeout", "error"].includes(row.A.status);
    const win = aFinished && row.B.expected_path_recall >= row.A.expected_path_recall && row.B.total_context_bytes < row.A.total_context_bytes;
    const aRecall = row.A.expected_path_recall === null ? "n/a" : row.A.expected_path_recall.toFixed(2);
    lines.push("| " + row.id + " | " + (row.A.total_context_bytes ?? "n/a") + " | " + row.B.total_context_bytes + " | " + (row.A.latency_ms?.toFixed(2) ?? "n/a") + " | " + row.B.latency_ms.toFixed(2) + " | " + aRecall + " | " + row.B.expected_path_recall.toFixed(2) + " | " + (win ? "yes, fixture-only" : aFinished ? "no" : "no (Arm A unavailable)") + " |");
  }
  lines.push('', '## Interpretation', '');
  lines.push(result.live_agent_behavior.status === 'not_measured'
    ? 'No repository-search reduction is claimed: no normalized live-agent trace was supplied.'
    : 'Live-agent metrics below are derived solely from the supplied normalized trace.');
  lines.push('', '## Freshness', '', `Fingerprint scan at report time: ${result.freshness.detected ? `STALE (${result.freshness.stale_paths.join(', ')})` : 'fresh'}.`);
  lines.push('', '## Method', '', `Arm A invokes the unmodified \`hooks/session-start\` against a disposable fixture Git repository. Arm B uses deterministic BM25 lexical ranking over the documented allowlist with a ${result.configuration.max_bytes}-byte full serialized retrieval-pack budget and a ${result.configuration.max_excerpt_bytes}-byte per-excerpt cap. Token figures are estimates at four bytes per token.`);
  return `${lines.join('\n')}\n`;
}

export function runBenchmark({ fixture, memoryDir, queriesFile, outputDir, maxBytes = DEFAULT_MAX_BYTES, maxResults = DEFAULT_MAX_RESULTS, maxExcerptBytes = DEFAULT_MAX_EXCERPT_BYTES, traceFile, armATimeoutMs = 10_000 } = {}) {
  if (!fixture || !queriesFile || !outputDir) throw new Error('Required: fixture, queriesFile, outputDir');
  const queries = JSON.parse(readFileSync(queriesFile, 'utf8')).queries;
  validateRetrievalOptions(maxBytes, maxResults, maxExcerptBytes);
  const prepared = prepareFixture(fixture, memoryDir);
  try {
    const eagerOutcome = runEagerHook(prepared.project, prepared.home, armATimeoutMs);
    const rows = queries.map((query) => {
      const retrievalStartedAt = process.hrtime.bigint();
      const pack = retrieve(prepared.project, prepared.memory, query.query, { maxBytes, maxResults, maxExcerptBytes });
      const retrievalLatencyMs = Number(process.hrtime.bigint() - retrievalStartedAt) / 1_000_000;
      return {
        id: query.id, query: query.query, expected_paths: query.expected_paths,
        A: eagerOutcome.status === 'completed'
          ? { status: 'completed', latency_ms: eagerOutcome.latency_ms, ...eagerMetrics(eagerOutcome.context, prepared.project, prepared.memory, query.expected_paths) }
          : unavailableEagerMetrics(eagerOutcome),
        B: retrievalMetrics(pack, query.expected_paths, retrievalLatencyMs),
      };
    });
    const result = {
      schema_version: 'matt-matt.memory-ab.v1', generated_at: 'deterministic-fixture-run',
      configuration: { max_bytes: maxBytes, max_results: maxResults, max_excerpt_bytes: maxExcerptBytes, arm_a_timeout_ms: armATimeoutMs, token_estimate: 'ceil(bytes / 4), estimate only' },
      corpus: { fixture: 'disposable copy', query_count: queries.length }, queries: rows,
      freshness: staleFingerprintDetection(prepared.project, prepared.memory),
      live_agent_behavior: parseTrace(traceFile, queries),
      limitations: [
        'Expected-path recall is a fixture relevance metric, not proof that an agent solved a task.',
        'Repository-search reduction is not measured without a normalized live-agent trace.',
        'BM25 lexical ranking cannot judge semantic equivalence or code correctness.',
        'The fixture uses a local temporary Git repository and does not represent full production repository scale.',
      ],
    };
    mkdirSync(outputDir, { recursive: true });
    writeFileSync(join(outputDir, 'memory-ab.json'), `${JSON.stringify(result, null, 2)}\n`);
    writeFileSync(join(outputDir, 'memory-ab.md'), markdownReport(result));
    return result;
  } finally {
    rmSync(prepared.temporary, { recursive: true, force: true });
  }
}

function parseArgs(args) {
  const values = {};
  for (let index = 0; index < args.length; index += 1) {
    const token = args[index];
    if (!token.startsWith('--')) throw new Error(`unexpected argument: ${token}`);
    if (index + 1 >= args.length || args[index + 1].startsWith('--')) throw new Error(`missing value for ${token}`);
    values[token.slice(2)] = args[index + 1];
    index += 1;
  }
  return values;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const args = parseArgs(process.argv.slice(2));
  const result = runBenchmark({
    fixture: resolve(args.fixture || 'tests/memory-ab/fixtures/project'),
    memoryDir: args['memory-dir'] ? resolve(args['memory-dir']) : undefined,
    queriesFile: resolve(args.queries || 'tests/memory-ab/fixtures/queries.json'),
    outputDir: resolve(args.output || 'memory-ab-results'),
    maxBytes: args['max-bytes'] ? Number(args['max-bytes']) : DEFAULT_MAX_BYTES,
    maxResults: args['max-results'] ? Number(args['max-results']) : DEFAULT_MAX_RESULTS,
    maxExcerptBytes: args['max-excerpt-bytes'] ? Number(args['max-excerpt-bytes']) : DEFAULT_MAX_EXCERPT_BYTES,
    traceFile: args.trace ? resolve(args.trace) : undefined,
    armATimeoutMs: args['arm-a-timeout-ms'] ? Number(args['arm-a-timeout-ms']) : 10_000,
  });
  process.stdout.write(`Wrote ${result.queries.length} query results to ${resolve(args.output || 'memory-ab-results')}\n`);
}
