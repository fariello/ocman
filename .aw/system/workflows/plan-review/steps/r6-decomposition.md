# Check R6: Decomposition and Splitting

Decide whether the plan is too large, multi-faceted, or broad for a single plan and should become a plan Set.

Guidelines:
- If the plan spans multiple distinct features, modules, or deliverables that can be sequenced, evaluate decomposition into an Order 00 orchestrator and numbered child plans.
- A recommended split is an in-scope finding that forces review readiness to `no-go`.
- In the review record's `### Step R6` subsection, record `- Checked: <what was examined>` followed by `- Split-Recommended: yes` or `- Split-Recommended: no`.
- When `- Split-Recommended: yes`, include these breakdown fields in `### Step R6` so the automated split step can author the replacement Set:
  - `- Proposed-Set: <set-id>` (a new lowercase letter-first mnemonic Set id, 14 characters or fewer preferred, 24 characters maximum, distinct from the current Set and existing Sets)
  - `- Orchestrator-Scope: <summary of the Order 00 orchestrator scope>`
  - `- Child-Plans:` followed by one indented bullet per child plan describing its Order number and scope boundary
- When check S7 writes `no-go` and `### Step R6` records `- Split-Recommended: yes`, the runner executes the automated split step (`agent_workflows/review_split.py`): it authors and validates the new Set, transfers `from_backlog`, `from_spec`, and `blocks_release`, rewrites dependent plans onto the new orchestrator, retires the original through `aw ipd set superseded`, and reports the new plans in `next_actions` without enqueuing them into the active run.
- Automatic splitting is refused for plans whose pre-review status was `approved` and for plans already created by a prior split (`split_from` set); in those cases, the `no-go` verdict and proposed breakdown remain for a human maintainer.

Record notes in the review record's `### Step R6` subsection starting with `- Checked: <what was examined>`.
Record findings per `_findings.md` in the current round's single `### Findings` table.
