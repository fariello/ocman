# handoff

Session-continuity generator: capture this session's EPHEMERAL context (discussion, decisions and
their why, abandoned approaches, tacit preferences) into a resume document so a fresh session picks up
where this one left off. Session context is the core; the on-disk record is a thin supporting frame.
It writes a `prompt_kind: session-handoff` draft to the gitignored `.aw/records/prompts/untracked/` lane, applies a
sensitivity/privacy gate + `aw check-local-leaks`, and NEVER auto-commits - the human promotes it. Run
`/aw-handoff [focus]`, or from any agent: "read and execute `.aw/system/workflows/handoff/handoff.md`". See
`.aw/system/workflows/index.md` for the catalog and `/aw-whatnext` for the short next-action ordering.
