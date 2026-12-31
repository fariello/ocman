# .aw/records/specs/

Design specifications and RFC-style documents. This is the `spec` workflow's home for detailed
proposals that are larger than an IPD and describe a design or contract before implementation.

**Before creating or editing a spec, read this README.** Create new specs with `aw specs new`
(named `YYYYMMDD-<id6>-01-<id6>-<slug>.spec.md`) and change status or metadata only through
`aw specs set`, `aw specs note`, and `aw describe` (never hand-name files or hand-edit
`.aw/records/meta/<id6>.jsonl` or YAML front matter). Legacy `YYYYMMDD-HHMM-NN-<slug>.spec.md`
names remain valid (grandfathered). When a spec cites repository code or documentation, use durable
anchors (`path::Symbol`, `path#Heading`, or `path` "text"; line numbers are hints only) and
verify citations with `aw check citations`.

Specs describe intended design and rationale. When a spec is implemented, the implementation plan
(IPD) and its walkthrough carry the execution record; the spec remains as the design reference.
