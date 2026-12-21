---
name: plan-review
description: Use when the user invokes /aw-plan-review or asks to plan-review (Pre-execution plan reviewer: review and improve a proposed implementation plan before any code is written (edits planning documents only). Single-file version). Do not use for unrelated requests or when no plan-review action was requested.
semantic-digest: 22897e4bfb4ef23d6848e1fa52e2b24b1bd42e39bc6eaa28ee41f3ce471315da
---

# Skill: plan-review

This skill is a discovery/dispatch router only. The authoritative workflow semantics, state machine, and evidence contract live in the canonical source and runtime, NOT in this file.

## Canonical behavior

Read and execute @.aw/system/workflows/plan-review/plan-review.md. Treat that file as the controlling instruction and follow it fully.

- Canonical semantic digest: `22897e4bfb4ef23d6848e1fa52e2b24b1bd42e39bc6eaa28ee41f3ce471315da`

## Explicit invocation (works even if this skill is disabled)

    read and execute .aw/system/workflows/plan-review/plan-review.md

## Package resources

- `reference/canonical-body.md` (reference)
