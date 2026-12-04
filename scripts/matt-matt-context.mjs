#!/usr/bin/env node
/**
 * Read-only, dependency-free project context retrieval for matt-matt.
 *
 * Canonical matt-matt artifacts are always eligible. Source, tests, docs, and
 * guidance are eligible only when Git tracks them and they sit under the
 * reviewed allowlist. This intentionally does not capture raw sessions.
 */
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, lstatSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { basename, join, relative, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

export const DEFAULT_MAX_BYTES = 6_000;
export const DEFAULT_MAX_EXCERPT_BYTES = 800;
export const DEFAULT_MAX_RESULTS = 8;
// Fixed cap prevents an allowlisted source file from dominating memory or startup time.
export const MAX_INDEXED_FILE_BYTES = 512 * 1024;

const EXCLUDED_DIRECTORIES = new Set([
  '.git', 'node_modules', 'vendor', 'dist', 'build', 'coverage', '.next', '.cache',
  'secrets', '.secrets', '.aws', '.ssh', 'SESSIONS',
]);
const SECRET_NAME = /^(?:\.env(?:\.|$)|\.npmrc$|\.netrc$|\.pypirc$)|(?:^|[._-])(?:id_rsa|id_ed25519|private[._-]?key)(?:[._-]|$)/i;
const CANONICAL_EXCLUDED_NAMES = new Set(['CANDIDATES.jsonl']);
const TEXT_EXTENSIONS = new Set([
  '.c', '.cc', '.cpp', '.cs', '.css', '.go', '.html', '.java', '.js', '.json',
  '.jsx', '.kt', '.mjs', '.md', '.py', '.rb', '.rs', '.sh', '.sql', '.swift',
  '.ts', '.tsx', '.vue', '.yaml', '.yml', '.toml', '.txt', '.xml',
]);
const TRACKED_CONTENT_ROOTS = new Set([
  'src', 'test', 'tests', 'docs', 'app', 'lib', 'packages', 'cmd', 'internal',
  'client', 'server', 'api', 'components', 'pages', 'routes', 'hooks', 'scripts',
  'skills', 'commands', 'agents',
]);
const ROOT_DOCUMENTS = new Set(['AGENTS.md', 'CLAUDE.md', 'README.md']);

function sha256(value) {
  return createHash('sha256').update(value).digest('hex');
}

function utf8Bytes(value) {
  return Buffer.byteLength(value, 'utf8');
}

function safeRelative(root, file) {
  return relative(root, file).split(sep).join('/');
}

function isTextFile(file) {
  return !readFileSync(file).includes(0);
}

function isExcluded(relativePath) {
  const parts = relativePath.split('/');
  return parts.some((part) => EXCLUDED_DIRECTORIES.has(part))
    || SECRET_NAME.test(basename(relativePath));
}

function walk(root, predicate = () => true) {
  const found = [];
  if (!existsSync(root)) return found;
  for (const entry of readdirSync(root, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    const file = join(root, entry.name);
    // Dirent deliberately excludes symbolic links: never traverse outside roots.
    if (entry.isDirectory()) {
      if (!EXCLUDED_DIRECTORIES.has(entry.name)) found.push(...walk(file, predicate));
    } else if (entry.isFile() && predicate(file)) {
      found.push(file);
    }
  }
  return found;
}

function git(root, args) {
  try {
    return execFileSync('git', args, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] });
  } catch {
    return '';
  }
}

export function slugFromRemote(remote) {
  const value = String(remote || '').trim();
  let repository = value;
  try {
    const parsed = new URL(value);
    repository = `${parsed.hostname}${parsed.pathname}`;
  } catch {
    // Handles scp-like Git remotes such as git@github.com:org/repo.git.
    repository = value.replace(/^[^@/]+@/, '').replace(':', '/');
  }
  return repository.replace(/\.git$/, '').replace(/[^A-Za-z0-9._/-]+/g, '-').replace(/[/]+/g, '-').toLowerCase();
}

export function projectSlug(root = process.cwd()) {
  const remote = git(root, ['remote', 'get-url', 'origin']);
  return remote ? slugFromRemote(remote) : basename(resolve(root)).replace(/[^a-z0-9._-]+/gi, '-').toLowerCase();
}

export function deriveMemoryDir(root = process.cwd(), home = process.env.HOME || '') {
  return home ? join(home, '.matt-matt', 'memory', projectSlug(root)) : '';
}

export function tokenize(text) {
  return text.toLowerCase().replaceAll('_', ' ').replaceAll('-', ' ').match(/[a-z0-9./]{2,}/g) || [];
}

function splitMarkdown(text) {
  const lines = text.split(/\r?\n/);
  const chunks = [];
  let start = 0;
  for (let index = 1; index < lines.length; index += 1) {
    if (/^#{1,6}\s+/.test(lines[index])) {
      chunks.push({ start: start + 1, end: index, text: lines.slice(start, index).join('\n') });
      start = index;
    }
  }
  chunks.push({ start: start + 1, end: lines.length, text: lines.slice(start).join('\n') });
  return chunks.filter((chunk) => chunk.text.trim());
}

function splitFixed(text, size = 80) {
  const lines = text.split(/\r?\n/);
  const chunks = [];
  for (let start = 0; start < lines.length; start += size) {
    chunks.push({ start: start + 1, end: Math.min(start + size, lines.length), text: lines.slice(start, start + size).join('\n') });
  }
  return chunks.filter((chunk) => chunk.text.trim());
}

function approvedMemoryFiles(memoryDir) {
  if (!memoryDir || !existsSync(memoryDir)) return [];
  return ['MEMORY.md', 'FAILURES.md', 'PROJECT_MEMORY.md']
    .map((name) => join(memoryDir, name))
    .filter((file) => existsSync(file) && lstatSync(file).isFile());
}

function isAllowedTrackedPath(path) {
  if (isExcluded(path)) return false;
  const parts = path.split('/');
  const extension = `.${basename(path).split('.').pop()}`;
  return (parts.length === 1 && ROOT_DOCUMENTS.has(parts[0]))
    || (parts.length > 1 && TRACKED_CONTENT_ROOTS.has(parts[0]) && TEXT_EXTENSIONS.has(extension));
}

function isCanonicalFile(root, file) {
  const path = safeRelative(root, file);
  return !isExcluded(path)
    && !CANONICAL_EXCLUDED_NAMES.has(basename(path))
    && TEXT_EXTENSIONS.has(`.${basename(path).split('.').pop()}`);
}
export function redactSensitiveText(text) {
  const credentialAssignment = /^(\s*(?:[\[{,]\s*)?(?:export\s+)?["']?(?:[a-z][a-z0-9_]*?)?(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|credential)[a-z0-9_]*["']?\s*[:=]\s*).+$/gim;
  const privateKeyBlock = /-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----/g;
  return text.replace(credentialAssignment, (match, prefix) => `${prefix}[REDACTED]`)
    .replace(privateKeyBlock, '[REDACTED PRIVATE KEY]');
}

export function collectAllowedInputs(root, memoryDir) {
  const trackedOutput = git(root, ['ls-files', '-z']);
  const trackedPaths = trackedOutput ? trackedOutput.split('\0').filter(Boolean).sort() : [];
  const tracked = new Set(trackedPaths);
  const files = new Map();
  const add = (file, kind, pathRoot = root, gitTracked = false) => {
    if (!existsSync(file)) return;
    const details = lstatSync(file);
    if (!details.isFile() || details.isSymbolicLink() || statSync(file).size > MAX_INDEXED_FILE_BYTES || !isTextFile(file)) return;
    const path = pathRoot === root ? safeRelative(root, file) : `memory/${basename(file)}`;
    if (isExcluded(path) || files.has(path)) return;
    files.set(path, { file, path, kind, git_tracked: gitTracked });
  };

  for (const folder of ['.matt-matt/docs', '.matt-matt/plans']) {
    for (const file of walk(join(root, folder), (candidate) => isCanonicalFile(root, candidate))) {
      const path = safeRelative(root, file);
      add(file, 'canonical', root, tracked.has(path));
    }
  }
  for (const file of approvedMemoryFiles(memoryDir)) add(file, 'approved_memory', memoryDir, false);
  // Iterate Git's index instead of walking the full checkout. Arbitrary untracked source stays out.
  for (const path of trackedPaths) {
    if (!isAllowedTrackedPath(path)) continue;
    add(join(root, path), 'tracked', root, true);
  }
  return [...files.values()].sort((a, b) => a.path.localeCompare(b.path) || a.kind.localeCompare(b.kind));
}
function dirtyPathsFromGit(root) {
  const status = git(root, ['status', '--porcelain=v1', '-z', '--untracked-files=all']);
  const paths = new Set();
  const records = status ? status.split('\0') : [];
  for (let index = 0; index < records.length; index += 1) {
    const record = records[index];
    if (!record || record.length < 4) continue;
    const code = record.slice(0, 2);
    paths.add(record.slice(3).replaceAll('\\', '/'));
    if ((code.includes('R') || code.includes('C')) && records[index + 1]) paths.add(records[++index].replaceAll('\\', '/'));
  }
  return paths;
}

function provenance(input, head, dirtyPaths) {
  if (input.kind === 'approved_memory') return { head, worktree_freshness: 'external_memory' };
  if (!input.git_tracked) return { head, worktree_freshness: 'untracked' };
  if (head === 'UNAVAILABLE') return { head, worktree_freshness: 'git_unavailable' };
  return { head, worktree_freshness: dirtyPaths.has(input.path) ? 'modified' : 'matches_HEAD' };
}
function makeChunks(root, memoryDir) {
  const head = git(root, ['rev-parse', 'HEAD']).trim() || 'UNAVAILABLE';
  const dirtyPaths = dirtyPathsFromGit(root);
  const inputs = collectAllowedInputs(root, memoryDir);
  const chunks = [];
  for (const input of inputs) {
    const originalText = readFileSync(input.file, 'utf8');
    const text = redactSensitiveText(originalText);
    const sourceHash = sha256(originalText);
    const pieces = input.path.endsWith('.md') ? splitMarkdown(text) : splitFixed(text);
    for (const piece of pieces) {
      chunks.push({ path: input.path, kind: input.kind, start_line: piece.start, end_line: piece.end, text: piece.text,
        content_sha256: sourceHash, ...provenance(input, head, dirtyPaths) });
    }
  }
  const mapText = inputs.filter((input) => input.kind !== 'approved_memory').map((input) => input.path).sort().join('\n');
  if (mapText) {
    chunks.push({ path: '[repo-map]', kind: 'git_metadata', start_line: 1, end_line: mapText.split('\n').length,
      text: mapText, content_sha256: sha256(mapText), head, worktree_freshness: head === 'UNAVAILABLE' ? 'unavailable' : 'derived_from_current_worktree' });
  }
  return chunks;
}

export function bm25Rank(query, chunks) {
  const terms = [...new Set(tokenize(query))];
  const docs = chunks.map((chunk) => tokenize(chunk.text));
  const averageLength = docs.reduce((sum, doc) => sum + doc.length, 0) / Math.max(docs.length, 1);
  const documentFrequency = new Map();
  for (const doc of docs) for (const term of new Set(doc)) documentFrequency.set(term, (documentFrequency.get(term) || 0) + 1);
  return chunks.map((chunk, index) => {
    const frequency = new Map();
    for (const term of docs[index]) frequency.set(term, (frequency.get(term) || 0) + 1);
    let score = 0;
    let matchedTerms = 0;
    for (const term of terms) {
      const tf = frequency.get(term) || 0;
      if (!tf) continue;
      matchedTerms += 1;
      const df = documentFrequency.get(term) || 0;
      const idf = Math.log(1 + ((docs.length - df + 0.5) / (df + 0.5)));
      score += idf * ((tf * 2) / (tf + 1.2 * (1 - 0.75 + 0.75 * (docs[index].length / Math.max(averageLength, 1)))));
    }
    return { ...chunk, matched_terms: matchedTerms, score: Number(score.toFixed(8)) };
  }).filter((chunk) => chunk.score > 0)
    .sort((a, b) => b.score - a.score || a.path.localeCompare(b.path) || a.start_line - b.start_line);
}

function truncateUtf8(text, maxBytes) {
  const encoded = Buffer.from(text, 'utf8');
  if (encoded.length <= maxBytes) return text;
  return encoded.subarray(0, Math.max(0, maxBytes)).toString('utf8').replace(/\uFFFD$/, '');
}

function serializedPackBytes(pack) {
  return utf8Bytes(JSON.stringify(pack));
}

function requirePositiveFiniteInteger(name, value) {
  if (!Number.isFinite(value) || !Number.isInteger(value) || value <= 0) throw new Error(`${name} must be a positive finite integer; received ${value}`);
}

export function validateRetrievalOptions(maxBytes, maxResults, maxExcerptBytes) {
  requirePositiveFiniteInteger('maxBytes', maxBytes);
  requirePositiveFiniteInteger('maxResults', maxResults);
  requirePositiveFiniteInteger('maxExcerptBytes', maxExcerptBytes);
  if (maxBytes < serializedPackBytes({ budget_bytes: maxBytes, max_excerpt_bytes: maxExcerptBytes, results: [] })) {
    throw new Error(`maxBytes is too small to serialize an empty retrieval pack; received ${maxBytes}`);
  }
}

function fitCandidate(results, chunk, maxBytes, maxExcerptBytes) {
  const fullBytes = utf8Bytes(chunk.text);
  let low = 1;
  let high = Math.min(fullBytes, maxExcerptBytes);
  let best = null;
  while (low <= high) {
    const middle = Math.floor((low + high) / 2);
    const excerpt = truncateUtf8(chunk.text, middle);
    const excerptBytes = utf8Bytes(excerpt);
    if (!excerptBytes) { low = middle + 1; continue; }
    const { text: ignoredText, ...locator } = chunk;
    const candidate = { ...locator, excerpt, excerpt_bytes: excerptBytes, truncated: excerptBytes < fullBytes };
    const pack = { budget_bytes: maxBytes, max_excerpt_bytes: maxExcerptBytes, results: [...results, candidate] };
    if (serializedPackBytes(pack) <= maxBytes) { best = candidate; low = middle + 1; } else high = middle - 1;
  }
  return best;
}

export function retrieve(root, memoryDir, query, options = {}) {
  const maxBytes = options.maxBytes ?? DEFAULT_MAX_BYTES;
  const maxResults = options.maxResults ?? DEFAULT_MAX_RESULTS;
  const maxExcerptBytes = options.maxExcerptBytes ?? DEFAULT_MAX_EXCERPT_BYTES;
  validateRetrievalOptions(maxBytes, maxResults, maxExcerptBytes);
  const results = [];
  const selectedPaths = new Set();
  for (const chunk of bm25Rank(query, makeChunks(root, memoryDir))) {
    if (results.length >= maxResults || selectedPaths.has(chunk.path)) continue;
    const candidate = fitCandidate(results, chunk, maxBytes, maxExcerptBytes);
    if (candidate) { results.push(candidate); selectedPaths.add(chunk.path); }
  }
  const pack = { budget_bytes: maxBytes, max_excerpt_bytes: maxExcerptBytes, results };
  const actualPackBytes = serializedPackBytes(pack);
  // Diagnostics stay available to programmatic callers without expanding the wire pack.
  Object.defineProperties(pack, {
    actual_excerpt_bytes: { value: results.reduce((sum, result) => sum + result.excerpt_bytes, 0), enumerable: false },
    actual_pack_bytes: { value: actualPackBytes, enumerable: false },
    estimated_tokens: { value: Math.ceil(actualPackBytes / 4), enumerable: false },
  });
  return pack;
}

function parseArgs(args) {
  const values = {};
  for (let index = 0; index < args.length; index += 1) {
    const token = args[index];
    if (!token.startsWith('--')) throw new Error(`unexpected argument: ${token}`);
    const name = token.slice(2);
    if (!['project-root', 'memory-dir', 'query', 'max-bytes', 'max-results', 'max-excerpt-bytes', 'format'].includes(name)) throw new Error(`unknown option: ${token}`);
    if (index + 1 >= args.length || args[index + 1].startsWith('--')) throw new Error(`missing value for ${token}`);
    values[name] = args[index + 1];
    index += 1;
  }
  return values;
}

export function formatContextText(pack) {
  const header = `matt-matt bounded context: ${pack.results.length} result(s), ${pack.actual_pack_bytes}/${pack.budget_bytes} serialized bytes.`;
  const body = pack.results.map((result) => [
    `### ${result.path}:${result.start_line}-${result.end_line} score=${result.score} sha256=${result.content_sha256} head=${result.head} freshness=${result.worktree_freshness}`,
    result.excerpt,
  ].join('\n')).join('\n\n');
  return `${header}${body ? `\n\n${body}` : ''}\n`;
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.query) throw new Error('--query is required');
  const root = resolve(args['project-root'] || '.');
  const memoryDir = args['memory-dir'] ? resolve(args['memory-dir']) : deriveMemoryDir(root);
  const pack = retrieve(root, memoryDir, args.query, {
    maxBytes: args['max-bytes'] ? Number(args['max-bytes']) : DEFAULT_MAX_BYTES,
    maxResults: args['max-results'] ? Number(args['max-results']) : DEFAULT_MAX_RESULTS,
    maxExcerptBytes: args['max-excerpt-bytes'] ? Number(args['max-excerpt-bytes']) : DEFAULT_MAX_EXCERPT_BYTES,
  });
  const output = args.format === 'text' ? formatContextText(pack) : args.format === 'json' || !args.format ? JSON.stringify(pack) : (() => { throw new Error('--format must be json or text'); })();
  process.stdout.write(`${output}\n`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try { main(); } catch (error) { process.stderr.write(`matt-matt-context: ${error.message}\n`); process.exitCode = 2; }
}
