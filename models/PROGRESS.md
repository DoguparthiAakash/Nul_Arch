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

## Stage status

| Stage | Status | Gate evidence |
| --- | --- | --- |
| 1. Recon and skeleton | COMPLETE | 22 common tests pass; `make models-test` runs |
| 2. NUL-D v0.1 | COMPLETE | 113 tests pass (22 common + 91 NUL-D) |
| 3. NUL-XE 1.0 | COMPLETE | 264 tests pass (22 common + 91 NUL-D + 151 NUL-XE) |
| 4. Integration and fuzzing | COMPLETE | 291 tests pass (22 common + 91 NUL-D + 151 NUL-XE + 19 integration + 8 fuzz) |
| 5. NUL-P cycle model | COMPLETE | 352 tests pass (22 common + 91 NUL-D + 151 NUL-XE + 19 integration + 8 fuzz + 61 NUL-P) |
| 6. Spec-defect pass | NOT STARTED | |
| 7. Quality gate | NOT STARTED | |
| 8. Documentation | NOT STARTED | |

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

Not started.

## Stage 7: quality gate

Not started.

## Stage 8: documentation

Not started.
