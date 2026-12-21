# Agent Workflows

<!-- WORKFLOWS-VERSION: 1.3.0rc2.dev17296+g0812a23c9 -->
Version: `1.3.0rc2.dev17296+g0812a23c9` (source of truth: `.aw/system/VERSION`). Scheme:
git-tag-driven semantic versioning (baseline `v1.0.0`); `VERSION` is DERIVED from the
tag, not hand-edited. The installer stamps this into each target so `/aw-list-workflows`
and `setup-repo` can report the installed version.

Reusable, tool-agnostic agent workflows for this repository. Each workflow is a
capability with its own subdirectory here. To run one, read and execute its body
file (the path below), or use the matching slash command in a tool that supports them
(`/aw-<verb>`, for example `/aw-plan-review`).

These workflows are invoked on demand; they are not always-loaded context. `AGENTS.md`
carries only a one-line pointer to this index, not the workflow contents.

## Workflows

The table below is the manifest. The installer reads it to generate per-tool command
shims. Keep the columns stable: `command | body | lens | description | arg-hint`. The
optional `lens` column lets several commands share one body (the `assess` harness) while
focusing on different concerns; leave it `-` when not used. The optional `arg-hint` column
(5th) sets the generated shim's arguments line: leave it empty (or omit the column) to keep
the generic "target path(s) and/or flags" line; set `none` for a command that takes no
arguments (the shim then omits the arguments line); or write a short clause that slots into
"If the user provided arguments, <arg-hint>: $ARGUMENTS".

<!-- WORKFLOWS-MANIFEST:BEGIN -->
| command | body | lens | description |
|---|---|---|---|
| release-review | .aw/system/workflows/release-review/README.md | - | Full pre-release repository review and hardening: deep audit through eight personas, the Fix Bar, fix/validate/report, push and release decisions. |
| release-review-plan | .aw/system/workflows/release-review/README.md | - | Release review in planning-only mode: audit and consolidated implementation plan, stopping before implementation. |
| plan-review | .aw/system/workflows/plan-review/plan-review.md | - | Pre-execution plan reviewer: review and improve a proposed implementation plan before any code is written (edits planning documents only). Single-file version. |
| spec-review | .aw/system/workflows/spec-review/spec-review.md | - | Pre-approval SPEC reviewer: review a specification at `to-review`, record typed findings + a verdict, and advance it to `reviewed` via `aw specs set` (that transition now requires the record as its attestation). The spec-time sibling of plan-review, kept a separate body because plan-review's IPD-lint preflight, required `Readiness` write, and E/V rubric each corrupt a spec; findings/verdict/record machinery stays shared. Asks spec questions (testable requirements, covering acceptance criteria, recorded decisions, dispositioned open questions). Never approves: only a human may. |
| verify-execution | .aw/system/workflows/verify-execution/verify-execution.md | - | Post-execution cross-check: verify an EXECUTED plan (IPD) was actually done as written AND in spirit. Runs a 5-dimension Intent & Spirit Audit (explicit requirements, implicit intent, empirical validation, scope, artifacts) against the real diff, MANDATES re-running the repo's real validation with captured output (no un-run "tests pass" claims), and rates execution fidelity (FIDELITY_EXEMPLARY..DIVERGED) mapped onto the verdict. Always writes a run record and EMITS a corrective IPD for any gap (never fixes in place; commits only its own files path-scoped, safe to run while another agent works). Verdict MATCHES/DIVERGES/INCOMPLETE + GO/NO-GO on "truly executed?". Used to cross-check another agent's or a past session's work. |
| ipd-lifecycle | .aw/system/workflows/ipd-lifecycle/ipd-lifecycle.md | - | Authoritative execution-and-transition gate for an approved IPD: runs the deterministic `aw ipd lint` at pre-execution, pre-transition, and post-transition and fails closed (exit 1 is a structural finding, exit 2 a hard stop, quarantined/legacy are not conforming). Defines the terminal transaction (workflow-history line, terminal Status, git mv, path-scoped lifecycle commit) as a POST-gate step, never a checklist item, with pre/post-commit recovery. The in-between sibling of plan-review (before building) and verify-execution (after building). Never approves a plan/spec and never tags/releases. |
| exec-set | .aw/system/workflows/exec-set/exec-set.md | - | Autonomous IPD Set execution: a thin entry point over the deterministic Set coordinator that runs every approved, runnable child of a Set with maximal safe parallelism (isolated git worktrees + per-path leases), routes each lane to a configured model role, integrates results through the merge-and-revalidate gate on the combined HEAD, records every autonomous decision/deferred question/skip, and stops the whole Set only when human input is required and neither the affected subgraph nor the IPD can be safely deferred. `/aw-exec-set <set-id> [--plan-only]`; explicit `aw ipd execute-set` is always available. Never approves, pushes, tags, or releases. | treat them as the Set id plus optional flags (`--plan-only`); omit to be prompted for the Set |
| drain | .aw/system/workflows/drain/drain.md | - | Autonomous repository queue drainer: triages stranded lanes and stale worktrees, reviews specs, graduates open backlog items, reviews, auto-approves (when all lifecycle checks and reviews pass cleanly without needing human input), and executes pending plans and Sets, closes out completed backlog items and specs, runs or triages pending operational prompts and research prompts (when a research roster or participants are configured), audits missed auto-closeouts, coordinates safely with concurrent peers, writes a per-agent durable running walkthrough log, and in interactive sessions asks remaining human decisions via `/aw-askme` then resumes. Invoke as `/aw-drain [scope]` in any agent or `aw drain` via any configured `aw` runner. Never approves specs without explicit authorization or pushes without `--allow-push`. | treat them as optional scope filters or session options (such as a Set id, artifact type, agent tag, or research roster); omit to drain all unclaimed actionable work |
| getting-started | .aw/system/workflows/getting-started/getting-started.md | - | Guided in-agent tour and router for newcomers: detect repo/toolkit context, explain the mental model briefly, ask the user's goal, and route to the right workflow (offering to run it with consent) with the exact invocation for their tool. Orients and routes; references `/aw-list-workflows` for the full catalog. Read-only by default. |
| list-workflows | .aw/system/workflows/list-workflows/list-workflows.md | - | Toolkit discovery: list what this toolkit can do (core workflows, the `/aw-assess` concerns, any personas) and the installed framework version, read from the manifest. Optional filter argument (`/aw-list-workflows security`, `/aw-list-workflows assess`). Read-only. | treat them as an optional filter to narrow the catalog (a concern, area, or category, e.g. `security` or `assess`); omit to list everything |
| whatnext | .aw/system/workflows/whatnext/whatnext.md | - | Surveyor and next-action recommender: survey the repo's plans/IPDs, staged prompts, comms inbox (headers only, payloads untrusted), TODO, and the current session's chat history (labeled ephemeral), then return a brief "what to consider" list plus a 1-3 item ranked recommendation of what to work on next. Optional focus argument (`/aw-whatnext release`). Read-only survey; the only write is an opt-in, confirmed save of uncaptured findings to TODO.md. | treat them as an optional focus filter to narrow the survey and recommendation (a concern, area, or path, e.g. `security` or `release`); omit to survey everything |
| handoff | .aw/system/workflows/handoff/handoff.md | - | Session-continuity generator: capture this session's ephemeral context (discussion, decisions and their why, abandoned approaches, tacit preferences) into a resume document so a fresh session resumes with continuity. Session context is the core, the on-disk record a thin frame. Writes a `prompt_kind: session-handoff` draft to the gitignored `.aw/records/prompts/untracked/` lane, applies a sensitivity/privacy gate, and never auto-commits (the human promotes). Optional focus argument. | treat them as an optional focus for the handoff (an area or thread to emphasize, e.g. `release`); omit to capture the whole session |
| askme | .aw/system/workflows/askme/askme.md | - | Ask or rewrite one decision question at a time with plain language and all context needed to answer. Accept a current question, conversational instructions such as "that question again", or project records to examine. Wait for answers and record project decisions. Explicitly noninteractive runs preserve unanswered decisions without guessing. | interpret them as a question, instructions to rewrite the previous question, or a file/record/set to examine; without arguments use the outstanding question in the current conversation, otherwise this session's unanswered project questions |
| plain | .aw/system/workflows/plain/plain.md | - | Rewrite your previous message for a capable engineer who has not seen this work: explain each term, tell a failure as the steps that happened, mark an unverified cause as unverified, keep every fact, and send only the rewrite. Use when the user says the message was unclear or asks for the plain version. | treat them as which part of the previous message to rewrite or what was unclear; omit to rewrite the whole previous message |
| research | .aw/system/workflows/research-prompt/research-prompt.md | - | Research prompt producer: turns a research topic into a house-conformant, upload-ready research handoff prompt (a `.prompt.md`) staged in `.aw/records/prompts/pending/`. | treat them as the research topic and optional scope; omit to be prompted for the topic |
| verify | .aw/system/workflows/verify/verify.md | - | Proof, not prose: discover the repo's own test/lint/build/type-check commands (`run_checks.py`), run the approved ones (confirm-per-check by default, `--yes` for batch; hard denylist for network/deploy/publish/install), and capture real exit codes/metrics/logs as committed evidence. Honest about what could not be verified. Reused by release-review and assess. |
| spec | .aw/system/workflows/spec/spec.md | - | Front of funnel: turn a fuzzy request into a reviewable specification (goals, non-goals, users, requirements, testable acceptance criteria, constraints, open questions). Guided/interactive; writes the spec to the repo's convention. Produces the artifact that `/aw-advise spec-editor` interrogates and `spec-review` reviews. |
| incident | .aw/system/workflows/incident/incident.md | - | Blameless post-mortem for a production incident: timeline, impact, systemic contributing factors, what went right/wrong, and follow-up actions emitted as IPDs into pending/. Reactive complement to the reliability/logging-audit/intrusion-detection lenses. Repo-scoped and honest about it (operator holds the real monitoring/on-call data). |
| release-notes | .aw/system/workflows/release-notes/release-notes.md | - | Release discipline: decide the version bump from the actual changes, draft the changelog and human release notes (prose-style guide; breaking changes prominent), and update CHANGELOG/version files with confirmation. Never publishes, tags, pushes, or deploys. Distinct from release-review Section 9 (which executes a release). |
| migrate | .aw/system/workflows/migrate/migrate.md | - | Assess-and-plan a high-risk migration (framework/DB/dependency-major/layout): inventory the blast radius, name the invariants that must survive, and propose a staged, reversible plan with characterization tests first and per-stage rollback + verify checks. Emits an IPD; does not execute. |
| benchmark | .aw/system/workflows/benchmark/benchmark.md | - | Guided performance benchmarking (informational, not a regression gate): author an ISOLATED benchmarks/ suite in the target repo (inert when unused), deeply capture and diagnose the machine/environment (`bench_env.py`: CPU/RAM/GPU/load/filesystem, flags NFS working sets, powersave governor, swapping, busy/login-node with suggested remedies), run with warm-up and >=2 iterations, detect HPC schedulers and (on explicit per-submission consent) generate + submit a job script, and produce a shareable, anonymizable results bundle. Read-only on system state; never publishes. |
| setup-repo | .aw/system/workflows/setup-repo/setup-repo.md | - | Guided, idempotent, drift-aware repo setup AND conformance check: detect state, classify each area (conformant/partial/missing/outdated), then ask-before-each-change to install tools and add secret-scanning, the plan/IPD lifecycle (dirs + documented contract), .gitignore/CI/pre-commit/hygiene files. Safe to re-run after updates; stages changes. |
| scaffold | .aw/system/workflows/scaffold/scaffold.md | - | Guided, wizard-style creation of a new assess-* lens, standalone workflow, or command: generate from the existing patterns, wire the manifest, and regenerate shims. Authoring/meta workflow. |
| assess | .aw/system/workflows/assess/assess.md | - | Assess ONE concern deeply and propose an IPD. `/aw-assess <concern> [scope]` (e.g. `/aw-assess security`, `/aw-assess prose src/`); bare `/aw-assess` lists concerns and asks. The `assess-<concern>` rows below are the concern catalog (they define the lenses), not separate commands. | treat them as the concern to assess plus an optional scope, e.g. `security` or `prose src/`; bare invocation lists the concerns and asks |
| assess-all | .aw/system/workflows/assess-all/assess-all.md | - | Cross-concern rollup: run the assess family (all, a group, or a subset - confirms scope and cost first) and synthesize ONE prioritized, de-duplicated, cross-concern IPD plus a rollup record, instead of many separate IPDs. The broad propose-a-plan review (release-review is the broad fix-in-place review). Reuses the lenses as the single source of truth. |
| assess-performance | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/performance.md | Assess runtime/resource performance and propose an IPD. |
| assess-security | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/security.md | Assess security posture and propose an IPD. |
| assess-privacy | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/privacy.md | Assess privacy/data-protection handling and propose an IPD. |
| assess-accessibility | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/accessibility.md | Assess accessibility and propose an IPD: WCAG 2.1 AA for graphical UIs, plus a WCAG-inspired rubric for terminal/CLI/TUI output (color never the sole signal, no load-bearing dim/blink, honor NO_COLOR/FORCE_COLOR/TERM/non-TTY, screen-reader-friendly plain mode). Preserves polish via graceful degradation + an opt-out toggle rather than stripping color/spinners; consults interactively before proposing look/feel changes. |
| assess-ui-ux | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/ui-ux.md | Assess UI/UX usability and intuitiveness and propose an IPD. |
| assess-self-documentation | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/self-documentation.md | Assess in-product learn-as-you-go clarity and propose an IPD. |
| assess-documentation | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/documentation.md | Assess repository documentation and propose an IPD. |
| assess-functionality | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/functionality.md | Assess functionality completeness vs. user/stakeholder needs and propose an IPD. |
| assess-use-cases | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/use-cases.md | Assess use-case/scenario coverage and propose an IPD. |
| assess-edge-cases | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/edge-cases.md | Assess edge cases and failure modes and propose an IPD. |
| assess-bugs | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/bugs.md | Assess for bugs/correctness defects and propose an IPD. |
| assess-reliability | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/reliability.md | Assess reliability/resilience/fault-tolerance and propose an IPD. |
| assess-testing | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/testing.md | Assess testing rigor, completeness, and efficiency (retire, consolidate, optimize for detection) and propose an IPD. |
| assess-architecture | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/architecture.md | Assess architecture and extensibility and propose an IPD. |
| assess-api-design | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/api-design.md | Assess public API/contract design and propose an IPD. |
| assess-data-modeling | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/data-modeling.md | Assess object and data-modeling quality and propose an IPD. |
| assess-compatibility | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/compatibility.md | Assess compatibility and interoperability and propose an IPD. |
| assess-supply-chain | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/supply-chain.md | Assess dependencies/licensing/supply-chain and propose an IPD. |
| assess-guiding-principles | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/guiding-principles.md | Assess conformance to the project's guiding principles and propose an IPD. |
| assess-compliance | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/compliance.md | Assess compliance against applicable regimes (parameterized) and propose an IPD. |
| assess-memory-resources | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/memory-resources.md | Assess memory/resource/lifetime/concurrency safety and propose an IPD. |
| assess-data-exfiltration | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/data-exfiltration.md | Assess data-exfiltration resistance (egress paths, leakage, DLP-relevant patterns) and propose an IPD. |
| assess-intrusion-detection | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/intrusion-detection.md | Assess intrusion-detection readiness (security signals, audit-trail detectability) and propose an IPD. |
| assess-ransomware-resilience | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/ransomware-resilience.md | Assess ransomware resilience (immutable/tested backups, blast radius, integrity) and propose an IPD. |
| assess-threat-model | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/threat-model.md | Assess overall threat model and defense-in-depth hardening and propose an IPD. |
| assess-logging-audit | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/logging-audit.md | Assess logging and audit-trail quality/integrity/safety and propose an IPD. |
| assess-compliance-readiness | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/compliance-readiness.md | Assess readiness for a formal regime (FIPS / NIST 800-171 / CMMC L2, parameterized) - repo-slice only, not a certification - and propose an IPD. |
| assess-generalization | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/generalization.md | Assess generalization/extensibility/configurability (productization for reuse across orgs/tenants/deployments) and propose an IPD. |
| assess-secrets | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/secrets.md | Scan the working tree and git history for committed secrets/keys/PII/PHI (via tools/scan_secrets.py, read-only, redacted) and propose a rotate-first remediation IPD. |
| assess-local-leaks | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/local-leaks.md | Detect maintainer/machine identifying info that must not be in a public artifact (home paths, usernames, other local accounts, private repo names, hostnames, session ids) across the working tree, git history, and the built wheel (via `aw check-local-leaks`, consuming its `--agent` record stream); enumerate emails/usernames and ask which are intended-public; propose a scrub/allowlist IPD. The class ordinary secret scanners miss (D92/D93). |
| assess-prose | .aw/system/workflows/assess/assess.md | .aw/system/workflows/assess/lenses/prose.md | Assess prose quality/style across ALL prose (docs, comments/docstrings, UI strings, error/help/CLI text, commit messages) against the distilled nonfiction style guide - quiet force, no mechanical fingerprints, modifier restraint, no em dashes. IPD by default; supports an optional author-in-the-loop interactive mode. |
| advise | .aw/system/workflows/advise/advise.md | - | Interrogate and coach: an expert persona examines the current context or a named artifact (spec/plan/design/decision), asks probing questions, surfaces gaps and assumptions, and coaches the author. `/aw-advise <persona> [artifact]` (e.g. `/aw-advise skeptic`, `/aw-advise spec-editor plan.md`); bare `/aw-advise` lists personas and asks. Interactive; edits planning/prose only with per-change consent; never runs code. The `advise-<persona>` rows below are the persona catalog, not separate commands. | treat them as the persona to consult plus an optional artifact, e.g. `skeptic` or `spec-editor plan.md`; bare invocation lists the personas and asks |
| advise-skeptic | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/skeptic.md | The "grill me": assume the artifact is flawed; interrogate assumptions, missing cases, and unstated risks. |
| advise-spec-editor | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/spec-editor.md | Requirements analyst: turn fuzzy intent into testable, unambiguous requirements; hunt ambiguity and missing acceptance criteria. |
| advise-architect | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/architect.md | Interrogate design trade-offs, coupling, boundaries, and extensibility vs. over-engineering. |
| advise-red-teamer | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/red-teamer.md | Adversary: interrogate security, abuse, and misuse paths from an attacker's viewpoint. |
| advise-staff-engineer | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/staff-engineer.md | Mentor: coach toward the simplest maintainable approach (KISS/YAGNI); cut accidental complexity. |
| advise-domain-expert | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/domain-expert.md | Stakeholder proxy: would a real user/buyer want this; does it serve the actual goal; what is missing. |
| advise-naive-user | .aw/system/workflows/advise/advise.md | .aw/system/workflows/advise/personas/naive-user.md | The uninitiated newcomer: surface unclear intent, undefined jargon, and unstated prerequisites. |
<!-- WORKFLOWS-MANIFEST:END -->

## Running a workflow (by tool)

Every workflow is just an instruction file plus (for some tools) a generated slash-
command shim that says "read and execute" it. The **substance works in any agent**; only
the convenience of a native `/command` is tool-specific.

The slash-command surface across hosts is `/aw-<verb> [args...]` (e.g.
`/aw-assess security`, `/aw-plan-review`, `/aw-verify`). The installer generates one shim per
non-catalog workflow, named `aw-<verb>.md`, in `.opencode/commands/` and `.claude/commands/`.
The `aw-` prefix keeps the toolkit's commands apart from a host's built-in or user-defined
commands.

| Tool | How to run a workflow |
|---|---|
| **OpenCode** | Native `/command`: type `/aw-<verb> [args...]` (e.g. `/aw-release-review`, `/aw-assess security`, `/aw-setup-repo`). Shims live in `.opencode/commands/aw-<verb>.md`. The concern or parameters follow the verb, e.g. `/aw-assess performance src/server`. |
| **Claude Code** | Native `/command` via `.claude/commands/aw-<verb>.md`: type `/aw-<verb> [args...]` (e.g. `/aw-assess security`). Arguments supported (`$ARGUMENTS`). |
| **Cursor, Codex, Antigravity, VS Code Copilot, or any other agent** | **No repo-file slash-command mechanism** - use the universal fallback: tell the agent to *read and execute* the workflow body, e.g. "Read and execute `.aw/system/workflows/assess/assess.md`, applying the lens `.aw/system/workflows/assess/lenses/security.md`" (or for a non-lens workflow, just its body path, e.g. "Read and execute `.aw/system/workflows/setup-repo/setup-repo.md`"). The body paths are listed in the manifest above. |

`AGENTS.md` at the repo root points here, so any tool that reads `AGENTS.md` can discover
the workflow list without being told the paths.

## Meta / authoring workflows (`setup-repo`, `scaffold`)

Two guided, wizard-style workflows differ from the reviewers above: they are
interactive and MAY change files (with per-step confirmation), rather than only
proposing.

- **`/aw-setup-repo`** walks the repo owner through best-practices and security setup -
  installing tools (via `setup-repo/tools/setup_tools.py`, which detects and, on
  confirmation, installs gitleaks/pre-commit/detect-secrets), adding secret-scanning CI
  and a local hook, the **plan/IPD lifecycle** (`.aw/records/plans/pending/` + `executed/` +
  `superseded/` + `not-executed/` + `reusable/` plus a documented contract in
  `AGENTS.md`/`CONTRIBUTING` so coding agents
  follow it), `.gitignore` hygiene, hygiene files, a stack CI baseline, a pre-commit
  config, dependency hygiene, and branch-protection advice. Ask-before-each-change,
  stages (does not commit). It is **idempotent and drift-aware**: the same command is a
  fresh setup, a quiet re-run, or a post-update **conformance check** that classifies
  each area (conformant/partial/missing/outdated) and only proposes the gaps.
- **`/aw-scaffold`** walks the owner through adding a new `assess-*` lens, standalone
  workflow, or command: generate from the existing pattern, wire the manifest, and
  regenerate shims. Authoring/meta; edits framework files only.

## The `assess-*` family (single-concern, IPD-producing)

The `assess-<concern>` workflows all share one body, the `assess/` harness, focused by
a per-concern **lens** file. Each one assesses a single concern deeply and writes two
durable outputs: a dated Implementation Plan Document (IPD) into the project's
pending-plans directory (default `.aw/records/plans/pending/`), and a run record (report +
full findings + decisions/evidence) under `.aw/workflow-artifacts/assess-<concern>/<RUN_ID>/`
- mirroring release-review's durability. It does NOT change code and does NOT
auto-execute. The intended pipeline is:

```
/aw-assess <concern>  ->  IPD in pending/  ->  plan-review (optional)  ->  human approval  ->  execution
```

Use `release-review` for a broad, all-concerns review that fixes in place; use
`/aw-assess <concern>` when you want a deep, single-concern pass that proposes a plan for
human approval first. The concern is the command's first argument; a bare `/aw-assess`
lists the concerns and asks which to run.

**`assess-all`** is the cross-concern rollup: it runs the family (all, a group, or a
subset - confirming scope and cost first) and synthesizes ONE prioritized, de-duplicated
IPD plus a rollup record, rather than N disconnected IPDs. It orchestrates the existing
lenses (which remain the single source of truth for concerns) and adds the
synthesis/cross-prioritization layer. It is the broad propose-a-plan review, the companion
to `release-review`'s broad fix-in-place review. Its command gets its own shim despite the
`assess-` prefix (a documented exception in the installer).

The family includes engineering, UX, docs, and verification concerns, plus
**cybersecurity** lenses (`data-exfiltration`, `intrusion-detection`,
`ransomware-resilience`, `threat-model`, `logging-audit`) and a
**`compliance-readiness`** lens parameterized by regime (e.g.
`/aw-assess compliance-readiness nist-800-171`).

`assess-generalization` covers **productization**: how ready the project is to be
reused, deployed, administered, and maintained by others across organizations, tenants,
and environments (de-hardcoding org-specific assumptions, configuration architecture,
admin/operability, and abstraction seams). It is the reuse-focused sibling of
`assess-architecture` (which centers on structural soundness), and defers to
`assess-security` for authorization and secrets.

> Honesty note on `assess-compliance-readiness`: regimes like FIPS, NIST 800-171, and
> CMMC L2 are mostly organizational/operational, not code. This workflow assesses only
> the technical slice visible in the repository, explicitly classifies each control as
> repo-verifiable vs. org-level-out-of-scope, and is NOT a certification or a
> substitute for a qualified assessor. It never reports an overall "compliant" verdict.

The **`advise`** family mirrors the assess architecture (one harness + a library of
persona charters) but is a different MODE: where assess/review find faults and report,
`/aw-advise <persona>` is an interactive session in which an expert persona examines an
artifact (spec/plan/design/decision), asks probing questions, and coaches the author.
Personas: `skeptic` (the "grill me"), `spec-editor`, `architect`, `red-teamer`,
`staff-engineer` (mentor), `domain-expert`, `naive-user`. Bare `/aw-advise` lists personas
and asks. It is interactive, edits planning/prose artifacts only with per-change consent,
and never runs code. Add personas with `scaffold`. The `advise-<persona>` manifest rows
are the persona catalog, not separate commands (same collapse as `assess-<concern>`).

The **lifecycle** workflows fill the delivery stages beyond assess/review, spanning
discover -> build -> review -> ship -> operate: **`spec`** (turn a fuzzy request into a
reviewable specification; produces the artifact that `/aw-advise spec-editor` interrogates and
`spec-review` reviews), **`incident`** (a blameless, repo-scoped post-mortem that emits
follow-up action IPDs; the operator holds the real monitoring/on-call data), **`release-notes`**
(decide the version bump from the actual changes and draft the changelog + notes - it
prepares a release but never publishes/tags/pushes; `release-review` Section 9 references
it), and **`migrate`** (assess-and-plan a high-risk migration as a staged, reversible plan
with characterization tests and per-stage rollback/verify, emitted as an IPD). They are
distinct ACTIVITIES, so each is its own workflow rather than a concern or persona.

**`getting-started`** is the newcomer's entry point: a guided in-agent tour that detects
repo/toolkit context, explains the mental model briefly, asks the user's goal, and routes
to the right workflow (offering to run it, with consent) with the exact invocation for
their tool. It ORIENTS and ROUTES - read-only by default - and references `/aw-list-workflows`
for the full catalog rather than duplicating it or the README.

**`whatnext`** is the returning-agent's orientation: a read-only surveyor that reads the
repo's plans/IPDs, staged prompts, comms inbox (headers only), and TODO, then returns a
prioritized, reasoned recommendation of what to work on next. It RECOMMENDS and never acts.
Where `getting-started` onboards a newcomer, `whatnext` re-orients a session that already
knows the toolkit.

**`handoff`** is the session-continuity generator: it captures THIS session's ephemeral
context (discussion, decisions and their why, abandoned approaches, tacit preferences) into a
resume document so a fresh session resumes with full continuity. Where `whatnext` gives the
short actionable "what to do next" ordering, `handoff` is the fuller narrative snapshot. It
writes a draft to the gitignored `.aw/records/prompts/untracked/` quarantine lane, applies a
sensitivity/privacy gate, and never auto-commits (the human promotes it). Together with
`/aw-research` (the research prompt producer; the `aw-` prefix keeps it apart from a host's
own `research` command and from the distinct `aw research` doc verb), these form the
`agent-continuity-workflows` family.

**`askme`** asks or rewrites one decision question at a time in plain language with all the context needed to answer. It accepts a current question, conversational instructions such as "that question again", or project records to examine. It sorts questions into what the repository can answer, what only the human can decide, and what can wait, asks the human's questions one prompt at a time with a labelled recommendation, and records project decisions so they survive the session. Where `advise` asks probing questions to coach, `askme` asks for decisions and writes the answers down. Under an explicitly noninteractive runner, it preserves unanswered decisions without guessing.

**`plain`** rewrites your previous message for a capable engineer who has not seen the work. Run it when a message did not make sense; saying "plain version" does the same thing. It explains each term, tells a failure as the steps that happened, marks an unverified cause as unverified, keeps every fact, and sends only the rewrite.

## Notes

- `release-review-plan` shares the `release-review` body; it runs that runbook in
  planning-only mode (see the runbook's planning-only instructions).
- `release-review/` contains the shared policy (`fix-decision-policy.md`,
  `00-run-protocol.md`) that `plan-review` and the `assess` harness reference as a
  sibling (`../release-review/...`).
- The installer copies these workflows into a target repository, generates the
  per-tool command shims from this manifest (passing the `lens` to shared-body
  commands), and adds a one-line pointer to `AGENTS.md`. See the `aw install` CLI
  (`agent_workflows/engine.py`).
- **Parameterized command surface (assess and advise):** the single `assess` and `advise`
  rows each generate one parameterized command (`/aw-assess <concern>`, `/aw-advise <persona>`).
  The `assess-<concern>` and `advise-<persona>` rows are the **catalog** (the source of
  truth for each concern's lens / each persona's charter); the installer does NOT generate
  a shim per catalog row (`is_concern_catalog_row` / `CATALOG_ROW_PREFIXES` in
  `agent_workflows/engine.py`). Re-running the installer on an older install prunes retired
  per-item shims automatically. The run-record directory conventions remain
  `.aw/workflow-artifacts/assess-<concern>/<RUN_ID>/` and
  `.aw/workflow-artifacts/advise-<persona>/<RUN_ID>/`.
