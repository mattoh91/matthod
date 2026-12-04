# Refactor while preserving behavior

Use when the user wants a structural change with the same observable behavior.

1. Identify the requested simplification, affected callers, and public or persisted contracts. If the project has a verification map, use the [feature map guide](../references/feature-map.md) to select affected user entry points. Otherwise locate their existing repository checks. Run the authorized baseline before editing and record the inputs, outputs, side effects, and any failures relevant to the change.
2. Restructure the smallest part that achieves the simplification. Update affected internal callers together. Preserve supported interfaces and the ability to read existing data. If a behavior change is necessary, identify the affected contract and resolve scope before making that change.
3. Rerun the same entry points and checks with equivalent starting state and inputs. Compare results, including error behavior and side effects that callers rely on. Inspect the diff for unrelated changes and tests weakened to fit the new implementation.
4. Report the structural change, the before/after evidence for each affected contract, and any compatibility gaps or checks that could not run.
