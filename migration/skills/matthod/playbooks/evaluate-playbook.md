# Evaluate a playbook change

Use when the user asks whether revised instructions improve outcomes over the previous version.

1. Identify both instruction versions, the behavior expected to improve, and what must still work. Select representative project fixtures, including a case that could reveal a regression. Define observable pass criteria before running either version.
2. For each version, start a fresh session on a separate disposable copy of the same inputs. Hold the task prompt, fixture state, model and settings, tools, permissions, and run budget constant. Use existing local fixtures and checks. Run paid trials only within an explicitly authorized budget.
3. Inspect the resulting files, diff, side effects, or delivered answer against the criteria. Run the same independent checks on both outputs. For judgments that require a grader, give the grader the task, rubric, and outputs under randomized neutral labels. Withhold version identities, expected winner, and prior verdicts until scoring is complete.
4. Report paired results per case with the deciding evidence, regressions, cost or run counts where measured, and any missing controls. Use an inconclusive verdict when noise, too few trials, or unequal conditions prevent attribution. Label fixture preparation or a dry run as such.
