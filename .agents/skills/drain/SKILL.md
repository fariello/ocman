---
name: drain
description: Use when the user invokes /aw-drain or asks to drain (Autonomous repository queue drainer: triages stranded lanes and stale worktrees, reviews specs, graduates open backlog items, reviews, auto-approves (when all lifecycle checks and reviews pass cleanly without needing human input), and executes pending plans and Sets, closes out completed backlog items and specs, runs or triages pending operational prompts and research prompts (when a research roster or participants are configured), audits missed auto-closeouts, coordinates safely with concurrent peers, writes a per-agent durable running walkthrough log, and in interactive sessions asks remaining human decisions via `/aw-askme` then resumes. Invoke as `/aw-drain [scope]` in any agent or `aw drain` via any configured `aw` runner. Never approves specs without explicit authorization or pushes without `--allow-push`). Do not use for unrelated requests or when no drain action was requested.
semantic-digest: 2ece01e62300d401e4935fa29bc071294a60305a2084c61dcc43d5908f3bfac9
---

# Skill: drain

This skill is a discovery/dispatch router only. The authoritative workflow semantics, state machine, and evidence contract live in the canonical source and runtime, NOT in this file.

## Canonical behavior

Read and execute @.aw/system/workflows/drain/drain.md. Treat that file as the controlling instruction and follow it fully.

- Canonical semantic digest: `2ece01e62300d401e4935fa29bc071294a60305a2084c61dcc43d5908f3bfac9`

## Explicit invocation (works even if this skill is disabled)

    read and execute .aw/system/workflows/drain/drain.md

## Package resources

- `reference/canonical-body.md` (reference)
