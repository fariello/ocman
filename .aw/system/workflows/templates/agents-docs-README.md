# .aw/records/

Durable reference documentation, research notes, and narrative execution walkthroughs.

**Read a tree's `README.md` before creating or editing any artifact in that tree.** Use the owning `aw` commands rather than hand-naming files or hand-editing metadata logs. When a technical document cites repository code or documentation, use durable anchors (`path::Symbol`, `path#Heading`, or `path` "text"; line numbers are hints only) and verify citations with `aw check citations`.

These are the STANDARD buckets. The list sets expectations; it does NOT limit what may live under `.aw/records/` (other durable-doc content is allowed):

- **`research/`** - durable research, surveys, or analysis that an agent relied on for design or architecture decisions.
- **`walkthroughs/`** - narrative walkthroughs documenting the execution, validation, and verification details of implemented plans.
- **`specs/`** - design specifications and RFC-style documents (the `spec` workflow's home).
- **`prompts/`** - a historical/reference prompt library, kept as origin material; not maintained in lockstep with the workflows and not the current spec.
- **`roadmaps/`** - forward-looking roadmap and consideration documents.

Buckets follow the standard naming convention: `YYYYMMDD-HHMM-NN-<slug>.md` (local time), except where a type has adopted the uniform artifact grammar `YYYYMMDD-<setid>-NN-<id6>-<slug>.<type>.md` (plans, specs, prompts, research, backlog). Walkthrough files end with `-walkthrough.md`. A prompt is named by `aw prompts new` in that uniform grammar (`.prompt.md`, with a minted `<id6>`); pre-cutover historical prompt filenames remain valid and are grandfathered.
