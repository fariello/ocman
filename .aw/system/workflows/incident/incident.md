# Workflow: incident (blameless post-mortem)

Conduct a structured, blameless post-mortem for a production incident: build the timeline,
assess impact, identify contributing factors (systemic, not personal), capture what went
right and wrong, and emit concrete follow-up actions as IPDs. This is the REACTIVE
complement to the preventive reliability / logging-audit / intrusion-detection lenses.

Guided and interactive. It writes a post-mortem document and emits action IPDs; it does
not change code.

## Honesty about scope (read first)

This workflow is REPO-SCOPED. The authoritative incident data - monitoring, SIEM, on-call
timelines, dashboards, customer reports - lives with the operator, not the repository.
This workflow structures the post-mortem and reasons from the code, config, and any
evidence the user provides. It must clearly mark what is known-from-evidence vs.
reconstructed-or-assumed, and it must not fabricate a timeline or a root cause it cannot
support. Ask the user for the operational facts; do not invent them.

## Blameless discipline

Focus on systems and contributing factors, never on individual blame. Phrase findings as
"the system allowed X" / "the process lacked Y", not "person Z erred". The goal is to make
the same failure harder next time, not to assign fault.

## Where it goes

Write the post-mortem to the project's convention (ask if unclear): `docs/incidents/`,
`docs/postmortems/`, or create `docs/incidents/`. Name it
`YYYY-MM-DD-<incident-slug>.md`. Emit follow-up action IPDs into the project's pending
plans directory (default `.aw/records/plans/pending/`), one per action, dated and named. These
run through the normal IPD -> plan-review -> approve -> execute pipeline.

## Protocol

1. **Gather the facts.** From `$ARGUMENTS` and the user: what happened, when detected, how
   detected, who/what was affected, current status. When asking the operator for missing
   operational facts (timestamps, logs, alerts, or other operator data), you must read and
   follow `../askme/askme.md` (one question at a time, with self-contained context). Mark
   each fact as evidenced or reported.
2. **Build the timeline:** detection -> escalation -> diagnosis -> mitigation ->
   resolution, with times. Note gaps where data is missing rather than filling them in.
3. **Assess impact:** who/what was affected, for how long, severity, data integrity, and
   any customer/financial/compliance dimension the user reports.
4. **Contributing factors (systemic):** the chain of conditions that let it happen - code
   defects, missing tests/alerts, config, process gaps, unclear ownership. Prefer "why did
   the system permit this" over a single "root cause".
5. **What went right / wrong:** honest assessment of detection, response, and communication.
6. **Follow-up actions:** concrete, owned, prioritized. Emit each as an IPD into pending/,
   cross-referenced from the post-mortem. Tie preventive actions to the relevant assess
   lens where useful (e.g. add tests -> assess-testing; add alerting -> logging-audit).
7. **Write and confirm:** read and follow `../askme/askme.md` to review and confirm the
   post-mortem and each emitted action IPD with the user before writing; write them only
   on confirmation, and list the emitted action IPDs. Create each emitted action IPD with
   `aw ipd scaffold` and
   transition it with `aw ipd set to-review <id6> --message "/aw-incident (<agent/model>): emitted
   from post-mortem <slug>"` (or keep it `draft` if a stub; never hand-edit front matter or add
   a `## Workflow history` section). **Commit** the post-mortem and the action IPDs (with their
   metadata logs), and NEVER push (commit-only).
8. **Closing report.** End by presenting the shared closing report
   (`../assess/templates/closing-report.md`): the artifacts CREATED (the post-mortem path and
   EACH action IPD path, one per line), or - if the post-mortem yielded no follow-up actions -
   that no action IPDs were created and why (only the post-mortem was written), plus the next
   steps (review the post-mortem; `/aw-plan-review` each action IPD, then approve).

## Post-mortem structure

- **Summary:** one paragraph - what, impact, resolution.
- **Timeline** (with evidenced/reported markers).
- **Impact.**
- **Contributing factors** (systemic).
- **What went well / what did not.**
- **Follow-up actions** (each linked to its IPD).
- **Appendix:** evidence considered and its limits.

## Guardrails

- Repo-scoped and honest about it; never fabricate operational data or a root cause.
- Blameless; systems and processes, not people.
- Guided writes; confirm before writing the post-mortem and before creating action IPDs.
- Emits plans (IPDs) for action; it does not execute them.
