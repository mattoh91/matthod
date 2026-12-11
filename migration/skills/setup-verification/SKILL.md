---
name: setup-verification
description: Create a project-local verifier and feature map, or add requested coverage to an existing verifier. Use when the user wants reusable instructions for driving the app.
---

# Set up project verification

1. **Find the real entry points.** Inspect project instructions, quickstarts,
   manifests, routes, commands, existing end-to-end tests and fixtures. Identify
   what users actually drive and how to observe a successful outcome. Find
   existing verification skills and feature maps across the project's supported
   hosts before choosing a destination.

2. **Choose one project-local verifier.** Extend an existing verifier and keep
   its map in place. Otherwise follow the repository's skill convention. The
   defaults are `.agents/skills/verify-<app>/` for Codex and
   `.claude/skills/verify-<app>/` for Claude Code, relative to the project
   root. Use the actual app name and the active host. Where hosts have separate
   entry points, have each link to the same map.

3. **Write the runnable instructions.** Give `SKILL.md` YAML frontmatter with
   the skill's `name` and a `description` naming the app, surface and trigger.
   Use the project's actual commands, working directories and stable handles.

   - **Isolate and launch.** Use a disposable fixture and an owned instance,
     port or data directory. Include any local setup, seed and readiness steps.
     For a short-lived CLI, give the build and invocation for a fresh fixture.
   - **Check health.** Give a read-only check that identifies the expected
     build or instance and confirms it can serve the journey.
   - **Drive and capture.** Reuse the existing harness. If there is none, use
     a browser, shell, HTTP client or library caller on the public interface.
     Capture the action, observable result and
     relevant side effects in an identified evidence directory outside scratch
     state. Keep credentials and private data out of fixtures, output and proof.
   - **Clean up.** Give exact teardown steps for this run's processes and
     disposable state. Run them after failed attempts too.

4. **Seed the map.** Link the verifier to the existing feature index, or create
   `features/README.md` under the skill. Link individual recipes for 3–5
   priority user journeys, or fewer if the app has fewer. Select them from
   actual use cases. Record each entry point, precondition, drive steps and
   expected result and side effects. Where a recipe covers several entry
   points, record the status of each separately. Include fixture, revision or
   working changes, evidence location and known limits for demonstrated paths.

5. **Prove the instructions.** Follow them from a fresh fixture through launch,
   health check and at least one mapped journey end to end on the real surface.
   Compare the observed outcome with the recipe, clean up, then reopen the
   saved evidence. Mark only the demonstrated journey **verified** and link
   its proof. Leave untested recipes **mapped**. Mark a journey **blocked**
   when a prerequisite prevents execution, and name the missing prerequisite.
   Mark observed failures **failed** with the expected and actual result. If no
   journey completes with readable proof after teardown, report setup as
   incomplete.
