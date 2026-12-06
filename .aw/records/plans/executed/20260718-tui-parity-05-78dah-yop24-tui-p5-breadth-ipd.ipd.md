---
id: 78dah-yop24
status: executed
---
<!-- aw-managed: metadata lives in .aw/records/meta/78dah-yop24.jsonl; use `aw show 78dah-yop24`; agents read .aw/AGENT_QUICKSTART.md -->
# IPD: TUI parity Phase 5 - breadth (project bundles, move, backup clean, search, filter)

## Concern

functionality (CLI<->TUI parity), ui-ux

## Scope

project export/import, session + project move, backup clean, content search, and
(pending OQ) filter, in `ocman_tui/`. Closes the remaining parity gaps.

## Goal

Bring the remaining CLI capabilities into the TUI so parity is complete: project `.ocbox`
export/import, session move (and local project move), pruning old backup archives, content
search, and (pending OQ-4) the `filter` re-scope tool.

## Project conventions discovered (Step 0)

- Conventions as in the umbrella (no dashes, path-scoped commits, worker threads, tabs).
- Reuse points (verified against source 2026-07-18):
  - `bundle_project_data(project_id, bundle_path, progress_callback=None)` and
    `bundle_session_data(session_id, bundle_path, ...)` write the `.ocbox`.
  - `.ocbox` `meta.json` carries `"kind"` (`"project"` vs session/legacy). The CLI import
    auto-detects by reading it (`ocman/cli.py:14962-14979`): open the zip, read
    `meta.json`, `kind == "project"` -> `extract_and_import_project(bundle_path, ...)`, else
    `extract_and_import_session(bundle_path, ...)`. Each importer HARD-ERRORS on the wrong
    kind (`cli.py:10214`, `10541`), so the TUI MUST detect first and route (PR-001).
  - Local move: `db_move_session_metadata(session_id, old_dir, new_dir)`,
    `db_move_project_metadata(project_id, old_worktree, new_worktree)`,
    `move_directory_structure(old_path, new_path)` (already the basis of the existing
    `MoveProjectModal`). `db_rebase_paths(old_prefix, new_prefix, *, while_running=False)`
    exists but is NOT wired here (see Scope check; T-15 dropped).
  - `cli_clean_backups(days: float, dry_run: bool, verbosity: int, assume_yes: bool=False)`
    PRINTS to stdout and prompts unless `assume_yes`; the TUI captures stdout via
    `TextualLogRedirector` and passes `assume_yes=True` (PR-002), same pattern as prune/reclaim.
  - `db_search_sessions(query, project_id=None, lines_per_session=10, session_id=None,
    max_sessions=500) -> list[dict]`; each result dict has `id`, `title`, `match_where`
    ("content"|"title"), `snippet`, and `snippets` (PR-003).
  - `filter`: the top-level CLI filter re-scopes a doc via the LLM with the same egress
    guards the TUI compaction already uses (size cap `filter_max_bytes`, secret scan). OQ-4
    RESOLVED = include it.
- Current TUI: `ExportSessionModal`/`ImportSessionModal` are session-scoped; export button
  disabled for project selections; `MoveProjectModal` does a local physical move only; the
  worker-thread + `TextualLogRedirector` capture pattern is established
  (`widgets/database.py`, `widgets/storage.py`).

## Findings (from the umbrella)

| ID | Severity | Remediation Risk | Persona | Area | Finding | Evidence |
|----|----------|------------------|---------|------|---------|----------|
| T-09 | Medium | Medium | PU | bundles | project export & import absent | CLI `bundle_project_data`/`extract_and_import_project` |
| T-10 | Low | Low | PU | move | session move absent; project move local-only; move/rebase imports unused | `core.py:50-51` |
| T-11 | Low | Low | PU | backup | backup clean absent | CLI `backup clean` |
| T-12 | Low | Med | PU | search | content search absent | CLI `db_search_sessions` |
| T-13 | Low | Med | PU | filter | filter (LLM re-scope) absent | CLI `filter` |
| T-15 | Low | Low | PU | rebase | db rebase absent (import unused) | `core.py:51` |

## Proposed changes (ordered, validatable)

Executed as ONE IPD in the ordered steps below (OQ-P5-1 RESOLVED = keep as one plan).

| Step | Source | Change | Files | Rem.Risk | Validation |
|------|--------|--------|-------|----------|------------|
| 1 | T-09, PR-001 | Project export/import. Enable the Export button for a project selection -> `bundle_project_data(project_id, dest)`. Extend the import path to AUTO-DETECT kind: open the `.ocbox`, read `meta.json` `kind`; `"project"` -> `extract_and_import_project(bundle_path, ...)`, else `extract_and_import_session(bundle_path, ...)` (mirrors `cli.py:14962-14979`). Reuse the existing import modal; add project-target handling. | `ocman_tui/app.py`, `core.py` | Medium | TUI test: export a project bundle, then import it back (round-trip restores the project). |
| 2 | T-10 | LOCAL move only (OQ-3 RESOLVED). Add a session-move action (metadata via `db_move_session_metadata` + optional physical via `move_directory_structure`) and keep/confirm the local project move. Show a short note that remote/git-aware move stays on the CLI (`ocman session move ID --to host:/path`). Do NOT build the remote runbook or `--confirm-remote-delete` in the TUI. `db_rebase_paths` is NOT wired (T-15 dropped, see Scope check). | `ocman_tui/app.py`, `core.py` | Low/Med | TUI test: a local session move updates the session's directory in the DB; parity vs the CLI metadata-only move. |
| 3 | T-11, PR-002 | "Prune old backups" action (age input, default from config) in the Database Admin backup card -> `cli_clean_backups(days, dry_run=False, verbosity=0, assume_yes=True)`, stdout captured to the log via `TextualLogRedirector`. | `ocman_tui/widgets/database.py`, `core.py` | Low | TUI test: an old archive is removed, a recent one kept. |
| 4 | T-12, PR-003 | Content search: a search box (in the sidebar area or a small panel) that runs `db_search_sessions(query)` in a worker and lists hits (title + match_where + snippet); selecting a hit sets it as the current session (drives the existing detail view). | `ocman_tui/app.py`/widget, `core.py` | Med | TUI test: a seeded content match is found and selecting it sets `selected_session_id`. |
| 5 | T-13 | filter (OQ-4 RESOLVED = include). Add a filter action: pick an input doc (a recovery/compacted file), a scope, and a model; run the CLI filter logic reusing the SAME egress guards as the TUI compaction (size cap `filter_max_bytes`, secret scan). Run in a worker; capture output. | `ocman_tui/app.py`, `core.py` | Med | TUI test with a mocked LLM call: produces the scoped output file; the size-cap / secret-scan guards are exercised. |

## Deferred / out of scope (with reason)

| Finding ID | Remediation Risk | Axis | Reason | Recommended later step |
|------------|------------------|------|--------|------------------------|
| T-10 (remote/git-aware move) | Med | Complexity | OQ-3 RESOLVED: the remote `host:/path` runbook + `--confirm-remote-delete` is an inherently multi-step copy-verify-delete shell workflow; it stays CLI-only. The TUI shows a pointer note. | Keep CLI-only; revisit only if users ask. |
| T-15 (`db rebase`) | Low | Complexity/Scope | Advanced/rare bulk path rewrite with no natural TUI entry point; not traceable to a real TUI need. Dropped from the TUI (over-scope). | Keep CLI-only (`ocman db rebase`). |

## Scope check

- Over-scope: do NOT build the remote-move runbook (OQ-3) or wire `db rebase` (T-15) in the
  TUI. Reuse existing modals/cards rather than adding new screens where possible.
- Under-scope: none. Project bundles, local move, backup clean, search, and filter are all
  in scope per the resolved OQs.

## Required tests / validation

- `PYTHONPATH=. /home/user/venv/p3.14/bin/pytest -q` and PASTE THE ACTUAL runner output
  (never a claimed pass).
- TUI `run_test()` tests: (a) project bundle export+import round-trip; (b) import auto-detect
  routes project vs session by `meta.json` kind; (c) local session move updates the DB
  directory; (d) backup clean removes old / keeps recent; (e) search finds a seeded match and
  selecting it sets the current session; (f) filter with a mocked LLM produces the scoped
  output and honors the guards.
- Parity spot-checks vs the CLI equivalents.

## Spec / documentation sync

Update the README/ARCHITECTURE TUI section (consolidated pass at the end of the parity
effort) and add a CHANGELOG entry for Phase 5. After Phase 5, the umbrella roadmap moves to
`executed/`.

## Open questions

- OQ-P5-1: RESOLVED (maintainer 2026-07-18) - keep P5 as ONE IPD, execute the steps in order.
- OQ-3: RESOLVED (maintainer 2026-07-18) - LOCAL move only in the TUI; remote/git-aware
  stays CLI-only with a pointer note.
- OQ-4: RESOLVED (maintainer 2026-07-18) - INCLUDE filter in the TUI (Step 5).

No open questions remain.

## Approval and execution gate

This IPD is a proposal and is NOT auto-executed. Execution contract:

- Open questions: none (OQ-P5-1/OQ-3/OQ-4 resolved above).
- Execution checklist (MUST): before writing any code, the executing agent MUST create a
  TodoWrite checklist that tracks this phase at step granularity, and keep it current (mark
  each item in_progress/completed as work proceeds, exactly one in_progress at a time). At
  minimum, one item per numbered Step above, plus: core.py re-exports; the full-suite run
  with pasted output; CHANGELOG entry; commit (path-scoped); set Status executed + git mv to
  executed/; move the umbrella roadmap to executed/ (this is the last phase). Add sub-items
  when a Step has distinct parts (e.g. Step 1 = export button + import auto-detect + project
  target; Step 2 = session move + local project move + CLI-pointer note).
- Scope fence: ONLY project export/import, LOCAL session/project move, backup clean, content
  search, and filter, reusing existing modals/cards/guards. Do NOT build remote/git-aware
  move, wire `db rebase`, or change the CLI. No new runtime dependencies.
- Honesty rule (hard MUST): paste the ACTUAL `pytest -q` output in the execution report;
  never claim a pass you did not run.
- Commits: path-scoped, NEVER push, NEVER tag.
- Lifecycle: on completion set `Status: executed` and `git mv` this IPD to
  `.agents/plans/executed/`; then the umbrella roadmap also moves to `executed/` (last phase).

Next: human approval sets `Status: approved`; then execute per the above.
