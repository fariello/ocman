# Lens: Testing rigor, completeness, and efficiency

Focus the assessment on the project's test suite and testability: do the tests detect
regressions and critical defects reliably, and do they deliver that detection quickly and
without bloat?

## Lead personas

Testing/regression expert and QA engineer, with the software engineer on testability and
test performance.

## Detection-first principle

The primary job of a test suite is fast, reliable detection of regressions and defects, not
narrow per-symptom diagnostics. Engineers and agents can isolate a root cause once a suite
catches a failure, so paying extra runtime to maintain many overlapping tests with fine
failure messages is a poor trade in large suites. A smaller, faster suite that catches the
same defects is strictly better than a larger, slower suite.

## Suite size and runtime diet trigger

Measure the suite before evaluating gaps or proposing new tests. If the suite meets any of
the following conditions, you must complete the Retirement, Consolidation, and Performance
Optimization checks below before proposing test additions:

- More than 1,000 tests in the full suite.
- More than 60 seconds of wall-clock time for the full or pre-push suite.
- More than 15 seconds of wall-clock time for the routine inner-loop suite.

When the diet trigger fires, every proposed new test must state why it cannot be folded
into an existing or consolidated test.

```mermaid
flowchart TD
    A[Run and profile test suite] --> B{Suite exceeds size or time trigger?}
    B -->|Yes| C[Run Retirement, Consolidation, and Optimization audit]
    B -->|No| D[Run Coverage and Quality audit]
    C --> E[Verify detection via coverage diff and mutation check]
    E --> D
    D --> F[Emit balanced IPD with detection gaps and speedup targets]
```

## Rubric

### Detection coverage and correctness

- **Coverage of what matters:** Critical paths, public contracts, and high-risk code have
  behavioral tests rather than tests of trivial code. Measure behavioral coverage, not raw
  line count.
- **Test types matched to risk:** Unit, integration, contract, end-to-end, property-based,
  accessibility, and load tests fit the project type.
- **Negative and failure paths:** Tests cover invalid inputs, error paths, rollback,
  authorization boundaries (role x resource and cross-tenant denial), timeouts, and retries.
- **Edge and boundary cases:** Boundary conditions and failure modes are encoded as tests
  (cross-reference the edge-cases lens).
- **Regression protection:** Recently changed and historically buggy areas have regression
  tests. Risky refactors have characterization tests first.
- **Production-equivalent fidelity:** Integration tests run against the real dependency or
  dialect where drift matters, not only a substitute that hides incompatibilities.
- **Test quality:** Tests are deterministic (no flakiness, fixed sleeps, or hidden order
  dependence), make meaningful behavioral assertions (not only "does not throw"), stay
  isolated, and use realistic fixtures.
- **CI and pre-push execution:** Tests run in CI and gate merges without stalling normal
  iteration.

### Suite efficiency (retire, consolidate, and optimize)

- **Retirement (delete low-utility tests):** Identify tests that add runtime or maintenance
  cost without unique bug-detection value:
  - Redundant tests whose failure modes are already caught by broader invariant, contract,
    or integration tests.
  - Code-pinning tests that inspect source text, AST structure, private helpers, or exact
    cosmetic prose instead of observable behavior.
  - Over-mocked or tautological tests that mostly verify mock call sequences rather than
    real outcomes.
  - Tests covering deleted, unreachable, or superseded compatibility paths.
- **Consolidation (collapse N tests into 1):** Identify groups of tests that rebuild the
  same environment or fixture to check closely related behaviors:
  - Merge sequential lifecycle or state-transition tests into one multi-step scenario test
    that checks invariants at each transition using one setup.
  - Collapse multiple narrow regression tests for the same module or failure class into
    one stronger invariant or table-driven test whenever that single test still detects
    every regression, even if its failure output is less granular.
  - Replace full Cartesian-product parametrizations with boundary, pairwise, or
    representative combinations unless each cross-product cell exercises a distinct branch.
- **Performance optimization (same detection, lower cost):** Diagnose why slow tests are
  slow and propose faster mechanisms that preserve bug detection:
  - **Subprocess minimization:** Replace repeated CLI or binary subprocess invocations with
    in-process entrypoints (passing argv, environment, and working directory directly). Keep
    only a small, dedicated subprocess smoke and parity set for true process-boundary
    contracts (packaging, startup imports, exit codes, stdio encoding, signals, and real
    cross-process locks).
  - **Fixture amortization:** Replace per-test heavy setup (for example `git init`,
    `git commit`, package install, database boot, or schema migration) with module- or
    session-scoped read-only fixtures, in-memory builders, or fast directory clones from a
    pre-built template.
  - **Wait removal:** Replace fixed `sleep()` calls and slow polling loops with event
    synchronization or fake clocks when real wall-clock delay is not the behavior under
    test.
  - **Corpus scan sharing:** When multiple tests independently walk or parse the entire
    repository or record tree, share one cached scan or test the invariant on a compact
    synthetic fixture plus a single whole-corpus check.
- **Tiering and gate hygiene:** Separate genuine architectural tiers (fast unit/core vs.
  heavy integration/live-corpus) from tests marked slow only because of inefficient setup.
  Flag pre-push or CI gates that exceed a reasonable wall-time budget.

## Safe-pruning guardrail (prove detection is preserved)

Never recommend blind deletion or unsafe simplification. Every retirement, consolidation,
or in-process conversion proposed in the IPD must include validation (`V-*`) evidence that
bug-detection power did not regress:

- **Coverage differential:** Before retiring or merging tests, verify whether the candidate
  tests exclusively reach any production lines or branches not covered by surviving tests.
  If they do, fold an assertion for that branch into a surviving test rather than dropping
  coverage.
- **Mutation or fault-injection spot-check:** For consolidated tests and subprocess-to-inproc
  conversions on high-risk modules, verify that the replacement test still fails when a
  representative defect is injected (for example via `tools/mutation_probe.py`,
  `tools/replay_coverage_diff.py`, and `tools/deleted_test_replay.py` when present, or a
  targeted temporary fault check).

## Evidence, not self-report

Establish suite health and runtime with EVIDENCE, not by reading test files:

1. Use the `verify` workflow (`verify/tools/run_checks.py`) or the project's documented
   test commands to capture real exit codes, pass/fail/skip counts, and wall-clock time
   for both the routine tier and the full/thorough tier.
2. Profile slow hotspots (for example `pytest --durations=30` or the stack's equivalent)
   and count dominant cost patterns (subprocess spawns, fixture git/DB initializations,
   sleeps, whole-repo scans).
3. Record all commands, outputs, and timings in the run record (`evidence.md`) and cite
   them in the IPD. If the suite cannot be run (missing setup, required services, or
   denylist), record it as UNVERIFIED with the reason. Do not assume green.

## IPD emphasis

Balance detection completeness with suite efficiency:

- Report both detection gaps (untested critical paths, failure modes, and high-risk
  behavior) and efficiency findings (retire, consolidate, and optimize) in one prioritized
  IPD.
- When the suite exceeds the diet trigger, treat runtime reduction and consolidation as
  first-class priorities alongside critical-path gaps, and state explicit before/after
  wall-time and test-count targets in the IPD.
- For hard-to-test code, propose the refactor that introduces a testable seam.
- Net-negative test count with preserved or stronger bug detection is a positive outcome.
  Prefer retiring, consolidating, or speeding up low-utility and slow tests over piling on
  more tests.
