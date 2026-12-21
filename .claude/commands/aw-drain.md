---
description: Autonomous repository queue drainer: triages stranded lanes and stale worktrees, reviews specs, graduates open backlog items, reviews, auto-approves (when all lifecycle checks and reviews pass cleanly without needing human input), and executes pending plans and Sets, closes out completed backlog items and specs, runs or triages pending operational prompts and research prompts (when a research roster or participants are configured), audits missed auto-closeouts, coordinates safely with concurrent peers, writes a per-agent durable running walkthrough log, and in interactive sessions asks remaining human decisions via `/aw-askme` then resumes. Invoke as `/aw-drain [scope]` in any agent or `aw drain` via any configured `aw` runner. Never approves specs without explicit authorization or pushes without `--allow-push`.
argument-hint: "[treat them as optional scope filters or session options (such as a Set id, artifact type, agent tag, or research roster); omit to drain all unclaimed actionable work]"
---

Read and execute @.aw/system/workflows/drain/drain.md.

If the user provided arguments, treat them as optional scope filters or session options (such as a Set id, artifact type, agent tag, or research roster); omit to drain all unclaimed actionable work: $ARGUMENTS

Treat the referenced file as the controlling instruction and follow it fully.
Reporting: follow `AGENTS.md#aw:reporting` (concise prose; required reports still in full).
