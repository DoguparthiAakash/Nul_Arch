# NUL-X Phase 2a models

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

These are executable Python reference models built from the Phase 1
specifications. They are not RTL, not calibrated, and not evidence of
performance, power, area, thermal, or security properties.

**Nothing in this directory is a performance, power, area, thermal, or security
result.**

## Run

From the repository root:

```sh
python -m unittest discover -s models -p "test_*.py" -v
```

or:

```sh
make models-test
```

The Makefile uses `python3` when available and falls back to `python`. On this
Windows host only `python` 3.14.6 is installed; `python3`, Verilator, and Spike
are not present. WSL is installed but `WSLService` is stopped and disabled:

```text
Wsl/0x80070422: The service cannot be started, either because it is disabled
or because it has no enabled devices associated with it.
```

The exact Windows command used for the gate is:

```powershell
python -m unittest discover -s models -p "test_*.py" -v
```

A `models-test-win` Makefile target is provided for a Windows host that has
`make` but not WSL or `python3`:

```sh
make models-test-win
```

The NUL-P sweep is:

```sh
make models-sweep
```

It writes `models/results/SWEEP.md` and `models/results/sweep.csv`.

## Layout

| Path | Purpose |
| --- | --- |
| `common/nulcommon.py` | Status codes, NXD-1 memory, windows, helpers |
| `nuld/nuld_model.py` | NUL-D v0.1 graph admission, scheduling, memory hazards |
| `nulxe/nulxe_model.py` | NUL-XE 1.0 descriptor, queue, register, completion model |
| `tests/test_integration.py` | End-to-end NUL-XE + NUL-D flows |
| `tests/test_fuzz.py` | Seeded descriptor/graph fuzzing and invariants |
| `nulp/nulp_model.py` | Trace-driven out-of-order cycle model |
| `nulp/sweep.py` | NUL-P0/P1 parameter sweeps |
| `PROGRESS.md` | Resume state and stage evidence |
| `SPEC_GAPS.md` | GAP-n log for unspecified or ambiguous behavior |
| `SPEC_FINDINGS.md` | Spec-defect review |
| `COVERAGE.md` | Requirement-to-test map |
| `PHASE2A_REPORT.md` | Final Phase 2a report |

## Limits and assumptions

- Synthetic traces only; no real workload or hardware calibration.
- Latencies are relative model parameters, not timing, frequency, or power
  claims.
- No cache arrays or branch-predictor state are modeled; the NUL-P model uses
  trace-declared dependencies and latency parameters.
- Energy and power fields report **0** unless a calibrated model exists. No
  fabricated energy value is emitted.
- NXD-1 memory map only. The product map is out of scope.
- No NUL-XE instruction encodings are defined or modeled.
- The Phase 1 documents are read-only inputs. Gaps are logged in
  `SPEC_GAPS.md`, not fixed by editing the specification.

## Evidence boundaries

- Simulation cycles are not timing.
- A model is not an implementation.
- A passing test is not silicon validation.
- NXD-1 is a demonstrator, not a product SoC.
