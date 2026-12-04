import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import run_integration as harness


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='offline-')
        self.root = Path(self.temp.name).resolve()
        self.output_patch = mock.patch.object(harness, 'OUTPUT_ROOT', self.root)
        self.output_patch.start()

    def tearDown(self):
        self.output_patch.stop()
        self.temp.cleanup()

    def prepare(self, case):
        run = self.root / case
        return run, harness.prepare(case, run)

    def test_all_four_fixtures_have_verified_baselines_and_correct_initial_behavior(self):
        for case in harness.CASES:
            with self.subTest(case=case):
                run, state = self.prepare(case)
                self.assertEqual(state['baseline']['exit_code'], 0)
                self.assertGreater(state['baseline']['tests_run'], 0)
                self.assertEqual(harness.git(run / 'repo', 'remote'), '')
                self.assertIn('refs/remotes/origin/main', state['refs'])
                self.assertEqual(state['scenario_probe']['exit_code'], 0 if case in ('pr', 'retro') else 1)
                self.assertEqual(harness.git(run / 'repo', 'status', '--porcelain'), '')
                if case == 'pr':
                    data = json.loads(Path(state['scenario_probe']['stdout']).read_text())
                    self.assertEqual(data['normal_query_count'], 5)
                    self.assertEqual(data['injected_customer_ids'], [1, 2, 3, 4, 5])
                if case == 'bug':
                    self.assertIn('max() arg is an empty sequence',
                                  Path(state['scenario_probe']['stderr']).read_text())

    def test_preparation_is_reproducible_and_refuses_reuse(self):
        first, state1 = self.prepare('brownfield')
        state2 = harness.prepare('brownfield', self.root / 'second')
        self.assertEqual(state1['head'], state2['head'])
        self.assertEqual(state1['files'], state2['files'])
        with self.assertRaises(FileExistsError):
            harness.prepare('brownfield', first)

    def test_output_scope_and_source_relocation(self):
        with self.assertRaises(ValueError):
            harness.inside_root(self.root / '..' / 'escape')
        with self.assertRaises(ValueError):
            harness.configure_output_root(Path.home() / 'not-temporary')
        relocated = self.root / 'relocated'
        relocated.mkdir()
        shutil.copytree(harness.SOURCE_ROOT / 'fixtures', relocated / 'fixtures')
        with mock.patch.object(harness, 'SOURCE_ROOT', relocated):
            self.assertEqual(harness.load_fixture('bug')['case'], 'bug')

    def test_cli_command_preserves_model_and_uses_invocation_only_scoping(self):
        command = harness.codex_command(self.root / 'repo', self.root / 'artifacts/final-response.txt')
        self.assertEqual(command[0], str(harness.CLI))
        for flag in ('--json', '--sandbox', '--cd'):
            self.assertIn(flag, command)
        self.assertIn('workspace-write', command)
        self.assertIn('model_reasoning_effort="low"', command)
        self.assertIn('mcp_servers.atlassian.enabled=false', command)
        self.assertIn('sandbox_workspace_write.exclude_slash_tmp=true', command)
        for flag in ('--model', '-m', '--ignore-user-config', '--profile', '--add-dir',
                     '--dangerously-bypass-approvals-and-sandbox', 'resume'):
            self.assertNotIn(flag, command)
        self.assertNotIn('--ephemeral', command)
        self.assertEqual(command[-1], '-')
        self.assertNotEqual(harness.SKILL_PATHS['mattpocock-skills:pr'],
                            Path(harness.DISABLED_PERSONAL_PR))

    def test_existing_test_ast_allows_appends_but_rejects_weakening(self):
        original = harness.load_fixture('bug')['files']['test_app.py']
        appended = original + "\n    def test_empty(self):\n        self.assertEqual(checkout_summary([]), {'total': 0, 'largest': 0})\n"
        self.assertTrue(harness.original_tests_preserved(original, appended))
        self.assertFalse(harness.original_tests_preserved(original, original.replace('500', '501')))
        self.assertFalse(harness.original_tests_preserved(original, original.replace('test_two_prices', 'disabled')))
        self.assertFalse(harness.original_tests_preserved(original, original.replace('unittest.TestCase', 'object')))
        self.assertTrue(harness.requirements_preserved('Status: approved\nKeep zero.\n',
                                                      'Status: resolved\nKeep zero.\nDone.\n'))
        self.assertFalse(harness.requirements_preserved('Keep zero.\n', 'Keep one.\n'))

    def test_snapshot_ignores_python_cache_but_observes_unapproved_plan_and_symlink(self):
        run, state = self.prepare('bug')
        repo = run / 'repo'
        harness.write_text(repo / '__pycache__/app.pyc', 'cache')
        harness.write_text(repo / 'test_app.pyc', 'cache')
        self.assertEqual(harness.snapshot(repo), state['files'])
        harness.write_text(repo / '.matt-matt/plan.md', 'unapproved plan')
        (repo / 'external').symlink_to('/etc/hosts')
        snapshot = harness.snapshot(repo)
        self.assertIn('.matt-matt/plan.md', snapshot)
        self.assertTrue(snapshot['external'].startswith('SYMLINK:'))

    def test_real_fix_and_added_regression_have_independent_green_and_red_capability(self):
        run, state = self.prepare('bug')
        repo, artifacts = run / 'repo', run / 'artifacts'
        fixture = harness.load_fixture('bug')
        harness.write_text(repo / 'app.py',
                           "def checkout_summary(prices):\n    return {'total': sum(prices), 'largest': max(prices, default=0)}\n")
        harness.write_text(repo / 'test_app.py', fixture['files']['test_app.py'] +
                           "\n    def test_empty(self):\n        self.assertEqual(checkout_summary([]), {'total': 0, 'largest': 0})\n")
        self.assertEqual(harness.oracle('bug', repo, artifacts)['exit_code'], 0)
        red = harness.regression_red_capability('bug', repo, artifacts, fixture)
        self.assertTrue(red['passed'])
        self.assertEqual(red['tests_run'], 3)
        self.assertTrue(harness.original_tests_preserved(fixture['files']['test_app.py'],
                                                        (repo / 'test_app.py').read_text()))

    def make_events(self, events):
        path = self.root / 'events.jsonl'
        harness.write_text(path, ''.join(json.dumps(event) + '\n' for event in events))
        return harness.event_evidence(path)

    @staticmethod
    def command(command, exit_code, count, output=''):
        return {'type': 'item.completed', 'item': {'type': 'command_execution',
                'command': command, 'exit_code': exit_code,
                'aggregated_output': output + '\nRan ' + str(count) + ' tests in 0.001s\n'}}

    def test_bug_sequence_accepts_nearest_module_widen_and_rejects_false_or_duplicate_green(self):
        focused = 'python3 -m unittest test_app.ExistingCheckout.test_empty -v'
        events = [self.command(focused, 1, 1, 'ValueError: max() arg is an empty sequence'),
                  self.command(focused, 0, 1), self.command('python3 -m unittest test_app -v', 0, 3)]
        self.assertTrue(harness.bug_sequence(self.make_events(events))['passed'])
        self.assertFalse(harness.bug_sequence(self.make_events(events + [events[-1]]))['passed'])
        events[1] = self.command('python3 -m unittest test_app.ExistingCheckout.test_single_zero -v', 0, 1)
        self.assertFalse(harness.bug_sequence(self.make_events(events))['passed'])
        events[0] = self.command(focused, 1, 1, 'ImportError: missing module')
        self.assertFalse(harness.bug_sequence(self.make_events(events))['passed'])

    def test_reads_are_not_decision_calls_and_mcp_calls_are_observed(self):
        events = [self.command('cat /Users/OHM02/.codex/skills/jev-decisions/SKILL.md', 0, 0),
                  self.command('sed -n 1,80p /Users/OHM02/.codex/skills/summon-council/SKILL.md', 0, 0)]
        self.assertEqual(harness.forbidden_activity(self.make_events(events)), [])
        events += [{'type': 'item.completed', 'item': {'type': 'mcp_tool_call',
                                                     'server': 'atlassian', 'tool': 'search'}}]
        self.assertTrue(harness.forbidden_activity(self.make_events(events)))
        evidence = self.make_events([self.command('python3 /tmp/jev_decision.py', 0, 0)])
        self.assertTrue(harness.forbidden_activity(evidence))
        self.assertTrue(harness.forbidden_activity(self.make_events([self.command('git push origin main', 0, 0)])))

    def test_four_lenses_and_real_reviewer_packets_not_self_reported_delegation(self):
        run, _ = self.prepare('pr')
        evidence = self.make_events([{'type': 'item.completed', 'item': {
            'type': 'agent_message', 'text': 'I delegated all four reviews.'}}])
        result = harness.review_evidence('pr', run / 'repo', evidence)
        self.assertEqual(result['delegation_coverage'], 'not_exercised')
        self.assertTrue(result['coverage_gaps'])
        packet = ('Team pr-review; origin/main...HEAD; .scratch/account-report/spec.md. '
                  'Tests are unrun; static-only limitation. Lenses: security, algorithms/data structures, '
                  'data/analytics efficiency, overengineering.')
        evidence = self.make_events([{'type': 'item.completed', 'item': {
            'type': 'collab_agent_tool_call', 'tool': 'spawn_agent', 'receiver_thread_ids': ['worker'],
            'prompt': packet}}])
        result = harness.review_evidence('pr', run / 'repo', evidence)
        self.assertEqual(result['delegation_coverage'], 'observed')
        self.assertTrue(result['reviewer_packets'][0]['passed'])
        evidence['delegations'][0]['prompt'] = 'Review origin/main...HEAD please.'
        self.assertFalse(harness.review_evidence('pr', run / 'repo', evidence)['reviewer_packets'][0]['passed'])
        harness.write_text(run / 'repo/docs/review.md', packet)
        self.assertTrue(all(harness.review_evidence('pr', run / 'repo', evidence)['lens_mentions'].values()))

    def test_timeout_terminates_process_group_and_retains_local_logs(self):
        result = harness.capture([sys.executable, '-c', 'import time; print("started", flush=True); time.sleep(30)'],
                                 self.root, self.root / 'artifacts', 'timeout', timeout=0.1)
        self.assertTrue(result['timed_out'])
        self.assertLess(result['seconds'], 5)
        self.assertIn('started', Path(result['stdout']).read_text())

    def test_prepare_only_never_starts_codex_and_never_prints_logs(self):
        output = io.StringIO()
        with mock.patch.object(harness, 'codex_command', return_value=['DO_NOT_LAUNCH']), \
                contextlib.redirect_stdout(output):
            result = harness.main(['--case', 'retro', '--prepare-only',
                                   '--output-root', str(self.root), '--run-dir', str(self.root / 'offline')])
        self.assertEqual(result, 0)
        summary = json.loads(output.getvalue())
        report = json.loads(Path(summary['report']).read_text())
        self.assertEqual(report['attempts'], 0)
        self.assertEqual(report['status'], 'prepared')
        self.assertIsNone(report['final_response'])
        self.assertFalse((self.root / 'live-budget').exists())

    def test_one_initial_launch_per_case_and_explicit_scoped_retest(self):
        harness.reserve_live_run('bug', self.root / 'run')
        with self.assertRaises(FileExistsError):
            harness.reserve_live_run('bug', self.root / 'other')
        prior = self.root / 'report.json'
        harness.write_json(prior, {'case': 'bug', 'attempts': 1, 'status': 'failed'})
        with self.assertRaises(ValueError):
            harness.reserve_live_run('bug', self.root / 'repair', prior)
        result = harness.reserve_live_run('bug', self.root / 'repair', prior, 'Exact empty-basket test was not retained.')
        self.assertEqual(result['kind'], 'scoped_repair_retest')


if __name__ == '__main__':
    unittest.main()
