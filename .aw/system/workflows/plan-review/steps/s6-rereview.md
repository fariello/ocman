# Check S6: Re-Review Decision

Decide whether the review's own edits or unresolved issues need another pass.

## Rules
1. A re-review pass is needed if:
   - `E-*` or `V-*` items were added or removed.
   - Scope paths (`scope_paths`) or item dependencies (`item_dependencies`, inspected via `aw show <id6>`) changed.
   - Edits made during review introduced new questions, findings, or structural ambiguities requiring another check.
2. In an interactive run, the agent decides the same thing and loops itself at most twice (spec Section 8.3). If the second pass still produces a re-review need, S7 must record `no-go` via `aw meta log-review` and add an open question `Blocking: yes` naming what still changed.
3. In a runner run, the runner reads the marker line below and automatically triggers another pass if needed (up to two passes).
4. Do NOT write any verdict output (do not run `aw meta log-review`, do not transition status with `aw ipd set reviewed`, and do not hand-edit metadata logs or front matter) in this step (MD-15). Verdicts are recorded in S7 only.
5. If recording a progress note in the plan's metadata log, record it ONLY through a same-status note call (which appends a `note` event without changing status):
   `aw ipd set to-review <id6> --message "review progress (<agent/model>): <note>"`
   NEVER invoke `aw meta log-review` during S6 and NEVER hand-edit a `## Workflow history` section; S6 records progress notes only, while S7 records the gate review event.

## Marker Requirement (Section 8.1)
End your reply with exactly one of these lines as the last non-empty line:

```text
AW-REVIEW: AGAIN
```
or
```text
AW-REVIEW: DONE
```
