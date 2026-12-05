# Phase 2a progress

Evidence label: **Modeled** (Phase 2a, pre-approval, DR-23).

## Tool availability (2026-12-04)

| Tool | Result |
| --- | --- |
| `python3` (Windows) | NOT FOUND |
| `python` (Windows) | `C:\Python314\python.exe`, Python 3.14.6 |
| `python3` (WSL Debian) | `/usr/bin/python3`, Python 3.13.5 |
| `make` (Windows) | NOT FOUND |
| `make` (WSL Debian) | `/usr/bin/make` |
| `verilator` | NOT FOUND (Windows and WSL) |
| `spike` | NOT FOUND (Windows and WSL) |
| `git` | available |

`GAP-1`: the task names `python3`; the Windows host has only `python`, but WSL
Debian has `python3` and `make`. Tests are run in WSL with
`make models-test`, which uses `python3`; the Makefile also falls back to
`python` on a host without `python3`.

On 2026-12-05 the WSL service was stopped and disabled; `Start-Service
WSLService` was denied. Stage 6 therefore ran the equivalent unittest command
with Windows `python` 3.14.6. The Makefile gate is unchanged for hosts where WSL
or `python3` is available.

## Stage status

| Stage | Status | Gate evidence |
| --- | --- | --- |
| 1. Recon and skeleton | COMPLETE | 22 common tests pass; `make models-test` runs |
| 2. NUL-D v0.1 | COMPLETE | 113 tests pass (22 common + 91 NUL-D) |
| 3. NUL-XE 1.0 | COMPLETE | 264 tests pass (22 common + 91 NUL-D + 151 NUL-XE) |
| 4. Integration and fuzzing | COMPLETE | 291 tests pass (22 common + 91 NUL-D + 151 NUL-XE + 19 integration + 8 fuzz) |
| 5. NUL-P cycle model | COMPLETE | 352 tests pass (22 common + 91 NUL-D + 151 NUL-XE + 19 integration + 8 fuzz + 61 NUL-P) |
| 6. Spec-defect pass | COMPLETE | 354 tests pass; 19 findings in `models/SPEC_FINDINGS.md` |
| 7. Quality gate | COMPLETE | 354 tests pass; `models/COVERAGE.md`; no stubs or non-stdlib imports |
| 8. Documentation | COMPLETE | Append-only records in four docs; `models/PHASE2A_REPORT.md`; 354 tests pass |
| 9. Fuzz scale and invariants | COMPLETE | 361 tests pass; 20,000 seeded fuzz iterations in 12.8 s; three runs OK |
| 10. Spec revision proposal | COMPLETE | 6 High + 9 Medium findings proposed; no spec/model change; 361 tests pass |

## Stage 1: recon and skeleton

**Files created**

- `models/__init__.py`, `models/common/__init__.py`, `models/nuld/__init__.py`,
  `models/nulxe/__init__.py`, `models/nulp/__init__.py`, `models/tests/__init__.py`
- `models/common/nulcommon.py`
- `models/common/test_common.py`
- `models/README.md`
- `models/SPEC_GAPS.md`
- `models/PROGRESS.md`
- Makefile targets `models-test` and `models-sweep`
- `docs/DECISIONS.md` DR-23

**Test command**

```sh
wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"
```

**Last result**

`Ran 22 tests in 0.004s — OK` (window boundaries, overflow, zero-length,
permissions, disabled windows, alignment, memory region edges, CRC, serial
arithmetic).

**Open questions**

- None blocking. `GAP-1` records the interpreter name.

## Stage 2: NUL-D v0.1

**Status:** COMPLETE.

**Files created**

- `models/nuld/nuld_model.py` — binary header/node/edge/token/completion
  records, config-block parser, graph builder, admission, token-pool records,
  scheduler, memory hazards, faults, cancellation, tick model.
- `models/nuld/test_nuld.py` — 91 tests.

**Test command**

```sh
wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"
```

**Last result**

`Ran 113 tests in 0.024s — OK` (22 common + 91 NUL-D).

Coverage includes every header/table field boundary, checksum, limits, magic,
version, reserved bits, cycles, duplicate ids/edges, port bounds, unconnected
inputs, opcode/precision/engine rejection, config-block boundaries, declared
range overflow/window/permission/exclusive checks, all NXD-1 node opcodes,
INT8 wrap, INT8 MAC 32-bit accumulate, LOAD/STORE, DMA, BARRIER, FENCE, fan-out,
token-pool READY/CONSUMED records, priority/engine capacity, memory-hazard
serialization, poison propagation, fault cancellation, `ALLOW_PARTIAL`,
`ERROR_ABORT`, cancellation idempotence, completion-once, and the cycle guard.

**Model choices recorded**

- `GAP-21` … `GAP-40` added to `models/SPEC_GAPS.md`.
- `GAP-39` is a specification inconsistency: NUL-XE `precision` has no INT32
  code, while DATAFLOW requires INT32. The model uses `elem_type` values
  (`2=s8`, `6=s32`).
- `GAP-22`: the graph completion record has no fault-code field even though
  §6.2 requires one. Fault codes are kept in the model and the completion
  `error_node` is written; `reserved` remains zero.
- `GAP-23`: non-DMA nodes use engine class 2 (NUL-D PE), DMA uses 5. Control
  class 6 is rejected because NXD-1's engine mask is NUL-D + DMA only.

**Test changes during Stage 2**

- Corrected three test window constructions that passed a size where the
  `Window` API takes an absolute limit. The model was correct; the tests were
  wrong. No assertion was weakened.
- Restructured the token-pool lifecycle test to stop before the consumer
  dispatches so that a READY record can be observed. The original test raced
  the consumer and raised `IndexError`; the new test asserts both READY and
  CONSUMED records.

**Open questions**

- Multi-graph graph-age ordering is not exercised (`GAP-36`); Stage 4
  integration should run the NUL-XE queue with one graph at a time or add a
  global scheduler.
- NUL-D control registers (VERSION/CAPABILITIES/STATUS/counters) are not yet
  modeled; they are NXD-1 block registers, not graph-format fields.

## Stage 3: NUL-XE 1.0

**Status:** COMPLETE.

**Files created**

- `models/nulxe/nulxe_model.py` — 128-byte descriptor encode/decode, 32-byte
  completion records, graph-status and energy-snapshot records, 64 KiB register
  block, four contexts, SQ/CQ rings, validation, dispatch, NUL-D launch/cancel/
  query/signal, NMT copy/fill/prefetch/fence, NSY fence/barrier/event, NDB
  marker/timestamp, NPR energy query, interrupts, counters, timeout, and the
  deterministic virtual clock.
- `models/nulxe/test_nulxe.py` — 151 tests.

**Test command**

```sh
wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"
```

**Last result**

`Ran 264 tests in 0.056s — OK` (22 common + 91 NUL-D + 151 NUL-XE).

Coverage includes descriptor field round-trips and reserved bytes; global and
per-context register reset values, read-only behavior, privilege/debug access,
secure-context gating, window programming/alignment/limit/permissions, queue
setup and freeze rules; doorbell idempotence, ring full/wrap/head-tail
bookkeeping; every §12 validation step and precedence pair; all supported
descriptor classes; unsupported classes and opcodes returning `NOT_SUPPORTED`;
context isolation; duplicate/older sequence, descriptor-ID duplicates, missing
dependencies, cycles, and failed-dependency faults; NDP launch/query/cancel/
signal with NUL-D; graph completion records; `NO_COMPLETION` success and error
behavior; completion/error/threshold interrupts; CQ backpressure, drain, and
stalled state; timeout, error abort, and `CTRL.ABORT_ON_ERROR`; busy/idle/fault/
stalled status; counters; and `run_until_idle`.

**Model choices recorded**

- `GAP-41` … `GAP-60` added to `models/SPEC_GAPS.md`.
- `GAP-41`: `BAD_CONFIG` is a register error bit only; queue/window/CTRL
  programming errors do not emit a descriptor completion.
- `GAP-42`: a descriptor `context_id` that does not match the queue context
  returns `BAD_PERMISSION`.
- `GAP-43`: completion `engine_id` uses 0 = command processor, 2 = NUL-D,
  5 = DMA, matching the engine-mask bit positions.
- `GAP-45`: context 0, `PRIVILEGE=3`, or a non-zero `SEC_DOMAIN` is treated as a
  secure context.
- `GAP-47`: both ring sizes must equal `QUEUE_MAX_ENTRIES` (16 on NXD-1),
  windows must cover both rings, and the rings must not overlap.
- `GAP-48`: `CTRL.RESET_QUEUES` also resets `SEQUENCE` to `0xFFFF_FFFF`.

**Test changes during Stage 3**

- Fixed the test harness to write `CTRL` at offset 0 instead of using the
  `CTRL_*` bit constants as register offsets. The model was correct; the
  harness was wrong. No assertion was weakened.
- Corrected the NMT FILL expectation: `src0_addr` is a 64-bit pattern, so the
  test now uses `0x4141414141414141` to produce ten `A` bytes. The model was
  correct; the original test assumed a one-byte pattern.
- The model was fixed for three defects found by the new tests: an illegal
  queue reset while enabled could disable the context; retrying a CQ-full
  completion could enqueue it twice; and a dependent of an already-rejected
  descriptor could hang instead of faulting. Assertions were not weakened.
- Validation was reordered to follow §12 (version/length, class/opcode,
  context/graph, addresses, alignment/overflow, permissions, engine mask,
  dependencies/graph, queue slot, reserved bits).

**Open questions**

- NUL-D graph-age ordering across concurrently active graphs remains
  unexercised (`GAP-36`); Stage 4 should either serialize launches or add a
  global scheduler.
- `NDP QUERY`/`CANCEL` of an unknown graph is modeled as a zeroed status record
  and an idempotent success (`GAP-50`).
- The NUL-XE global interrupt aggregation and `CQ_CTRL` threshold layout are
  model conventions (`GAP-51`, `GAP-52`).

## Stage 4: integration and fuzzing

**Status:** COMPLETE.

**Files created**

- `models/tests/test_integration.py` — 19 end-to-end NUL-XE + NUL-D tests.
- `models/tests/test_fuzz.py` — 8 seeded fuzz tests.

**Test command**

```sh
wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"
```

**Last result**

`Ran 291 tests in 0.217s — OK` (22 common + 91 NUL-D + 151 NUL-XE +
19 integration + 8 fuzz).

**Integration coverage**

Queue/doorbell submissions through NUL-XE into NUL-D graph execution:
ADD graph sink value; DMA copy followed by a dependent graph load; graph store
visibility; graph DMA; two sequential graphs; two concurrent graphs in one
context; two contexts running independently; graph fault reported in both the
descriptor and graph completion records; launch/query/cancel while running;
`NO_COMPLETION` launch still writing the graph record; timeout and error-abort
graph cancellation; NMT fill followed by a graph load; dependency on a completed
launch; queue wrap with launches; NUL-D engine IDs; mixed copy/launch queue.

**Fuzz coverage (explicit seeds in every test)**

| Test | Seed | Cases |
| --- | ---: | ---: |
| Descriptor round-trip | `0x5EED0001` | 200 |
| Completion round-trip | `0x5EED0002` | 200 |
| Mutated descriptors through NUL-XE | `0x5EED0010` | 120 |
| Mutated graph headers through NUL-XE | `0x5EED0011` | 40 |
| Random supported descriptors | `0x5EED0020` | 150 |
| Random DAGs against a Python oracle | `0x5EED0030` | 80 |
| DAG determinism replay | `0x5EED0031` | 30 |
| Random submit/step/drain queue sequences | `0x5EED0040` | 120 |

Fuzz failures report the seed and iteration through `subTest`. Mutations are
checked to produce only defined completion statuses and never to raise an
unhandled exception. DAG fuzzing compares the sink token with an independent
Python evaluation of the same add/mul/relu/copy DAG and checks that replaying
the same seed produces an identical completion record.

**Model changes**

- `NulXe._drain_canceled` lets in-flight nodes reach a safe point after
  timeout, error abort, or `NDP CANCEL`, then writes the `CANCELED` graph
  completion. This follows `DATAFLOW_ARCHITECTURE` §6.3 steps 3-5; previously
  a timed-out graph could be dropped before its completion record was written.
- `GAP-36` updated: NUL-XE advances active graphs in launch order, so the older
  graph gets first use of shared NUL-D engine capacity each tick. NUL-D itself
  still has no global cross-graph scheduler.

**Test changes during Stage 4**

- The integration harness built `STORE -> SINK` edges. A NUL-D `STORE` has no
  output port, so admission correctly returned `BAD_LENGTH`. The harness was
  fixed; the model was not changed for this.
- Integration assertions read the live graph from the NUL-XE context instead of
  re-admitting the header. Re-admission creates a fresh graph with no consumed
  tokens, so the old assertions could not observe execution.
- `PREC_INT32` loads are four bytes wide in the model; the DMA-then-load and
  fill-then-load expectations now use the first four bytes. The previous
  expectations incorrectly assumed an eight-byte load.
- The fault test now expects `completed_nodes=2`: the two source nodes finish
  before the store faults on its declared range.
- No assertion was weakened; the model fix above was required by the spec.

**Open questions**

- Cross-graph scheduling is a coarse launch-order approximation (`GAP-36`); a
  future global scheduler may change relative progress but not the interface.
- `NDP QUERY`/`CANCEL` of an unknown graph remains the Stage 3 convention
  (`GAP-50`).

## Stage 5: NUL-P cycle model

**Status:** COMPLETE.

**Files created**

- `models/nulp/nulp_model.py` — line-oriented synthetic trace parser,
  P0/P1 configuration profiles, and a trace-driven out-of-order cycle model
  with in-order fetch/commit, register dependencies, per-class functional
  units, ROB capacity, load/store AGUs, load-miss latency, branch flush and
  fixed mispredict penalty, and fences.
- `models/nulp/sweep.py` — 72-configuration P0/P1 sweep over four synthetic
  traces; writes `models/results/sweep.csv` and `models/results/SWEEP.md`.
- `models/nulp/test_nulp.py` — 61 tests.
- `models/results/sweep.csv`, `models/results/SWEEP.md` — 288 sweep rows.

**Test command**

```sh
wsl -e sh -lc "cd /mnt/e/Nul_Arch && make models-test"
```

**Last result**

`Ran 352 tests in 0.232s — OK` (22 common + 91 NUL-D + 151 NUL-XE +
19 integration + 8 fuzz + 61 NUL-P).

**Coverage**

- Profiles: P0 and P1 defaults, copy isolation, unknown profile
  `NOT_SUPPORTED`, and rejection of zero/negative parameters.
- Trace parsing: comments, blanks, hex addresses, flags, duplicate/unknown
  fields, missing fields, malformed numbers, per-op field rules, and file
  loading.
- Execution: single ALU, width and ALU limits, dependency chains, MUL/FP
  latency, load and load-miss latency, store AGU, branch correct/mispredict
  flush and penalty, refetch termination, fence ordering, ROB-full stalls,
  determinism, IPC/retired/cycle invariants, zero energy/power, and the
  max-cycle guard.
- Sweep: file creation, CSV fields, zero energy/power columns, evidence label,
  and byte-for-byte determinism.

**Sweep result**

`make models-sweep` produced 288 rows (72 configurations × 4 traces). All
energy and power columns are `0`. The Markdown summary groups P0 and P1 cycle
ranges; the CSV has the full parameter set. These are relative model outputs,
not performance results.

**Model choices recorded**

- `GAP-61` … `GAP-69` added to `models/SPEC_GAPS.md`.
- `GAP-61`: the model defines a synthetic line-oriented trace format because
  trace transport/encoding is U-24.
- `GAP-62`: latencies are relative integer parameters; no frequency, timing,
  or voltage is emitted.
- `GAP-63`: `mispredict` is trace-supplied and consumed once per trace index.
- `GAP-64`: `miss` adds a fixed latency; no cache arrays or TLB are modeled.
- `GAP-65`: energy and power are always zero.
- `GAP-66`: P0/P1 use the lower-bound exploration points and expose sweeps.
- `GAP-69`: Spike is not installed; Spike trace conversion was skipped.

**Test changes during Stage 5**

- No assertion was weakened. The first run was green after the initial test
  file was written.
- The `models-sweep` Makefile recipe was changed from a script path to
  `python3 -m models.nulp.sweep` so package imports work from the repository
  root. `models-test` is unchanged.

**Open questions**

- Spike trace conversion is not done (`GAP-69`); synthetic traces only.
- No cache, TLB, coherence, predictor-state, or energy model exists
  (`GAP-63`…`GAP-65`).
- Distributed schedulers and wakeup/select are simplified to a single
  age-ordered ready list (`GAP-68`).

## Stage 6: spec-defect pass

**Status:** COMPLETE.

**Files changed**

- `models/SPEC_FINDINGS.md` — new review report with 19 findings: 6 High,
  9 Medium, 4 Low. No Phase 1 document was edited.
- `models/nulxe/nulxe_model.py` — dependencies require completion; reserved
  descriptor fields return `BAD_VERSION`; the NXD-1 opcode set is exactly
  `NXD1_SPEC` §8.
- `models/nulxe/test_nulxe.py` — completion-wait regression test; reserved-field
  and NXD-1-subset expectations updated.
- `models/nulp/nulp_model.py` — a fence now waits for an older memory operation
  that has not issued yet.
- `models/nulp/test_nulp.py` — issue-order regression test for the fence fix.
- `models/tests/test_fuzz.py` — random supported descriptors no longer emit
  NDP SIGNAL or NMT PREFETCH.
- `models/SPEC_GAPS.md` — corrected `GAP-15`, `GAP-16`, `GAP-44`, `GAP-49`,
  `GAP-53`; added `GAP-70` … `GAP-77`.

**Test command**

The WSL service was stopped and disabled in this session, and
`Start-Service WSLService` was denied. The Windows host does not have
`python3` or `make`, so the equivalent command was run directly:

```sh
cmd /c "python -m unittest discover -s models -p ""test_*.py"" -v"
```

`models-test` and `models-sweep` remain the intended WSL/`python3` gate and were
not changed.

**Last result**

`Ran 354 tests in 0.419s — OK`.

**Model corrections**

1. **Dependency completion.** `NulXe._dependencies_ready` tested only
   `DescriptorState.status == OK`, so a dependency that had been accepted but
   not completed counted as satisfied. A high-priority dependent could execute
   before a slow `NDP LAUNCH` finished. It now requires
   `DescriptorState.completed` first, per `NUL_XE_SPEC` §4.7.
   Regression: `test_dependency_waits_for_completion`; the dependent is an
   `NMT FILL` and the test checks that its destination bytes are unchanged
   after the first step. The test fails on the old code.
2. **Reserved descriptor fields.** §4.1 says readers ignore reserved fields,
   §10 says a non-zero reserved field returns `BAD_VERSION` in v1.0, and §12
   assigns no status. The model now follows §10 for reserved flag bits and
   reserved bytes `0x66`-`0x67`/`0x7F`. Non-reserved enum range errors remain
   `BAD_LENGTH`.
3. **NXD-1 opcode subset.** `NUL_XE_SPEC` §4.4 names the NDP and NMT classes,
   while `NXD1_SPEC` §8 gives the exact NXD-1 subset without NDP SIGNAL or NMT
   PREFETCH. The model now implements exactly `NXD1_SPEC` §8; both opcodes
   return `NOT_SUPPORTED`.
4. **NUL-P fence readiness.** `_fence_ready` rejected only an older memory
   operation whose `done_cycle` was later than the current cycle. An operation
   that had not issued (`done_cycle < 0`) did not block the fence. It now does.
   Regression: `test_fence_does_not_issue_before_blocked_load`, which records
   issue cycles and checks `fence_issue >= load_done`. The test fails on the old
   code.

**Findings summary**

The full report is `models/SPEC_FINDINGS.md`. The highest-impact findings are:

- `SF-1`: §4.3 requires `BAD_CONFIG` for a conflicting completion-flag pair,
  but §6.1 has no `BAD_CONFIG` completion status.
- `SF-2`: reserved fields are both ignored (§4.1) and rejected with
  `BAD_VERSION` (§10); §12 gives no status.
- `SF-11`: §6.2 requires a fault code in the graph completion record, but the
  §6.1 record has no fault-code field.
- `SF-12`: the graph completion `status` field has no numeric enum.
- `SF-13`: the NUL-D node `precision` field has no enum and the NUL-XE table has
  no INT32 code.
- `SF-18`: `NUL_XE_SPEC` §4.4 and `NXD1_SPEC` §8 describe different NXD-1
  opcode subsets.
- `SF-19`: forward dependency references have no stated disposition.

**Test changes during Stage 6**

- `test_reserved_flag_bits_rejected`, `test_reserved_descriptor_byte_66_rejected`,
  and `test_reserved_descriptor_byte_7f_rejected` now expect `BAD_VERSION`
  instead of `BAD_LENGTH`, following the explicit §10 rule.
- `test_ndp_signal_records_event` became `test_ndp_signal_not_supported`;
  `test_nmt_prefetch_completes_without_memory_change` became
  `test_nmt_prefetch_not_supported`. Both now expect `NOT_SUPPORTED`, matching
  `NXD1_SPEC` §8. The fuzz generator emits only the exact subset.
- Two regression tests were added:
  `test_dependency_waits_for_completion` and
  `test_fence_does_not_issue_before_blocked_load`.
- No assertion was weakened. Each changed expectation follows a normative
  statement that the earlier model misread.

**Open questions**

- The finding report records defects; it does not change Phase 1. All 19
  findings remain open until the specification owners resolve them.
- NUL-XE round-robin aging is not observable because the model has no
  descriptor-level service limit (`GAP-75`).
- NUL-P has no load/store queue capacity or pipeline-depth parameter
  (`GAP-77`); it cannot show LSQ-full or pipeline-depth sensitivity.
- Spike trace conversion remains unavailable (`GAP-69`).

## Stage 7: quality gate

**Status:** COMPLETE.

**Files created**

- `models/COVERAGE.md` — requirement-to-test map for common primitives, NUL-D,
  NUL-XE, integration, fuzzing, and NUL-P; test inventory; quality checks;
  deliberate exclusions; reproduction commands.

**Test command**

WSL remained unavailable, so the equivalent Windows command was used:

```sh
cmd /c "python -m unittest discover -s models -p ""test_*.py"" -v"
```

**Last result**

`Ran 354 tests in 0.523s — OK`. A second run without `-v` also passed:
`Ran 354 tests in 0.503s — OK`.

**Quality checks**

| Check | Result |
| --- | --- |
| Full suite twice | 354 tests, OK both runs |
| Python compile | all changed model/test files compile |
| Stdlib only | AST scan found no third-party imports |
| No stubs | no bare `pass`, `TODO`, `FIXME`, or `NotImplemented` |
| NUL-P sweep | 288 rows; every `energy_uJ` and `average_power_mW` value is `0` |
| Phase 1 documents | no changes in `docs/architecture/` or `docs/specifications/` since `3c0f475` |
| Tracked model artifacts | no `__pycache__`, `.pyc`, or `models/build/` files tracked |
| Makefile | `models-test` and `models-sweep` present; existing targets unchanged |
| Determinism | seeded fuzz tests and `test_sweep_is_deterministic` pass |

No model or test change was needed during Stage 7. The pre-existing tracked
`__pycache__` files under `Nul_Cpu/` are outside the Phase 2a models and were not
touched.

**Open questions**

- The coverage map names the model limits that remain: NUL-P load/store queues
  and pipeline depth (`GAP-77`), NUL-XE dispatch aging (`GAP-75`), output-buffer
  accounting (`GAP-73`), and Spike trace conversion (`GAP-69`).
- No performance, power, energy, area, thermal, security, or Linux claim is
  made.

## Stage 8: documentation

**Status:** COMPLETE.

**Files changed**

- `docs/DECISIONS.md` — appended a Phase 2a status record under DR-23.
- `docs/STATUS.md` — appended the pre-approval model status.
- `docs/TODO.md` — appended Phase 2a follow-ups.
- `docs/ROADMAP.md` — appended the Phase 2a checkpoint.
- `models/PHASE2A_REPORT.md` — final stage table, totals, top findings, limits,
  and reproduction commands.

Only append operations were used on the four `docs/` files. No
`docs/architecture/` or `docs/specifications/` file was edited.

**Test command**

```sh
cmd /c "python -m unittest discover -s models -p ""test_*.py"" -v"
```

**Last result**

`Ran 354 tests in 0.558s — OK`.

**Final state**

- Branch `phase2a-models`; stages 1-8 complete.
- 354 tests, 8 seeded fuzz methods (1,040 iterations), 288 sweep rows.
- Energy and power fields are zero.
- 19 specification findings and 77 gaps remain open for their owners.
- No performance, power, energy, area, thermal, security, or Linux claim is
  made.

## Stage 9: fuzz scale and invariants

**Status:** COMPLETE.

**Files changed**

- `models/tests/test_fuzz.py` — fixed budget of 20,000 seeded cases across 12
  iteration-based methods; new memory-window, CQ-overwrite, completion-once,
  queue-wrap, and budget tests.
- `models/common/nulcommon.py` — optional `Memory.access_observer` pre-access
  hook; it can reject an access before storage changes. Default behavior is
  unchanged when no observer is installed.
- `models/common/test_common.py` — observer coverage and fail-before-write test.
- `Makefile` — added `models-test-win`; existing targets unchanged.
- `models/README.md` — exact Windows command, WSL error, and `models-test-win`
  note.

**Test command**

WSL could not be started:

```text
wsl --status -> Wsl/0x80070422
Get-Service WSLService -> Stopped, StartType Disabled
Start-Service WSLService -> cannot open WSLService service
```

The gate used Windows `python` 3.14.6:

```sh
cmd /c "python -m unittest discover -s models -p ""test_*.py"" -v"
```

**Last result**

`Ran 361 tests in 12.391s — OK` and `fuzz iterations=20000`.
The fuzz module alone: `Ran 13 tests in 12.778s — OK`.

Three consecutive full-suite runs:

```text
run 1 : Ran 361 tests in 12.012s | OK | fuzz iterations=20000 | wall=12.402s
run 2 : Ran 361 tests in 13.343s | OK | fuzz iterations=20000 | wall=13.727s
run 3 : Ran 361 tests in 13.201s | OK | fuzz iterations=20000 | wall=13.593s
```

**Fuzz budget**

| Area | Cases |
| --- | ---: |
| Descriptor round-trip | 2,000 |
| Completion round-trip | 2,000 |
| Mutated descriptor through NUL-XE | 2,000 |
| Mutated graph header through NUL-XE | 2,000 |
| Random supported descriptor | 3,000 |
| Random DAG vs Python oracle | 2,000 |
| DAG determinism replay | 1,000 |
| Random submit/step/drain | 2,000 |
| Memory window invariant | 1,500 |
| CQ overwrite invariant | 1,000 |
| Completion-once/inflight-drain invariant | 1,000 |
| 2^32 queue/sequence wrap invariant | 500 |
| **Total** | **20,000** |

The earlier Stage 8 note said "1,040 iterations"; the actual pre-Stage 9 sum was
940. The new fixed budget is asserted by `FuzzBudgetTests` so the count cannot
drift silently.

**New invariants**

- `MemoryWindowFuzzTests` installs `Memory.access_observer` and aborts on any
  read/write outside the context's enabled windows. The test exercises NDB
  marker/timestamp, NMT copy/fill, NSY event signal, NDP query, and NDP launch.
- `CqOverwriteFuzzTests` aborts on a completion write that is not exactly the
  next free CQ slot or that occurs when the CQ is full.
- `CompletionInvariantFuzzTests` checks exactly one record for each accepted
  descriptor without `NO_COMPLETION`, no record for suppressed success, and
  `INFLIGHT_COUNT == 0` after drain.
- `QueueWrapFuzzTests` starts SQ/CQ indices at `0xFFFF_FFFC`, submits 4-8
  descriptors, and checks `0xFFFF_FFFF -> 0` sequence/ring wrap, header/tail
  equality, and zero in-flight count.
- Three-digit and `2^32` arithmetic use explicit masks; there are no timing or
  performance assertions.

**Test changes**

- Existing fuzz iteration counts were increased to the fixed budget; no case
  generator or assertion was removed or weakened.
- Two common tests and five fuzz tests were added.
- No model RTL, spec, or architecture file was changed.

**Open questions**

- WSL remains disabled on this host; the Windows command and
  `models-test-win` target are now documented.
- The 20,000-case gate is about 12-13 s on this host, below the 120 s limit.
- The memory-window invariant is exercised with one programmed context per
  system; cross-context access attribution remains a test-harness limitation,
  not a model guarantee.

## Stage 10: specification revision proposal

**Status:** COMPLETE. Proposal only; no specification, architecture, model, or
test change.

**Deliverable**

- `docs/reports/SPEC_REVISION_PROPOSAL.md` — exact current text, replacement
  text, rationale, and model/test impact for every High and Medium finding. It
  also contains a disposition summary and the approval gate.

**Coverage**

| Severity | Findings | Proposed |
| --- | --- | ---: |
| High | SF-1, SF-2, SF-11, SF-12, SF-13, SF-18 | 6 |
| Medium | SF-3, SF-4, SF-5, SF-6, SF-10, SF-14, SF-15, SF-16, SF-19 | 9 |
| Low | SF-7, SF-8, SF-9, SF-17 | appendix only |

The 15 proposal sections are `## SF-1` through `## SF-19`, excluding the four
Low findings. Every section has a document/section reference, a quoted current
text block, replacement text, a design rationale, and a model/test impact.

**Correction recorded in the proposal**

- `models/SPEC_FINDINGS.md` SF-10 summary says the model completes `NSY
  BARRIER` immediately. The model actually queues arrivals and releases all
  waiters when `dim1` is reached (`NulXe._barrier_arrive`). The proposal records
  the correction; the findings file is unchanged because Stage 10 is
  proposal-only.

**Verification**

- Every quoted current-text block was compared with
  `docs/specifications/NUL_XE_SPEC.md`, `docs/architecture/NXD1_SPEC.md`, and
  `docs/architecture/DATAFLOW_ARCHITECTURE.md` at this commit.
- `git diff --stat` for the stage contains only
  `docs/reports/SPEC_REVISION_PROPOSAL.md` and this progress file.
- `git diff 3c0f475 -- docs/architecture docs/specifications` is empty: no
  Phase 1 document was edited.
- Full suite: `Ran 361 tests — OK`.

**Approval gate**

AWAITING OWNER APPROVAL: spec revision

Implementation of any proposal item is blocked until the owner writes exactly
`APPROVED: spec revision` in this file. Until then the proposal is review input
only; the models remain at their Stage 9 behavior.

**Environment note**

- The shared checkout `E:/Nul_Arch` took ownership of branch `phase2a-models`
  during this stage. This worktree continues the same history from `7a4d505` on
  local branch `phase2a-models-local`; no commits were lost and no other
  process's files were staged.
