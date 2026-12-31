# plans/reusable/

Recurring or standing plans, rollouts, and process docs that are run repeatedly or read
across sessions (for example, a periodic audit or a rollout runbook).

Not a terminal state: entries remain in `reusable/` with status `reusable` for as long as
they are reused, rather than moving to `executed/` after a single run. Create reusable plans
with `aw ipd scaffold` using the uniform artifact filename
`YYYYMMDD-<setid>-NN-<id6>-<slug>.ipd.md`, like other plans.

Executing a reusable Implementation Plan Document (IPD) leaves the standing source file
untouched in `reusable/` with status `reusable` and records each run in a separate gitignored
frozen instance execution record keyed by `run_id` under
`<runs root>/<run-id>/instances/<id6>.json`. Runners and lifecycle guards enforce source
stability, instance record completeness, and non-terminalization (`IPD-REUSE-SOURCE-STABLE`,
`IPD-REUSE-INSTANCE`, and `IPD-REUSE-NO-TERMINAL-MOVE`), forbidding moves or transitions to
`executed/`.
