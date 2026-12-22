# NUL / NUL-X

NUL is an independent processor architecture project. The repository currently
contains the working **NUL CISC V0** and **NUL Hybrid V1** RTL prototypes, plus
the Phase 0 **NUL-X** architecture specification.

## NXD-0 prototype: architecture by layer

Start at [docs/architecture/layers/README.md](docs/architecture/layers/README.md)
(L0 program context down to L5 transistor level, with diagrams). Code is in
`rtl/`, `prototype/` and `circuits/`; `prototype/build_all.sh` rebuilds and
re-checks it.

## Current status

| Item | Status |
| --- | --- |
| NUL CISC V0 ISA and core | Implemented; directed tests pass |
| NUL Hybrid V1 core | Implemented; directed tests pass |
| V0 QEMU model | Implemented; smoke tests pass |
| NUL-X architecture specification | Written; no RTL or model |
| NUL-Q quantum extension (spec + JS reference simulator) | Implemented (statevector simulator, opcode 0x3E); no RTL; no quantum-speedup or silicon claims |
| JavaScript CPU + NUL-OS web demo | Implemented in `js/`; assembler bit-exact with the V0 Python reference; 30-check test suite passes |
| Synthesizable chip top | Not implemented (NXD-1); NXD-0 prototype slice exists, see below |
| NXD-0 prototype (RV-lite core + ROM + RAM) | RTL verified in simulation, gate-level and formal equivalence checked, synthesized to SKY130; core routed through OpenLane in CI with DRC/LVS clean (tool-reported), see NXD0_PROTOTYPE.md section 6; not fabricated |
| GDSII, package, board, silicon | Not implemented |
| Compiler, Linux, SDK | Not implemented |

There is no fabricated NUL chip, no advanced-node layout, and no measured
silicon performance. Legacy Glacier product pages, die renderings, and
conceptual RTL in the repository are historical artifacts, not product
evidence.

## Quick start

Run the functional baseline from WSL:

```sh
wsl -e bash -lc 'cd /mnt/e/Nul_Arch && make lint lint-v1 test-all compare'
wsl -e bash -lc 'cd /mnt/e/Nul_Arch && make qemu-test'
```

Run the JavaScript model (Node):

```sh
node test_nulcpu_js.js
```

Verilator is not installed system-wide. The Makefile checks
`~/.local/codex-tools/verilator/usr/bin/verilator` first. See
[docs/NUL_BASELINE.md](docs/NUL_BASELINE.md) for the extraction command and
expected results.

## Documentation map

- [docs/STATUS.md](docs/STATUS.md) - current program status and known gaps.
- [docs/NUL_V1_AUDIT.md](docs/NUL_V1_AUDIT.md) - Phase 0 audit and reusable
  components.
- [docs/NUL_BASELINE.md](docs/NUL_BASELINE.md) - reproducible V0/V1 baseline.
- [docs/EXISTING_ARCHITECTURE.md](docs/EXISTING_ARCHITECTURE.md) - implemented
  V0/V1 architecture.
- [docs/NUL_ISA_V0.md](docs/NUL_ISA_V0.md) - V0 instruction set.
- [docs/NUL_ISA_V1.md](docs/NUL_ISA_V1.md) - V1 instruction set and verification.
- [docs/NUL_X_SPEC.md](docs/NUL_X_SPEC.md) - NUL-X architecture specification.
- [docs/NUL_Q_SPEC.md](docs/NUL_Q_SPEC.md) - NUL-Q quantum coprocessor
  extension (spec + JS reference simulator).
- [js/README.md](js/README.md) - JavaScript CPU, NUL-OS shell and browser demo.
- [docs/MIGRATION_PLAN.md](docs/MIGRATION_PLAN.md) - migration from V1 to NUL-X.
- [docs/ROADMAP.md](docs/ROADMAP.md) - phased development and gates.
- [docs/DECISIONS.md](docs/DECISIONS.md) - architecture decisions.
- [docs/TODO.md](docs/TODO.md) - prioritized work.
- [docs/NUL_V1_ARCHITECTURE.html](docs/NUL_V1_ARCHITECTURE.html) - visual V1
  block diagram.
- [docs/PHYSICAL_DESIGN.md](docs/PHYSICAL_DESIGN.md) - SKY130 de-risking plan.
- [docs/COMMERCIAL_SOC_SCOPING.md](docs/COMMERCIAL_SOC_SCOPING.md) - commercial
  advanced-node scoping study.

## Evidence rules

- A specification is not an implementation.
- A simulation cycle count is not synthesis timing.
- An estimated power number is not a measurement.
- A GDSII is not a fabricated or tested chip.
- No capability is claimed until it has the appropriate implementation and
  verification evidence.
