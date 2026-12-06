---
id: 94wen-diz64
status: executed
---
<!-- aw-managed: metadata lives in .aw/records/meta/94wen-diz64.jsonl; use `aw show 94wen-diz64`; agents read .aw/AGENT_QUICKSTART.md -->
# IPD: `ocman kill` (standalone: kill opencode instance(s), no relaunch)

## Concern

feature (process lifecycle: kill a running opencode without relaunching)

## Scope

`ocman/cli.py` (new `kill` top-level command + a small `--force` SIGKILL escalation
on the existing kill helper + normalize + dispatch + help), tests, README, CHANGELOG. No TUI.
No DB schema change.

## Status-Note

(2026-07-20)

## Target version

rides the in-flight 1.3.0 line (candidate `v1.3.0-rc3` is out; a later
`v1.3.0-rc4` may follow on request). NOT promoting to final `1.3.0` yet.

## Goal

Kill the opencode process(es) running for the current directory (or matching a pattern),
WITHOUT relaunching. This is the "I'm leaving / I just want it stopped" counterpart to
`reconnect` (which kills + relaunches). It reuses the reconnect machinery
(`_reconnect_candidates`, `_kill_pid_gracefully`, ownership + PID-reuse guards) and simply
stops after killing.

## Design decisions (settled with maintainer)

- **Command:** top-level `ocman kill [PATTERN]`.
  - No arg: own-user opencode running AT or UNDER the current dir (same finder as reconnect,
    `_reconnect_candidates`).
  - `ocman kill <PATTERN>`: own-user opencode matching the SAME case-insensitive fields `lr`
    filters on (cwd / project / attributed session id/title/directory), reusing the
    `cli_list_running` pattern-match semantics.
  - one match -> kill; zero -> "nothing to kill" (exit 0); many -> ask interactively, individual
    picks + an "all" option (same UX as reconnect's many-branch).
- **Own-user only.** Only signal processes owned by the current user (verified via
  `os.stat(/proc/<pid>).st_uid == os.getuid()`). No `--all-users` in this cut (you cannot signal
  another user's process without root anyway; add later if a real need appears).
- **Signal:** SIGTERM + wait (`_kill_pid_gracefully`, ~5s), report died-vs-survived.
  - **`--force` / `-9`:** escalate a SURVIVOR to SIGKILL, re-validating the PID-reuse guard
    (owner + still-opencode) IMMEDIATELY before the second signal.
  - Exit non-zero if anything survived WITHOUT `--force` (so scripts can detect a stuck kill);
    with `--force`, a SIGKILLed survivor counts as killed.
- **Confirmation:** confirm by default (typed-yes, shows target(s)); `-y`/`--yes` skips;
  `--dry-run` lists what would be killed and does NOTHING (zero side effects).
- **No relaunch:** the whole point vs reconnect. So NO `require_opencode()`, NO `os.execvp`, no
  session resolution.
- **Platform:** Linux-only (detection is Linux-only); same graceful loud degradation as `lr`.

## Project conventions discovered (Step 0)

- Guiding principles: universal fallback. No em/en dashes in authored prose. Plans lifecycle
  `.agents/plans/pending/` -> `executed/`; `YYYYMMDD-HHMM-NN-<slug>.md`. Path-scoped commits,
  never push without approval, paste REAL pytest output.
- REUSE (all landed in the reconnect feature, ed8be89):
  - `_reconnect_candidates(cwd)` (own-user + cwd-subtree filter; Linux-guarded).
  - `_kill_pid_gracefully(pid, timeout)` (PID-reuse guard, SIGTERM+wait, zombie-aware
    `_pid_is_gone`, returns True if gone else False).
  - `_pid_looks_like_opencode(pid)`, `_pid_is_gone(pid)`.
  - `detect_running_instances` (cli.py:8048) + the `cli_list_running` `pattern` filter closure
    (cwd/project/session, case-insensitive) for the `<PATTERN>` form.
  - `confirm_destructive(render=False, action_verb=..., dry_run=, assume_yes=, interactive=)`.
  - `RunningDetectionError` fail-loud pattern; `die`, `info_prefix`, color helpers.

## Findings / requirements

| ID | Requirement | Evidence |
|----|-------------|----------|
| KL-01 | `ocman kill` (no arg) targets own-user opencode at/under CWD | `_reconnect_candidates` (cli.py ~11962) |
| KL-02 | `ocman kill <PATTERN>` matches own-user opencode by lr fields (cwd/project/session) | cli_list_running pattern filter (cli.py ~11974-11988) |
| KL-03 | one=kill, zero="nothing to kill" (exit 0), many=ask incl. "all" | reconnect many-branch precedent |
| KL-04 | SIGTERM+wait via _kill_pid_gracefully; report died vs survived | `_kill_pid_gracefully` |
| KL-05 | `--force`/`-9`: SIGKILL a survivor, PID-reuse re-validated before the 2nd signal | new escalation |
| KL-06 | confirm by default; `-y` skip; `--dry-run` = zero side effects | confirm_destructive cli.py:11589 |
| KL-07 | own-user only (no --all-users this cut) | os.stat /proc uid |
| KL-08 | Linux-only; graceful loud degradation | detection gating |
| KL-09 | exit non-zero if any survived without --force | scriptability |

## Proposed changes (ordered, validatable)

| Step | Source | Change | Files | Rem.Risk | Validation |
|------|--------|--------|-------|----------|------------|
| 1 | KL-05 | Extend the kill helper to support SIGKILL escalation WITHOUT duplicating logic: add `_kill_pid_gracefully(pid, *, timeout=5.0, force=False, verbosity=0)` -> bool. Behavior UNCHANGED when `force=False` (SIGTERM + wait, return gone?). When `force=True`: after the SIGTERM wait, FIRST check `_pid_is_gone(pid)` -> if already gone, return True and do NOT send SIGKILL (avoid signalling a possibly-recycled PID). Only if still alive: RE-RUN the PID-reuse guard (owner + `_pid_looks_like_opencode`, same as the pre-SIGTERM guard; PR-002); if the guard fails (recycled/foreign), raise RecoveryError rather than SIGKILL; else `os.kill(pid, SIGKILL)`, briefly re-poll `_pid_is_gone`, return the result. The `force` param defaults False; the reconnect call site is NOT modified and never passes `force` (PR-001), so reconnect is byte-for-byte unaffected. | cli.py | Medium | unit: force=True SIGKILLs a child that ignores SIGTERM -> True; already-dead-before-SIGKILL -> True with NO second signal; pre-SIGKILL guard refuses if the pid is no longer opencode; reconnect's call (no force) still returns as before |
| 2 | KL-01,KL-02,KL-07 | Add `_kill_targets(cwd, pattern) -> list[dict]`: if `pattern` is None -> `_reconnect_candidates(cwd)`; else enumerate via `detect_running_instances(all_users=False)`, own-user filter (reuse the /proc uid check), and keep instances matching `pattern` (case-insensitive) over cwd/project/session. FACTOR the existing nested `_inst_matches` closure out of `cli_list_running` (cli.py ~12243-12252) into a module-level `_instance_matches_pattern(inst, pattern) -> bool` and have BOTH `cli_list_running` and `_kill_targets` call it (single source of truth; kill and lr agree). This is a pure refactor of shipped `lr`/`list running` behavior: it MUST stay byte-for-byte identical, guarded by the existing `test_list_running_filter_matches_cwd_and_session` (which already exercises cwd/project/session match + no-match). Linux-guarded (RunningDetectionError -> die/degrade). | cli.py | Low | unit: no-pattern delegates to candidates; pattern matches cwd/project/session; own-user filter excludes a foreign pid; existing lr filter test still passes unchanged |
| 3 | KL-01..09 | Add `cli_kill(*, pattern, assume_yes, dry_run, force, verbosity)`: enumerate `_kill_targets`; zero -> print "no matching opencode instance" and return (exit 0); one -> that target; many -> interactive pick incl. "all" (non-TTY + many -> die). Render the plan (pids + cmdlines + whether SIGKILL). ONE `confirm_destructive(render=False, action_verb="kill <n> opencode instance(s)"[ + " (SIGKILL)" if force], dry_run, assume_yes, interactive)`; False (dry-run or no) -> return, ZERO side effects. Kill each via Step 1 (`force=force`); collect died vs survived; print the outcome (`Killed: ...`). If any survived, `die(...)` (non-zero exit) naming survivors (KL-09); if `--force` was NOT used, suggest it; if `--force` WAS used and something STILL survives (rare: uninterruptible-sleep/D-state, or SIGKILL guard-refused), report that plainly and still exit non-zero (PR-004 honesty: SIGKILL is not a guarantee of instant exit). | cli.py | Medium | e2e (os.kill/_kill monkeypatched): one-match kills; dry-run/no -> nothing; many->all; un-forced survivor -> non-zero exit + "try --force"; forced-but-still-survives -> non-zero exit + honest message; --force passes force=True through |
| 4 | KL-01..09 | Register `kill` top-level sub (`new_sub("kill", ...)`): positional `pattern` (nargs="?"), `--dry-run`, `--force`/`-9` (dest `force`), `-y/--yes`. Normalize -> `out["run_kill"]=True`, `out["kill_pattern"]=g("pattern")`, `dry_run`, `force`, `yes`. Add `"run_kill": False` + `"kill_pattern": None` to `_legacy_defaults`. Dispatch: `if getattr(args,"run_kill",False): cli_kill(...)`. | cli.py | Low | argparse accepts `kill`, `kill foo`, `kill --dry-run`, `kill -9 -y`; dispatch routes |
| 5 | all | Help text: add `kill` to the move-topic browse list + the other-verbs reference (note Linux-only, own-user, SIGTERM default / `--force` SIGKILL). | cli.py | Low | `ocman help` shows kill |
| 6 | all | CHANGELOG `[1.3.0]` Added entry; README command reference (Linux-only, own-user, SIGTERM/`--force`, relation to reconnect). | CHANGELOG.md, README.md | Low | docs accurate |

## Deferred / out of scope

- **`--all-users`:** deferred; own-user only this cut (cannot signal others without root anyway).
- **Kill by raw PID** (`ocman kill 12345`): out of scope; selection is dir/pattern-based. (A bare
  integer pattern would match the `lr` filter as text, not as a pid; do NOT special-case pid
  here. Revisit as a separate option if wanted.)
- **TUI kill affordance:** out of scope (CLI-only).
- **Non-Linux support:** out of scope (detection is Linux-only).

## Anti-regression / invariants

- `_kill_pid_gracefully` behavior is UNCHANGED for existing callers (reconnect): the new `force`
  param defaults False; the SIGKILL branch only runs when `force=True` AND a survivor remains.
- Never signals a non-own-user pid; PID-reuse guard re-validated before BOTH SIGTERM and (if
  `--force`) SIGKILL (best-effort; narrow TOCTOU remains, stated honestly).
- `--dry-run` and a user "no" each = ZERO side effects, exit 0.
- No relaunch, no `require_opencode`, no `execvp` in the kill path.
- If `_instance_matches_pattern` is factored out of `cli_list_running`, `lr`/`list running`
  behavior must be byte-for-byte unchanged (pure refactor; covered by existing lr tests).

## Required tests / validation

- `PYTHONPATH=. /home/user/venv/p3.14/bin/pytest -q` and PASTE ACTUAL output.
- Unit: `_kill_pid_gracefully(force=True)` SIGKILLs a real child that ignores SIGTERM (`sh -c
  "trap '' TERM; sleep 30"`) -> True; force pre-SIGKILL guard refuses a non-opencode pid.
  `_kill_targets`: no-pattern delegates to `_reconnect_candidates`; pattern matches
  cwd/project/session; own-user filter excludes a foreign pid.
- e2e `cli_kill` (os.kill/_kill_pid_gracefully monkeypatched): one-match kills the right pid, no
  exec anywhere; `--dry-run` -> no kill; user "no" -> no kill; many -> "all" kills all; a
  survivor -> non-zero exit + names it; `--force` passes force=True through.
- Regression: existing `lr`/`list running` tests still pass unchanged after the
  `_instance_matches_pattern` factor-out (if done).
- Cross-platform: `/proc`/`os.kill` tests Linux-guarded (mirror reconnect's `_linux_only`);
  parse/dispatch tests run everywhere. No weakened assertions, no new blanket skips.

## Spec / documentation sync

- CHANGELOG `[1.3.0]` Added: "`ocman kill [PATTERN]`: stop the opencode running in this dir (or
  matching PATTERN) without relaunching; own-user, Linux-only; SIGTERM by default, `--force`
  SIGKILL; confirm / `-y` / `--dry-run`."
- README: `kill` row in the command reference; note it is the no-relaunch counterpart to
  `reconnect`, own-user, Linux-only, SIGTERM default vs `--force` SIGKILL.
- Help text (`build_help` move topic + reference).

## Open questions

None. Selection, signal + `--force`, confirmation, own-user-only, and scope settled with the
maintainer. The /plan-review finding-driven items were resolved from repository evidence, not
the human: the `force` SIGKILL branch only runs on a still-alive survivor after re-checking
`_pid_is_gone` and re-running the PID-reuse guard; the `lr` pattern refactor is guarded by the
existing `test_list_running_filter_matches_cwd_and_session`; SIGKILL's non-guarantee for D-state
is reported honestly with a non-zero exit.

## Workflow history

- 2026-07-20 created (its_direct/pt3-claude-opus-4.8): the standalone kill deferred by the
  reconnect IPD.
- 2026-07-20 /plan-review (its_direct/pt3-claude-opus-4.8): APPROVE WITH REVISIONS APPLIED.
  PR-001 (reconnect call site NOT modified; `force` defaults False so reconnect is byte-for-byte
  unaffected), PR-002 (force branch: check `_pid_is_gone` FIRST, then re-run the PID-reuse guard,
  then SIGKILL, so a recycled PID after the wait is never SIGKILLed), PR-003 (factor
  `_instance_matches_pattern` out of `cli_list_running`, guarded byte-for-byte by the existing lr
  filter test), PR-004 (honest exit/report when `--force` SIGKILL still leaves a D-state
  survivor). No open questions; no unfixed BLOCKER/HIGH. GO - PENDING HUMAN APPROVAL.
- 2026-07-20 approved by maintainer; executed (its_direct/pt3-claude-opus-4.8). All 6 steps done.

## Post-execution summary

- Step 1: extracted `_reuse_guard_ok(pid)` (returns True proceed / None already-gone / raises on
  reuse) and reused it in `_kill_pid_gracefully(pid, *, timeout=5, force=False, verbosity=0)`.
  force=True: after the SIGTERM wait, if still alive -> re-check `_pid_is_gone`, re-run the guard,
  then SIGKILL + re-poll. reconnect call site unchanged (no `force`), verified.
- Step 2: factored `_instance_matches_pattern(inst, pattern)` module-level (cwd/project/session,
  ci); `cli_list_running` now calls it (lr behavior unchanged, guarded by
  test_list_running_filter_matches_cwd_and_session). Added `_kill_targets(cwd, pattern)`:
  no-pattern -> `_reconnect_candidates`; pattern -> own-user + `_instance_matches_pattern`.
- Step 3: `cli_kill(pattern, assume_yes, dry_run, force, verbosity)`: zero -> clean message,
  return; one -> that target; many -> ask incl. "all" (non-TTY+many -> die); render plan; ONE
  `confirm_destructive` (dry-run/no -> zero side effects); kill via Step 1; print Killed; any
  survivor -> `die` non-zero (suggest --force if not used).
- Step 4: `kill` top-level sub (`pattern?`, `--dry-run`, `-9/--force`, `-y`); normalize ->
  `run_kill`/`kill_pattern`; dispatch after reconnect; defaults added.
- Step 5: help (move-topic browse line + other-verbs reference).
- Step 6: CHANGELOG `[1.3.0]` Added (kill) + README command-reference row.
- Tests: 9 new (parse/dispatch; `_instance_matches_pattern`; force SIGKILL reaps a
  SIGTERM-ignorer; `_kill_targets` no-pattern-delegate + pattern-own-user-filter; e2e one-match;
  dry-run/no-op; zero-match clean; survivor non-zero exit). Existing lr filter test still passes
  (refactor guard). Full suite: **452 passed, 2 skipped** (was 443).
- Release: rides the 1.3.0 line; NOT promoted to final 1.3.0.

## Approval and execution gate

- Execution checklist (MUST): before coding, create a TodoWrite step-granular checklist tracking
  Steps 1-6, the unit + e2e tests (incl. the real ignore-SIGTERM SIGKILL test), the full-suite
  run with pasted output, README+CHANGELOG+help sync, the path-scoped commit(s), and the
  Status-executed + `git mv` to `executed/`.
- Scope fence: ONLY the kill surface (the `force` param on `_kill_pid_gracefully`, `_kill_targets`,
  optional `_instance_matches_pattern` factor-out, `cli_kill`, the `kill` subcommand +
  normalize/dispatch/defaults, help, README/CHANGELOG, tests). No TUI, no DB schema, no new
  dependency, no `--all-users`, no relaunch, no change to reconnect's behavior.
- Honesty rules (hard MUST): paste ACTUAL `pytest -q` output; never claim a pass not run. Tests
  never really `os.kill` except the controlled real-child unit tests (which reap/cleanup).
- Safety MUST: own-user only; PID-reuse re-validated before SIGTERM AND before any SIGKILL
  (best-effort); `--dry-run`/no = zero side effects; non-zero exit on an un-forced survivor.
- Commits: path-scoped, NEVER push without approval, NEVER tag outside an approved release step.
- Lifecycle: on completion set `Status: executed` and `git mv` this IPD to `executed/`.

Next: human review (optionally `/plan-review`) sets `Status: approved`; then execute per the above.
