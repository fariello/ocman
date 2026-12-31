# .aw/records/prompt-library/

A historical/reference prompt library: standalone, copy-paste prompts kept as origin and reference
material. They are independent of the installable workflows under `.aw/system/workflows/`, which are the
canonical, maintained versions of these ideas.

**Before creating or editing a prompt in this directory, read this README.** Files here are
historical reference material and carry no metadata logs. Do not queue active prompts here: stage
operational prompts with `aw prompts new` under `.aw/records/prompts/`, or edit maintained workflows
under `.aw/system/workflows/`. When a reference prompt cites repository code or documentation, use
durable anchors (`path::Symbol`, `path#Heading`, or `path` "text"; line numbers are hints only)
and verify citations with `aw check citations`.

These files are historical reference: not stamped with the framework version, not updated in lockstep
with the workflows, and not the current spec. When a prompt has a maintained successor, prefer the
workflow; the prompt is retained to show provenance and for direct copy-paste use in a tool that has
no workflow installed. They keep their historical filenames (not the dated convention).
