---
id: 75tat-dir28
status: executed
---
<!-- aw-managed: metadata lives in .aw/records/meta/75tat-dir28.jsonl; use `aw show 75tat-dir28`; agents read .aw/AGENT_QUICKSTART.md -->
# IPD: `ocman kill` accepts a PID and shows the same enriched preview before killing

## Concern

UI/UX + capability (CLI). `ocman kill` today targets by the current directory or a
case-insensitive PATTERN (cwd/project/session). It cannot target a specific PID, and a numeric
arg is NOT matched against pid (it falls through to substring matching over session ids, which is
misleading). The maintainer wants `ocman kill <PID>` to work and to show the SAME enriched
preview added by 20260724-killpreview-01 (PID / Kind / Uptime / Project / Session + provenance, and
Listener/Auth when a listener exists) before killing.

## Scope

`ocman/cli.py` (`cli_kill` arg handling + a new PID-target resolver; the `kill` subparser
help text only if needed), `tests/test_ocman.py`. No DB change, no dependency, no signal-handling
change. Builds on the just-executed `.agents/plans/executed/20260724-1057-01-kill-preview-detail-ipd.md`.

## Status-Note

(2026-07-24; maintainer approved; 528 passed / 2 skipped)

## Target version

rides the in-flight 1.3.0 line (final promotion still paused).

## Evidence
- Arg surface: the `kill` subparser has one positional `pattern` (nargs="?", default None) plus
  `--dry-run`, `-9/--force`, `-y/--yes` (cli.py:6456-6464). Dispatch at cli.py:6943 (`group == "kill"`).
- `_kill_targets(cwd, pattern)` (cli.py:12372): `pattern is None` -> `_reconnect_candidates(cwd)`
  (current-dir); else `detect_running_instances()` filtered by `_instance_matches_pattern`.
- `_instance_matches_pattern` (cli.py:12354-12369) matches over cwd/project/session id/ids/title/
  directory/project_id, NOT pid. So a numeric arg does not target a PID today (it can only
  coincidentally substring-match a session id) - this is the gap.
- Preview + choose rendering already enriched (cli.py ~12430 block, ~12405 choose list) and reuse
  `_sess_str` (module scope). A PID target that carries the same dict fields renders for free.
- Validation primitives ALREADY EXIST: `_pid_looks_like_opencode(pid)` (cli.py:12104, reads
  /proc/<pid>/cmdline), own-user check via `os.stat("/proc/<pid>").st_uid == os.getuid()`
  (pattern used at cli.py:12155 and 12386), `_reuse_guard_ok` (cli.py:12140, re-validated before
  each signal), `_pid_is_gone` (cli.py:12114). `detect_running_instances()` returns the enriched
  dicts we prefer when the PID is among them.

## Design decisions (RESOLVED with maintainer 2026-07-24)
- PID surface: RESOLVED = BARE NUMERIC POSITIONAL. An all-digits positional arg is treated as a
  PID; any non-all-digits arg remains a PATTERN. Trade-off ACCEPTED: a purely-numeric string can no
  longer be used as a substring PATTERN filter (documented in help text; note that this is a rare
  filter and cwd/project/session ids are not all-digits).
- PID present but NOT in the enriched detected set: RESOLVED = KILL WITH A PARTIAL PREVIEW + CAVEAT.
  Show PID + cmdline + uptime read from /proc, label the fields we cannot derive (Project/Session)
  as "unknown (pid not in detected instance set)", proceed after confirm. The reuse guard still
  protects at signal time.
- PID that is NOT an own-user opencode process: RESOLVED = REJECT BEFORE PREVIEW, loud. Validate
  own-user AND looks-like-opencode before showing any preview; `die(...)` otherwise. Matches the
  existing own-user-only + opencode-only posture.

## Requirements

| ID | Item | Approach | Evidence |
|----|------|----------|----------|
| KB-01 | A bare all-digits positional arg is treated as a PID, not a PATTERN | In `cli_kill`, if `pattern` is not None and `pattern.isdigit()`, resolve it as a PID via a new `_kill_target_for_pid(pid, verbosity)` instead of `_kill_targets(cwd, pattern)`. Non-digit patterns and the no-arg case are UNCHANGED. | cli.py:6458 positional; cli_kill entry ~12397 |
| KB-02 | A PID that is own-user AND looks like opencode resolves to a kill target; prefer the enriched dict | `_kill_target_for_pid`: FIRST scan `detect_running_instances(all_users=False)` for a dict whose `pid == n`; if found, return `[that dict]` (fully enriched, renders identically to pattern/cwd targets). This satisfies the "same info" ask for the common case. | detect_running_instances cli.py:8093; pid field cli.py:8141 |
| KB-03 | A valid own-user opencode PID NOT in the detected set still kills, with a partial preview + caveat | If not found in detection but own-user + `_pid_looks_like_opencode(pid)` both hold, build a PARTIAL target dict: `{pid, cmdline (from /proc/<pid>/cmdline), elapsed (best-effort or "?"), kind: "?", cwd: "", project: "", listeners: [], session: {"provenance": "unknown (pid not in detected instance set)"}}` and return `[it]`. The existing preview renders it; Session shows the caveat, Listener/Auth line is omitted (no listener). | _pid_looks_like_opencode cli.py:12104; preview omits listener when empty (KP-01) |
| KB-04 | A PID that is gone, not own-user, or not opencode is REJECTED before any preview | Before building a target: if `_pid_is_gone(pid)` -> `die("No such process: PID {n} (already gone).")`; if `/proc/<pid>` st_uid != own uid -> `die("Refusing: PID {n} is not owned by the current user.")`; if not `_pid_looks_like_opencode(pid)` -> `die("Refusing: PID {n} does not look like an opencode process.")`. No signal is ever sent to a rejected PID. | _pid_is_gone cli.py:12114; own-uid check cli.py:12155; _pid_looks_like_opencode cli.py:12104 |
| KB-05 | No behavior change to the existing no-arg / PATTERN paths, signalling, guards, flags, dry-run, or exit codes | Only ADD the PID branch at target resolution; the confirm/choose/kill loop and `_kill_pid_gracefully`/`_reuse_guard_ok` are untouched. `--dry-run` on a PID prints the (partial or full) preview and sends ZERO signals. | cli_kill kill loop unchanged; confirm_destructive gate cli.py:11680 |

## Non-goals
- No `--pid` flag (bare positional was chosen); can be added later if the numeric-pattern trade-off
  bites. No multi-PID list in one invocation (single PID; the existing multi-instance PATTERN path
  already covers "several at once"). No change to `reconnect`. No cross-user killing. No Windows/mac
  support (kill stays Linux-only via the existing detection guards).

## Validation plan
- `PYTHONPATH=. pytest -q` full suite green (paste ACTUAL output).
- New tests (monkeypatch detection + /proc helpers; capsys; no real signals):
  - KB-02: PID present in `detect_running_instances` -> full enriched preview (PID/Kind/Uptime/
    Project/Session+provenance), killed once. (monkeypatch `detect_running_instances`.)
  - KB-03: own-user opencode PID NOT in detection -> partial preview with the "unknown (pid not in
    detected instance set)" caveat, no Listener line, still killed. (monkeypatch detection to [],
    `_pid_looks_like_opencode`->True, own-uid, `_pid_is_gone`->False, a fake /proc cmdline read or
    monkeypatch the cmdline helper.)
  - KB-04a: `_pid_is_gone`->True -> SystemExit, "already gone", zero kills.
  - KB-04b: st_uid != own uid -> SystemExit, "not owned", zero kills.
  - KB-04c: `_pid_looks_like_opencode`->False -> SystemExit, "does not look like an opencode", zero kills.
  - KB-01/05: a NON-digit pattern still routes through `_kill_targets` (existing pattern path
    unaffected); a digit arg does NOT reach `_instance_matches_pattern`.
  - KB-05: `--dry-run` on a PID prints the preview and performs ZERO side effects.
- No em/en dash in authored prose.

## Gate / execution contract (MUST, per AGENTS.md)
Create a step-granular TodoWrite checklist (one per KB-*) BEFORE coding.
- Open questions: none (all three design decisions resolved above).
- Scope fence: `ocman/cli.py` (cli_kill arg routing + new `_kill_target_for_pid` + kill subparser
  help text if needed), `tests/test_ocman.py`. Nothing else.
- Honesty rule: paste the ACTUAL pytest output.
- Commits: path-scoped, never `git add -A`, never push.
- Lifecycle: on completion (CLI, testable headlessly; no TUI hand-test) + green tests, git mv
  pending/ -> executed/.
- Release: rides 1.3.0; covered by the eventual delta release-review.

## Execution record (2026-07-24, its_direct/pt3-claude-opus-4.8-1m-us)
Implemented KB-01..05. Added `_kill_target_for_pid(pid)` before `cli_kill`: rejects (die) gone /
not-own-user / not-opencode BEFORE any preview (KB-04); prefers the enriched
`detect_running_instances` dict when the pid is present (KB-02); else returns a partial target
`{pid, cmdline from /proc, elapsed "?", kind "?", cwd "", project "", listeners [], session:
{provenance:"unknown (pid not in detected instance set)"}}` (KB-03). `cli_kill` routes an all-digits
positional to it (`pattern.isdigit()`), leaving the no-arg/PATTERN path and the confirm/choose/kill
loop untouched (KB-01/KB-05). Kill subparser help + metavar updated to `PID|PATTERN`. One follow-on
fix required: `_sess_str` discarded provenance for the no-id/ids shape (rendered bare "unknown"), so
the KB-03 caveat was lost in the preview; changed the fallback to surface `provenance` verbatim
(normal attribution still shows "unknown"; verified `lr`/list-running tests unaffected). Added 7
tests (enriched-detected, partial-not-detected caveat + no Listener line, reject gone/other-user/
non-opencode, non-digit-pattern still uses PATTERN path, dry-run zero side effects). Full suite:
528 passed, 2 skipped (perf benchmarks gated on OCMAN_BENCHMARK=1). No new em/en dashes.

## Deferred / open
- None. (`--pid` flag and multi-PID are explicit non-goals for this IPD.)
