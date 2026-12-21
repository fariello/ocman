# plans/pending/

Implementation Plan Documents (IPDs) that are queued or under review/implementation.

Created with `aw ipd scaffold` using the uniform artifact filename
`YYYYMMDD-<setid>-NN-<id6>-<slug>.ipd.md`. Reviewed (optionally with `/aw-plan-review`) and approved
by a human via `aw ipd set approved <id6> --by-human` before execution. **Move to `executed/` ONLY
through `aw ipd finalize` after the change is implemented, verified, and tested.** If a plan is
dropped instead of run, retire it with `aw ipd set superseded|not-executed <id6> --message "<reason>"` -
never leave an abandoned plan here.
