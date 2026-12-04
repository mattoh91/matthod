---
name: summon-council
description: Run independent reviews of a high-impact architecture, implementation, or delivery decision when the user requests a council or multiple independent perspectives.
---

# Summon Council

Use for high-impact or explicitly requested multi-perspective review, not every
small change. Establish a bounded review packet: decision/diff, requirements,
relevant code and constraints, acceptance evidence, and the precise question.
Do not give reviewers another reviewer's findings or a desired conclusion.

When native subagents are available and authorized, dispatch independent,
read-only reviewers covering:

1. Requirements and correctness.
2. Security and privacy.
3. Algorithms, data structures, and concurrency.
4. Data/analytics efficiency and operational side effects.
5. Simplicity, maintainability, and overengineering.

Each packet includes context, instructions, success criteria, relevant paths,
permitted tools/side effects, and the required evidence. Reviewers return ranked,
grounded findings and uncertainty; they do not edit shared files or publish.
Request separate perspectives, not simulated agreement. Use host-supported
models only; never invent cheaper model IDs or claim model selection happened
when the host does not support it.

Reconcile findings against source and tests. Deduplicate, investigate conflicts,
and report actionable risks, alternatives, residual uncertainty, and any decision
that needs human approval. Majority vote is not evidence. Do not auto-approve
merges, migrations, or other risky actions.

If independent agents cannot run, explain that limitation and offer a sequential
multi-lens review. Never label that fallback an independent council.
