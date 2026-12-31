# .aw/records/prompts/

Operational STAGING for prompts, organized by lifecycle state. Prompt files use the uniform artifact
grammar `YYYYMMDD-<setid>-NN-<id6>-<slug>.prompt.md` (the creating machine's local date; `<setid>`
is the Set id, defaulting to the slug for a prompt that belongs to no group; `NN` is the order
within that Set; `<id6>` is the prompt's own stable 6-character citation handle; `<slug>` is
lowercase kebab-case; `.prompt` is the uniform artifact-type facet), the same convention as plans
and specs.

**Before creating or editing a staged prompt, read this README.** Create, transition, and rename
tracked prompts with `aw prompts new`, `aw prompts set`, `aw rename prompts`, and `aw describe`
rather than hand-naming files or hand-editing `.aw/records/meta/<id6>.jsonl` or the leading metadata
comment (`aw prompts new` is dry-run by default; pass `--apply` to write, never auto-staged). When a
prompt cites repository code or documentation, use durable anchors (`path::Symbol`, `path#Heading`,
or `path` "text"; line numbers are hints only) and verify citations with `aw check citations`.

Any pre-cutover legacy `YYYYMMDD-HHMM-NN-<slug>.prompt.md` names are converted to the clustered
grammar by `aw migrate metadata` (or individually with `aw rename prompts <legacy-name> --to-id6`).

All `aw`-owned metadata and event history live in `.aw/records/meta/<id6>.jsonl` (inspected with
`aw show <id6>` and `aw show <id6> --history`; never hand-edited). To keep the prompt upload-ready
with zero visible non-prompt lines, the `.prompt.md` file carries NO `---` YAML front matter and NO
`## Workflow history` section; instead it carries its `id` and `status` mirror plus pointer notice
in a SINGLE leading HTML comment on line 1 (spec `45xew-rij49` 4.1, OQ-25):

```text
<!-- aw-managed-prompt: id: <id6> | status: <status> . Pipeline metadata only; not part of the prompt. Metadata: .aw/records/meta/<id6>.jsonl -->
```

Recognized prompt kinds (recorded as `prompt_kind` in the prompt's metadata log, set via
`aw prompts new --kind ...`): `run-once` and `research` prompts QUEUED to be executed (the original
staging use), and `session-handoff` resume prompts produced by `/aw-handoff` (a prompt for the NEXT
session rather than a task to run now). Handoff drafts are written to the gitignored `untracked/`
lane (below) and promoted only after review.

This is NOT the same as `.aw/records/prompt-library/`. The two prompt homes are:

- **`.aw/records/prompts/`** (here): operational staging. "What prompt is queued to run?" A prompt
  lands in `pending/`, is run, and its lifecycle is tracked by transitioning it between the buckets
  below with `aw prompts set` (or `aw set prompts`). Answer `ls .aw/records/prompts/pending/` with a
  glance.
- **`.aw/records/prompt-library/`**: the evergreen, copy-paste prompt LIBRARY (reference material,
  not stamped with a framework version, not a run queue).

## The prompt -> results convention

A staged prompt produces RESULTS. Keep them apart:

- The PROMPT lives here (`.aw/records/prompts/<bucket>/`).
- Its RESULTS (the durable research/analysis you rely on) are filed under
  `.aw/records/research/<topic>/` (see `.aw/records/research/README.md`).

This separation follows the filesystem-encoded-state principle (GUIDING_PRINCIPLES P5, DECISIONS
D91): the prompt's lifecycle is glanceable from its directory; the results are durable, path-cited
artifacts.

## The lifecycle

- **`pending/`** - queued to run, or being iterated on.
- **`executed/`** - the prompt has been run and its results filed (terminal; `done/` is an accepted
  alias).
- **`superseded/`** - replaced by a better/subsequent prompt; kept for the record.
- **`not-executed/`** - deliberately decided against, no replacement.
- **`reusable/`** - prompts meant to be re-run repeatedly (for example a recurring verification
  runbook); not a terminal state.

Transition a tracked prompt's status with `aw prompts set <status> <selector>` (or
`aw set prompts <status> <selector>`), which updates `.aw/records/meta/<id6>.jsonl`, updates the
leading `aw-managed-prompt` comment mirror, and moves the file to the matching bucket. Retire a
prompt with `aw prompts set superseded <selector> -m "<reason>"` or
`aw prompts set not-executed <selector> -m "<reason>"`. Never silently delete a prompt; retiring
preserves the record and the reason.

## The `untracked/` quarantine lane (gitignored) - DECISIONS D94

`.aw/records/prompts/untracked/` is a GITIGNORED quarantine lane for raw, sensitive, or
work-in-progress prompts that must NOT be accidentally committed - most importantly `/aw-handoff`
session-handoff drafts, which capture raw session context. It mirrors the inter-agent comms
`untracked/` lane (D81): the directory you write to IS the privilege level.

This lane is named `untracked/`; its retired name was `local/`, which an older checkout or an older
adopter repo may still show for the same lane. Run `aw normalize-lanes` to rename it forward.

- **`untracked/`** (gitignored): never committed. Write raw/sensitive/WIP prompts here. The
  framework-owned `.aw/.gitignore` ignores it via `records/*/untracked/` (it does not touch the repo
  root `.gitignore`). The installer materializes the directory so it is discoverable, but git does
  not track it empty and its contents can never be committed.
- **The tracked lifecycle buckets** (`pending/`, `executed/`, ...): durable prompts that travel with
  the repo, visible to other agents and humans.

To make an `untracked/` prompt durable: REVIEW and scrub it (remove secrets and personal or
sensitive content; consider `aw check-local-leaks`), then mint the tracked record with
`aw prompts new` or move and register it cleanly into `.aw/records/prompts/pending/`. Promotion is a
deliberate human act, never automatic.
