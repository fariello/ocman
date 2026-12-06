# plans/superseded/

Implementation Plan Documents (IPDs) that were REPLACED by a better or subsequent plan -
kept for the record, not the live path.

To retire a plan here, run `aw ipd set superseded <id6> --message "<reason>; superseded by <id6>"`,
which records the transition and reason in `.aw/records/meta/<id6>.jsonl`, updates the `status`
mirror, and moves the file into this directory (preserving history). **Never silently delete** a
plan - the record of what we tried and why we changed course is valuable. Use `not-executed/`
instead if the plan was dropped with no replacement.
