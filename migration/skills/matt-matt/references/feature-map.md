# Use the project's verification map

A feature map connects a user-visible outcome to the real entry points, a
repeatable way to drive them, and observable proof. Use the project's map
whether or not matt-matt created it.

## Map shape

Keep one `features/README.md` index per verifier with links to the recipes,
their user entry points, and shared setup. One recipe may cover multiple entry
points; name and check each separately. A new recipe should answer:

| Field | What to record |
| --- | --- |
| User outcome and entry points | What someone is trying to do; where they start (button, command, endpoint). |
| Preconditions | Fixture data, roles, runtime, and an isolated starting state. |
| Drive | Actual actions or commands from the repo, in the order a user takes them. |
| Proof | Expected visible result and side effects; how to check them and save evidence outside disposable state. |
| Limits and last run | Known gotchas; status per entry point, with revision/patch, environment and evidence for runs. No run yet means mapped only. |

## Using the map

### Find a journey

1. Follow the project's instructions or verification docs first. In the
   relevant app or package, look for a local `verify-*/SKILL.md` and its
   `features/README.md` under `.agents/skills/`, `.claude/skills/` or
   `.cursor/skills/`. Follow a documented equivalent in its existing location.
   In a monorepo pick the verifier for the affected app, not the first match.
2. From the index, open the affected feature entries. Identify the surface the
   user actually used and any other entry point the change affects. Follow
   those pointers into the current checkout. If neither the documented path
   nor the app's verifier locations yield a useful entry, resume the task
   using the project's own sources and checks.

### When the task calls for running a check

1. Use the recorded preconditions, fixtures, launch/readiness steps and
   cleanup. Check that commands still match the checkout before running them.
2. Drive the selected entries within the authorized scope, using an isolated
   instance or disposable data. Capture the action, observable result, and any
   relevant side effect. Record which entry points were exercised, against
   which revision or working changes, and where the evidence survives cleanup.
3. A listed journey is **mapped**; call it **verified** only after the observed
   result meets its criterion. Mark failures as **failed**, unmet prerequisites
   as **blocked**, and unrun paths as **not run**. If the map is stale or has
   no matching entry, say so and use the best existing project check. A unit
   test alone doesn't establish that a browser or CLI interaction worked.

With no map, continue using the project's tests or a focused reproducer. Setup
is a separate requested outcome; ordinary work does not generate a new map.
