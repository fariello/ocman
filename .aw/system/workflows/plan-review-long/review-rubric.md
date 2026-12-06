# Plan Review Engineering Rubric

Apply only relevant items. `Not applicable` requires a reason.

## A. Plan completeness

Verify:

- problem, driver, goals, non-goals, scope, and exclusions;
- acceptance criteria;
- existing mechanisms to reuse;
- target components when knowable;
- ordered implementation steps and dependencies;
- assumptions and open questions;
- validation commands and expected evidence;
- rollout, rollback, recovery, and follow-up ownership;
- an execution contract in the gate: resolved open questions, a scope fence, the hard-MUST
  honesty rule (paste the actual runner output), path-scoped commit and never-push, and the
  lifecycle transition (unconditional finalize obligation with conditional runner/executor ownership;
  flag both a hand-rolled `git mv` to `executed/` and an unconditional `aw ipd finalize` instruction).

SCOPE-FENCE WORDING (2026-09-01 maintainer ruling; kept in deliberate parity with the single-file
variant). A fence is a DECLARATION so the runner can tell afterwards whether an out-of-scope file was
edited or an in-scope file was not. It MUST NOT instruct the executor to STOP over a scope question.
Do NOT flag a plan for lacking a "STOP and report" clause, and DO flag one that HAS it for the
out-of-scope-edit case: the earlier mandate propagated that wording into 224 executed plans and it
contradicts the work done to stop `aw oc run` stranding unfinished turns. The correct requirement is
that an out-of-scope edit be made and then JUSTIFIED, which `aw ipd finalize` already enforces by
refusing to complete without a `--scope-reason` per out-of-scope path and a `--scope-ack` per
declared-but-unmodified path. A stop directive for a genuinely unsafe condition (an unresolvable
concurrent-edit conflict, or a prerequisite whose symbols are absent) is a DIFFERENT case and remains
correct.

For an agent-executable plan (an IPD or similar with actionable steps), it must carry BOTH a top execution checklist AND an end
verification/cross-check checklist that maps 1:1 with concrete per-item evidence; a weak or
absent verification checklist (one that could let an agent claim completion without doing every
step) is an UNDER-SCOPE finding.
- **Qualified spec citations (post-cutover spec trace convention):** When a plan links a post-cutover spec via `from_spec` (set with `--from-spec <spec-id6>` and shown by `aw show <id6>`; filename date `>= 20261001`), every mandatory spec requirement citation in `E-*` items and every acceptance criterion citation in `V-*` items MUST be qualified with `<spec-id6>` (for example `` `89xjll` R-3 `` or `89xjll AC-2`), because `SPEC-PLAN-TRACE` ignores unqualified tokens in both directions (spec 89xjll Section 6.2b).
- **Live-artifact success criteria vs. stable code facts (re-derivation convention):** An `Expected outcome` or acceptance criterion that counts **live artifacts** (such as pending plans, open review findings, or stranded repository state) MUST state the required property and require re-derivation at execution time; a count measured at authoring belongs in the item's prose as context, never as the bar. Criteria counting **stable code facts** (schema keys, enum members) or an orchestrator counting its own declared children are EXEMPT, because these are fixed authored facts rather than drifting live populations. In contrast, a collected test count and a test function name are ARTIFACTS OF TEST ORGANIZATION, not stable authored facts; neither may serve as a V-item's bar (a test function name is permitted only as a non-binding pointer). A V-item must instead demand the behaviour pinned plus the mechanism that pins it, and must require re-derivation at execution time. (Review is the only enforcement surface; no mechanical lint rule is attempted because distinguishing live artifact counts from stable code facts requires semantic reading.)
- **Canonical no-error-added proof shape vs. unsatisfiable exit-0 demands (evidence-feasibility convention):** When a plan demands proof that an advisory rule adds no error, the author must demand evidence that can actually be produced. The canonical proof requires two limbs:
  (a) a **registry severity assertion**, showing the rule id resolves through `check_engine.rule_spec` to the intended severity; and
  (b) a **gate-consequence measurement**, driving `artifact_core.drift_exit_code` with the finding list and pasting its return value as a contrastive pair--asserting the real finding list exits 1 (e.g. `drift_exit_code(drift) == 1` for `warning` or `error`) AND that the same finding list with its severity swapped to `info` exits 0 (e.g. `drift_exit_code([d._replace(severity="info") for d in drift]) == 0`). The pair is what localizes the exit code to the severity under test.
  Where the rule is live on the repository corpus, an author may also permit or prefer an optional third limb: a **per-rule count delta** from `python3 -m agent_workflows check all --agent` before and after, showing the new rule id as the only id whose count moved.
  **Anti-pattern to flag:** Demanding "a synthetic tree whose only finding is the new rule, on which `aw check` exits 0" is **unsatisfiable** for any severity other than `info`. In `artifact_core.drift_exit_code`, `info` is the only severity exempted (both `error` and `warning` exit 1; clean/empty trees and `info`-only trees exit 0). `warning` does NOT mean "cannot fail anything"; `error` and `warning` have identical gate consequence (both exit 1) and differ only in condition classification. Writing an exit-0 demand for a non-`info` rule forces the executor to either refuse the item or mis-register the rule as `info`, shipping a contract defect. Reviewers must flag an unsatisfiable exit-0 demand as an in-scope plan defect. Proofs must be behavioral; demanding a source census, caller count, or `read_text`/`inspect` search against `agent_workflows/*.py` is strictly prohibited by GUIDING_PRINCIPLES P16.
- **Runtime-demonstration reachability vs. unsatisfiable observation demands (reachability convention):** For each `V-*` item whose `Required evidence:` demands that the software be **observed** doing something (such as a run, a dispatch, a state transition, or a queue re-evaluation)—as distinct from items demanding a diff, a file's content, a test result, or a search result, which are reachable by construction—the reviewer must verify reachability. The reviewer must **name the code path** (by symbol, per the repository's citation convention) that would produce the demanded observation or **name the sibling `E-*`** that creates that path within the same plan. When neither exists, the reviewer must raise an **UNDER-SCOPE** finding and either add the `E-*` that makes the demonstration reachable or rewrite the demand down to what is observable, recording which remedy was chosen. This check costs one question per runtime-demonstration item and no separate investigation because the reviewer is already reading the cited symbols for rubric G.
  **Measured precedent to flag:** In `akzy45` E-03/V-03, the plan demanded that an item blocked on a prerequisite which later succeeds in the same run become runnable without `--retry-incomplete`. No such code path exists on either host: `requeue_interrupted` and the `if retry_incomplete:` branch both sit outside the dispatch loop in `oc_runipd.run_queue` and `agy_runipd.run_queue`, with zero re-queue calls inside either dispatch loop. That plan was reviewed and approved, and its review round had already re-verified E-03 and corrected its premise once without catching that the surviving demonstration was unreachable. Review is the only enforcement surface; no mechanical lint rule is attempted because verifying reachability requires semantic reading of evidence demands and code paths.
- **Right-sizing and conceptual density (per E-item):** Evaluate whether each E-item addresses exactly **one concern** and is **executable in one focused pass**. A passing count-based size check (`aw ipd lint`) measures only structural count (>18 E-leaves / >5 groups), NOT conceptual density. For each IPD and each E-item, ask:
  (a) Does one E-item name multiple distinct deliverables or touch multiple independent code regions/files?
  (b) Does it bundle multiple independent test-surfaces (would it need several unrelated V-items)?
  (c) Could it be executed and verified as two or more independent passes?
  (d) Would a faster/weaker model lose focus/context executing it as one item?
  If YES to any diagnostic question, recommend splitting into smaller child IPDs (an UNDER-SCOPE / REPLAN finding)—a passing count-based size lint does NOT clear this.
- **Maintainer sizing signals:** A maintainer's sizing or splitting question is an actionable FINDING to investigate by decomposition, never a signal to dismiss because the size lint passed.

Structural conformance is enforced by the deterministic linter, not re-judged by prose: run
`aw ipd lint --phase author --agent <plan-file>` as a structural preflight before semantic review
and `--phase review-finalize --agent <plan-file>` after edits (identical contract in the single-file
`plan-review` and this long-form flow). Only a `conforming` disposition proceeds; exit `1` is a
STRUCTURAL finding to repair; exit `2` (the linter could not run) is a hard stop, never a skip. The
linter proves STRUCTURE and STATE only (heading order, `E-*`/`V-*` bijection, state legality,
metadata, and coarse count thresholds); coverage, correctness, evidence sufficiency, and conceptual density
per E-item remain the reviewer's separate semantic judgment. A passing count-based size lint does NOT
clear right-sizing. The `machine preflight unavailable: bootstrap` label is valid only while the linter does
not yet exist; once `aw ipd lint` is available, unavailable lint fails closed.

The plan must be executable by another qualified agent or developer without
inventing architecture.

## B. Data and integrity

Check:

- transactions and rollback;
- concurrency, uniqueness, ordering, and lost updates;
- idempotency and retry behavior;
- production data-store dialect and parameter safety;
- migrations, indexes, and compatibility;
- audit integrity and provenance;
- retention, deletion, restoration, and archival.

## C. Security, privacy, and abuse resistance

Check:

- verified identity and default-deny authorization;
- route/action, object/row, tenant, and organization scope;
- bypass, impersonation, delegation, and break-glass paths;
- secret handling;
- boundary validation and unknown fields;
- injection and unsafe outbound access;
- upload validation, isolation, and scanning when needed;
- rate, replay, quota, and automation controls;
- privacy minimization and safe errors.

## D. Architecture, scale, and KISS

Check:

- existing canonical mechanisms are reused;
- one implementation exists per business action;
- new models, services, dependencies, abstractions, and execution paths are
  justified;
- async work, caches, partitioning, and scaling seams solve real needs;
- time and state assumptions are testable;
- speculative scale, reuse, and generic metadata systems are avoided.

## E. Invariants and compatibility

Check:

- every affected invariant is named and mapped to a test;
- intended correct behavior is preserved unless deliberately changed;
- accidental behavior is not frozen when project policy says to replace it;
- public API, schema, config, file-format, integration, and migration effects
  are explicit;
- breaking changes are approved, migrated, and documented.

## F. Testing and verification

Require relevant tests for:

- happy paths and validation failures;
- authorization and cross-scope denial;
- constraints, transactions, and rollback;
- retries, idempotency, and concurrency;
- dependency and integration failures;
- accessibility and user recovery;
- contracts, end-to-end behavior, and performance limits.

Use production-equivalent dependencies when differences matter. Keep fixtures
realistic. State exact commands, environments, and expected evidence.

## G. UX and accessibility

Check:

- minimum user effort and no repeated entry;
- clear defaults, terminology, and next steps;
- loading, empty, error, success, and recovery states;
- preserved input after correctable errors;
- contextual help and no silent failure;
- keyboard operation, focus, semantics, names, contrast, and assistive feedback;
- novice, power-user, and stakeholder outcomes.

## H. Operations and documentation

Check:

- structured logs and correlation where relevant;
- metrics, health, readiness, and actionable alerts;
- timeouts, retries, backoff, degraded behavior, and terminal failure paths;
- rollout, rollback, reconciliation, and recovery;
- logs do not expose secrets or unnecessary sensitive data;
- specs, docs, examples, schemas, and release notes remain synchronized.

## I. Writing and diagrams

Check:

- the plan follows `../technical-writing/technical-writing.md`, including requirement 12;
- the reviewer fixes writing defects in place within its authority and records a finding where a fix would change meaning or where a required diagram is missing and cannot be drawn from the text alone.
