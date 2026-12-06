---
id: 66hek-wug67
status: executed
---
<!-- aw-managed: metadata lives in .aw/records/meta/66hek-wug67.jsonl; use `aw show 66hek-wug67`; agents read .aw/AGENT_QUICKSTART.md -->
# IPD: `ocman reconnect` (kill the orphaned opencode here + relaunch on its session)

## Concern

feature (process lifecycle: recover from an SSH-drop-orphaned opencode)

## Scope

`ocman/cli.py` (new `reconnect` top-level command + a `db_`-less process
kill/launch helper layer + normalize + dispatch + help), tests, README, CHANGELOG. No TUI
in this IPD. No DB schema change.

## Status-Note

(2026-07-20)

## Target version

rides the in-flight 1.3.0 line (candidate `v1.3.0-rc2` already cut; a later
`v1.3.0-rc3` may follow on request). NOT promoting to final `1.3.0` yet (maintainer still
adding functionality).

## Goal / motivating scenario

A network/SSH interruption terminates the terminal, but the `opencode` process it was running
keeps running orphaned (detached from the dead tty), indefinitely. On reconnect the user
currently must: `cd` back to the project, find and kill that stale opencode, then relaunch
opencode on the session it was on (they prefer `-s ses_XXXX`, visible in `ocman ls --long`).

`ocman reconnect` automates the annoying middle+end: from the current directory, find the
opencode running here, kill it (if unambiguous, else ask), and foreground-exec a fresh
`opencode -s ses_XXXX` in the user's reconnected shell. The user still does the `cd`.

## Design decisions (settled with maintainer)

- **Command:** top-level `ocman reconnect` (names the SSH-reconnect use case). Combined
  kill+relaunch only; a standalone kill is deferred to a future IPD.
- **Target selection (current dir):** find own-user opencode instances whose `cwd` is AT or
  UNDER the current directory (reuse the `lr` detection + filter path).
  - exactly one -> kill it (SIGTERM);
  - zero -> nothing to kill; proceed to launch;
  - many -> list them and ASK interactively, offering individual picks AND an "all" option;
    kill the chosen set.
- **Session to resume:**
  - single kill -> the killed process's `-s ses_XXXX` if its argv had one (via
    `_attribute_session` provenance `launched-with`), else the most-recently-updated session in
    the cwd's project. Show which it picked and why.
  - kill-all (many case) -> ASK which session to resume (from the project's sessions).
  - zero kill -> most-recent session in the project; if ambiguous/none, ASK (or error clearly
    if the project has no sessions).
- **Relaunch model:** FOREGROUND `os.execvp("opencode", ["opencode", "-s", ses_id])` in the
  user's current shell, inheriting its environment. ocman BECOMES opencode (point of no
  return). No daemon; this sidesteps the lost-environment / lost-server-password risk of a
  detached respawn because the new process inherits the reconnected interactive shell's env.
- **Kill/exec timing:** SIGTERM, then POLL `/proc/<pid>` up to a short timeout (~5s) for exit.
  If it exits -> exec opencode. If it does NOT exit in time -> STOP and report (suggest
  re-running, a future `--force` for SIGKILL); do NOT exec over a still-live instance.
- **Confirmation:** confirm by default (show kill target(s) + the exact launch command); `-y`
  / `--yes` skips; `--dry-run` prints the plan and does nothing (no signal, no exec).
- **Platform:** Linux-only (detection is Linux-only; `os.execvp` is POSIX). Same graceful
  "Linux only / NOT an all-clear" degradation as `lr` on non-Linux; never a silent no-op.

## Project conventions discovered (Step 0)

- Guiding principles: universal fallback. No em/en dashes in authored prose. Plans lifecycle
  `.agents/plans/pending/` -> `executed/`; `YYYYMMDD-HHMM-NN-<slug>.md`.
- Contract: path-scoped commits, never push without approval, paste REAL pytest output.
- Detection: `detect_running_instances` (cli.py:8048) enriches `detect_running_opencode_status`
  (cli.py:7775). Per-instance fields include `pid`, `ppid`, `user`, `cwd`, `cmdline`,
  `project`, `kind`, `listeners`, `auth`, `exposed`, `vulnerable`, and `session`
  (`_attribute_session`, cli.py:8104). Detection is HARD Linux-gated (win32/non-linux ->
  "unknown"/raise `RunningDetectionError`); cwd from `/proc/<pid>/cwd`.
- `_attribute_session` (cli.py:8104-8130) ALREADY extracts `-s`/`--session ses_XXXX` from the
  captured cmdline (regex at 8111) and returns provenance `launched-with (may be stale)`. This
  is the reliable "known session" path; otherwise provenance is `directory (one-to-many)` or
  `unknown`.
- Ownership: enumerator defaults to current user (`ps -u`); authoritative own-ness is
  `os.stat(f"/proc/{pid}").st_uid == os.getuid()` (cli.py:8075-8082). ocman excludes its own
  pid/ppid from the listing (7810-7814).
- No process-signalling code exists anywhere (only ocman's OWN SIGINT/SIGTERM handlers for temp
  cleanup at 4063). No `os.kill`, no Popen of a long-running opencode. `require_opencode()`
  (cli.py:1226) validates `shutil.which("opencode")` presence only (returns None).
- `_current_user` (7736), `_render_running_opencode` (7857) for listing, `confirm_destructive`
  (11589) for typed-yes, `cli_list_running` (11947) as the sibling read command + its `pattern`
  filter closure.
- `require_safe_to_mutate` is NOT used here: it refuses to act WHILE opencode runs, which is the
  opposite of reconnect's purpose. Reconnect deliberately acts on a running instance.

## Findings / requirements

| ID | Requirement | Evidence |
|----|-------------|----------|
| RC-01 | Enumerate own-user opencode instances with cwd at/under CWD (Linux) | detect_running_instances cli.py:8048; cwd 7846 |
| RC-02 | Ownership-safe kill: only signal pids where /proc/<pid> st_uid == getuid() | cli.py:8075-8082 |
| RC-03 | PID-reuse guard: re-validate /proc/<pid> (uid + still-opencode cmdline) immediately before os.kill | ps args at 7824; race risk |
| RC-04 | SIGTERM then poll up to ~5s for exit; if still alive, STOP (no exec) | os.kill(pid,0) existence check |
| RC-05 | Session pick: killed proc's `-s` (launched-with) else project most-recent; kill-all -> ask; zero-kill -> most-recent/ask | _attribute_session cli.py:8111-8118; db_list_sessions |
| RC-06 | Foreground `os.execvp("opencode", ["opencode","-s",sid])`; all ocman work BEFORE exec | require_opencode cli.py:1226 |
| RC-07 | Confirm by default; `-y` skip; `--dry-run` plan-only (no signal, no exec) | confirm_destructive cli.py:11589 |
| RC-08 | Linux-only; graceful loud degradation elsewhere | detection gating cli.py:7791-7795, 8058-8059 |
| RC-09 | Many-case interactive selection: individual picks + "all" | maintainer decision |
| RC-10 | ONE confirmation covering BOTH the kill(s) AND the relaunch; on no/dry-run -> exit 0 with ZERO side effects (no kill, no exec) | confirm_destructive returns False on BOTH dry_run and cancel (cli.py:11614-11626) |
| RC-11 | `require_opencode()` checked UP FRONT (before any kill), so a missing binary aborts before destruction (never kill-then-fail-to-relaunch) | require_opencode cli.py:1226 |
| RC-12 | Partial-kill honesty: if a multi-kill leaves some dead and some alive, STOP (no exec) and report EXACTLY which pids died and which survived | os.kill/timeout semantics |
| RC-13 | "Nothing to resume" error: zero-kill AND no project/session for CWD -> clear error, NEVER exec bare `opencode` with no `-s` (would start an unintended fresh session) | _pick_reconnect_session None path |
| RC-14 | PID-reuse guard is best-effort (narrow TOCTOU remains between re-check and os.kill); state honestly, do not imply it is airtight | inherent race |

## Proposed changes (ordered, validatable)

| Step | Source | Change | Files | Rem.Risk | Validation |
|------|--------|--------|-------|----------|------------|
| 1 | RC-01 | Add `_reconnect_candidates(cwd) -> list[dict]`: call `detect_running_instances()`, keep instances whose `cwd` equals CWD or is under it (normalized), AND that are own-user (recompute `os.stat(/proc/<pid>).st_uid == os.getuid()`; add an `is_own` field or filter here). Returns the filtered list. Linux-guarded; on non-Linux raise/degrade like `cli_list_running`. | cli.py | Low | unit: seeds fake instances (monkeypatch detect_running_instances), asserts cwd-subtree + own-user filtering |
| 2 | RC-02,RC-03,RC-04,RC-14 | Add `_kill_pid_gracefully(pid, *, timeout=5.0) -> bool`: preflight `os.kill(pid, 0)`; re-read `/proc/<pid>/cmdline` and confirm it still looks like opencode AND `st_uid==getuid()` (PID-reuse guard) -> else abort with a clear message; `os.kill(pid, SIGTERM)`; poll `/proc/<pid>` existence up to timeout; return True if it exited, False if still alive (caller then STOPS, does not exec). No SIGKILL in this IPD. A docstring note (RC-14) states the guard is best-effort: a narrow TOCTOU window remains between the re-check and `os.kill`, so this reduces but cannot eliminate the wrong-process risk. | cli.py | Medium | unit with a real short-lived child process (spawn `sleep`, verify SIGTERM reaps it, returns True; a process that ignores SIGTERM returns False within timeout) |
| 3 | RC-05,RC-13 | Add `_pick_reconnect_session(killed_instances, cwd, interactive) -> str \| None`: if exactly one killed and it has a `launched-with` `-s` id -> that id; elif killed-all or ambiguous -> interactively pick from the project's sessions (most-recent first; default = most-recent); zero-kill -> most-recent in project, or ask if ambiguous. Returns None ONLY when there is no session to resume for this CWD (no project row AND no sessions under the dir). The caller (Step 4) MUST treat None as a clear "nothing to resume here" error and MUST NOT exec a bare `opencode` with no `-s` (that would start an unintended fresh session, RC-13). Reuse `db_list_sessions`/project resolution from CWD (mirror the `ls` cwd->project logic). | cli.py | Medium | unit: launched-with id chosen; fallback to most-recent; no-project/no-session -> None (and Step-4 test asserts a clear error + no exec) |
| 4 | RC-01..14 | Add `cli_reconnect(*, assume_yes, dry_run, verbosity)` handler, in this exact order: (a) `require_opencode()` UP FRONT (RC-11) so a missing binary aborts BEFORE any kill; (b) enumerate candidates (Step 1); (c) branch zero/one/many (many -> interactive pick incl. "all" per RC-09); (d) resolve the session (Step 3) -> if None, error clearly "nothing to resume here" and return, NO kill/exec (RC-13); (e) build launch argv `["opencode","-s",sid]`; (f) render the FULL plan (which pids/cmds will be killed + the exact launch command); (g) ONE confirmation via `confirm_destructive(render=False, action_verb="kill <n> instance(s) and relaunch opencode -s <sid>", dry_run=dry_run, assume_yes=assume_yes)` covering BOTH kill and relaunch (RC-10); if it returns False (dry-run OR user-no) -> return with ZERO side effects (no kill, no exec); (h) kill the chosen pids via Step 2; if ANY fails to exit -> STOP, report EXACTLY which died and which survived (RC-12), do NOT exec; (i) `os.execvp("opencode", argv)` (point of no return; nothing after it). | cli.py | Medium-High | e2e with execvp + os.kill monkeypatched: one-match -> confirm, signal correct pid, execvp correct argv; dry-run -> no kill/exec; user-no -> no kill/exec; missing opencode -> abort BEFORE any kill; partial-kill (one won't die) -> reports both, no exec; no-session-for-cwd -> clear error, no exec |
| 5 | RC-06,RC-08 | Register `reconnect` top-level sub (`new_sub("reconnect", ...)`): flags `-y/--yes`, `--dry-run`. Normalize to `out["run_reconnect"]=True` + `dry_run`/`yes`. Dispatch: `if getattr(args,"run_reconnect",False): cli_reconnect(...)`. Add `"run_reconnect": False` to `_legacy_defaults`. | cli.py | Low | argparse accepts `reconnect`, `reconnect -y`, `reconnect --dry-run`; dispatch routes |
| 6 | all | Help text: add `reconnect` to the browse overview + reference (other verbs). | cli.py | Low | `ocman help` shows reconnect |
| 7 | all | CHANGELOG `[1.3.0]` Added entry; README command reference (with the Linux-only + env-inherited-from-current-shell notes). | CHANGELOG.md, README.md | Low | docs accurate |

## Deferred / out of scope

- **Standalone kill (no relaunch)** / `--no-launch`: deferred to a future IPD (maintainer chose
  combined-flow-now).
- **SIGKILL escalation / `--force`:** out of scope; if SIGTERM does not reap within the timeout,
  reconnect stops and reports. (A future `--force` can add SIGKILL with its own confirm.)
- **macOS/Windows:** out of scope (detection is Linux-only). macOS exec would work but detection
  does not; revisit only if detection gains a macOS path.
- **TUI reconnect affordance:** out of scope (CLI-only here).
- **Preserving the killed process's full argv/env** (flags beyond `-s`, model, server password):
  out of scope and intentionally NOT attempted. Reconnect launches a clean `opencode -s <id>`
  inheriting the current shell's env; the IPD documents that other original flags/env are not
  reproduced.

## Anti-regression / invariants

- No existing command changes; purely additive (new top-level verb + new helpers).
- Detection/ownership semantics unchanged; reconnect is a new consumer of `detect_running_instances`.
- Never signals a non-own-user pid; never signals a pid that no longer looks like opencode
  (PID-reuse guard, best-effort per RC-14); never execs over a still-live instance.
- `--dry-run` AND a user "no" at the single confirm each perform ZERO side effects (no signal,
  no exec) and exit 0 (RC-10).
- `require_opencode()` is checked BEFORE any kill; a missing binary never leaves the user with a
  killed instance and no relaunch (RC-11).
- A multi-kill that only partially succeeds STOPS (no exec) and reports which pids died vs
  survived (RC-12); reconnect never execs after a partial kill.
- If there is no session to resume for the CWD, reconnect errors clearly and NEVER execs a bare
  `opencode` with no `-s` (RC-13).
- ocman never signals its own pid/ppid (already excluded from the listing); re-assert in Step 1.

## Required tests / validation

- `PYTHONPATH=. /home/user/venv/p3.14/bin/pytest -q` and PASTE ACTUAL output.
- Unit: `_reconnect_candidates` cwd-subtree + own-user filter (monkeypatched instances);
  `_kill_pid_gracefully` against a REAL short-lived child (`subprocess.Popen(["sleep","30"])`):
  SIGTERM reaps -> True; a child that traps/ignores SIGTERM -> False within timeout (or simulate
  via monkeypatched os.kill/poll to stay deterministic and fast); PID-reuse guard aborts when the
  re-read cmdline is not opencode.
- `_pick_reconnect_session`: launched-with id chosen; fallback to project most-recent; no
  project/no session for CWD -> None.
- e2e `cli_reconnect` with `os.execvp` and `os.kill` MONKEYPATCHED (never really exec/kill in
  tests): one-match -> single confirm, signals that pid + execvp argv `["opencode","-s",sid]`;
  `--dry-run` -> no kill/exec, plan printed; user answers "no" -> no kill/exec (RC-10);
  missing opencode (monkeypatch require_opencode to raise) -> aborts BEFORE any os.kill (RC-11);
  partial-kill (one pid won't exit) -> reports died-vs-survived, no exec (RC-12); zero-match with
  a resolvable session -> no kill, execs on most-recent; zero-match with NO session for CWD ->
  clear error, no exec (RC-13).
- Cross-platform: guard the exec/kill/`/proc` tests to Linux (mark or skip off-Linux, consistent
  with the existing `real_process_detection` convention); the arg-parsing/help tests run
  everywhere. No weakening of assertions.

## Spec / documentation sync

- CHANGELOG `[1.3.0]` Added: "`ocman reconnect`: from the current project dir, kill the orphaned
  opencode and relaunch it on its (or the most-recent) session; Linux-only; foreground exec
  inheriting your shell env."
- README: add `reconnect` to the command reference; note Linux-only, foreground-exec (ocman
  becomes opencode), env inherited from the current shell (original flags/server-password NOT
  reproduced), confirm-by-default / `-y` / `--dry-run`.
- Help text (`build_help` overview + reference).

## Open questions

None. Scenario, selection, session-pick, relaunch model, timing, confirmation, name, and scope
all settled with the maintainer. The /plan-review finding-driven items were resolved from
repository evidence (not the human): confirm_destructive returns False on BOTH dry-run and
cancel, so a single confirm cleanly covers kill+relaunch with zero side effects on no/dry-run;
require_opencode is a pure precheck safe to call up front; the None-session and partial-kill
paths are explicit error/stop paths.

## Workflow history

- 2026-07-20 created (its_direct/pt3-claude-opus-4.8): authored from maintainer SSH-drop scenario.
- 2026-07-20 /plan-review (its_direct/pt3-claude-opus-4.8): APPROVE WITH REVISIONS APPLIED.
  PR-001/RC-10 (single confirm covers kill+relaunch; dry-run AND user-no both = zero side
  effects, exit 0), PR-002/RC-12 (partial-kill: stop + report died-vs-survived, no exec),
  PR-003/RC-14 (PID-reuse guard is best-effort; narrow TOCTOU stated honestly),
  PR-004/RC-13 (no-session-for-CWD -> clear error, never exec bare `opencode` with no `-s`),
  PR-005/RC-11 (require_opencode() checked UP FRONT, before any kill, so a missing binary never
  leaves a killed instance with no relaunch). No open questions; no unfixed BLOCKER/HIGH.
  GO - PENDING HUMAN APPROVAL.
- 2026-07-20 approved by maintainer; executed (its_direct/pt3-claude-opus-4.8). All 7 steps done.

## Post-execution summary

- Step 1: `_reconnect_candidates(cwd)` (cli.py, before `cli_list_running`): calls
  `detect_running_instances(all_users=False)`, re-checks own-user via
  `os.stat(/proc/<pid>).st_uid == os.getuid()`, keeps instances whose cwd == or is under CWD.
- Step 2: `_kill_pid_gracefully(pid, timeout=5)` + `_pid_looks_like_opencode` + a new
  `_pid_is_gone` (zombie-aware: treats state 'Z' as gone, since a reaped/zombie child still
  answers `os.kill(pid,0)`). PID-reuse guard re-validates owner + still-opencode immediately
  before SIGTERM; best-effort TOCTOU noted. Returns True if gone within timeout, else False.
- Step 3: `_pick_reconnect_session(killed, cwd, interactive)`: single killed with `launched-with`
  `-s` -> that id; else sessions under cwd (most-recent first) with interactive pick (default
  most-recent); None when no session for the cwd.
- Step 4: `cli_reconnect(assume_yes, dry_run, verbosity)`: require_opencode() up front; enumerate
  (Linux-guarded, fail-loud); zero/one/many branch (many -> ask incl. "all"); pick session, None
  -> clear "nothing to resume" error (no kill/exec); render plan; ONE
  `confirm_destructive(render=False, dry_run, assume_yes)` covering kill+relaunch, False -> zero
  side effects; kill chosen pids, on any survivor STOP + report died-vs-survived (no exec);
  `os.execvp("opencode", ["opencode","-s",sid])`.
- Step 5: `reconnect` top-level sub (`--dry-run`, `-y`); normalize -> `run_reconnect`; dispatch
  after `show_running`; `"run_reconnect": False` in `_legacy_defaults`.
- Step 6: help (move-topic browse line + other-verbs reference).
- Step 7: CHANGELOG `[1.3.0]` Added (reconnect) + README command-reference row.
- Tests: 11 new (parse/dispatch; candidate own-user+cwd filter; real-child SIGTERM reaps;
  PID-reuse guard refuses non-opencode; session-pick launched-with/fallback/None; e2e one-match
  kill+execvp; dry-run no side effects; missing-opencode aborts before kill; partial-kill stops +
  reports, no exec). `/proc`/`os.kill`/`execvp` tests are Linux-guarded. Full suite:
  **437 passed, 2 skipped** (was 426).
- Release: rides the 1.3.0 line; NOT promoted to final 1.3.0.

## Approval and execution gate

- Execution checklist (MUST): before coding, create a TodoWrite step-granular checklist tracking
  each of Steps 1-7, the unit + e2e tests (incl. the real-child SIGTERM test and the
  execvp/os.kill-monkeypatched e2e), the full-suite run with pasted output, README+CHANGELOG+help
  sync, the path-scoped commit(s), and the Status-executed + `git mv` to `executed/`.
- Scope fence: ONLY the reconnect surface (the new helpers, `cli_reconnect`, the `reconnect`
  subcommand + normalize/dispatch + defaults, help, README/CHANGELOG, tests). No TUI, no DB
  schema, no new runtime dependency, no standalone kill, no SIGKILL, no change to `lr`/detection.
- Honesty rules (hard MUST): paste ACTUAL `pytest -q` output; never claim a pass not run. AND the
  product honesty MUSTs: (a) tests never really `os.kill`/`os.execvp` (monkeypatch them, except
  the one controlled real-child SIGTERM unit test); (b) the command must state plainly that it is
  Linux-only, that it becomes opencode (foreground exec), and that only `-s <session>` is
  reproduced (not other original flags/env).
- Safety MUST: default-own-user-only; PID-reuse re-validation immediately before `os.kill`
  (best-effort, RC-14); `require_opencode()` UP FRONT before any kill (RC-11); ONE confirm
  covering kill+relaunch, with dry-run/no = zero side effects (RC-10); never exec over a still-live
  or partially-killed set, reporting died-vs-survived (RC-12); never exec bare `opencode` with no
  session when nothing is resumable for the CWD (RC-13).
- Commits: path-scoped, NEVER push without approval, NEVER tag outside an approved release step.
- Lifecycle: on completion set `Status: executed` and `git mv` this IPD to `executed/`.

Next: human review (optionally `/plan-review`) sets `Status: approved`; then execute per the above.
