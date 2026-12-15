# Bug fix

Use when the requested result is a corrected defect. Matt's `diagnosing-bugs`
owns the diagnosis loop. Preserve existing user changes and unrelated failures.

- [ ] Identify the failing user action. Consult the [project feature map](../references/feature-map.md)
  when available. Reproduce on the affected surface with a fixed input and
  record actual versus expected behavior. For a broken Export button, click
  Export; a direct call to the exporter exercises a different path.
- [ ] Narrow to the smallest failing case that still expresses the symptom.
  Trace the cause and add a regression check that fails on the original code
  for that reason (or demonstrate an existing check already does).
- [ ] Fix the cause and rerun that exact check. Then repeat the **original
  user action**, with the same input and environment, and run the relevant
  wider checks. Use project-native checks when no map exists.
- [ ] Report the before/after outcome, regression evidence, and any path you
  could not drive. If the real surface is unavailable, name the missing
  prerequisite and limit the claim to what ran.
