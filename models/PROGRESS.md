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
| 2. NUL-D v0.1 | NOT STARTED | |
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

Not started.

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
