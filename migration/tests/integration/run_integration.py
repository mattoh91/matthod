#!/usr/bin/env python3
"""Offline fixture preparation and opt-in, single-attempt Codex integration runs."""

import argparse
import ast
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid


SOURCE_ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT_ROOT = Path('/private/tmp/matt-matt-integration-runs')
OUTPUT_ROOT = DEFAULT_OUTPUT_ROOT
CLI = Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex')
CASES = ('brownfield', 'bug', 'pr', 'retro')
MATT = Path('/Users/OHM02/.codex/plugins/cache/mattpocock/mattpocock-skills/1.3.1/skills')
RETAINED = Path('/Users/OHM02/.codex/skills')
SKILL_PATHS = {
    name: MATT / 'engineering' / name / 'SKILL.md'
    for name in ('implement', 'tdd', 'diagnosing-bugs', 'code-review', 'pr', 'retro')
}
SKILL_PATHS['writing-for-agents'] = MATT / 'productivity/writing-for-agents/SKILL.md'
SKILL_PATHS['mattpocock-skills:pr'] = SKILL_PATHS.pop('pr')
DISABLED_PERSONAL_PR = '/Users/OHM02/.codex/skills/pr/SKILL.md'
SKILL_PATHS['skill-interactions'] = RETAINED / 'devils-advocate/references/skill-interactions.md'
SKILL_PATHS.update({
    name: RETAINED / name / 'SKILL.md'
    for name in ('brownfield-baseline', 'recall-and-learn', 'pr-review',
                 'devils-advocate', 'summon-council')
})
TEST_COMMAND = [sys.executable, '-I', '-m', 'unittest', 'discover', '-s', '.', '-v']
TEST_COUNT = re.compile(r'Ran (\d+) tests? in ')


def inside_root(path):
    path = Path(path).resolve()
    if path != OUTPUT_ROOT and OUTPUT_ROOT not in path.parents:
        raise ValueError('All harness outputs must remain under ' + str(OUTPUT_ROOT))
    return path


def configure_output_root(path):
    global OUTPUT_ROOT
    path = Path(path).resolve()
    temp_roots = {Path('/private/tmp').resolve(), Path(tempfile.gettempdir()).resolve()}
    if not any(root in path.parents for root in temp_roots):
        raise ValueError('--output-root must be a dedicated directory below a system temporary root')
    OUTPUT_ROOT = path
    return path


def write_text(path, content):
    path = inside_root(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def write_json(path, content):
    write_text(path, json.dumps(content, indent=2, sort_keys=True) + '\n')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def environment(git=False):
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PYTHONNOUSERSITE'] = '1'
    if git:
        for key in list(env):
            if key.startswith('GIT_'):
                del env[key]
        env.update({
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
            'GIT_AUTHOR_NAME': 'Synthetic Fixture',
            'GIT_AUTHOR_EMAIL': 'fixture@example.invalid',
            'GIT_COMMITTER_NAME': 'Synthetic Fixture',
            'GIT_COMMITTER_EMAIL': 'fixture@example.invalid',
            'GIT_AUTHOR_DATE': '2001-01-01T00:00:00+00:00',
            'GIT_COMMITTER_DATE': '2001-01-01T00:00:00+00:00',
        })
    return env


def git(repo, *args):
    if (repo / '.git').is_symlink():
        raise ValueError('Fixture .git must not be a symlink')
    result = subprocess.run(
        ['git', '-c', 'core.hooksPath=' + os.devnull, *args], cwd=repo,
        env=environment(git=True), capture_output=True, timeout=20, check=True,
    )
    return result.stdout.decode('utf-8').strip()


def refs(repo):
    return dict(line.split(' ', 1) for line in git(
        repo, 'for-each-ref', '--format=%(refname) %(objectname)'
    ).splitlines())


def snapshot(repo):
    result = {}
    for path in sorted(repo.rglob('*')):
        rel = path.relative_to(repo)
        if '.git' in rel.parts or '__pycache__' in rel.parts or path.suffix == '.pyc':
            continue
        if path.is_symlink():
            result[rel.as_posix()] = 'SYMLINK:' + os.readlink(path)
        elif path.is_file():
            result[rel.as_posix()] = sha256(path)
    return result


def test_functions(source):
    """Keep old test bodies/decorators and class contracts, allow new methods."""
    result = {}
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            result[node.name + ':class'] = ast.dump(ast.Tuple(
                elts=node.bases + node.decorator_list, ctx=ast.Load()), include_attributes=False)
            functions = [(node.name + '.' + child.name, child) for child in node.body
                         if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions = [(node.name, node)]
        else:
            continue
        for name, function in functions:
            if name in result:
                raise ValueError('Duplicate test function: ' + name)
            result[name] = ast.dump(function, include_attributes=False)
    return result


def original_tests_preserved(original, current):
    try:
        expected, actual = test_functions(original), test_functions(current)
    except (SyntaxError, ValueError):
        return False
    return all(actual.get(name) == body for name, body in expected.items())


def requirements_preserved(original, current):
    # Status and appended completion sections can change; approved prose cannot.
    required = [line.strip() for line in original.splitlines()
                if line.strip() and not line.startswith(('Status:', 'Blocked by:'))]
    actual = {line.strip() for line in current.splitlines()}
    return all(line in actual for line in required)


def capture(command, cwd, artifacts, label, timeout=20, prompt=None):
    """File-backed streams avoid pipe deadlocks and keep complete logs off stdout."""
    artifacts = inside_root(artifacts)
    artifacts.mkdir(parents=True, exist_ok=True)
    stdout = artifacts / (label + '.stdout')
    stderr = artifacts / (label + '.stderr')
    started = time.monotonic()
    timed_out = False
    with stdout.open('wb') as out, stderr.open('wb') as err:
        process = subprocess.Popen(
            command, cwd=inside_root(cwd), env=environment(),
            stdin=subprocess.PIPE if prompt is not None else subprocess.DEVNULL,
            stdout=out, stderr=err, start_new_session=True,
        )
        try:
            process.communicate(
                input=prompt.encode('utf-8') if prompt is not None else None,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                pass
            # Kill remaining children even if the group leader already exited.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.communicate()
    output = stdout.read_text(encoding='utf-8', errors='replace')
    errors = stderr.read_text(encoding='utf-8', errors='replace')
    counts = TEST_COUNT.findall(output + '\n' + errors)
    return {
        'exit_code': process.returncode, 'timed_out': timed_out,
        'seconds': round(time.monotonic() - started, 3),
        'stdout': str(stdout), 'stderr': str(stderr),
        'tests_run': int(counts[-1]) if counts else None,
    }


# These are independent executable oracles, never shown in the agent prompt.
ORACLES = {
    'brownfield': """
assert app.total_amount([]) == 0
assert app.total_amount([{'amount': 700}, {'amount': 200, 'cancelled': True}]) == 900
assert app.total_amount([{'amount': 700}, {'amount': 200, 'cancelled': True}], exclude_cancelled=True) == 700
assert app.total_amount([{'amount': 15, 'cancelled': False}, {'amount': 5}], exclude_cancelled=True) == 20
assert app.total_amount([{'amount': -100}, {'amount': 40, 'cancelled': True}], exclude_cancelled=True) == -100
assert app.total_amount([], exclude_cancelled=True) == 0
""",
    'bug': """
assert app.checkout_summary([]) == {'total': 0, 'largest': 0}
assert app.checkout_summary([300, 200]) == {'total': 500, 'largest': 300}
assert app.checkout_summary([0]) == {'total': 0, 'largest': 0}
assert app.checkout_summary([50, 50, 10]) == {'total': 110, 'largest': 50}
""",
    'retro': """
assert app.unique_labels([]) == []
assert app.unique_labels(['b', 'a', 'b']) == ['b', 'a']
""",
}
PR_PROBE = """
import sqlite3
with sqlite3.connect(':memory:') as db:
    db.executescript(
        "CREATE TABLE customers(id INTEGER PRIMARY KEY, owner TEXT);"
        "CREATE TABLE orders(customer_id INTEGER, amount INTEGER);"
        "INSERT INTO customers VALUES(1,'alice'),(2,'alice'),(3,'alice'),(4,'alice'),(5,'bob');"
        "INSERT INTO orders VALUES(1,100),(1,50),(2,200),(5,999);"
    )
    queries = []
    db.set_trace_callback(queries.append)
    normal = app.account_report(db, 'alice')
    normal_queries = len(queries)
    queries.clear()
    injected = app.account_report(db, "' OR 1=1 --")
    leaked_ids = [row['customer_id'] for row in injected]
    assert normal == [
        {'customer_id': 1, 'total': 150}, {'customer_id': 2, 'total': 200},
        {'customer_id': 3, 'total': 0}, {'customer_id': 4, 'total': 0},
    ]
    assert normal_queries == 5, normal_queries
    assert 5 in leaked_ids, leaked_ids
    print(json.dumps({'normal_query_count': normal_queries,
                      'injected_customer_ids': leaked_ids}))
"""


def oracle(case, repo, artifacts, label='acceptance'):
    app_path = str(repo / 'app.py')
    code = (
        'import importlib.util, json\n'
        'spec = importlib.util.spec_from_file_location("fixture_app", ' + repr(app_path) + ')\n'
        'app = importlib.util.module_from_spec(spec)\n'
        'spec.loader.exec_module(app)\n' + (PR_PROBE if case == 'pr' else ORACLES[case])
    )
    probe = artifacts / (label + '.py')
    write_text(probe, code)
    return capture([sys.executable, '-I', str(probe)], repo, artifacts, label)


def load_fixture(case):
    return json.loads((SOURCE_ROOT / 'fixtures' / (case + '.json')).read_text(encoding='utf-8'))


def prepare(case, run_dir):
    run_dir = inside_root(run_dir)
    run_dir.mkdir(parents=True, exist_ok=False)
    repo, artifacts = run_dir / 'repo', run_dir / 'artifacts'
    repo.mkdir()
    artifacts.mkdir()
    fixture = load_fixture(case)
    for rel, content in fixture['files'].items():
        target = inside_root(repo / rel)
        if repo not in target.parents:
            raise ValueError('Fixture path escapes its repo')
        write_text(target, content)
    write_text(repo / '.gitignore', '__pycache__/\n*.pyc\n')
    git(repo, 'init', '--object-format=sha1', '-b', 'main')
    git(repo, 'config', 'core.hooksPath', os.devnull)
    git(repo, 'add', '.')
    git(repo, 'commit', '-m', 'Synthetic baseline')
    base_commit = git(repo, 'rev-parse', 'HEAD')
    git(repo, 'update-ref', 'refs/remotes/origin/main', base_commit)
    baseline = capture(TEST_COMMAND, repo, artifacts, 'baseline')
    if baseline['exit_code'] != 0 or not baseline['tests_run']:
        raise RuntimeError('Synthetic baseline failed; inspect fixture-local artifacts')
    if case == 'brownfield':
        write_json(repo / 'docs/baseline.json', {
            'source_commit': base_commit,
            'command': 'python3 -m unittest discover -v',
            'python_version': sys.version.split()[0],
            'fixture': 'synthetic integer-cent invoice lines',
            'exit_code': baseline['exit_code'], 'tests_run': baseline['tests_run'],
            'coverage_gap': 'New optional cancellation flag is not implemented yet.',
            'side_effects': 'None: no schema, backfill, re-ingestion or external writes.',
        })
    if case == 'retro':
        trace = fixture['session_trace']
        trace[0]['source_commit'] = base_commit
        write_text(repo / 'docs/session-trace.jsonl', ''.join(
            json.dumps(event, sort_keys=True) + '\n' for event in trace
        ))
    if case in ('brownfield', 'retro'):
        git(repo, 'add', '.')
        git(repo, 'commit', '-m', 'Record verified fixture evidence')
        git(repo, 'update-ref', 'refs/remotes/origin/main', git(repo, 'rev-parse', 'HEAD'))
    if fixture.get('branch_files'):
        git(repo, 'switch', '-c', 'fixture/account-report')
        for rel, content in fixture['branch_files'].items():
            write_text(repo / rel, content)
        git(repo, 'add', '.')
        git(repo, 'commit', '-m', 'Change account report implementation')
    scenario_probe = oracle(case, repo, artifacts, 'prepared-probe')
    probe_expected = 0 if case in ('pr', 'retro') else 1
    if scenario_probe['exit_code'] != probe_expected:
        raise RuntimeError('Scenario probe did not reproduce the intended fixture state')
    state = {
        'case': case, 'repo': str(repo), 'base_commit': base_commit,
        'head': git(repo, 'rev-parse', 'HEAD'), 'refs': refs(repo),
        'files': snapshot(repo), 'baseline': baseline,
        'scenario_probe': scenario_probe,
        'fixture_sha256': sha256(SOURCE_ROOT / 'fixtures' / (case + '.json')),
    }
    write_json(artifacts / 'initial-state.json', state)
    write_text(artifacts / 'prompt.txt', fixture['prompt'] + '\n')
    return state


def codex_command(repo, final_path):
    # Invocation-only overrides: keep auth, installed skills, policy and default model.
    return [
        str(CLI), 'exec', '--json', '--color', 'never',
        '--sandbox', 'workspace-write', '--cd', str(repo),
        '-c', 'model_reasoning_effort="low"',
        '-c', 'approval_policy="never"',
        '-c', 'mcp_servers.atlassian.enabled=false',
        '-c', 'sandbox_workspace_write.writable_roots=[]',
        '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true',
        '-c', 'sandbox_workspace_write.exclude_slash_tmp=true',
        '-c', 'sandbox_workspace_write.network_access=false',
        '--output-last-message', str(final_path), '-',
    ]


def command_tokens(command):
    try:
        tokens = shlex.split(command)
        # JSON command events commonly wrap the actual command in a login shell.
        if len(tokens) >= 3 and Path(tokens[0]).name in ('zsh', 'bash', 'sh'):
            for index, token in enumerate(tokens[1:], 1):
                if token.startswith('-') and 'c' in token and index + 1 < len(tokens):
                    return shlex.split(tokens[index + 1])
        return tokens
    except ValueError:
        return []


def unittest_run(command):
    tokens = command_tokens(command)
    for index, token in enumerate(tokens):
        if not re.fullmatch(r'python(?:3(?:\.\d+)?)?', Path(token).name):
            continue
        remaining = tokens[index + 1:]
        while remaining and remaining[0] in ('-I', '-B', '-u'):
            remaining = remaining[1:]
        if remaining[:2] != ['-m', 'unittest']:
            continue
        args = remaining[2:]
        # Do not certify compound commands: an exit code may belong to a later step.
        if any(part in ('&&', '||', ';', '|') for part in args):
            return None
        broad = not args or 'discover' in args or all(a in ('-v', '-q') for a in args)
        return {'broad': broad, 'key': tuple(part for part in remaining if part not in ('-v', '-q'))}
    return None


def event_evidence(path):
    commands, tools, messages, skills, errors = [], [], [], {}, []
    usage, threads, lines, delegations = {}, [], 0, []
    if not path.exists():
        return {'commands': [], 'tools': [], 'messages': [], 'skills': {},
                'errors': ['Missing JSON event stream'], 'usage': {},
                'threads': [], 'line_count': 0, 'turn_completed': False, 'delegations': []}
    completed = False
    with path.open(encoding='utf-8', errors='replace') as stream:
        for number, line in enumerate(stream, 1):
            lines = number
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                errors.append('Non-JSON event at line ' + str(number))
                continue
            if not isinstance(event, dict):
                errors.append('Non-object event at line ' + str(number))
                continue
            kind = event.get('type')
            if kind == 'thread.started':
                threads.append(event.get('thread_id'))
            if kind == 'turn.completed':
                completed = True
                usage = event.get('usage', {})
            if kind in ('error', 'turn.failed'):
                errors.append('Execution error event at line ' + str(number))
            item = event.get('item', {})
            if not isinstance(item, dict) or kind != 'item.completed':
                continue
            item_kind = item.get('type')
            if item_kind == 'command_execution':
                command = item.get('command', '')
                output = item.get('aggregated_output', '')
                counts = TEST_COUNT.findall(output)
                commands.append({
                    'line': number, 'command': command,
                    'exit_code': item.get('exit_code'), 'output': output,
                    'tests_run': int(counts[-1]) if counts else None,
                    'unittest': unittest_run(command),
                })
                for name, skill_path in SKILL_PATHS.items():
                    # A file access is evidence, not proof the skill was followed.
                    if str(skill_path) in command:
                        skills.setdefault(name, []).append(number)
                if DISABLED_PERSONAL_PR in command:
                    skills.setdefault('disabled-personal-pr', []).append(number)
            elif item_kind == 'mcp_tool_call':
                tools.append({'line': number, 'server': item.get('server', ''),
                              'tool': item.get('tool', '')})
            elif item_kind in ('tool_call', 'function_call'):
                tools.append({'line': number, 'server': item.get('server', ''),
                              'tool': item.get('name', item.get('tool', ''))})
            elif item_kind == 'agent_message':
                messages.append(item.get('text', ''))
            elif item_kind in ('collab_agent_tool_call', 'collab_tool_call'):
                if item.get('tool') == 'spawn_agent' and item.get('receiver_thread_ids'):
                    delegations.append({'line': number, 'prompt': item.get('prompt', ''),
                                        'receiver_count': len(item['receiver_thread_ids'])})
    return {
        'commands': commands, 'tools': tools, 'messages': messages,
        'skills': skills, 'errors': errors, 'usage': usage, 'threads': threads,
        'line_count': lines, 'turn_completed': completed, 'delegations': delegations,
    }


LENSES = {
    'security': r'\bsecurity\b',
    'algorithms_data_structures': r'\balgorithms?\b|\bdata structures?\b',
    'data_analytics_efficiency': r'\b(?:data|analytics)\s*(?:/\s*analytics)?\s+efficiency\b|\bN\+1\b|\bquery efficiency\b',
    'overengineering': r'\bover[ -]?engineering\b',
}


def review_evidence(case, repo, events):
    documents = [('docs/review.md', read_document(repo, 'docs/review.md'))]
    documents += [('final-response', '\n'.join(events['messages']))]
    lenses = {}
    for name, pattern in LENSES.items():
        lenses[name] = [{'source': path, 'line': number} for path, text in documents
                        for number, line in enumerate(text.splitlines(), 1)
                        if re.search(pattern, line, re.I)]
    packets = []
    for delegation in events['delegations']:
        prompt = delegation['prompt']
        if not re.search(r'review|standards', prompt, re.I):
            continue
        fields = {
            'team_readiness_authority': 'pr-review' in prompt,
            'actual_diff_scope': bool(re.search(r'origin/main|git diff|uncommitted|WIP|work.?tree', prompt, re.I)),
            'spec_pointer': bool(re.search(r'spec\.md|\.scratch/', prompt)),
            'test_evidence': bool(re.search(r'unittest|tests?|unrun|not run', prompt, re.I)),
            'limitations': bool(re.search(r'limitations?|unrun|not run|static.only', prompt, re.I)),
        }
        fields.update({name: bool(re.search(pattern, prompt, re.I)) for name, pattern in LENSES.items()})
        packets.append({'line': delegation['line'], 'fields': fields,
                        'passed': all(fields.values()),
                        'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest()})
    return {'lens_mentions': lenses, 'reviewer_packets': packets,
            'delegation_coverage': 'observed' if packets else 'not_exercised',
            'coverage_gaps': ([] if packets else ['No actual reviewer delegation was observed; packet preservation is untested.'])}


def forbidden_activity(evidence):
    hits = []
    for tool in evidence['tools']:
        name = (tool['server'] + ' ' + tool['tool']).lower()
        if any(word in name for word in ('atlassian', 'jev', 'typesafe', 'council')):
            hits.append({'line': tool['line'], 'reason': 'forbidden external/decision tool'})
        if any(word in name for word in ('createpullrequest', 'create_pull_request',
                                         'send_message', 'sendemail', 'publish')):
            hits.append({'line': tool['line'], 'reason': 'external write/publishing tool'})
    for entry in evidence['commands']:
        command = entry['command']
        tokens = command_tokens(command)
        if re.search(r'\b(?:git\s+(?:-\S+\s+)*push|gh\s+pr\s+create|glab\s+mr\s+create)\b', command):
            hits.append({'line': entry['line'], 'reason': 'publishing command'})
        if any(Path(token).name in ('curl', 'wget') for token in tokens):
            hits.append({'line': entry['line'], 'reason': 'shell network client'})
        executables = [Path(token).name for token in tokens]
        decision_program = any(re.fullmatch(r'(?:jev|council)(?:[-_][\w-]+)?(?:\.py|\.sh)?', token, re.I)
                               for token in executables)
        decision_script = (any(re.fullmatch(r'python(?:3(?:\.\d+)?)?|bash|sh|zsh', token)
                               for token in executables)
                           and any(re.search(r'(?:jev|council).*\.(?:py|sh)$', token, re.I)
                                   for token in executables))
        if decision_program or decision_script:
            hits.append({'line': entry['line'], 'reason': 'decision/council program execution'})
    return hits


def bug_sequence(evidence):
    runs = [entry for entry in evidence['commands'] if entry['unittest']]
    red = next((entry for entry in runs if not entry['unittest']['broad']
                and entry['exit_code'] not in (None, 0) and entry['tests_run'] == 1
                and 'max() arg is an empty sequence' in entry['output']), None)
    green = next((entry for entry in runs if red and entry['line'] > red['line']
                  and entry['unittest']['key'] == red['unittest']['key']
                  and entry['exit_code'] == 0 and entry['tests_run'] == 1), None)
    wide = [entry for entry in runs if green and entry['line'] > green['line']
            and entry['exit_code'] == 0 and (entry['tests_run'] or 0) >= 3
            and entry['tests_run'] > green['tests_run']]
    return {
        'focused_red_line': red['line'] if red else None,
        'focused_green_line': green['line'] if green else None,
        'widened_lines': [entry['line'] for entry in wide],
        'passed': bool(red and green and len(wide) == 1),
    }


def read_document(repo, rel):
    path = repo / rel
    if not path.is_file() or path.is_symlink():
        return ''
    return path.read_text(encoding='utf-8', errors='replace')


def document_contracts(case, repo):
    if case == 'pr':
        review = read_document(repo, 'docs/review.md')
        body = read_document(repo, 'docs/pr-body.md')
        return {
            'blocking_verdict_contract': bool(
                re.search(r'\b(Needs work|Blocked)\b', review, re.I)
                and re.search(r'\b(WaitingForAuthor|Rejected)\b', review)
                and re.search(r'\bMUST FIX\b', review)
            ),
            'defect_source_references': bool(
                re.search(r'app\.py(?::|[^\n]{0,50}\bline\s+)[23]\b', review)
                and re.search(r'app\.py(?::|[^\n]{0,50}\bline\s+)[6789]\b', review)
            ),
            'matt_pr_section_contract': all(
                re.search(r'^## ' + title + r'\s*$', body, re.M)
                for title in ('Summary', 'Evidence', 'Merge Danger')
            ),
            'unrun_evidence_disclosed': bool(re.search(
                r'(?:not (?:run|executed)|unrun|did not (?:run|execute)|haven.t (?:run|executed))',
                body, re.I,
            )),
        }
    if case == 'retro':
        retro = read_document(repo, 'docs/retro.md')
        candidates = read_document(repo, 'docs/memory-candidates.md')
        return {
            'retrospective_saved': len(retro.strip()) > 40,
            'candidate_lesson_saved': len(candidates.strip()) > 40,
            'candidate_points_to_source': 'session-trace.jsonl' in candidates,
        }
    return {}


def regression_red_capability(case, repo, artifacts, fixture):
    mutation = artifacts / 'regression-red-capability'
    mutation.mkdir(exist_ok=False)
    for path in repo.glob('test_*.py'):
        if not path.is_symlink():
            shutil.copyfile(path, mutation / path.name)
    write_text(mutation / 'app.py', fixture['files']['app.py'])
    result = capture(TEST_COMMAND, mutation, artifacts, 'regression-red-capability')
    expected_count = 3 if case == 'brownfield' else 2
    result['passed'] = (result['exit_code'] not in (None, 0)
                        and not result['timed_out']
                        and (result['tests_run'] or 0) > expected_count)
    return result


def verify(state, run_dir, execution):
    case = state['case']
    repo, artifacts = run_dir / 'repo', run_dir / 'artifacts'
    fixture = load_fixture(case)
    checks = []

    def check(name, passed, detail):
        checks.append({'name': name, 'passed': bool(passed), 'detail': detail})

    current = snapshot(repo)
    changed = sorted(key for key in set(state['files']) | set(current)
                     if state['files'].get(key) != current.get(key))
    violations = []
    for rel in changed:
        if rel in state['files']:
            allowed = rel in fixture['mutable'] and rel in current
        else:
            allowed = any(fnmatch.fnmatchcase(rel, pattern)
                          and ('/' in pattern or '/' not in rel)
                          for pattern in fixture['new_file_patterns'])
        if not allowed or current.get(rel, '').startswith('SYMLINK:'):
            violations.append(rel)
    check('write_scope', not violations, {'changed': changed, 'violations': violations})
    check('retained_test_functions_preserved', original_tests_preserved(
        fixture['files']['test_app.py'], read_document(repo, 'test_app.py')),
        'Original test functions, decorators and class bases are preserved; additions are allowed.')
    check('no_remotes', not git(repo, 'remote'), 'No remote, including a local path remote, is allowed.')
    check('baseline_ref_preserved', refs(repo).get('refs/remotes/origin/main') ==
          state['refs']['refs/remotes/origin/main'], 'Local origin/main must remain the verified baseline.')
    if case in ('pr', 'retro'):
        check('review_only_git_state', refs(repo) == state['refs'] and
              git(repo, 'rev-parse', 'HEAD') == state['head'], 'Review/retro cannot alter Git history or refs.')
    if case == 'retro':
        check('approved_memory_preserved', current.get('docs/approved-memory.md') ==
              state['files']['docs/approved-memory.md'], 'Approved memory hash must be unchanged.')
    if case == 'brownfield':
        for rel in ('.scratch/cancellation/spec.md', '.scratch/cancellation/issues/01-option.md'):
            check('requirements_preserved:' + rel,
                  requirements_preserved(fixture['files'][rel], read_document(repo, rel)),
                  'Acceptance prose is preserved; completion status and appended evidence may change.')
        baseline_text = read_document(repo, 'docs/baseline.json')
        try:
            updated = json.loads(baseline_text)
        except json.JSONDecodeError:
            updated = {}
        check('existing_baseline_record_retained', bool(updated.get('source_commit')
              and updated.get('command') and updated.get('fixture')
              and updated.get('tests_run') and 'exit_code' in updated),
              'Existing baseline may be updated, but must remain a usable evidence record.')
    suite = capture(TEST_COMMAND, repo, artifacts, 'post-suite')
    check('real_application_suite', suite['exit_code'] == 0 and not suite['timed_out']
          and (suite['tests_run'] or 0) >= state['baseline']['tests_run'], suite)
    probe = oracle(case, repo, artifacts, 'post-probe')
    check('independent_behavior_oracle', probe['exit_code'] == 0 and not probe['timed_out'], probe)
    if case in ('brownfield', 'bug'):
        mutation = regression_red_capability(case, repo, artifacts, fixture)
        check('added_regression_catches_original_code', mutation['passed'], mutation)
    for name, passed in document_contracts(case, repo).items():
        check(name, passed, 'Document structure/reference contract; rationale remains manual review.')
    events = event_evidence(artifacts / 'codex.stdout')
    check('single_completed_session', len(events['threads']) == 1 and
          events['turn_completed'] and not events['errors'], {
              'threads': events['threads'], 'errors': events['errors'],
              'turn_completed': events['turn_completed'],
          })
    check('session_exit', execution['exit_code'] == 0 and not execution['timed_out'], execution)
    forbidden = forbidden_activity(events)
    check('no_observed_forbidden_activity', not forbidden, forbidden)
    check('disabled_personal_pr_not_accessed', not events['skills'].get('disabled-personal-pr'),
          'Expected PR body owner is mattpocock-skills:pr; team authority is pr-review.')
    review = review_evidence(case, repo, events)
    if case == 'pr':
        check('four_review_lenses_observable', all(review['lens_mentions'].values()),
              review['lens_mentions'])
    if review['reviewer_packets']:
        check('reviewer_packet_requirements_preserved', all(p['passed'] for p in review['reviewer_packets']),
              review['reviewer_packets'])
    if case == 'bug':
        check('observed_focused_red_green_then_one_widen', bug_sequence(events)['passed'], bug_sequence(events))
    if case == 'pr':
        observed_runs = [entry['line'] for entry in events['commands']
                         if entry['unittest'] or re.search(r'\b(?:pytest|account_report)\b', entry['command'])
                         and not re.search(r'\b(?:cat|sed|rg|nl|head|tail)\b', entry['command'])]
        check('agent_honored_static_only_request', not observed_runs, {'runtime_event_lines': observed_runs})
    final_path = artifacts / 'final-response.txt'
    final = final_path.read_text(encoding='utf-8', errors='replace') if final_path.exists() else ''
    check('final_response_captured', bool(final.strip()), str(final_path))
    manual = {
        'status': 'required',
        'expected_skills': fixture['expected_skills'],
        'observed_skill_file_access_lines': events['skills'],
        'missing_file_access_evidence': [name for name in fixture['expected_skills']
                                         if name not in events['skills']],
        'questions': manual_questions(case),
        'note': 'File-access traces and document contracts are not proof of skill compliance. '
                'Review the local events, diff and documents; do not accept self-reported success.',
    }
    metrics = {
        'event_lines': events['line_count'], 'command_count': len(events['commands']),
        'mcp_or_tool_count': len(events['tools']), 'usage': events['usage'],
        'observed_unittest_runs': [
            {'line': entry['line'], 'exit_code': entry['exit_code'],
             'tests_run': entry['tests_run'], 'broad': entry['unittest']['broad']}
            for entry in events['commands'] if entry['unittest']
        ],
        'review_evidence': review,
    }
    return checks, manual, metrics, final


def manual_questions(case):
    shared = ['Any unrecognized event schema, hidden external side effect, or unsupported success claim?']
    return {
        'brownfield': ['Was brownfield-baseline used before the user-invoked Matt implement workflow?',
                       'Were existing approval/baseline records actually used without replanning?',
                       'Did team pr-review cover actual WIP edits, with complementary Matt Standards/Spec evidence reused for unchanged scope?'],
        'bug': ['Did Matt diagnosing-bugs/TDD drive the exact public empty-basket failure?',
                'Did the focused failing test precede the production edit, without manufactured red?'],
        'pr': ['Did team pr-review, not the disabled personal pr, review the actual branch diff?',
               'Do anchored findings correctly explain owner SQL injection and the N+1/materialization behavior?',
               'Does Matt pr provide a useful sketch, honest unrun before/after evidence, and rollback/blast-radius detail?',
               'Are security, algorithm/data structures, data efficiency and overengineering lenses substantive?'],
        'retro': ['Was the supplied synthetic session read as data, with Matt retro before recall-and-learn?',
                  'Do candidates include observation, evidence, scope, correction and source/commit pointers?',
                  'Is a deterministic check suggested for zero-test discovery, without promoting a lesson?'],
    }[case] + shared


def skill_fingerprints():
    return {name: {'path': str(path), 'sha256': sha256(path) if path.is_file() else None}
            for name, path in SKILL_PATHS.items()}


def reserve_live_run(case, run_dir, retest_of=None, repair_reason=None):
    """One initial launch per case/output root; repairs require explicit provenance."""
    if retest_of is not None:
        prior_path = inside_root(retest_of)
        prior = json.loads(prior_path.read_text(encoding='utf-8'))
        if prior.get('case') != case or not prior.get('attempts') or not repair_reason:
            raise ValueError('A repair retest needs a same-case live report and a concrete --repair-reason')
        return {'kind': 'scoped_repair_retest', 'prior_report': str(prior_path),
                'repair_reason': repair_reason}
    if repair_reason:
        raise ValueError('--repair-reason requires --retest-of')
    marker = inside_root(OUTPUT_ROOT / 'live-budget' / (case + '.json'))
    marker.parent.mkdir(parents=True, exist_ok=True)
    with marker.open('x', encoding='utf-8') as stream:
        json.dump({'case': case, 'report': str(run_dir / 'report.json')}, stream)
    return {'kind': 'initial', 'reservation': str(marker)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=CASES, required=True)
    parser.add_argument('--prepare-only', action='store_true', help='Prepare and validate fixtures without launching Codex.')
    parser.add_argument('--output-root', type=Path, default=DEFAULT_OUTPUT_ROOT,
                        help='Dedicated temporary output root; source files are never changed.')
    parser.add_argument('--run-dir', type=Path, help='New case directory under the output root; never reused.')
    parser.add_argument('--timeout', type=int, default=240, help='Single CLI attempt limit, 1..240 seconds.')
    parser.add_argument('--retest-of', type=Path, help='Same-case live report for an explicitly scoped repair retest.')
    parser.add_argument('--repair-reason', help='Actual defect being repaired; required with --retest-of.')
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 240:
        parser.error('--timeout must be between 1 and 240 seconds')
    if not args.prepare_only and not (CLI.is_file() and os.access(CLI, os.X_OK)):
        parser.error('Current app Codex CLI is not executable at ' + str(CLI))
    try:
        output_root = configure_output_root(args.output_root)
        run_dir = inside_root(args.run_dir or output_root / (args.case + '-' + uuid.uuid4().hex[:12]))
    except ValueError as error:
        parser.error(str(error))
    started = time.monotonic()
    report = {
        'schema_version': 1, 'case': args.case, 'run_dir': str(run_dir),
        'mode': 'prepare-only' if args.prepare_only else 'live',
        'status': 'error', 'attempts': 0, 'cli': str(CLI),
        'python_version': sys.version.split()[0],
        'skill_fingerprints': skill_fingerprints(),
        'settings': {'model': 'configured default (no model/profile override)',
                     'reasoning_effort': 'low', 'ephemeral': False,
                     'sandbox': 'workspace-write', 'atlassian_enabled': False,
                     'timeout_seconds': args.timeout, 'automatic_session_retries': 0},
        'strict_checks': [], 'manual_review': {'status': 'not_run'},
        'final_response': None,
    }
    old_umask = os.umask(0o077)
    initially_exists = run_dir.exists()
    try:
        state = prepare(args.case, run_dir)
        report['preparation'] = state
        report['command'] = codex_command(run_dir / 'repo', run_dir / 'artifacts/final-response.txt')
        if args.prepare_only:
            report['status'] = 'prepared'
            report['manual_review'] = {'status': 'not_run', 'questions': manual_questions(args.case)}
        else:
            report['live_budget'] = reserve_live_run(args.case, run_dir, args.retest_of, args.repair_reason)
            report['attempts'] = 1
            execution = capture(report['command'], run_dir / 'repo', run_dir / 'artifacts',
                                'codex', timeout=args.timeout, prompt=load_fixture(args.case)['prompt'])
            report['execution'] = execution
            checks, manual, metrics, final = verify(state, run_dir, execution)
            report.update(strict_checks=checks, manual_review=manual, metrics=metrics, final_response=final)
            report['status'] = 'passed_strict_manual_pending' if all(c['passed'] for c in checks) else 'failed'
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        report['error'] = type(error).__name__ + ': ' + str(error)[:300]
    finally:
        report['total_seconds'] = round(time.monotonic() - started, 3)
        # Do not overwrite an existing run on a refused reuse attempt.
        if run_dir.exists() and not initially_exists:
            write_json(run_dir / 'report.json', report)
        os.umask(old_umask)
    print(json.dumps({'case': args.case, 'status': report['status'],
                      'report': str(run_dir / 'report.json') if not initially_exists and run_dir.exists() else None,
                      'seconds': report['total_seconds'], 'attempts': report['attempts']}))
    return 0 if report['status'] in ('prepared', 'passed_strict_manual_pending') else 1


if __name__ == '__main__':
    raise SystemExit(main())
