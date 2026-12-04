# Diagnose or improve performance

Use for a latency, throughput, or resource-use question. Establish whether the requested outcome is an explanation or an optimization.

1. Choose the user-visible operation, metric and unit, representative input size, and concurrency. Pin the workload, starting state, runtime settings, and measurement boundary. Reuse an existing benchmark when it exercises that path.
2. Run the baseline repeatedly. Record the number of runs and their spread. Check completed work, errors, and output correctness so a timeout, cache hit, or skipped operation cannot masquerade as an improvement. Use a separate profile or counters to locate where time or resources go.
3. For diagnosis only, stop with the measurements, supported cause, and remaining uncertainty. For an optimization, change the measured bottleneck, then compare baseline and candidate under the same workload and cache conditions. Interleave repeated runs when timing drifts. Recheck outputs and affected regressions.
4. Report the command, workload, before/after values when available, variation, and correctness results. Call the comparison inconclusive if the apparent gain falls within run-to-run noise or the two versions completed different work.
