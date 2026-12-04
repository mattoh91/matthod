import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { cpSync, mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import {
  bm25Rank, collectAllowedInputs, retrieve, runBenchmark, staleFingerprintDetection, tokenize,
} from '../../scripts/matt-matt-memory-ab.mjs';

const root = resolve('tests/memory-ab/fixtures/project');
const memory = resolve('tests/memory-ab/fixtures/memory');
const temporary = mkdtempSync(join(tmpdir(), 'matt-matt-memory-ab-tests-'));
const project = join(temporary, 'project');
const projectMemory = join(temporary, 'memory');

function setupProject() {
  cpSync(root, project, { recursive: true });
  cpSync(memory, projectMemory, { recursive: true });
  execFileSync('git', ['init', '--quiet'], { cwd: project });
  execFileSync('git', ['config', 'user.email', 'test@example.invalid'], { cwd: project });
  execFileSync('git', ['config', 'user.name', 'Test'], { cwd: project });
  execFileSync('git', ['add', '--force', '.'], { cwd: project });
  execFileSync('git', ['commit', '--quiet', '-m', 'fixture'], { cwd: project });
}

try {
  setupProject();

  const taxPack = retrieve(project, projectMemory, 'Singapore Australia tax calculation', { maxBytes: 2_000, maxResults: 8, maxExcerptBytes: 300 });
  assert(taxPack.results.some((result) => result.path === 'src/tax.js'), 'ranking returns tax implementation');
  assert(taxPack.results.some((result) => result.path.endsWith('spec_001_tax.md')), 'ranking returns tax spec');
  const repeatedTokens = tokenize('tax tax tax');
  assert.equal(repeatedTokens.length, 3, 'document tokenization retains term frequency');
  const frequencyRanks = bm25Rank('tax', [
    { path: 'repeated', text: 'tax tax tax' },
    { path: 'single', text: 'tax other other' },
  ]);
  assert(frequencyRanks.find((item) => item.path === 'repeated').score > frequencyRanks.find((item) => item.path === 'single').score, 'BM25 rewards repeated document terms');
  console.log('[PASS] deterministic BM25 ranking preserves term frequency');

  const smallPack = retrieve(project, projectMemory, 'checkout tax audit', { maxBytes: 500, maxResults: 8 });
  assert(smallPack.actual_pack_bytes <= 500, 'full serialized retrieval pack obeys the budget');
  assert(smallPack.results.length > 0, 'full-pack budget can retain a useful result');
  assert.throws(() => retrieve(project, projectMemory, 'tax', { maxBytes: 1 }), /maxBytes is too small/, 'too-small pack budget fails clearly');
  assert.throws(() => retrieve(project, projectMemory, 'tax', { maxResults: 0 }), /maxResults must be a positive finite integer/, 'zero maxResults fails clearly');
  assert.throws(() => retrieve(project, projectMemory, 'tax', { maxExcerptBytes: Number.NaN }), /maxExcerptBytes must be a positive finite integer/, 'invalid maxExcerptBytes fails clearly');
  console.log('[PASS] full-pack budget and retrieval option validation are enforced');

  const boundedLongPack = retrieve(project, projectMemory, 'Singapore Australia tax calculation', { maxBytes: 2_000, maxResults: 8, maxExcerptBytes: 300 });
  const longResult = boundedLongPack.results.find((result) => result.path === 'docs/long-tax.md');
  assert(longResult && longResult.excerpt_bytes <= 300, 'long top-ranked excerpt is capped');
  assert(boundedLongPack.results.some((result) => result.path === 'src/tax.js'), 'excerpt cap leaves room for tax implementation');
  assert(boundedLongPack.results.some((result) => result.path.endsWith('spec_001_tax.md')), 'excerpt cap leaves room for tax specification');
  console.log('[PASS] per-excerpt cap preserves multiple relevant paths');

  const allowed = collectAllowedInputs(project, projectMemory).map((input) => input.path);
  assert(!allowed.some((path) => path.includes('.env')), 'secret-shaped .env is excluded');
  assert(!allowed.some((path) => path.includes('raw-transcript')), 'raw transcript is excluded');
  assert(!allowed.includes('notes.md'), 'tracked text outside approved roots is excluded');
  assert(allowed.includes('memory/MEMORY.md'), 'approved memory is included');
  const repoMapPack = retrieve(project, projectMemory, 'docs src checkout', { maxBytes: 2_000, maxResults: 8 });
  assert(repoMapPack.results.every((result) => !result.excerpt.includes('.env') && !result.excerpt.includes('SESSIONS/raw-transcript.md')), 'retrieval text never exposes excluded paths');
  console.log('[PASS] allowlist and repo map exclude secret and raw-session paths');

  const credentialPack = retrieve(project, projectMemory, 'credential handling API key', { maxBytes: 1_000, maxResults: 8 });
  const credentialResult = credentialPack.results.find((result) => result.path === 'docs/credential-notes.md');
  assert(credentialResult, 'tracked documentation with a credential assignment remains retrievable');
  for (const value of ['fixture-api-key-must-not-escape', 'fixture-yaml-api-key-must-not-escape', 'fixture-json-api-key-must-not-escape']) {
    assert(!credentialResult.excerpt.includes(value), `credential value ${value} is redacted`);
  }
  assert(credentialResult.excerpt.includes('[REDACTED]'), 'credential redaction marker is present');
  console.log('[PASS] retrievable documentation redacts common assignment shapes');

  const baseline = staleFingerprintDetection(project, projectMemory).snapshot;
  writeFileSync(join(project, 'src/tax.js'), `${readFileSync(join(project, 'src/tax.js'), 'utf8')}\n// changed after snapshot\n`);
  const stale = staleFingerprintDetection(project, projectMemory, baseline);
  assert(stale.detected && stale.stale_paths.includes('src/tax.js'), 'changed source fingerprint is stale');
  console.log('[PASS] stale source fingerprint is detected');

  const outA = join(temporary, 'out-a');
  const outB = join(temporary, 'out-b');
  const common = {
    fixture: root, memoryDir: memory, queriesFile: resolve('tests/memory-ab/fixtures/queries.json'),
    maxBytes: 3_500, maxResults: 8, maxExcerptBytes: 1_000, armATimeoutMs: 10_000,
  };
  const runA = runBenchmark({ ...common, outputDir: outA });
  const runB = runBenchmark({ ...common, outputDir: outB });
  assert.equal(runA.live_agent_behavior.status, 'not_measured', 'no trace remains explicitly unmeasured');
  assert(readFileSync(join(outA, 'memory-ab.md'), 'utf8').includes('No repository-search reduction is claimed'), 'report is honest without trace');
  const deterministicB = (run) => run.queries.map(({ B }) => {
    const { latency_ms, ...content } = B;
    return content;
  });
  assert.deepEqual(deterministicB(runA), deterministicB(runB), 'retrieval content repeats exactly when timings are excluded');
  assert(runA.queries.every((row) => row.B.total_context_bytes <= 3_500), 'all full retrieval packs respect the budget');
  assert(runA.queries.every((row) => Number.isFinite(row.A.latency_ms) && Number.isFinite(row.B.latency_ms)), 'both arms expose per-query latency');
  assert(readFileSync(join(outA, 'memory-ab.md'), 'utf8').includes('B latency ms'), 'Markdown report includes A/B latency columns');
  const trace = join(temporary, 'trace.jsonl');
  writeFileSync(trace, [
    JSON.stringify({ arm: 'A', query_id: 'tax-policy', event: 'search' }),
    JSON.stringify({ arm: 'B', query_id: 'tax-policy', event: 'read', path: 'src/tax.js', sequence: 2 }),
    JSON.stringify({ arm: 'B', query_id: 'tax-policy', event: 'success', success: true }),
  ].join('\n'));
  const traced = runBenchmark({ ...common, outputDir: join(temporary, 'traced'), traceFile: trace, armATimeoutMs: 1 });
  assert.equal(traced.live_agent_behavior.status, 'measured_from_supplied_trace', 'normalized trace is reported as measured input');
  assert.equal(traced.live_agent_behavior.arms.B.first_relevant_file_discovery.path, 'src/tax.js', 'trace reports first relevant read');
  console.log('[PASS] report honesty, trace metrics, full-pack budgets, and retrieval repeatability');

  const timeoutRun = runBenchmark({ ...common, outputDir: join(temporary, 'timeout'), armATimeoutMs: 1 });
  assert(timeoutRun.queries.every((row) => row.A.status === 'timeout'), 'Arm A timeout is recorded, not thrown');
  assert.equal(timeoutRun.queries[0].A.total_context_bytes, null, 'timed-out Arm A is not compared by bytes');
  console.log('[PASS] Arm A timeout is bounded and reported');
} finally {
  rmSync(temporary, { recursive: true, force: true });
}
