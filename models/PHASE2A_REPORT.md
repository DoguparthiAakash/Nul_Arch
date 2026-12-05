# Phase 2a final report

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

Date: 2026-12-05. Branch: `phase2a-models`.

This report covers the Phase 2a executable reference models authorized by DR-23.
It is not Phase 1 approval, not an approved Phase 2 baseline, and not evidence
of performance, power, energy, area, thermal, security, or Linux behavior.

## Stage results

| Stage | Scope | Commit | Gate evidence |
| --- | --- | --- | --- |
| 1 | Skeleton and common primitives | `eaaf66b` | 22 common tests pass |
| 2 | NUL-D v0.1 | `59317f2` | 113 tests pass (22 common + 91 NUL-D) |
| 3 | NUL-XE 1.0 | `51d1f0b` | 264 tests pass (22 common + 91 NUL-D + 151 NUL-XE) |
| 4 | Integration and fuzzing | `48a5026` | 291 tests pass (19 integration + 8 fuzz added) |
| 5 | NUL-P0/P1 cycle model | `e950b5f` | 352 tests pass; 288 sweep rows |
| 6 | Specification-defect pass | `9b2358e` | 354 tests pass; 19 findings |
| 7 | Quality gate | `d957c69` | 354 tests pass; `models/COVERAGE.md` |
| 8 | Documentation | this commit | Append-only records in four docs; this report |

All stages were green before the next stage began. No stage was skipped.

## Totals

| Measure | Result |
| --- | --- |
| Tests | 354 passing |
| Test modules | 6 |
| Test classes | 25 |
| Fuzz test methods | 8 |
| Fuzz iterations | 1,040 |
| Test runtime | 0.558 s (final verbose run) |
| NUL-P sweep | 288 rows = 72 configurations x 4 traces |
| Sweep runtime | about 0.51 s |
| Specification findings | 19 (6 High, 9 Medium, 4 Low) |
| Model gaps recorded | 77 (`GAP-1` … `GAP-77`) |
| Energy/power values | `0` everywhere |

The test count by module is 22 common, 91 NUL-D, 152 NUL-XE, 19 integration,
8 fuzz, and 62 NUL-P. The NUL-XE and NUL-P counts are each one higher than their
stage-entry counts because Stage 6 added one regression test to each.

Fuzz coverage is deterministic and seeded: descriptor round-trip (300
iterations), completion round-trip (200), mutated descriptors (120), mutated
graph headers (40), random supported descriptors (150), random DAGs against a
Python oracle (80), DAG replay (30), and random queue sequences (120).

## Top five specification findings

The full list is in [`SPEC_FINDINGS.md`](SPEC_FINDINGS.md). The five
highest-impact findings are:

1. **SF-1 (High): `BAD_CONFIG` has no completion status code.**
   `NUL_XE_SPEC.md` §4.3 requires `BAD_CONFIG` when `NO_COMPLETION` and
   `COMPLETION_IRQ` are both set, but the §6.1 completion enum has no
   `BAD_CONFIG`. It exists only as `ERROR_STATUS` bit 0. The model returns
   `BAD_LENGTH` because no conforming completion value exists (`GAP-53`).
2. **SF-2 (High): reserved-field behavior is ignore vs reject.**
   `NUL_XE_SPEC.md` §4.1 says readers ignore reserved fields, §10 says a
   non-zero reserved field returns `BAD_VERSION` in v1.0, and §12 assigns no
   status. The model follows §10 for reserved descriptor bits and bytes
   (`GAP-49`).
3. **SF-11 (High): a required fault code has no field.**
   `DATAFLOW_ARCHITECTURE.md` §6.2 requires a graph completion record with a
   fault code, but the 32-byte §6.1 record has no fault-code field. The model
   keeps the fault code in memory and writes only `error_node` (`GAP-22`).
4. **SF-12 (High): graph completion `status` has no numeric enum.**
   `DATAFLOW_ARCHITECTURE.md` §6.1 defines a 16-bit `status` without values;
   `NUL_XE_SPEC.md` §6.1 defines a different descriptor enum. The model reuses
   NUL-XE codes for graph completion (`GAP-18`, `GAP-57`).
5. **SF-18 (High): NUL-XE and NXD-1 disagree on the NXD-1 opcode subset.**
   `NUL_XE_SPEC.md` §4.4 names the NDP and NMT classes; `NXD1_SPEC.md` §8 gives
   the exact subset without NDP SIGNAL or NMT PREFETCH. The model now implements
   exactly `NXD1_SPEC.md` §8; both opcodes return `NOT_SUPPORTED` (`GAP-44`).

Also High: **SF-13**, the NUL-D node `precision` field has no enum and the
NUL-XE `precision` table has no INT32 code. The model maps `2` to s8 and `6` to
s32 (`GAP-39`).

## What was not done

- **No RTL, compiler, Linux port, floorplan, or GDSII.** These remain gated on
  Phase 1 approval and are outside Phase 2a.
- **No performance, power, energy, area, thermal, security, or Linux claim.**
  All energy and power fields are zero. The NUL-P sweep is a relative
  sensitivity exercise, not timing or efficiency evidence.
- **No Spike trace conversion.** `spike` is not installed (`GAP-69`); only
  synthetic traces are exercised.
- **No NUL-P load/store queue capacity or pipeline-depth model.** The model has
  width, ROB, issue width, functional-unit counts, and relative latencies only
  (`GAP-77`).
- **No NUL-P cache arrays, TLB, coherence, or predictor state.** The trace
  supplies miss and mispredict events (`GAP-63`, `GAP-64`).
- **No calibrated NUL-P/NUL-XE/NUL-D energy model.** Values are zero by design
  (`GAP-65`).
- **No NUL-XE dispatch aging observation.** `NUL_XE_SPEC.md` §8.3 specifies
  round-robin aging within a priority; the model has no descriptor service
  limit, so aging has no observable effect (`GAP-75`).
- **No NUL-D output-buffer accounting.** The token pool and edge buffer depth
  are modeled; the separate output-buffer capacity named in §4.1/§6.4 is not
  (`GAP-73`).
- **No window privileged/secure predicate or NUL-XE NSY BARRIER protocol.**
  The specifications do not define them; the model records deterministic
  choices (`GAP-70`, `GAP-72`).
- **No NXD-1 area/timing feasibility or baseline V0/V1 re-runs.** Verilator,
  Yosys, OpenROAD, and related tools are not installed.
- **The WSL `make` gate was not available in the final session.** The WSL
  service was stopped and disabled; `Start-Service WSLService` was denied. The
  same unittest and sweep commands were run with Windows Python 3.14.6. The
  Makefile targets are unchanged.
- **The 19 findings and 77 gaps remain open.** Phase 1 documents were not
  edited; resolution belongs to the specification owners.

## Exact reproduction commands

From the repository root, with `python3` and `make`:

```sh
git checkout phase2a-models
python3 -m unittest discover -s models -p "test_*.py" -v
python3 -m models.nulp.sweep
```

Equivalent Makefile gate:

```sh
make models-test
make models-sweep
```

On the current Windows host, where `python3` and the WSL service are not
available:

```powershell
python -m unittest discover -s models -p "test_*.py" -v
python -m models.nulp.sweep
```

Final suite output from this run:

```text
Ran 354 tests in 0.558s
OK
```

Expected sweep line:

```text
Wrote 288 rows to models/results/sweep.csv and SWEEP.md
```

No `git push`, tag, amend, reset, or clean is part of this reproduction.
