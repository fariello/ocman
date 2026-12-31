# setup-repo

Guided, idempotent, drift-aware repo setup and conformance check: detect state, classify
each area (conformant, partial, missing, or outdated), then ask before each change to
install tools, add secret scanning, establish the plan/IPD lifecycle, clean up installed
documentation parity drift, and add hygiene files. Run `/aw-setup-repo`, run
`/aw-setup-repo docs` for targeted installed documentation parity cleanup (backed by
`aw doctor --json` and `aw docs cleanup`, without clearing `.aw/setup-repo-needed.md`), or
from any agent: "read and execute `.aw/system/workflows/setup-repo/setup-repo.md`". Safe
to re-run; leaves changes for git diff review and never commits or pushes unless asked.

## Subdirectories

- `tools/` - deterministic helpers the wizard orchestrates: `setup_tools.py`
  (detect/install dev tools) and `normalize_plan_names.py` (check/normalize plan
  filenames).
