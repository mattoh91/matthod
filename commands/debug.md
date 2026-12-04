---
description: "Localize and repair a bug with a tight deterministic reproducer"
---

Use `matt-matt:systematic-debugging` to identify the likely failing component and root-cause evidence. Then use `matt-matt:boundary-reproducer` to freeze the exact input, observable output, state, side effects, and focused command at the smallest stable boundary. Use `matt-matt:test-driven-development` for the red-green repair loop and keep broad suites out of that loop. Finally use `matt-matt:verification-before-completion` to widen once through affected module tests, nearest integration, the original scenario, and full regression. Capture durable repeated lessons with `matt-matt:capturing-failure-modes`.
