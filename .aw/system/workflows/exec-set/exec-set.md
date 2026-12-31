# Exec Set (autonomous IPD Set execution)

Treat this file as a THIN entry point. The authoritative behavior lives in the deterministic runtime
(`aw ipd execute-set` and the Set coordinator), never in this prose. This workflow tells an agent or
human how to invoke that runtime, inspect it, answer a deferred question, and resume - without reading
the implementation.

`/aw-exec-set` runs every approved, runnable child of an IPD Set with maximal SAFE parallelism, routes
each lane to the right model role, integrates results deterministically, and asks a human only under
the exact two-part stop rule. Planning is mandatory inside execution; `--plan-only` inspects the
compiled plan without launching a worker.

## Invocation

    /aw-exec-set <set-id> [--plan-only]

or, explicitly (always available, in any agent):

    aw ipd execute-set <set-id> [--plan-only] [--resume <run-id>]

`--plan-only` compiles the Set into its execution manifest and prints the waves, serial fallbacks,
ownership, and model-role assignments; it launches no worker. `--resume <run-id>` reconstructs a
prior run's state and continues it without replaying completed side effects.

## What it does (authority stays in the runtime)

1. Compile the approved Set into a validated cross-IPD dependency graph and an immutable execution
   manifest (Order 01). Uncertain ownership serializes; an unapproved child is a deferred gate that
   blocks only its descendants.
2. Schedule the maximal provably-safe wave via the concurrency analyzer (Order 03); every node
   reaches a recorded disposition (running / deferred / serialized / blocked) - none is silently
   ignored.
3. Launch each write lane in an isolated git worktree with a fresh session and a per-path exclusive
   lease (Orders 03-04); a worker never writes coordinator-owned surfaces. A host capability is used
   only with current positive probe evidence, else a safe fallback or explicit refusal.
4. Record every autonomous decision, deferred question, and skip in the run ledger and durable
   projections (Order 02). A worker mutation is permitted only after the coordinator records an
   authorization.
5. Integrate returned path-scoped commits through the merge-and-revalidate gate; revalidate on the
   COMBINED HEAD (per-lane green never implies integrated green).
6. Stop the whole Set ONLY when `needs_human AND no_robust_decision AND cannot_defer_subgraph AND
   cannot_defer_ipd`, evaluated after draining independent work. A child's `STOP and report` returns
   control to the coordinator; it never terminates the Set (single-IPD execution is unchanged).

## Inspecting, answering, and resuming a run

- Run status:            `aw runs status <run-id>`
- Autonomous decisions:  `aw runs decisions <run-id>`
- Unresolved questions:  `aw runs questions <run-id>`
- Resume after an answer: `aw ipd execute-set --resume <run-id>`

An unresolved question is also promoted to an attention-visible blocked backlog item
(`Gate-Kind: decision`); answering it lets the run resume. Deferred work produces a PARTIAL result and
a durable walkthrough; a partial Set is NEVER reported complete.

## The final report

The report begins with completed / deferred / failed / remaining tables, lists the decisions and the
open questions, states whether combined-HEAD validation passed, and never calls a partial Set
complete. Treat any agent-authored "complete" as a claim that must agree with the ledger + lifecycle
state.

## Runner guarantees, orchestrator retirement, and unattended queues

Before warning a human about running plans unattended, consult `aw host capabilities` and
`aw oc run --help` rather than inferring runtime behavior from author-time notes inside plans.
Notes inside an IPD warning that files are high-contention or must not run concurrently are
guidance for a human or agent editing files by hand; they do not describe runner behavior.

WHAT THE RUNNER DOES FOR YOU, verifiable via `aw host capabilities` and `aw oc run --help`:
the runner sorts the queue with dependency depth as the first sort key (`queue_sort_key`,
`dependency_depth`), so a dependent plan never precedes its dependency. The runner re-checks
dependencies at dispatch time (not only when building the queue), and an unmet edge marks only
that item `dependency-blocked` and continues instead of failing the run. An orchestrator is not
agent-executed, and once every child of its Set has reached a TERMINAL status ON DISK
(`executed`, `superseded`, or `not-executed`), the runner retires it to `executed` in that same
run on supported hosts without spending an agent turn, so an Order-0 parent in the queue needs
no manual step. Each execute item runs in its own isolated git worktree by default
(`isolate_worktree`; opt out with `--no-isolate-worktree`), and its changes return through the
merge-and-revalidate gate, so two plans naming the same file are safe even in parallel.

WHAT RETIREMENT DELIBERATELY REFUSES:
Retirement is gated on EVERY child having reached a TERMINAL status (`executed`, `superseded`,
or `not-executed`) and on no non-terminal status qualifying. A deliberately retired `superseded`
or `not-executed` child ends its participation in the Set and is named by its actual disposition,
while an `executed:` dependency edge still requires `executed`. The runner refuses to retire an
orchestrator when any of these conditions hold, and names which condition it hit:
- the child table declares an unauthored row,
- the Set has zero children on disk,
- one or more children have not reached a terminal status (or failed to finish in this run), or
- the orchestrator's own lifecycle transition refuses.

A refusal leaves the orchestrator in `pending/` and does not fail the run. Report retirement
refusals to a human, because each requires a human act (authoring the missing child, running the
remaining children, or resolving the transition refusal).

### Orchestrator coverage gate

Orchestrator retirement skips the pre-transition E/V checkpoint on the premise that a parent
performs no work of its own. That premise fails when a parent carries work that no child covers.
Before any agent turn, lane worktree, or session starts, a run that may RETIRE an orchestrator
asks a MODEL once per orchestrator it could retire, and asks again immediately before retiring it
whether the parent carries work no child covers. When uncovered work exists, the run refuses
unattended (or prompts on a TTY).

- The refusal is durable and readable afterwards in `aw runs`, not only in scrollback.
- The refusal QUOTES each uncovered passage.
- When it fires, add a child plan that owns the quoted work and add its row to the parent's
  `## Child IPDs` table. Do NOT delete the parent's checklist or criteria to make the gate pass.
- Work that the orchestrator assigns by id6 or by an Order number present in its `## Child IPDs`
  table to a child in that table is covered and is not reported.
- The same check also gates `aw ipd set to-review|reviewed|approved` on an orchestrator and a
  backlog graduation handoff, so fix quoted passages before advancing status.
- `aw ipd coverage <id6>` records the coverage result in the orchestrator's metadata log
  (inspect with `aw show <id6>`) and re-checks only when text relevant to coverage changes, so
  ticking a checkbox does not trigger a re-probe.
- If the model host cannot be reached, the run proceeds with a loud warning and records the
  known hole rather than halting the run.
- A maintainer who accepts the risk may pass `--allow-uncovered-orchestrator-work '<why>'`,
  which requires a justification and records it.

### Advising on unattended queues

To answer "what can I run unattended?", report the plans whose status in `aw attention` or
`aw find plans --status approved` is `approved` and suggest `aw oc run all` (or a specific
setid). Raise only genuine blockers:
- a plan whose scope the human may not want executed yet,
- an item-dependency edge (shown by `aw show <id6>`) pointing to something that will never
  execute,
- a genuinely open `- Blocking: yes` question,
- a capability that `aw host capabilities` reports as refused for the action class,
- a refused orchestrator retirement with the reason the run recorded, or
- a run that the orchestrator coverage gate refused (or warned past), naming the orchestrator
  and stating that the parent carries work no child covers (the remedy is authoring the missing
  child, not treating the gate as broken).

Do NOT flag file overlap, queue order, or an Order-0 parent's placement in the queue as
unattended-run hazards: the runner handles all three.

## What this workflow is not

- It never approves a plan or a spec (human approval is a separate, prior step) and never launches a
  worker in `--plan-only` mode.
- It never pushes, tags, publishes, deploys, or releases; those remain separate, explicitly approved
  gates.
