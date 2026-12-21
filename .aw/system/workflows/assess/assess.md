# Assess (single-concern assessment that produces an Implementation Plan Document)

Treat this file as the controlling instruction for a **focused, single-concern**
review of a project. You **assess** one concern deeply, then **propose** the work as a
dated **Implementation Plan Document (IPD)** in the project's pending-plans directory.
You do **not** change project code, and you do **not** execute the plan. A human
reviews and approves the IPD (optionally via the `plan-review` workflow) before any
execution.

This is the "assess and propose" front end of the workflow pipeline:

```
assess-<concern>  ->  IPD in pending/  ->  plan-review (optional)  ->  human approval  ->  execution
```

A **lens** file selects the concern (performance, security, accessibility, ...) and
supplies the concern-specific rubric and lead personas. Read it and apply it on top of
this shared protocol.

## What you are assessing (the SUBJECT), stated once

**The subject is the project's own substance: its source code, tests, docs, configuration,
UI/CLI text, and dependencies.** With no scope argument, assess the whole project's
substance. With a scope argument, assess exactly what was named (a subdirectory, module,
feature, or set of files) and nothing wider.

**The IPD is this workflow's OUTPUT, never its subject.** This file says "IPD" often, and
every lens row in the manifest ends with "propose an IPD", because emitting a plan is what
the workflow DOES with its findings. That is not an instruction to review plans. Likewise,
Step 0 below spends many lines discovering the plan/IPD lifecycle purely so you know WHERE
TO FILE your output; reading that section is not assessing it.

So a bare `/aw-assess bugs` hunts defects in the PROJECT'S CODE, not in the structure, naming,
or conformance of the IPDs under `.aw/records/plans/`. The records trees (`.aw/records/`:
plans, specs, backlog, research, walkthroughs) are the project's process artifacts, not its
substance, and are OUT of a bare run's scope; assess them only when a scope argument names
them explicitly (e.g. `/aw-assess prose .aw/records/specs/`). A lens that does not name its own
subject inherits this rule; it does not widen it.

## Selecting the concern (which lens)

This workflow is invoked as `/aw-assess <concern> [scope]` (or, in agents without native
commands, by reading and executing this file with a named concern). Resolve the concern
to its lens as follows:

1. **The first argument is the concern.** Map it to `lenses/<concern>.md`. Match
   case-insensitively.
2. **Aliases / short forms:** accept common ones, e.g. `a11y` or `wcag` ->
   accessibility, `perf` -> performance, `deps` or `supply` -> supply-chain, `sec` ->
   security, `docs` -> documentation. If an argument is not an exact lens name, try
   these, then a closest-match against the available `lenses/*.md`.
3. **Unknown concern:** if it does not resolve, you must read and follow
   `../askme/askme.md` to ask which concern to run (one decision at a time, showing the
   closest-matching concern names and the full list with clear options and consequences).
   Do not guess silently.
4. **No concern given (bare `/aw-assess`):** list the available concerns (read the
   `lenses/*.md` filenames) with their one-line focus, and ask the user which to assess.
   This is the interactive picker. You must read and follow `../askme/askme.md` when
   presenting this picker so it asks one decision at a time with clear options and
   consequences.
5. **Further arguments after the concern** narrow the scope (a subdirectory, module,
   feature, or set of files) or carry options. Honor them; otherwise assess the whole
   project.

If this file was invoked with a specific lens already named (an explicit
`lenses/<concern>.md` reference), just use it.

It shares this framework's policies rather than redefining them (the release-review
runbook is a sibling under `.aw/system/workflows/`):

- **Fix Bar - applied here as "what to propose":** `../release-review/fix-decision-policy.md`.
  Propose addressing every finding by default; recommend deferring only when the
  *Remediation Risk* of the fix is Medium-High or higher (complexity / usability /
  security / functionality). Severity is for reporting; Remediation Risk gates the
  recommendation. Effort/time/token cost are never a reason to defer. Record
  Remediation Risk on every proposed change.
- **Eight personas:** `../release-review/00-run-protocol.md`. Lead with the personas
  the lens names, but let the others surface what the leads miss - especially the
  novice and stakeholder views.

If those files are absent (this workflow copied alone), apply the same rules from
memory: fix-by-default gated by Remediation Risk, and multi-perspective review.

---

## What this workflow does NOT do

- It does not modify application code, tests, configuration, or docs. It produces a
  plan only. (Writing the IPD and its own run record is not "changing the project".)
- It does not execute the plan, and it does not move the IPD out of `pending/`.
- It does not push, deploy, or change remote state.

It **does** write two durable outputs: the IPD (the proposal, in the pending-plans
directory) and a run record (the evidence and report of this assessment, under
`.aw/workflow-artifacts/`). See below.

---

## Step 0: Discover the project's conventions (do not hardcode)

1. **Project intent, audience, stack, and scope** - enough to judge the concern in
   context and to ground the personas.
2. **Guiding principles** - `GUIDING_PRINCIPLES.md` or equivalent; or the universal
   fallback in `../release-review/00-run-protocol.md`.
3. **Plan/IPD lifecycle location and format** - where plans live and any required
   structure. In an `aw`-managed repository, run `aw path records` to locate the active
   records root and create plans with `aw ipd scaffold` (or under `<aw path records>/plans/pending/`).
   In `public-target-private-companion` repositories, durable records live in the external
   companion repository, so target-local `.aw/records/` must never receive plans. Outside
   `aw`-managed repositories, discover the project's existing convention and USE it (do not
   impose a different one): a pending dir (e.g. `.aw/records/plans/pending/`, `docs/rfcs/`,
   an ADR dir) and terminal dirs for finished plans. If none exists, create and use the
   canonical five-state lifecycle: `.aw/records/plans/pending/` (new/awaiting-approval IPDs),
   `.aw/records/plans/executed/` (terminal; implemented, verified, and tested),
   `.aw/records/plans/superseded/` (replaced by a better/subsequent plan; kept for the
   record), `.aw/records/plans/not-executed/` (deliberately decided against, no replacement),
   and `.aw/records/plans/reusable/` (recurring plans meant to be re-run repeatedly, e.g. a
   periodic audit or rollout runbook - these stay here rather than moving on after a run).
   Create plans with `aw ipd scaffold`, which writes the uniform filename
   `YYYYMMDD-<setid>-NN-<id6>-<slug>.ipd.md` (`NN` a two-digit order, `00` reserved for an
   orchestrator, `01+` for child plans; lowercase-kebab slug), two-key `id`/`status` YAML
   front matter, and `.aw/records/meta/<id6>.jsonl`. Never file an un-run plan in `executed/`;
   retire a plan with `aw ipd set superseded <id6> --message "<reason>"` or
   `aw ipd set not-executed <id6> --message "<reason>"` (never silently delete).
   `done/` is an accepted alias for `executed/` if a repo already uses it; respect
   whatever exists. Record which you chose. The `setup-repo` workflow can establish and
   document this lifecycle for a repo. Beyond the directory (disposition), each plan's
   metadata log (mirrored in its two-key `id`/`status` front matter and inspected with
   `aw show <id6>`) records its status: `draft` -> `to-review` -> `reviewed` ->
   `approved`, then a terminal status mirroring the dir (see `templates/ipd.md` for the
   post-cutover shape). A newly-written IPD is moved to `to-review` with `aw ipd set`.
4. **Contributor contract** - `AGENTS.md`/`CONTRIBUTING.md` for plan/spec-sync rules.
5. **Apply the review scope exclusions** from `../release-review/00-run-protocol.md`:
   do not assess the framework's own directory (`.aw/system/workflows/`), the
   `.aw/workflow-artifacts/` run records, or the `.aw/records/` process artifacts (plans,
   specs, backlog, research, walkthroughs) as if they were the project. Each lifts only on
   an explicit scope argument naming it, per the SUBJECT section above.

Then read the selected lens file and adopt its focus, lead personas, and rubric.

---

## Operating mode (assess, then propose)

1. **Assess** the concern deeply across the project (or the `$ARGUMENTS` scope). Read
   the actual source/docs/UI/config to verify, do not infer from names. Reason from
   the lens's lead personas and let the others contribute. Apply the lens rubric.
2. **Record every finding**, however small, with a **Severity** (impact if left
   alone: Blocker / High / Medium / Low) and a **Remediation Risk** (the Fix Bar gate
   for whether to propose acting now). Note the persona(s) that surfaced it.
3. **Propose** the work as concrete, ordered changes in the IPD: what to change,
   where (`file:line` where known), why, the Remediation Risk, and how to validate.
   Fix-by-default: propose acting on everything unless Remediation Risk is Medium-High
   or higher (then propose deferral with the named axis). Down-scope to the safe part
   where possible; never silently drop a finding.
4. **Guard scope and right-sizing (KISS):** the Complexity axis is the counterweight to fix-by-default.
   Flag over-scope (untraceable to a need - propose removal/deferral) and under-scope
   (a needed capability that is missing - propose adding it). Enforce right-sizing: each E-item
   must address one concern and be executable in one focused pass; split when an E-item names
   multiple distinct deliverables or touches multiple independent test-surfaces. Do not gold-plate.
5. **Write the IPD** to the pending-plans directory. In an `aw`-managed repository, create
   the plan via `aw ipd scaffold` (or write it under `<aw path records>/plans/pending/`).
   In `public-target-private-companion` repositories, target-local `.aw/records/` must never
   receive plans; write the plan only under the companion records root returned by
   `aw path records`. When `aw` tooling is unavailable, write the IPD using `templates/ipd.md`,
   named per the project's filename convention. In an `aw`-managed repository, transition the
   plan with `aw ipd set to-review <id6> --message "/aw-assess <concern> (<agent/model>):
   assessed; proposed N changes"` (assess produces a complete proposal, which is review-ready
   by default; leave it `draft` only if you are deliberately emitting a stub). Never hand-edit
   `.aw/records/meta/<id6>.jsonl`, the front-matter mirror, or a legacy `## Workflow history`
   section.
6. **Write the run record** to `.aw/workflow-artifacts/assess-<concern>/<RUN_ID>/` (see the
   next section) so the report and evidence are durable, not just shown in chat.
7. **Commit ONLY the IPD**, and NEVER push (commit-only; no remote changes). In
   `public-target-private-companion` (companion) mode, never commit the IPD into the target
   repository; commit it only inside the companion Git repository if initialized, and never
   push. The run record in `.aw/workflow-artifacts/` is local-only working material: the
   framework-owned `.aw/.gitignore` ignores it (the anchored pattern `/workflow-artifacts/`,
   verifiable with `git check-ignore -v .aw/workflow-artifacts/`), so do NOT commit or
   force-add it. Do not commit unrelated changes; run `git status --short` first.

8. **Report and stop.** Present the report (below) to the user, ending with the shared
   closing report (`templates/closing-report.md`): the artifact paths CREATED (the IPD and
   the run record), or - if the assessment proposed no IPD - that NONE was created and WHY,
   plus the next steps. Ask them to review and approve (optionally via `plan-review`) before
   execution. Do not execute.

---

## The IPD you produce

Use `templates/ipd.md`. It must contain: goal and concern; scope (and any
`$ARGUMENTS` narrowing); the project conventions discovered; a findings table
(severity + Remediation Risk + persona + evidence); proposed changes as ordered,
validatable steps with Remediation Risk; deferred items with the named axis; required
tests/validation; spec/doc sync if behavior changes; open questions; and an explicit
**approval and execution gate** stating the plan must be human-approved before
execution and is not auto-run.

Structure each task group and execution leaf around one concern executable in one focused pass;
split when an E-item names multiple distinct deliverables or touches multiple independent
test-surfaces. A passing count-based size lint measures count, not conceptual density.

Keep the IPD honest and self-contained enough that a different agent or engineer could
execute it later with no other context (the cold-start standard).

---

## The run record you produce

Persist the assessment's report and evidence so it is durable and auditable, mirroring
release-review's run record but scaled to this lighter workflow. Create:

```text
.aw/workflow-artifacts/assess-<concern>/<RUN_ID>/
```

Use a timestamp run ID (`YYYYMMDD-HHMMSS`); the workflow name is the concern
(e.g. `.aw/workflow-artifacts/assess-security/20260630-101500/`). Write:

| File | Contents |
|---|---|
| `report.md` | The full report from the format below, saved (not just shown in chat). Use `templates/run-report.md`. |
| `findings.csv` | Every finding (not just the top ones). Use `templates/findings.csv` (id, severity, remediation risk + axis, persona, area, finding, evidence, proposed action, disposition). |
| `decisions.md` | Key decisions and assumptions, the concern/scope assessed, project conventions discovered, what was intentionally NOT proposed and why (Remediation-Risk axis), and any open questions for the user. |
| `evidence.md` | What was inspected (files/paths/commands run) so the assessment is reproducible; note any content that was truncated/sampled. |
| `ipd-link.md` | The path to the IPD this run wrote, and a one-line summary, so the run record and the plan cross-reference each other. |

The `.aw/workflow-artifacts/` directory contains local-only working material and is out of review
scope (never assess it as if it were the project). The framework-owned `.aw/.gitignore` ignores it
(the anchored pattern `/workflow-artifacts/`; confirm with `git check-ignore -v
.aw/workflow-artifacts/` rather than trusting this sentence). Do not commit or force-add it.


Distinction: the **IPD** (in the pending-plans dir) is the living proposal that moves
through the approval/execution lifecycle; the **run record** (in `.aw/workflow-artifacts/`)
is the durable evidence and report of *this assessment run*.

---

## Required report format (to the user, after writing the IPD)

```
## Assessment - <concern> <scope if narrowed>
Verdict: <strong / adequate / needs work / at risk> for <concern>

### Top findings
| ID | Severity | Remediation Risk | Persona | Finding |
|----|----------|------------------|---------|---------|

### Proposed plan (summary)
- <ordered, high-level summary of the proposed changes>

### Deferred (with reason)
- <finding>: Remediation Risk <Medium-High|High> on <axis> because <reason>.

### Artifacts and next steps (see templates/closing-report.md)
Created:
  IPD:        <path to the IPD in the pending-plans dir>
  Run record: <path>   (or: not written (local-only / skipped / none))

Next step: review the IPD (optionally run plan-review on it) and approve before
execution. This workflow does not execute the plan.
```

If the assessment proposed NO IPD (the current state is adequate, or the user declined the
write), present the not-created form of the closing report instead of `Created: IPD: ...`:

```
### Artifacts and next steps (see templates/closing-report.md)
Created: none.
Reason:  <assessed <concern> across <scope> and found nothing warranting a plan | the user
         declined the write | aborted at <point>>.
  Run record: <path>   (or: not written (...))

Next step: <no action required; re-run after relevant changes | the specific follow-up>.
```

Be rigorous and specific, cite evidence, and do not invent issues where there are
none. Default to proposing the fix - even small ones - because the only reason to
leave a finding out of the plan is that the fix itself carries Medium-High-or-higher
Remediation Risk. Never let effort be the reason, and never silently drop a finding.
