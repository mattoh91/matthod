# Build or change behavior

- [ ] Start from the agreed behavior, public entry point and existing regression evidence. Use `brownfield-baseline` for missing or stale evidence on an existing system. Pick the first unblocked slice in the approved scope.
- [ ] Use the project's [feature map](../references/feature-map.md) when available to select affected user journeys and their checks. Use existing checks and acceptance criteria when the map is absent.
- [ ] Use Matt's `tdd` at the agreed boundary. Observe a focused failure for the missing behavior, make the slice pass and rerun the affected journeys through their normal entry points. Follow project delegation rules for separable slices. Inspect each worker's actual diff and independently rerun meaningful checks.
- [ ] Use Matt's `code-review` on the intended change, including relevant work in progress. Reuse Standards and Spec findings that still cover the patch. Address confirmed defects and rerun affected checks after edits.
- [ ] Continue through the authorized scope. Report the delivered behavior, evidence for each affected journey, remaining coverage gaps and any blocking finding. Keep failed or unrun checks visible.
