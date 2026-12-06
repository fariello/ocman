# Quickstart (`.aw/`)

This repository uses `agent-workflows` (`aw`) to manage specifications, Implementation Plan Documents (IPDs), backlog items, research notes, staged prompts, reviews, walkthroughs, and releases under `.aw/`.

## What lives in `.aw/`

| Path | Purpose | Committed to git? |
|---|---|---|
| `.aw/records/` | Tracked project records (`plans/`, `specs/`, `backlog/`, `research/`, `prompts/`, `reviews/`, `walkthroughs/`, `releases/`) | Yes (except `untracked/` lanes and `runs/`) |
| `.aw/records/meta/<id6>.jsonl` | Append-only event log holding all `aw`-owned metadata and history for each record | Yes |
| `.aw/system/` | Installed workflow bodies (`.aw/system/workflows/index.md`) and framework version metadata | Yes |
| `.aw/config/project.json` | Shared repository policy and schema version | Yes |
| `.aw/config/local.json` | Machine-local configuration overrides | No (gitignored) |
| `.aw/inbox/` | Drop zone for raw external files (such as outside LLM research reports) before human review and `aw adopt` | No (gitignored; only `README.md` is tracked) |
| `.aw/state/` | Local SQLite metadata cache (`index.db`) and runner scratch; safe to delete anytime | No (gitignored) |

## Why records have a short header and a banner

Each managed `.md` file opens with a compact front-matter mirror (`id` and `status`, or `id` alone on status-less records) and an HTML comment banner (`<!-- aw-managed: ... -->`). Staged prompts use a single leading `<!-- aw-managed-prompt: ... -->` comment so they stay upload-ready.

Full metadata and event history live in `.aw/records/meta/<id6>.jsonl` rather than inside the Markdown body. Keeping metadata in per-record logs prevents merge conflicts across branches, keeps diffs focused on content, and ensures `aw` commands enforce lifecycle rules and attestations.

## Common daily commands

Inspect what is in flight or read a specific record:

```sh
aw attention                  # summary of ready, active, blocked, and done work
aw ipd board                  # plan board grouped by Set and status
aw find plans                 # list active plans (also: specs, backlog, research, prompts)
aw show <id6> --format json   # show current replayed metadata for one record
aw show <id6> --history       # show full sequence-ordered event history
aw show <id6>                 # show full Markdown content for one record
aw releases show next         # show the planned release and every item gating it
```

Create records (all creation verbs preview by default; add `--apply` to write):

```sh
aw backlog new --summary "..." --priority medium --work-kind feature --apply
aw specs new --title "..." --slug my-spec --apply
aw ipd scaffold --kind child --title "..." --set my-set --order 1 \
  --priority medium --work-kind feature --apply
aw research new --kind survey --slug my-topic --set my-topic --apply
aw prompts new --kind research --slug my-question --set my-topic --apply
```

Record human approval for a reviewed plan or spec:

```sh
aw ipd set approved <id6> --by-human --message "approved for execution"
aw specs set <spec-path> --status approved --by-human --message "approved"
```

## Keeping metadata healthy

- **Use `aw` commands instead of hand-editing** `.aw/records/meta/<id6>.jsonl`, front-matter mirrors, or lifecycle directories.
- **Check integrity** with `aw check meta` (verifies mirrors, filenames, directories, and review rounds against the logs) and `aw check` (runs full record validation).
- **Repair mirror drift** with `aw meta repair <id6>` (dry-run preview; pass `--apply` to repair deterministic drift).
- **Rebuild the local cache** with `aw index rebuild` if needed (normally automatic; deleting `.aw/state/index.db` is always safe).
- **Commit changes** with `aw commit <plan-id6> -- <paths>` (or `aw commit --no-plan -m "<message>" -- <paths>`) to keep commits path-scoped in shared checkouts.
- **Upgrade an older repository** with `aw migrate metadata` (dry-run by default; pass `--apply` to convert pre-cutover bullet-block records to the log format).
- **Enable human-scannable artifact IDs (`id10`, `MNCuVCu-CuVCuMN`, opt-in)** with `aw migrate artifact-ids`. The command previews by default, checks repository prerequisites (current metadata schema, clean `.aw/` layout, dual-format reader readiness, writable `.aw/config/project.json`, main checkout, and free integration lock), and prints a state-bound `--preview-token`. Run `aw migrate artifact-ids --apply --preview-token <token>` to set `artifact_ids.issuance_mode` to `"id10"` without rewriting any legacy records or logs; if repository state changes after the preview, `--apply` refuses without modifying `.aw/config/project.json`. Bare `aw migrate` never enables `id10`. To revert future mints to six-character `id6` identifiers while keeping existing `id10` records readable and mnemonic set ID rules active, run `aw migrate artifact-ids --pause`.

## Where to read more

- `.aw/AGENT_QUICKSTART.md`: command-to-field reference for AI agents.
- `.aw/system/workflows/index.md`: full list of installed workflows and slash commands.
- `AGENTS.md`: repository agent instructions and execution contract.
- `docs/artifact-lifecycles.md`: complete lifecycle guide for every record type.
