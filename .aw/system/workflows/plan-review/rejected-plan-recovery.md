# Rejected Plan Review Recovery

> Write and proofread any revisions to this procedure per `../technical-writing/technical-writing.md`.

## Scope and labels

This procedure applies to a pending Implementation Plan Document (IPD) whose newest review verdict is `REJECT - NEEDS REPLAN` or whose readiness is `no-go`, when the automatic plan split (specification `34var-nim29` Section 10, `review_split.check_split_eligibility`) did not run or refused. Every behavior claim in this file carries one of two labels. **Implemented** means the behavior exists in the toolkit today and names the test in `tests/test_rejected_review_recovery.py` that demonstrates it (and may also cite supplementary unit coverage in `tests/test_retired_plan_orphan_checks.py`). **Proposed** means the behavior is not yet built and names the still-open carrier that owns it: Set `splitcov` (`37juk-joh93`, `80wip-kot49`, `40bas-ted77`; child `60tay-niz17` is executed) or plan `99rup-tof18`.

## Find the review and its reasons

Before editing, replacing, or retiring a rejected plan, run these read-only commands to inspect the review record, links, release gates, and dependents:

- `aw show <id6> --history`: shows the `review` events in the metadata log with each round's verdict and readiness.
- `aw find -t reviews <id6>`: prints the review record path. Open that file and read its latest `## Round <n>` findings table and the `REPLAN` explanation required by `steps/_findings.md`.
- `aw show review-decisions <id6>`: lists decisions the reviewer made on its own authority.
- `aw ipd recheck-readiness <id6>`: prints a preview that names each holding condition (**Implemented**, demonstrated by `test_only_a_new_review_clears_a_rejected_plan` in `tests/test_rejected_review_recovery.py`).
- `aw show <id6>`: shows `from_backlog`, `from_spec`, `blocks_release`, and `item_dependencies`.
- `aw graduation <source-id6>`: lists other plans or specs linked to the same backlog item or spec.
- `aw search <id6> --files-with-matches`: lists dependents and citations across the repository, including `executed:<id6>` dependency edges (**Implemented**, demonstrated by `test_manual_replacement_stays_traceable_until_it_ships` in `tests/test_rejected_review_recovery.py`).

**Proposed** (carrier plan `99rup-tof18`): displaying opt-in review verdicts and holding reasons for `no-go` plans directly in `aw attention --details` is planned under `99rup-tof18`. Until that plan ships, use the read-only commands above.

## Unavailable records

When `aw show <id6>` exits non-zero and prints `no artifact matched selector` (**Implemented**, demonstrated by `test_unavailable_record_is_reported_not_guessed` in `tests/test_rejected_review_recovery.py`), or when a cited review, source backlog item, spec, or dependent cannot be read, the reader must do four things:

1. Record the identifier, the exact command, and its output as unavailable.
2. Do not infer or guess that record's contents.
3. Do not retire, close, or rewrite any artifact whose safety depends on that record.
4. Report the gap to the human.

Application records `39yif-yiv88`, `72jej-cuz38`, `55yet-heh55`, and `76xex-tum59` (cited in findings `78vew-rik42`) were unavailable in this repository when this procedure was written. Because those records could not be inspected, this procedure was exercised on local test fixtures only.

## What does not repair a rejected plan

Three actions do not repair a rejected plan or clear its negative review verdict:

1. **Implemented** (`test_only_a_new_review_clears_a_rejected_plan` in `tests/test_rejected_review_recovery.py`): `aw ipd recheck-readiness <id6>` refuses while the newest review verdict is negative (holding on `negative-review-verdict`).
2. **Implemented** (`test_only_a_new_review_clears_a_rejected_plan` in `tests/test_rejected_review_recovery.py`): `aw ipd set approved <id6> --by-human` refuses ("This refusal has NO override"), including after moving the plan backward to `to-review` and forward again to `reviewed`.
3. **Implemented** (`test_superseding_the_original_does_not_close_its_source` and `test_manual_replacement_stays_traceable_until_it_ships` in `tests/test_rejected_review_recovery.py`): `aw graduation <source-id6>` shows carrier links, not obligation coverage. Linking a second plan does not prove that the replacement covers the original plan's obligations, and retiring a rejected original does not close its source backlog item.

Only a new gate review recorded with `aw meta log-review` clears a negative verdict (**Implemented**, demonstrated by `test_only_a_new_review_clears_a_rejected_plan` in `tests/test_rejected_review_recovery.py`).

## Classify the case

Use the review record's findings and `REPLAN` explanation to assign exactly one case from the table below:

| Case | When it applies | Who decides | Safe next action | Exit condition |
|---|---|---|---|---|
| Bounded revision | Findings can be fixed with bounded edits, and the goal and approach stand | Agent or human | `aw ipd set to-review <id6> --message ...`, edit, then `aw review <id6> --yes` | A new gate review with positive readiness, then human approval |
| Redesign | The approach is unsound but the goal and source requirements stand | Agent may author; human approves | Write replacement plan(s) with the replacement checklist; keep the original pending until each replacement is `approved`, then supersede it | Replacement carries every link and gate, coverage table complete, original superseded and unlinked |
| Split | R6 recommends decomposition and the automatic split refused or did not run | Agent may author; human approves | Same as redesign, with a replacement Set and an Order-00 orchestrator | Same as redesign, plus `aw ipd coverage <orch-id6>` passes |
| Blocked | The reasons need a human, external, or unavailable input | Human | Keep the plan pending; add a `- Blocking: yes` open question or a typed backlog gate; report | The input is recorded, then bounded revision or redesign |
| Abandonment | The work should not be done, or scope is dropped | Human only for discarding still-wanted work (`OQ-01`); evidence that work is already done or obsolete still justifies retirement under drain Step 3 | `aw ipd set not-executed <id6> --message ...` only after the human decision (or already-done/obsolete evidence) is recorded; reopen or re-gate the source | Source item reopened, re-graduated, or closed by its own rule; no gate silently dropped |

Keeping the original plan in `pending/` until every replacement is `approved` keeps both the original and the replacement visible in the release-blocker list and close gate while the replacement is unreviewed (**Implemented**, demonstrated by `test_manual_replacement_stays_traceable_until_it_ships` in `tests/test_rejected_review_recovery.py`).

## Decision flowchart

The flowchart below follows the same five cases as the classification table:

```mermaid
flowchart TD
    A["Review verdict REJECT - NEEDS REPLAN or readiness no-go"] --> B{"Automatic split ran and succeeded?"}
    B -->|Yes| Z["Follow the automatic split (Set splitcov owns it)"]
    B -->|No| C["Find the review and its reasons"]
    C --> D{"All cited records available?"}
    D -->|No| U["Report unavailable records; retire or close nothing"]
    D -->|Yes| E{"Classify the case"}
    E -->|Bounded revision| F["Revise in place, new review, human approval"]
    E -->|Redesign| G["Write replacement plan(s) with the replacement checklist"]
    E -->|Split| G2["Write replacement Set and Order-00 orchestrator with the replacement checklist"]
    E -->|Blocked| H["Keep pending; Blocking: yes question or typed gate"]
    E -->|Abandonment| I{"Human decision or already-done/obsolete evidence recorded?"}
    I -->|No| H
    I -->|Yes| J["Retire not-executed; reopen or re-gate the source"]
    G --> K{"Every original obligation covered or decided?"}
    G2 --> K
    K -->|No| H
    K -->|Yes| L{"Every replacement approved?"}
    L -->|No| M["Keep original pending"]
    L -->|Yes| N["Move links and dependents, then supersede the original"]
```

## Replacement checklist

This checklist applies to **Redesign** and to a hand **Split**. Complete every item below before retiring the original plan:

1. **Original review findings and open questions.** Review every finding and open question from the rejected plan so the replacement addresses the root cause instead of repeating it.
2. **Source backlog item and spec.** Read the source backlog item (`from_backlog`) and spec (`from_spec`) to confirm every acceptance criterion and constraint.
3. **Coverage table.** Include a coverage table in the replacement plan (or in the replacement Set's Order-00 orchestrator) that maps every original `E-*` item, deferred row, and open question either to a replacement item or to a recorded human decision.
4. **Overlap with other plans.** Run `aw graduation <source>` and `aw find plans` to confirm no other live plan already owns the same work or conflicts with the replacement.
5. **Release gates.** Check `blocks_release` on the original plan and its source so no release gate is dropped.
6. **Old and new carrier links.** Create each replacement with the correct source link:
   - For a backlog source, run `aw ipd scaffold --from-backlog <source>` so the replacement inherits `priority`, `work_kind`, and `blocks_release`.
   - For a spec source, run `aw ipd scaffold ...` followed by `aw ipd set draft <repl> --from-spec <source>` (`aw ipd scaffold` has no `--from-spec` flag).
   - Link the replacement to the original with `aw ipd set <status> <repl> --supersedes <orig>` (or `aw set <status> <repl> --supersedes <orig>`). This command records `supersedes: <orig>` in the replacement metadata log and inherits `blocks_release` from `<orig>` automatically unless the replacement already carries a release gate or you pass `--blocks-release` explicitly (**Implemented**, demonstrated by `test_superseded_gate_only_plan_is_flagged_until_replacement_links_with_supersedes` in `tests/test_rejected_review_recovery.py`, with supplementary unit coverage in `tests/test_retired_plan_orphan_checks.py`).
   - If you need a different release gate or want to override inheritance, pass `--blocks-release <release>` (or `--blocks-release -` to clear the gate) explicitly.
   - Update the source backlog item's Set list with `aw backlog set graduated <source> --graduated-to <all Sets, comma-separated>`. Note that `--graduated-to` replaces the stored list rather than appending to it, so include every Set ID that should remain listed.
7. **Prerequisites.** Copy the original plan's prerequisite edges exactly onto the replacement with `aw ipd dependencies set <repl> <edges>`.
8. **Downstream dependents.** Find every dependent referencing the original with `aw search executed:<orig> --files-with-matches` and retarget each edge with `aw ipd dependencies set <dependent> <edges>` (**Implemented**, demonstrated by `test_manual_replacement_stays_traceable_until_it_ships` in `tests/test_rejected_review_recovery.py`).
9. **Review, approval, and retirement.** Each replacement plan needs its own review and human approval before execution. Leave the original plan's review record and metadata history untouched. Only after every replacement is `approved` and carries the required links and release gates, supersede and unlink the original:
   ```sh
   aw ipd set superseded <orig> --from-backlog - --from-spec - --message "superseded by <repl>"
   ```
   (**Implemented**, demonstrated by `test_manual_replacement_stays_traceable_until_it_ships` in `tests/test_rejected_review_recovery.py`.) When retiring a gate-only superseded plan with no replacement gate, de-gate it explicitly with `aw ipd set superseded <orig> --blocks-release - --message "<reason>"` so `check.superseded-plan-release-gate-dropped` does not report a dropped gate.
10. **Rollback.** If you need to undo retirement before the replacement executes, reopen the original and restore its links and release gate:
    ```sh
    aw ipd set to-review <orig> --allow-terminal-reopen --from-backlog <source> --blocks-release <release> --message "reopened: <reason>"
    ```
    Then revert every dependent's edges with `aw ipd dependencies set <dependent> <original-edges>` (**Implemented**, demonstrated by `test_rollback_restores_the_original_as_a_release_blocker` in `tests/test_rejected_review_recovery.py`).
11. **Final closure.** Once every replacement has reached `executed` and the original is superseded and unlinked, close the source backlog item with `aw backlog set done <source>` (**Implemented**, demonstrated by `test_source_closes_once_the_replacement_is_executed` in `tests/test_rejected_review_recovery.py`).

## Retiring a plan that carries a gate or dependents

Follow these three rules whenever retiring a plan (`superseded` or `not-executed`) so that no release gate, backlog item, or downstream plan is silently dropped:

1. **Implemented** (`test_superseding_the_original_does_not_close_its_source` and `test_abandonment_keeps_the_gate_visible` in `tests/test_rejected_review_recovery.py`): while a `superseded` or `not-executed` plan keeps `from_backlog`, its source backlog item cannot close by handoff, and `aw backlog set done <source> --evidence <retired plan>` is refused.
2. **Implemented** (`test_abandonment_keeps_the_gate_visible` in `tests/test_rejected_review_recovery.py`): when a graduated backlog item's only carrier is retired and unlinked (`--from-backlog -`), `aw check all` reports `check.graduation-incomplete` as an error. Fix the error by running `aw backlog set open <source>`. The reopened backlog item stays in the release-blockers list, and `aw backlog set done <source>` remains refused.
3. **Implemented** (`test_superseded_gate_only_plan_is_flagged_until_replacement_links_with_supersedes` and `test_retired_dependency_target_is_flagged_until_dependent_retargets` in `tests/test_rejected_review_recovery.py`, with supplementary unit coverage in `tests/test_retired_plan_orphan_checks.py`): two error-level checks guard plans that carry only a release gate or have downstream dependents:
   - `check.superseded-plan-release-gate-dropped` (in `aw check release-gates` and `aw check all`, gated by `cutovers.retired_plan_gate`) flags a superseded gate-only plan whose `blocks_release` has no live or executed successor linked through `supersedes` or `split_from`. Link the replacement with `aw ipd set <status> <repl> --supersedes <orig>` (which inherits `blocks_release` automatically unless overridden), or de-gate the superseded plan explicitly with `aw ipd set superseded <orig> --blocks-release - --message "<reason>"` when no replacement gate applies.
   - `check.ipd-dependency-retired-target` (in `aw check plans`, `aw check all`, `aw ipd lint`, runner preflight, and the pre-commit dependency hook) flags any live plan carrying an `executed:<retired id6>` edge to a `superseded` or `not-executed` plan before any run. Retarget each affected dependent with `aw ipd dependencies set <dependent> <edges>`.

## Uncertain coverage and human-owned scope

If the coverage table leaves any original obligation mapped to neither a replacement item nor a recorded human decision:

1. Keep the original plan in `pending/`.
2. Add a `- Blocking: yes` open question to the replacement plan naming the uncovered obligations.
3. Do not retire the original plan or close its source.

The maintainer ruling for `OQ-01` of plan `50zuw-hom86` (resolved `2026-12-14`, owner: maintainer, recorded via `/askme`) decides who may abandon a plan or drop scope:

> An agent may rewrite or split the plan and carry its requirements forward. If the agent proposes to discard still-wanted work, it records the proposal and waits for a human decision. Evidence that work is already done or obsolete can still justify retirement.

## Relation to the automatic split

The automatic plan split (specification `34var-nim29` Section 10) runs only after a steps-mode review returns `no-go` with an R6 split recommendation, and `review_split.check_split_eligibility` refuses plans that were approved before review (`split-refused-approved`) and plans already created by a split (`split-refused-already-split`). When the automatic split did not run or refused, apply the hand split procedure in this file. **Proposed** (carrier Set `splitcov`: `37juk-joh93`, `80wip-kot49`, `40bas-ted77`; child `60tay-niz17` is executed): changes to the automatic split itself, including automatic obligation-coverage checks and model-judged coverage gates, are owned by Set `splitcov` and are not restated here.
