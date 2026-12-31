# Setup Repo (guided best-practices and security setup)

Treat this file as the controlling instruction for a **guided, wizard-style setup** of
a repository for best practices, security checks, and developer-experience hygiene. You
act as an interactive wizard: **detect the current state, then walk the user through
each area one step at a time, ask before making any change, and apply only what they
approve.**

Unlike the `assess-*` workflows (which only propose an IPD), this workflow MAY create
files and install tools - but ONLY with per-step user confirmation. It is idempotent
(safe to re-run) and respects whatever the repo already has.

**One command for three situations - it is a conformance check, not just first-time
setup.** Run it on a fresh repo (sets things up), on an already-set-up repo (a re-run:
finds nothing to do and says so), or after updating the framework (finds what the new
version now expects and offers to close the gap). For each area you MUST classify the
current state as **conformant** (matches the current baseline, skip), **partial** (some
of it present - offer to complete), **missing** (offer to add), or **outdated** (present
but behind the current baseline, e.g. an old generated file or tool version - offer to
refresh). Report the classification per area up front so the user sees the drift, then
only propose changes for the non-conformant items.

**Targeted mode (`/aw-setup-repo docs`):** When invoked with the `docs` argument
(for example `/aw-setup-repo docs`, forwarded through `$ARGUMENTS` from
`.opencode/commands/aw-setup-repo.md` or `.claude/commands/aw-setup-repo.md`, or when
`aw doctor` points the operator here), run only installed documentation parity discovery
from Step 0 (items 1 and 6) and proceed directly to Step 1c without walking unrelated
setup steps. Targeted `/aw-setup-repo docs` MUST NOT remove `.aw/setup-repo-needed.md`;
that reminder clears only after a full `/aw-setup-repo` pass reaches the Finish section.

## Operating principles (MUST)

- **Ask before each change.** You must read and follow `../askme/askme.md` whenever you
  present a proposed change or choice to the user (including license choice, CI checkup
  choice, and local-leaks default-NO/YES confirmations). Ask one decision at a time with
  self-contained context and consequences, explain why the change is proposed, and wait
  for the user's yes/no/skip before applying it. Never batch-apply without consent.
- **Idempotent + respectful.** Detect what already exists; do not overwrite or duplicate
  it. Re-running should converge, not churn. If a thing is already done, say "already
  set up" and move on.
- **Stage, do not commit** (unless the user asks you to commit). Leave changes staged so
  the user reviews the diff. Never push.
- **Tool installs go through the helper**, and only after confirmation: run
  `python3 .aw/system/workflows/setup-repo/tools/setup_tools.py` to detect, and
  `... --install <tool>` to install once the user agrees. The helper uses the platform's
  own package manager; it never pipes a download to a shell.
- **Fix Bar applies:** propose everything sensible by default; the only reason to skip a
  best-practice is real Remediation Risk (complexity/usability/security/functionality),
  not effort. But the USER's "skip" is always honored.
- **Honesty:** be clear about what is a repo change vs. an out-of-repo/organizational
  action you can only advise on (e.g. GitHub branch protection).

## Step 0: Discover the repo

Before proposing anything, determine and briefly report:

1. Is this a git repo? Current branch, remote, clean/dirty working tree. (If dirty, note
   it and offer to proceed carefully, changing only setup files.)
2. Project type / stack (languages, package manager, frameworks, whether it has an app /
   library / CLI / UI / just docs). This tailors the .gitignore, CI, and hygiene steps.
3. What is already present: `.aw/system/workflows/`, `.aw/records/plans/` (and its
    `pending/` + `executed/` + `superseded/` + `not-executed/` + `reusable/` subdirs;
    `done/` is an accepted alias for `executed/`), `.aw/records/` (and its `research/` +
    `walkthroughs/` subdirs), `.github/workflows/`,
    `.pre-commit-config.yaml`, `.gitignore`, `.gitleaksignore`, `README`, `CONTRIBUTING`,
    `AGENTS.md` (and whether it documents the plan lifecycle and docs rules), `LICENSE`,
    `.editorconfig`, lockfiles, `GUIDING_PRINCIPLES.md`.
4. Tool availability: run the helper in detect mode
   (`setup_tools.py`) and report which of gitleaks / pre-commit / detect-secrets exist.
5. Drift check (for re-runs / post-update): is `.aw/system/workflows/` present but behind
   the source you were invoked from (renamed/removed files, missing new lenses)? If so,
   the framework-install step (1) is "outdated", not "conformant".
6. Installed documentation parity check: run `aw doctor --json` and `aw docs cleanup --json`
   (read-only preview) to inspect scaffold READMEs under `.aw/records/` (or `.agents/` in
   legacy layout) and `.aw/inbox/README.md`. Classify Step 1c (installed documentation
   parity) using the exact output:
   - **conformant**: zero `stock_outdated` entries, zero `planned_files`, zero
     `ambiguous_items`, and zero `doctor.dangling-doc-reference` findings.
   - **outdated**: one or more unmodified retired stock READMEs (`classification == "known-stale"`
     listed in `stock_outdated`) and zero customized drifted files; upgradable with backup
     via `aw install`.
   - **partial**: one or more customized READMEs (`classification == "user-owned"`) with
     stale links, legacy `.agents/` references, retired stock boilerplate, or ambiguous
     sections (whether or not `stock_outdated` files are also present).

Then present a short **conformance report + checklist**: for each applicable step, its
classification (conformant / partial / missing / outdated / not applicable) and the
proposed action. Tell the user you will go through the non-conformant ones a step at a
time. Let them reorder or skip any. If everything is conformant, say so plainly and stop.

## The setup steps (go through each; ask before applying)

For each step: state its **conformance classification** (conformant / partial / missing /
outdated / not applicable), what you propose (nothing, if conformant), and why. Apply
only on confirmation. Mark clearly when a step is already-satisfied so re-runs are quiet.

### 1. Agent-workflows framework installed (and up to date)

If `.aw/system/workflows/` is absent, offer to run the installer (`install-workflows.py`, at
the agent-workflows repo root; not present inside an installed target)
so `/aw-release-review`, `/aw-assess`, etc. are available. If it is present but **outdated**
(the drift check in Step 0 found renamed/removed/missing files vs. the source), offer to
re-run the installer to update it (it clean-syncs and regenerates shims). This is the
natural first step (setup-repo may itself have been run from an installed copy).

### 1b. Plan / IPD lifecycle (so coding agents pick it up)

The `assess-*` and `plan-review` workflows use an Implementation-Plan-Document (IPD)
lifecycle. Establish it so any coding agent working in the repo follows it, not just
these workflows:

- **Directories:** discover the existing convention and respect it; otherwise offer to
  create the canonical five-state lifecycle, each with a committed `.gitkeep` so the empty
  dirs are tracked:
  - `.aw/records/plans/pending/` - new/awaiting-approval IPDs.
  - `.aw/records/plans/executed/` - terminal; implemented, verified, and tested.
  - `.aw/records/plans/superseded/` - replaced by a better/subsequent plan; kept for the
    record, not the live path.
  - `.aw/records/plans/not-executed/` - deliberately decided against, no replacement
    (explored/rejected or overtaken by events).
  - `.aw/records/plans/reusable/` - recurring plans meant to be re-run repeatedly (e.g. a
    periodic audit or rollout runbook); they stay here rather than moving on after a run.

  Plan files are named `YYYYMMDD-HHMM-NN-<slug>.md` (local date + time; `NN` a two-digit
  per-minute sequence, `00` reserved by convention for an orchestrator plan and `01+` for
  ordinary/child plans; `<slug>` lowercase kebab-case). If the repo already uses a terminal
  dir named `done/` (or another), keep it - do not rename; just record which is canonical
  for this repo.
- **Reference & Walkthroughs Directories:** offer to create the canonical docs subdirectories, each with a committed `.gitkeep`:
  - `.aw/records/research/` - durable reference and research.
  - `.aw/records/walkthroughs/` - narrative execution walkthroughs.
  Both follow the `YYYYMMDD-HHMM-NN-<slug>.md` naming norm (walkthroughs end in `-walkthrough.md`).
- **Documented contract (this is the part that makes agents pick it up):** offer to add
  a short, marker-delimited "Plan/IPD lifecycle and docs" note to `AGENTS.md` (and/or
  `CONTRIBUTING.md`) stating: proposals are dated IPDs in `.aw/records/plans/pending/`; each
  carries a front-matter `Status:` recording readiness (`draft` -> `to-review` -> `reviewed`
  -> `approved`; then a terminal status mirroring the dir) and an appended `## Workflow
  history`; they are reviewed (optionally via `plan-review`), approved by a human, then
  EITHER executed (moved to `executed/` once implemented+verified), retired to `superseded/`
  (replaced) or `not-executed/` (deliberately not run) with a `RETIRED YYYY-MM-DD: <reason>;
  superseded by <path/commit>` header + `git mv` (never a silent delete; never file an un-run
  plan in `executed/`), or kept in `reusable/` if recurring. Additionally, agents must
  immortalize relied-on research to `.aw/records/research/` and save narrative walkthroughs
  to `.aw/records/walkthroughs/` following their naming conventions. Marker-delimited so
  re-running updates it in place without duplicating.
- **Conformance:** if the dirs exist but the contract is undocumented, that is
  "partial" - offer to add the doc. If both exist, "conformant" - skip.
- **Filename normalization:** run the deterministic checker
  `python3 .aw/system/workflows/setup-repo/tools/normalize_plan_names.py --repo .` (check mode).
  By default it scans `.aw/records/plans/`, `.aw/records/prompts/`, and `.aw/records/` and lists any file
  not matching the canonical format with its proposed `old -> new` name or a status. The date is the
  file's CREATION proxy: a date already in the name wins; otherwise the EARLIEST of its
  git-first-commit / birthtime / mtime (local time). Statuses to relay to the user:
  - `to-rename` - ready; the tool will `git mv` it (staged, not committed).
  - `imported?` - the chosen date disagrees with the git-commit date by more than a day (a copied/
    imported file); held unless you pass `--assume-dates`. Confirm the date with the user first.
  - `non-numeric` - has no leading date; renamed only with `--rename-non-numeric`.
  - `nested` - a `*.md` below (not directly in) a lifecycle dir, e.g. a plan's reference inputs;
    left alone unless `--include-nested`. Usually you should NOT rename these.
  - `excluded` - matched a `--exclude` glob or the built-in `README.md` default.
  Also available: `--area <name>` (repeatable; scan exactly those top-level areas under the records base),
  `--all` (every area under the records base, never `workflows/`), `--exclude PATTERN`,
  `--no-default-excludes`. If any files are nonconforming, SHOW the user the full preview and ASK
  whether to normalize (and, for `imported?`/non-numeric/nested items, whether to pass
  `--assume-dates`/`--rename-non-numeric`/`--include-nested`). On yes, re-run with `--apply` (+ the
  agreed flags); it performs history-preserving `git mv`, staged NOT committed - remind the user to
  review and commit. On no, leave everything and record it as a noted gap. Classify: conformant /
  files-need-normalizing / not-applicable.
- **Artifact ID issuance mode (optional advisory):** check `artifact_ids.issuance_mode` in
  `.aw/config/project.json` on repositories at `metadata_schema >= 2` (or read the
  `Artifact IDs` output from `aw doctor`). Fresh `aw install` defaults to `"id10"`, while
  existing metadata-v2 repositories that omit `artifact_ids.issuance_mode` continue minting
  legacy `"id6"` identifiers.
  - Skip this advisory when `metadata_schema` is absent or below `2`, or when
    `artifact_ids.issuance_mode` is explicitly set to `"id10"` or paused at `"id6"`.
  - When `artifact_ids.issuance_mode` is absent or `null` (or malformed and falling back to
    `"id6"`), report an optional, non-failing advisory. Never classify this as a
    non-conformant defect and never auto-edit `project.json`.
  - Direct interested operators to run `aw migrate artifact-ids` (preview first, then
    `aw migrate artifact-ids --apply --preview-token <token>`) to opt into `"id10"`, or
    `aw migrate artifact-ids --pause` to record an explicit `"id6"` pause.

### 1c. Installed documentation parity cleanup

Reconcile parity drift in installed scaffold READMEs without overwriting customized
repository notes or bypassing git diff review. Operators pointed here by `aw doctor` may
invoke `/aw-setup-repo docs` to run Step 0 discovery (items 1 and 6) and this step alone.

```mermaid
flowchart TD
    A["Run aw doctor --json and aw docs cleanup --json (preview)"] --> B{"Drift class?"}
    B -->|Conformant| C["No changes needed; stop"]
    B -->|Outdated only| D["Direct maintainer to run aw install (backup-first upgrade)"]
    B -->|Partial / customized drift| E{"Scheduled target files tracked and clean in git?"}
    E -->|No| F["Stop and ask maintainer to track, commit, or stash target edits first"]
    E -->|Yes| G["Ask maintainer via ../askme/askme.md and run aw docs cleanup --apply --yes"]
    G --> H{"Ambiguous links or custom-mixed sections remaining?"}
    H -->|Yes| I["Inspect each item against live repo and template; ask maintainer one decision at a time via ../askme/askme.md"]
    H -->|No| J["Run aw doctor --json and verify 0 doctor.dangling-doc-reference findings"]
    I --> J
    J --> K["Present git diff for maintainer review (never auto-commit or push)"]
```

Follow these steps in order:

1. **Separate `known-stale` files from customized drifted files.**
   - For unmodified retired stock READMEs (`stock_outdated`, `classification == "known-stale"`),
     do NOT overwrite them manually or through `aw docs cleanup`. Direct the maintainer to
     run `aw install`, which upgrades unmodified retired stock READMEs with backup while
     leaving customized `user-owned` files untouched.
   - If only `stock_outdated` files exist and zero customized files have drift, report the
     list, recommend `aw install`, and stop Step 1c.
2. **Verify a tracked, clean git working tree before editing.**
   - Check `git status --porcelain` for every target README scheduled for editing (including
     files in a companion records repository when records live outside the main repo).
   - If any target file is outside a git work tree, untracked, or has uncommitted local
     changes, fail closed: do NOT edit or overwrite it. Ask the maintainer to track, commit,
     or stash those edits before proceeding.
3. **Preview and confirm mechanical cleanup.**
   - Run `aw docs cleanup --json` (read-only preview) and inspect `planned_files`,
     `mechanical_changes`, `stock_outdated`, and `ambiguous_items`.
   - Before modifying any file, ask the maintainer for confirmation following
     `../askme/askme.md`, stating the files that will change, the legacy link rewrites and
     standalone boilerplate reconciliations, and that custom project notes stay untouched.
   - On approval, run `aw docs cleanup --apply --yes`. It updates only safe mechanical items
     and leaves edits in the working tree without committing.
4. **Resolve remaining ambiguous items one decision at a time.**
   - For every entry in `ambiguous_items` (dangling links with no unique live target,
     unmapped `.agents/` references, or customized sections mixing retired boilerplate with
     repository-specific prose), inspect the surrounding lines in the target file, the live
     repository paths, and the referenced current template under
     `.aw/system/workflows/templates/` (or the inline `comms/README.md` template).
   - Ask the maintainer one decision at a time following `../askme/askme.md` before editing
     any ambiguous item. Always preserve all repository-specific project notes verbatim
     unless the maintainer explicitly directs a wording change.
5. **Verify zero dangling references and present `git diff`.**
   - Re-run `aw doctor --json` and verify that it reports zero
     `doctor.dangling-doc-reference` findings across the cleaned files (and zero
     `doctor.doc-customized-drift` findings once ambiguous items are resolved).
   - Leave all edits in the working tree and present `git diff` for maintainer review. Stage
     changes only if the maintainer asks; never auto-commit unless asked; never push.
   - If running targeted `/aw-setup-repo docs`, stop here and do NOT remove
     `.aw/setup-repo-needed.md`.

### 2. Secret scanning (CI + local hook)

- Ensure `gitleaks` is installed (offer to install via the helper if missing).
- Offer to add a CI secret-scan workflow (`gitleaks` over full history on push/PR) if
  none exists. If the repo has no CI host (e.g. not on GitHub), say so and skip/adapt.
- Offer a local pre-commit hook that runs `gitleaks protect` (see step 6 for the
  pre-commit framework; if the user does not want the full framework, offer a simple
  `.git/hooks/pre-commit` script instead, and explain hooks are per-clone/local).
- Offer a `.gitleaksignore` baseline (empty, documented) for future false positives.
- If the repo already has committed-secret risk, recommend running `/assess-secrets`.
- **Local-leaks CI backstop (ALWAYS ASK; default NO, `[y/N]`).** Distinct from secret
  scanning: the local-leaks check catches maintainer/machine IDENTIFYING info (home paths,
  usernames, hostnames, private repo names, session ids) that secret scanners miss. Ask
  whether to add the `.github/workflows/local-leaks.yml` CI backstop; on yes, call
  `engine.create_local_leaks_backstop(..., install_ci=True, install_hook=False)` (no-clobber;
  the generated CI installs `agent-workflows` and runs the check). Default NO because not
  every repo wants this gate; a decline installs nothing.

### 3. .gitignore hygiene

Propose adding, to the appropriate sections and WITHOUT duplicating existing lines:
- Credential/key patterns: `.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`,
  `*.keystore`, `.netrc`, `.npmrc`, `.pypirc`, `service-account*.json`,
  `credentials*.json`.
- Agent working material: `.aw/workflow-artifacts/` (with comment: `# agent-workflows working material (local-only; do not commit)`). Explicitly advise: NEVER `git add -f` or force-track `.aw/workflow-artifacts/`.
- Language/tooling artifacts appropriate to the detected stack (e.g. `__pycache__/`,
  `*.pyc`, `node_modules/`, `dist/`, `build/`, `.venv/`, coverage output).
- OS/editor cruft (`.DS_Store`, `Thumbs.db`, `*.swp`, `.idea/`, `.vscode/` if not used).
Validate with `git check-ignore` and confirm NO already-tracked file becomes ignored.


### 4. Repo hygiene files

For each missing standard file, offer to scaffold a minimal, honest starter (never a
bloated template): `README.md` (what it is, how to run), `CONTRIBUTING.md`, `LICENSE`
(ASK which license - do not assume; this is the user's legal choice), `.editorconfig`,
and (if the project has agent tooling) an `AGENTS.md` pointer. Skip any that exist.

### 5. CI baseline for the stack

If the repo has a CI host and no build/test/lint CI, offer a minimal workflow matched to
the detected stack (e.g. Python: lint + pytest; Node: install + lint + test). Keep it
minimal and use repo-native commands; do not invent tests. Skip if CI already covers it
or the repo is docs-only.

Read `ci_checkup_workflow` from `.aw/config/project.json` (default `tests.yml`) and check
whether `.github/workflows/<ci_checkup_workflow>` exists. `aw checkup` reads this workflow
to report CI status; without it, `aw checkup` reports CI as `UNKNOWN`. Classify this area
as conformant when the file exists. When the file is absent, ask before making any change
and offer two choices, applying only the choice the user approves: (1) scaffold a minimal,
stack-appropriate `.github/workflows/tests.yml` under the step 5 rules above, or (2) when
an existing workflow already runs the tests, set `ci_checkup_workflow` in
`.aw/config/project.json` to that workflow's filename.

### 6. Pre-commit framework (multi-hook)

Offer to install `pre-commit` (via the helper) and add a `.pre-commit-config.yaml` with
common, low-friction hooks: gitleaks (secrets), a large-file guard, end-of-file/
trailing-whitespace fixers, and a stack-appropriate formatter/linter if the user wants.
Then offer to run `pre-commit install`. Explain it is local per clone (each contributor
runs `pre-commit install`), and that CI (step 2/5) is the enforcement backstop.

- **Local-leaks pre-commit hook (ALWAYS ASK; default YES, `[Y/n]`).** Ask whether to add the
  `local-leaks` hook (blocks a commit that adds maintainer/machine identifying info); default
  YES because it is low-friction and protects a public repo. On yes, call
  `engine.create_local_leaks_backstop(..., install_ci=False, install_hook=True)`: if the repo
  has NO `.pre-commit-config.yaml`, it writes one carrying the whole-tree hook; if one ALREADY
  exists, it is NEVER edited - the function returns the hook block to MERGE in, so present that
  block and let the user add it. Note the hook needs `agent_workflows` importable in the hook
  environment. A decline installs nothing.

### 7. Dependency / supply-chain hygiene

- Check that lockfiles exist and are committed for the detected package manager; if the
  ecosystem supports pinning and they are missing, recommend generating them.
- Offer a dependency-audit CI step (e.g. `pip-audit`, `npm audit`, or the language's
  equivalent) if a CI host exists.
- For a deeper pass, recommend `/assess-supply-chain`.

### 8. Branch protection / repo settings (advisory only)

These live in the git host, not the repo, so you CANNOT set them - print clear
recommendations for the user to apply in their host settings: require PR review, require
status checks (the CI + secret-scan above) to pass, protect the default branch, restrict
force-push, and enable secret-scanning/Dependabot if the host offers it.

## Finish

Summarize: what was set up, what was skipped (and why), what tools were installed, and
the out-of-repo/advisory items the user must do themselves. Remind them the changes are
staged (not committed) and suggest a single setup commit. Point them at `/aw-release-review`
and the relevant `/aw-assess` workflows for deeper, ongoing checks.

**Clear the setup reminder:** Upon reaching this successful terminal summary after a full
`/aw-setup-repo` pass, remove the per-repo reminder file `.aw/setup-repo-needed.md` (e.g.
`rm -f .aw/setup-repo-needed.md`) to mark setup complete. Do NOT remove
`.aw/setup-repo-needed.md` after a targeted `/aw-setup-repo docs` run, and do NOT remove
it if the workflow was interrupted, cancelled, or failed validation; leave the reminder in
place so this repo still shows setup as pending. (The old `aw complete setup-repo` action
verb was removed; the gitignored marker file, which documents "delete this file to
dismiss", is now the clear mechanism.)

Do not push. Do not commit unless the user asks.
