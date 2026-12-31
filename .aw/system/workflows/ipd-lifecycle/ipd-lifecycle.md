# IPD lifecycle (authoritative execution and terminal-transition path)

Treat this file as the controlling instruction for BEGINNING execution of an approved IPD and for
performing its TERMINAL lifecycle transition. It is the single authoritative gate for both moments.
It exists because the repository has no other general execution/transition workflow: `verify-execution`
is POST-execution only (it cross-checks an already-executed plan and never gates pre-execution or
pre-transition). This workflow closes that gap (spec `.aw/records/specs/20260802-ipdstructlint-01-41tav-mey84-ipd-structure-and-linting.spec.md`, Sections 11 and 12.1).

The deterministic structural linter `aw ipd lint` is the gate at every checkpoint. It proves
STRUCTURE and STATE only; it never establishes semantic correctness, coverage, evidence
sufficiency, or truthful classification. Semantic judgment (did the work actually happen, is the
pasted evidence real) remains the executor's and reviewer's responsibility.

## Authoring tools and anti-forgery attestation contract

When authoring or executing an Implementation Plan Document (IPD), use the AW tools rather than
hand-numbering IDs or hand-placing checklists:

- Run `aw ipd scaffold` to create a conformant skeleton and metadata log with no review event.
- Run `aw ipd sync` to assign `E-*` and `V-*` IDs and generate matching validation skeletons.
- Run `aw ipd lint` to verify plan structure and lifecycle state deterministically.
- Consult this workflow, the plans tree README (`plans/README.md`), and `aw ipd --help` for the
  full structural contract (section order, execution and validation checklists, E/V bijection,
  states, metadata, and the lifecycle transaction).

NEVER WRITE ANOTHER ROLE'S ATTESTATION. Some metadata and checklist fields are outputs of a role
you are not performing, and hand-editing a metadata log or front-matter mirror forges the evidence
that gates read:

- **Review readiness:** `readiness` (`go`, `go-pending-approval`, `no-go`) is an output of
  `/aw-plan-review` recorded as a `review` event in the plan's metadata log by
  `aw meta log-review`. Never write `readiness` by hand while authoring; absence of a review event
  is the expected state and keeps gates fail-closed.
- **Metadata logs:** Never hand-edit `.aw/records/meta/<id6>.jsonl` (or the metadata log in a
  legacy layout) or its front-matter mirror. `aw check meta` and `aw ipd lint` fail closed on
  unattested or tampered metadata; repair metadata drift only via `aw meta repair <id6>`.
- **Approval, evidence, and execution state:** Never forge human approval (recorded only via
  `aw ipd set approved <id6> --by-human`), a `V-*` `Observed evidence` block you did not observe,
  or `Execution state: performed` for work you did not perform.

## Preconditions (before execution may start)

1. The controlling SPEC (if the plan implements one) is formally approved by the human maintainer.
2. The PLAN has status `approved` (inspected with `aw show <id6>`; human sign-off recorded via
   `aw ipd set approved <id6> --by-human`) or, for a low-complexity mechanical corrective,
   `auto-approved` per the repository's rules. Neither this workflow nor any agent may self-approve
   a plan it authored.
3. If either is missing, STOP and report; do not begin execution.

> Scope of `STOP and report` (additive clarification; execset Order 02): when a single IPD is run on
> its own, `STOP and report` means what it always has - halt and surface the situation to the human.
> When the same IPD runs as a CHILD under a Set coordinator (`aw ipd execute-set`), a child's `STOP
> and report` is CHILD-scoped: it returns control to the Set coordinator, which applies the exact
> two-condition stop rule (`hard_stop = needs_human AND no_robust_decision AND cannot_defer_subgraph
> AND cannot_defer_ipd`) after draining independent work, rather than terminating the whole Set. This
> is backward compatible: nothing changes for non-Set execution.

## Checkpoint 1: pre-execution gate

Run, on the plan file:

    aw ipd lint --phase pre-execution --agent <plan-file>

Proceed to execute ONLY when the process exits `0` AND the disposition is `conforming`.

### `aw ipd begin`: the durable, fail-closed start receipt

`aw ipd begin <plan> --actor <agent/model>` is the authoritative single-IPD execution entry. It runs
the `pre-execution` gate above and, on conformance, FREEZES the plan's requirements and `Scope-Paths`
and writes a LOCAL, gitignored receipt under `.aw/state/ipd-lifecycle/<id6>.receipt.json` binding
`{plan Id, plan content digest, frozen requirement/scope digest, base HEAD, actor/model, timestamp}`.
This is the durable proof - retained even after the fact - that the approved plan and its scope passed
the gate at a specific base HEAD, which Order 04's `aw ipd finalize` later requires.

It is fail-closed: a non-conforming lint (exit 1), an unrunnable lint / missing `--actor` /
an unversioned-or-ambiguous base HEAD / an uncommitted change to a path INSIDE the plan's frozen
`Scope-Paths` / unresolvable-or-ambiguous plan selector / interrupted write (exit 2) all
leave NO valid receipt and therefore NO execution authority. The baseline dirty-check is
Scope-Paths-scoped, not whole-tree: `begin` refuses only when the plan's OWN declared paths carry
uncommitted work; uncommitted work on DISJOINT paths is allowed (the same path-overlap rule that
governs receipt lifetime), so one agent can begin executing an IPD while other agents have unrelated
uncommitted changes elsewhere. The receipt is written atomically (an
interrupted write never leaves a partial receipt) and is resumable (a re-read returns the same
receipt). It PERSISTS across unrelated intervening commits on disjoint paths (HEAD movement alone does
not invalidate it, preserving a concurrent multi-agent workflow); it is invalidated only by a change
to the plan's own content digest or an intervening commit that touched a path inside the plan's
`Scope-Paths` (that path-overlap collision is enforced by `aw ipd finalize`, Order 04). It mutates no
tracked file and the receipt is never committed.

Fail-closed rules (identical at every checkpoint here):

- Exit `1` (a conformance error): a STRUCTURAL finding to repair; do NOT proceed. Fix the plan (or
  emit a corrective), re-run, and only then continue.
- Exit `2` (the linter could not run: invocation, parser, or internal failure): a HARD STOP. The
  tool being unable to run is never treated as a pass or a skip.
- A `quarantined` or `legacy/not evaluated` disposition is NOT `conforming` and does NOT authorize
  execution, even though the process exit is `0`.

## Execute

Execute the plan's `## Detailed Implementation Checklist (TODO)` items in dependency order. Mark an
`E-*` item `- [x]` with `Execution state: performed` ONLY after performing the action (that mark is
NOT validation). Then complete the `## Validation and cross-check` pass: for each `V-NN`, inspect
independently checkable evidence, fill `Observed evidence:`, and set `Result: pass` only when the
evidence supports the expected outcome. Commit the plan's PRODUCT changes path-scoped as you go
(never `git add -A`/`-a`; never push). The terminal lifecycle transition is NOT one of these
checklist items; it happens only at Checkpoint 2 below.

When an agent writes or revises plan text during execution (for example a re-scope or a new open
question), it follows `../technical-writing/technical-writing.md`; it never rewrites recorded evidence,
results, or recorded metadata log history (`aw show <id6> --history`) to improve their wording.

## Checkpoint 2: pre-transition gate

Completion gate: do not claim done or move a plan to `executed/` until
`aw ipd lint --phase pre-transition` reports `conforming` and every validation item (`V-*`) is
verified with concrete pasted evidence (real commands run and actual output pasted).

When every `E-*` is `performed`+checked and every `V-*` is `pass`+checked with nonempty observed
evidence, run:

    aw ipd lint --phase pre-transition --agent <plan-file>

Perform the terminal transaction below ONLY on exit `0` + `conforming`; otherwise apply the same
fail-closed rules (exit 1 = repair, exit 2 = hard stop).

### `aw ipd finalize`: the atomic terminal transaction

`aw ipd finalize <plan> --actor <agent/model> --message <summary> --apply` performs the entire
terminal transaction below as ONE scope-checked, evidenced command. It validates the matching
`aw ipd begin` receipt (refusing if absent or stale), runs `pre-transition` lint, then compares the
paths this execution changed SINCE the receipt's frozen base HEAD against the reviewed `Scope-Paths`:
it REFUSES (plan left unmoved) on any unexplained path outside `Scope-Paths` (the exact 65seb-xud22
signature: an extra `tests/test_empty_state_ux.py`), and computes+surfaces the in-scope
intervening-commit set as evidence (authorship-aware collision enforcement is the rollback order's
adversarial surface). On a clean in-scope precheck it appends the attributed `<agent/model>` transition
and finalize scope events to `.aw/records/meta/<id6>.jsonl` (never a generic actor), updates the
two-key front-matter `status` mirror to `executed`, moves the plan, updates the local metadata cache
(no generated INDEX files), creates the path-scoped lifecycle commit (the plan file and its metadata
log), runs `post-transition` lint, and reports the commit hash plus the captured
pre-execution/pre-transition/post-transition gate evidence.
Preview by default; `--apply` performs the transition. Exit 0 = finalized, 1 = refusal (gate/scope),
2 = cannot run. This is the ONLY supported terminal path; the manual ordered steps below are the
contract it implements.

No ungated bypass (Order 63mic-roq75): the raw `aw set executed <plan>` / `aw ipd set executed <plan>` (and
the `done` alias) no longer perform an ungated move - they TRANSPARENTLY DELEGATE into this gated
`aw ipd finalize` transaction (keyed on the artifact being a plan and the target being `executed`), so
`executed` is unreachable without the receipt, scope reconciliation, three gates, attributed history,
and lifecycle commit. They require an attributed `--actor <agent/model>`; a missing actor fails closed
naming the exact command (never a fabricated generic actor, never a bare dead-end). Plan RETIREMENT
(`superseded`/`not-executed`) uses `aw ipd set superseded <id6> --message "<reason>"` or
`aw ipd set not-executed <id6> --message "<reason>"` (finalize does not perform retirement), and every
non-plan artifact terminal transition (prompt/spec/backlog/release) plus every nonterminal plan
transition is unchanged. The post-transition attribution lint additionally rejects a generic
(`aw set`)/empty actor or empty summary on the newest terminal transition event, forward-only (the
existing executed tree is grandfathered via Order 74set-jog30's `Scope-Paths` cutoff).

Local commit gate (Order 58nug-wut16, defense-in-depth for the raw-commit path): Order 63mic-roq75's delegation
covers the CLI, but an agent that never touches the CLI can still hand-edit a plan's `status` mirror or
metadata log to `executed` (or `git mv` it into `executed/`) and `git commit` it raw, running no
finalize. A LOCAL `repo: local` pre-commit hook (`python3 -m agent_workflows ipd-executed-gate`,
installed into `.pre-commit-config.yaml` by `aw install`/`setup-repo`) inspects the staged diff and
metadata log and, for each PLAN transitioning to `executed`/`done` or moved into `executed/`, requires
matching finalize evidence in `.aw/state/` (the finalize transaction journal proving `aw ipd finalize`
performed THIS transition) or a valid orchestrator rollup-retirement append; absent evidence REFUSES
the commit naming `aw ipd finalize <plan>`. Honest limits: git hooks are LOCAL, not cloned by default,
and skippable with `--no-verify`, so this is PREVENTION, not an absolute gate; the deterministic
backstop is `aw check meta` and the `proclint` detector via `aw check`/`aw doctor`. There is
deliberately NO remote/CI enforcement. It does NOT fire on prompts (which share the `executed` token),
non-plan artifacts, nonterminal plan changes, or ordinary commits.

Untooled INTERMEDIATE status detector (proclint Order 14mem-zos95, the sibling of Order 58nug-wut16): the 58nug-wut16
gate covers the TERMINAL `->executed` commit, while intermediate transitions
(`draft`->`to-review`->`reviewed`->`approved`, where `approved` is a trust boundary) are guarded by the
commit-scoped detector (`check.status-untooled`) and `aw check meta`. Lifecycle status changes ONLY via
`aw set`/`aw ipd set`, which append an attributed `transition` event to `.aw/records/meta/<id6>.jsonl`
and update the `status` front-matter mirror; a hand-edited front-matter `status` produces mirror drift
and no matching tool-authored transition event. The commit-scoped detector compares the STAGED content
against HEAD and flags each plan whose status changed in this commit without a matching tool-authored
transition event, surfaced BOTH through `aw check`/`aw doctor` (over changed files - a fast no-op when
nothing is staged) AND, primarily, a LOCAL `repo: local` pre-commit hook (`python3 -m agent_workflows
ipd-status-untooled-gate`, installed into `.pre-commit-config.yaml` by `aw install`/`setup-repo`) that
refuses the commit naming `aw set <status> <id6>`. It is commit-scoped: only files changed in the commit
are examined (so historical records are NEVER scanned - no grandfathering), `executed/` records are
excluded (terminal; a move OUT of `executed/` is a staged change and IS checked), and status-less
types are excluded. Honest limits: `--no-verify` bypasses the hook; it is a safety net alongside
`aw check meta`, the `aw set` delegation, and the `ipdgates` gates. There is deliberately NO CI.

Recovery paths (no bypass MUST NOT mean no way forward): each stuck case has an honest, non-fabricating
recovery. (1) MISSING begin receipt: finalize refuses and points to running `aw ipd begin` (it does NOT
back-date a start that never happened); a genuinely pre-receipt/grandfathered plan records an honest
retroactive/advisory acknowledgment rather than a false "verified against a receipt". (2) A legitimate
mid-stream out-of-scope edit: light-touch - supply `--scope-reason <path>=<why>` (or widen `Scope-Paths`
and re-review) and proceed; the gate exists to make you NOTICE, not to force a rewrite. (3) Grandfathered
/ no `Scope-Paths`: the scope check is advisory-only, no lockout. finalize is a double-check gate ("did
you do what you said, and only that?"), NOT a correctness oracle: it cannot prove completeness or test
sufficiency - those remain the V-item evidence, a fresh-context verifier, and human review.

Two-way scope reconciliation (DECISIONS.md D141): rather than a bare refusal on any unforeseen edit,
finalize reconciles the scope delta in BOTH directions at this one unskippable step and RECORDS the
answers verbatim in the plan's metadata log events (`aw show <id6> --history`; it SURFACES + ATTRIBUTES
deviations; it does not judge their legitimacy). For each path this execution changed that is OUTSIDE the frozen `Scope-Paths`, a
short RECORDED REASON is required (reason given -> record + proceed; empty/missing -> do not finalize).
For each path DECLARED in `Scope-Paths` but NOT modified (the only check that catches MISSING work), a
one-word ACKNOWLEDGMENT is required (e.g. `not-needed`; acknowledge-and-proceed). On a TTY these are
collected in ONE batched prompt; headless (the normal agent context) they are supplied as repeatable
`--scope-reason <path>=<why>` and `--scope-ack <path>[=<note>]` flags. A headless run with a non-empty
delta and MISSING answers FAILS CLOSED (exit 1) naming each unanswered path and the exact
`aw ipd finalize ... --scope-reason/--scope-ack ...` re-invocation - it never hangs on a prompt and
never silently skips. A clean delta (nothing out-of-scope, nothing declared-but-unmodified) is a
frictionless no-op.

Crash-safe two-phase failure semantics (Order 72vir-voh28): the whole finalize transaction is wrapped in a
durable journal + exclusive writer lock under the gitignored `.aw/state/runtime/` tree (reusing the
`layout_migration.MigrationManager` pattern), with a two-phase boundary at the lifecycle commit. The
journal moves through phases `prepared` -> `mutating` -> `ready-to-commit` -> (`committed-incomplete` |
`complete`), with `unknown-outcome` as a fail-closed terminal-ambiguous state. BEFORE the commit, any
failed or interrupted step (log append, mirror update, move, staging) rolls back idempotently to the
pre-finalize plan and metadata log bytes/path and the exact prior Git-index entries for lifecycle-owned
paths, WITHOUT touching disjoint dirty or staged work. A
second finalizer for the same shared manifest fails with an actionable lock-owner/retry diagnostic; a
stale lock (dead PID) is reclaimed after consulting the journal. The commit boundary is classified by
OBSERVED repository state (the lifecycle commit's marker), never by whether the commit subprocess was
merely invoked: HEAD moved via our commit -> `committed-incomplete` until post-transition passes; HEAD
moved otherwise, or a corrupt/missing journal at a partial state -> `unknown-outcome` (fail closed,
never inferred success). A `committed-incomplete` transaction NEVER amends/resets or creates a second
lifecycle commit: re-running the SAME `aw ipd finalize <plan>` (the plan now lives in `executed/`)
resumes by re-running ONLY post-transition validation and marks the receipt + journal complete on
pass; a persistent failure stays `committed-incomplete` and requires a corrective follow-up IPD. Only a
`complete` transaction reports finalize success and consumes the begin receipt. On process restart, a
pre-commit journal is rolled back idempotently before a fresh attempt.

## The terminal transaction (post-gate; ordered, recoverable)

These ordered steps are what `aw ipd finalize` performs internally (see :105-107); they are documented here for understanding and recovery reasoning, not to be performed by hand:

1. Append the attributed `transition` (`-> executed`) and finalize scope events to `.aw/records/meta/<id6>.jsonl` (inspected with `aw show <id6> --history`).
2. Update the two-key front-matter `status` mirror to `executed` (retirements to `superseded` or `not-executed` use `aw ipd set`, not finalize).
3. `git mv` the file from `.aw/records/plans/pending/` to the matching terminal directory.
4. Create the path-scoped lifecycle commit (the plan file, its metadata log `.aw/records/meta/<id6>.jsonl`, and, if not already committed, its
   product changes; never `git add -A`; never push).
5. Run the post-transition check on the MOVED file:

       aw ipd lint --phase post-transition --agent <moved-plan-file>

6. Report the lifecycle commit identifier and any post-transition failure.

Recovery:

- BEFORE the lifecycle commit, any failure MUST leave the plan in its pre-transition directory and
  status with NO partial move; the state is recoverable by re-running after repair.
- AFTER the lifecycle commit, a failing `post-transition` check is reported as INCOMPLETE lifecycle
  finalization and repaired with a corrective follow-up IPD that cites it; it is NEVER reported as a
  successful transition and the completed commit is NOT rewritten.

## Bootstrap exception (narrow, temporary)

The only permitted exception to invoking `aw ipd lint` is the labeled bootstrap exception
(`machine preflight unavailable: bootstrap`), valid SOLELY while the implementation Set that creates
the linter is still creating it. Once `aw ipd lint` exists, the tool being unavailable is exit `2`
and fails closed; there is no permanent prose-only fallback.

## Shared checkout, commit recovery, and manual publish lock

Other agents and humans may work concurrently in the same checkout. Uncommitted changes and
untracked files you did not create are not yours: never revert, stage, commit, discard,
reformat, or clean up another party's work, even when it looks broken or unfinished. If a file
you must edit is changing under you and the two sets of changes cannot be safely combined, STOP
and report rather than overwriting.

### Tooled commits (`aw commit`) and failed raw-commit recovery

Commit through `aw commit`, not raw `git commit`. `aw commit` snapshots the Git index before
staging, stages only your explicit paths, commits only the intersection of those paths with what
it itself staged, and on any failure resets only its own paths so a co-worker's restored path
can never enter your commit. When a mutating pre-commit hook rewrites one of your own paths and
rejects, `aw commit` re-stages that path and retries once. If no form of `aw commit` fits your
case, state explicitly in your report what you ran and why, and verify the staged set as follows.

Before every raw commit, inspect the staged paths and unstage anything that is not yours:

```sh
git diff --cached --name-only    # every path here must be one you modified for this task
git restore --staged <path>      # unstage anything that is not yours, then commit
```

Path-scoping `git commit -- <paths>` is not sufficient on its own: it still commits whatever is
already staged for those paths, including a co-worker's edits to the same file. Scope the command
and verify the staged set. If you sweep someone else's work into your commit, their provenance
is lost and their tooling can no longer see its changes as pending; state so plainly in your
report if it happens.

Re-verify after every failed raw commit. When you run raw `git commit`, `pre-commit` stashes
unstaged changes and restores them when a hook rejects the commit, and that restore can leave
paths you never staged sitting in the index. A hook failure therefore invalidates any index
check you ran before it: re-run `git diff --cached --name-only` after every failed raw commit
attempt before retrying. A mutating hook (such as a whitespace or end-of-file fixer or a
formatter) also rewrites your file and rejects, so your retry must re-stage the rewritten path.
Never fix a polluted index with a bare `git reset` or `git stash`, which discards or unstages a
co-worker's work; unstage precisely, path by path, with `git restore --staged <path>`.

### Manual publish integration lock (`aw integration-lock`)

A driver in this checkout serializes its publishes to `main` behind a repository-scoped
integration lock so two drivers never merge at the same time. A manual merge without that lock
can race a live driver and discard completed validations or refuse a prepared fast-forward.

Before touching `main` by hand, inspect holder status and wrap the entire publish in the lock:

```sh
aw integration-lock --status                          # read-only check of current lock holder
aw integration-lock -- git merge --ff-only <branch>   # hold the lock across the whole publish
```

Wrap the whole publish, not only the merge, and re-read `main`'s tip inside the lock rather than
before acquiring it: a tip read while waiting is a stale read. When another party holds the
lock, `aw integration-lock` waits and names the holder, then exits 1 (with nothing merged)
rather than waiting forever.

This lock is a protocol, not an enforcement boundary. It binds every party that uses it, and it
cannot stop a raw `git merge` typed by someone who bypasses it. A merge-blocking Git hook is
deliberately not used here because it would be local-only, skippable, and would miss the fast-forward
happy path (which creates no commit). Publishing with `--ff-only` is a useful backstop because a
diverged tip refuses instead of merging, but `--ff-only` is not a substitute for holding the
lock because it is blind to a peer that advanced `main` in a way your branch can still
fast-forward over. Hold the lock and let `--ff-only` catch what the lock cannot.

## What this workflow is not

- It is not semantic review (`plan-review` before building) and it is not post-execution
  verification (`verify-execution` after building). It gates the BEGINNING of execution and the
  terminal transition, deterministically.
- It never approves a plan or a spec; human approval is a separate, prior step.
- It never creates or pushes a tag, GitHub Release, or registry upload.

## Set coordination contracts (additive; execset Order 03)

When a whole approved Set is run by the coordinator (`aw ipd execute-set`, over the compiled
execution manifest), the following contracts hold ON TOP OF this per-IPD lifecycle. They are additive
and change nothing for single-IPD execution.

- Scheduling: the coordinator composes the run engine's DAG/gate readiness and the concurrency
  analyzer's eligibility to run the maximal PROVABLY-safe wave; it never overrides the analyzer toward
  more concurrency, and every node reaches a recorded disposition (running/deferred/serialized/blocked)
  - none is silently ignored. Uncertain ownership serializes.
- Leases + isolation: every WRITE lane gets a REAL git worktree (under gitignored `.aw/worktrees/`), a
  fresh session, and a per-path EXCLUSIVE lease; a second lane cannot claim a path another lane owns.
  Workers never write coordinator-owned surfaces (`events.jsonl`, source IPDs, history, backlog,
  walkthroughs, the main worktree); the lease + worktree isolation fences them.
- Model roles: each lane is classified `coding | human_prose | mixed | verifier` and routed to an
  operator/host-configured model binding. A missing binding FAILS CLOSED (no silent default). The
  verifier lane is always a fresh context.
- Host launchers: a lane runs through ONE generic worker runner (argv + `shell=False`; bounded
  timeout + cancellation; a timed-out/cancelled worker is a FAILURE, never completion) plus thin
  per-host adapters. A launcher advertises a native host capability (subagents, model flags, resume,
  JSON, worktrees, permissions) ONLY with CURRENT positive probe evidence in the capability registry;
  otherwise it selects the documented safe external-process fallback or an explicit refusal. Captured
  worker output is redacted + leak-scanned before it enters the ledger, and a host exit 0 with no
  verified side effect can never finalize (the support matrix is generated from unexpired evidence,
  never aspirational capability).
- Decision handshake: a worker mutation is permitted only AFTER the coordinator durably records an
  authorization (write-ahead `decision_proposal -> coordinator record -> decision_authorized`); a
  consultation-preferred choice pauses as a proposal until the coordinator records its disposition.
- Integration + revalidation: returned path-scoped commits integrate in topological/IPD/lane order
  through the merge-and-revalidate gate, which reruns validation on the COMBINED HEAD (per-lane green
  never implies integrated green) and rejects on conflict/overlap/scope-violation/stale-base.
- Recovery + honesty: restart reconstructs lease/node state without replaying completed side effects
  (fail-closed on unknown outcomes); evidence bound to a pre-integration HEAD is invalidated before it
  can satisfy a terminal transition; deferred IPDs remain pending (never marked executed); a Set is
  `set_complete` only when every required child reached verified terminal lifecycle.
