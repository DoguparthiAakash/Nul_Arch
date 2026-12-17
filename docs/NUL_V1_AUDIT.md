# NUL V1 audit

Updated 2026-12-02.

This is the Phase 0 audit required before NUL-X work begins. It describes what
is actually implemented, what is reusable, what is only conceptual, and what
must not be claimed.

## 1. Executive summary

The repository contains a small, working, independently encoded 32-bit CPU
prototype:

- **NUL CISC V0**: a single-issue, in-order microsequencer with eight 32-bit
  registers, a two-address ISA, memory operands, branches, stack operations,
  and a 16 KiB flat-memory simulation SoC.
- **NUL Hybrid V1**: a parallel prototype that preserves every V0 encoding and
  adds a fixed 256-entry opcode map, a two-entry fetch queue, fused
  compare/branch, indexed load/store, memory read-modify-write, load-effective
  address, and conditional move.

V0 and V1 pass lint, directed RTL tests, instruction-by-instruction comparison
against a Python ISS, and a V0-only QEMU smoke test.

The repository does **not** contain:

- a NUL-X implementation,
- a synthesizable chip top,
- a real SRAM/ROM subsystem,
- caches, MMU, privilege levels, traps, interrupts, or CSRs,
- a compiler, linker, operating system, or Linux port,
- synthesis, timing, power, thermal, GDSII, package, board, or silicon
  results.

The existing V1 is a useful front-end/ISA prototype. It is not a
high-performance core and not a product SoC. NUL-X must be developed as a new,
parallel program with its own specifications, models, RTL, verification, and
physical-design gates.

## 2. Method and evidence

Inspected:

- repository history and working-tree state,
- active RTL, testbenches, harness, assembler, ISS, and Makefile,
- V0/V1 ISA documents and status/decision records,
- QEMU target source and smoke tests,
- legacy RTL, board, layout, and documentation artifacts,
- installed tool availability.

Executed:

| Command | Result |
| --- | --- |
| `make lint` | Passed with Verilator `-Wall` |
| `make lint-v1` | Passed with Verilator `-Wall` |
| `make test-all` | Passed: V0 105 commits, V1 83 commits, V0-on-V1 105 commits, illegal instruction rejected after 3 cycles |
| `make compare` | Passed: smoke 243 V0 / 220 V1 cycles; ALU 139 V0 / 93 V1 cycles |
| `make qemu-test` | Passed: arithmetic, CMP/JCC, LDIL, tohost exit; illegal instruction rejected once |

Not executed:

- synthesis,
- static timing analysis,
- formal verification,
- randomized RTL/ISS equivalence,
- coverage collection,
- gate-level or post-layout simulation,
- power/energy/thermal analysis,
- DRC, LVS, antenna, or IR-drop checks,
- GDSII generation or fabrication.

The cycle figures are functional-simulation counts from a flat-memory
testbench. They are not IPC on a pipelined product core, synthesis timing,
energy, or thermal evidence.

## 3. Repository snapshot

- Branch: `main`
- Last commit: `6c2fc0d` (`Updates`)
- Working tree: dirty. The V1 RTL, V1 testbench, assembler/ISS updates,
  documentation, and build outputs are not committed.
- Verilator is not installed system-wide. A working 5.032 binary was extracted
  to `~/.local/codex-tools/verilator`. The Makefile auto-detects that path.
- Yosys, OpenROAD, KLayout, Magic, Netgen, OpenLane, Icarus Verilog, GTKWave,
  cocotb, and SymbiYosys are not installed.
- `Nul_Cpu/qemu-upstream` is an untracked upstream QEMU checkout on branch
  `nul-cisc-v0`. QEMU 11.1.50 builds a `qemu-system-nul32` target that models
  V0 only.

## 4. Active implementation inventory

| File | Lines | Role | Status |
| --- | ---: | --- | --- |
| `Nul_Cpu/rtl/nul_core_top.v` | 648 | V0 in-order microsequencer | Implemented, lint-clean, directed tests pass |
| `Nul_Cpu/rtl/nul_core_v1.v` | 1019 | V1 fetch queue, map-driven decode, execute, LSU, stack | Implemented, lint-clean, directed tests pass |
| `Nul_Cpu/rtl/nul_decode_map.v` | 91 | Fixed 256-entry opcode length/class/legality map | Implemented |
| `Nul_Cpu/tb/nul_soc.v` | 107 | V0 flat-RAM simulation SoC | Simulation only |
| `Nul_Cpu/tb/nul_soc_v1.v` | 113 | V1 flat-RAM simulation SoC | Simulation only |
| `Nul_Cpu/tb/nul_harness.cpp` | 110 | Clock/reset driver, trace, pass/fail checks | Simulation only |
| `Nul_Cpu/tb/nul_asm.py` | 241 | Two-pass V0/V1 assembler | Implemented, limited |
| `Nul_Cpu/tb/nul_iss.py` | 338 | Reference interpreter and trace comparator | Implemented |
| `Nul_Cpu/tb/compare_cycles.py` | 58 | V0/V1 cycle comparison | Implemented |
| `Nul_Cpu/tb/programs/*.nul` | - | Directed smoke, illegal, and ALU benchmark programs | Implemented |
| `Nul_Cpu/qemu-upstream/target/nul32` | ~20 KiB | QEMU V0 TCG target | V0 only |
| `Nul_Cpu/qemu-upstream/hw/nul32` | ~3 KiB | QEMU `nul32-sim` board | V0 only |

The active Makefile compiles only the V0 or V1 core, its test SoC, and the
harness. No other RTL directory is part of the baseline build.

## 5. What actually works

### V0

- 32-bit word-granular instruction stream with a two-word `LDIL`.
- Eight writable 32-bit registers; `R7` is the stack pointer by convention.
- Flags `{V, C, N, Z}`.
- Arithmetic, logic, shifts, compare, byte/half/word loads and stores,
  read-modify-write `ADDM`, PC-relative jumps and branches, calls, returns,
  push, and pop.
- A six-state microsequencer: fetch, execute, extended fetch, memory, RMW
  write, halted.
- A same-cycle ready/valid instruction and data memory interface.
- Misalignment, illegal encoding, and `POP R7` halt with `illegal_instr`.
- A flat 16 KiB simulation memory with periodic ready backpressure.

### V1

- Every V0 encoding and behavior.
- A fixed 256-entry map that returns instruction length, unit class, control
  barrier, and legality from the first word.
- A two-entry instruction queue that overlaps fetch with execute for simple
  instructions.
- Fetch stops after a control instruction and resumes on redirect.
- Only mapped payload words are fetched and written into the queue.
- New one-word forms: `CMPBR`, `LDWX`, `STWX`, `RMEM`, `LEA`, `CMOV`.
- New two-word form: `CMPBRL`.
- Directed test covers all new forms plus V0 compatibility.

### Tooling and models

- Assembler supports V0 and V1 mnemonics used by the tests.
- Python ISS compares retired PC, encoding, register writeback, and memory
  effect.
- QEMU `nul32` executes V0 bare-metal images and rejects an illegal opcode.
- The QEMU board loads a flat image at address zero and exposes a test-exit
  register at `0x10000000`.

## 6. Reusable components

Reusable now, with qualification:

| Component | Reuse |
| --- | --- |
| `nul_core_top.v`, `nul_core_v1.v` | ISA/behavior reference and regression baseline |
| `nul_decode_map.v` | Starting point for a reviewed NUL-X decode map, not a final NUL-X encoding |
| `nul_soc.v`, `nul_soc_v1.v`, `nul_harness.cpp` | Simulation methodology and trace format |
| `nul_asm.py`, `nul_iss.py`, `compare_cycles.py` | Test-generation and differential-checking patterns |
| QEMU `target/nul32`, `hw/nul32` | V0 software model; must be extended or replaced for NUL-X |
| `rtl/gates/*` | Educational gate/ALU/register building blocks; not a verified production library |
| `rtl/tiny_gpu/*`, `rtl/simple_tpu/*`, `rtl/glacier_fusion/*`, `rtl/glacier_xt/*` | Candidate accelerator experiments; unverified, unintegrated, and not interface-compatible with NUL-X |

Not reusable as evidence:

- `rtl/core/nul_logos_engine.v`, `nul_axiomatic_gate.v`, `nul_quantum*`,
  `nul_entanglement*`, `nul_omega_point*`, and similar modules. These are
  conceptual or satirical RTL, not implemented computing mechanisms.
- `board/glacier_die_viewer.html` and other Glacier die/board visuals. These
  are conceptual renderings, not fabricated or placed-and-routed designs.
- `Nul_Cpu/docs/*.svg` and `*.png`. These describe the historical Glacier
  concept, not NUL V1.

## 7. Deficiencies and risks

### Critical

1. **No reproducible committed baseline.** The V1 work is uncommitted, and the
   working tree contains build outputs and generated files. A baseline tag must
   be created before NUL-X development.
2. **Legacy documentation makes unsupported product claims.** `Nul_Cpu/README.md`,
   `PROJECT_OVERVIEW.md`, `LATEST_DEVELOPMENTS.md`, and the board/die viewer
   claim production readiness, 320 TOPS, 3 nm, 400 mm², and commercial-product
   competitiveness. No such silicon, layout, measurement, or product exists.
   These files are now marked historical.

### High

3. **No chip top.** The SoC is a simulation wrapper with `initial` blocks,
   `$readmemh`, and flat register arrays. It cannot be taped out as-is.
4. **No real memory subsystem.** The 16 KiB flat RAM is a testbench model. A
   chip needs SRAM/ROM macros, registered read latency, wait states, boot
   loading, and memory protection.
5. **No privileged architecture.** There are no traps, interrupt vectors,
   CSRs, privilege levels, timers, or MMU. Linux cannot run.
6. **No compiler or operating system.** Only a limited assembler and ISS exist.
   There is no C compiler, linker, libc, kernel port, driver, or firmware.
7. **No NUL-X RTL.** The NUL-X architecture is a specification only. No
   NUL-R, NUL-E, NUL-P, vector, neural, dataflow, NoC, or EPM hardware exists.
8. **No synthesis or physical evidence.** There is no gate-level netlist,
   timing report, area report, power report, floorplan, GDSII, DRC/LVS result,
   package, or board.

### Medium

9. **V1 is not a pipeline.** It is a two-entry fetch queue plus a multi-cycle
   execute FSM. It has no forwarding, branch prediction, cache, or speculation.
   Do not describe it as superscalar or out-of-order.
10. **Directed testing only.** There is no randomized differential testing,
    formal verification, functional coverage, or assertion suite.
11. **QEMU models V0 only.** V1 opcodes are absent from the QEMU decoder.
12. **Limited performance evidence.** Two small directed images cannot support
    general IPC, workload, energy, or thermal claims.
13. **Legacy RTL is unverified.** Some modules contain embedded `initial`
    testbenches, `$display`, duplicate module names, or incomplete TODOs. They
    are not a qualified IP library.
14. **No multicore, coherence, atomics, or memory ordering model.** NUL-X
    requires all of these.
15. **No security architecture.** No secure boot, root of trust, debug
    authentication, isolation, or fault handling.

### Low

16. **Code duplication.** V0 and V1 duplicate ALU, flag, branch, and memory
    logic. This is acceptable for a baseline but should not be copied into
    NUL-X.
17. **Magic numbers and narrow interfaces.** Opcodes, state encodings, and
    widths are local constants. NUL-X needs versioned, documented interfaces.
18. **Repository hygiene.** `__pycache__`, build trees, generated hex files,
    and the QEMU checkout are untracked or modified. A `.gitignore` and a
    clean baseline are needed.

## 8. Documentation corrections

The following legacy files are retained for history but are not current
status:

- `Nul_Cpu/README.md` - historical Glacier product concept.
- `Nul_Cpu/PROJECT_OVERVIEW.md` - conceptual "Logos" narrative.
- `Nul_Cpu/LATEST_DEVELOPMENTS.md` - unverified marketing claims.
- `Nul_Cpu/docs/` - legacy Glacier diagrams.
- `Nul_Cpu/board/` - conceptual board and die renderings.
- `Nul_Cpu/layouts/` - simple CMOS cell experiments, not NUL layouts.

Current, evidence-backed status is in [STATUS.md](STATUS.md),
[NUL_ISA_V0.md](NUL_ISA_V0.md), [NUL_ISA_V1.md](NUL_ISA_V1.md), and
[NUL_BASELINE.md](NUL_BASELINE.md).

## 9. Phase 0 exit criteria

Phase 0 is complete when:

- [x] The active V0/V1 implementation is identified.
- [x] Existing tests are run and recorded.
- [x] Reusable components are separated from conceptual artifacts.
- [x] Architectural deficiencies are documented.
- [x] A reproducible baseline procedure exists.
- [x] A migration plan preserves the working baseline.
- [x] A NUL-X architecture specification exists.
- [x] Status, decisions, roadmap, and TODO are updated.
- [ ] The V1 baseline is committed and tagged. This requires an explicit
      version-control action and is not done by this audit.

## 10. Recommended immediate actions

1. Commit the V1 working tree and tag it `nul-v1-baseline`.
2. Add a `.gitignore` for build outputs, `__pycache__`, and the QEMU checkout.
3. Freeze V0/V1 behavior and keep their Makefile targets working.
4. Start Phase 1 with the NUL-R profile, NUL-XE descriptor ABI, memory model,
   and performance/energy model.
5. Do not write NUL-X RTL until the Phase 1 specifications and models have
   passed review.
6. Install and validate the SKY130 open-source flow only for the de-risking
   track, not as a substitute for commercial advanced-node access.

See [MIGRATION_PLAN.md](MIGRATION_PLAN.md) and [NUL_X_SPEC.md](NUL_X_SPEC.md).
