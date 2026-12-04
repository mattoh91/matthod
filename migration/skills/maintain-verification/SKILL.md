---
name: maintain-verification
description: Audit an existing project verifier and feature map against source and live user journeys, and repair confirmed drift. Use when the user asks to maintain, refresh or check the verifier itself.
---

# Maintain project verification

1. **Locate the verifier.** Follow project instructions to the affected app's
   verification skill or equivalent harness and its feature index. Use the
   existing locations, including a shared map. If several apps fit, resolve
   the target from the request or ask which app. If the verifier or map is
   missing, stop and point to `$setup-verification` with the missing piece.

2. **Check the index against the app.** Follow every index link and compare
   it with the recipes on disk. For each feature, trace its entry points,
   prerequisites and expected effects through the current source. Check recent
   user-facing changes for renamed, removed or newly exposed journeys. Record
   the source or accepted requirement behind each suspected discrepancy.

3. **Drive the mapped journeys.** Use the project's launch, health check,
   fixture and teardown instructions on an isolated instance. Exercise each
   documented entry point and any proposed new recipe through its actual
   interface. Compare expected and observed effects. Save evidence outside
   disposable state with the revision or working changes, fixture and result.
   After a failed drive, restore a known healthy state before continuing.
   Clean up owned resources and confirm the evidence is still readable.

4. **Repair confirmed drift.** Limit edits to the verifier's instructions,
   owned harness, index and recipes, including a map kept elsewhere in the
   project. Repeat the live check, evidence capture and cleanup for each
   correction. If the app violates its intended behavior, report the product
   regression with the reproducer and keep the expected outcome intact. When
   intent is unclear, record the discrepancy for a decision. Honor a request
   for an audit-only pass.

5. **Report coverage.** List confirmed corrections, product failures and
   blocked or unrun entry points with their reasons. Link the proof for what
   ran. Call the verifier clean only when every mapped entry point passed
   and the audit found no drift. Mark partial coverage explicitly.
