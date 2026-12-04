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
| 3. NUL-XE 1.0 | NOT STARTED | |
| 4. Integration and fuzzing | NOT STARTED | |
| 5. NUL-P cycle model | NOT STARTED | |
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

Not started.

## Stage 4: integration and fuzzing

Not started.

## Stage 5: NUL-P cycle model

Not started.

## Stage 6: spec-defect pass

Not started.

## Stage 7: quality gate

Not started.

## Stage 8: documentation

Not started.
