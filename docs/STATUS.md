# NUL architecture status

Updated 2026-12-02.

## Program phase

Phase 0 (NUL V1 audit) is complete except for the version-control freeze. The
working tree contains the V1 implementation and documentation, but it has not
been committed or tagged. Phase 1 (NUL-X architecture specification) has
started; there is no NUL-X RTL, model, compiler, FPGA build, layout, or silicon.

- Audit: [NUL_V1_AUDIT.md](NUL_V1_AUDIT.md)
- Reproducible baseline: [NUL_BASELINE.md](NUL_BASELINE.md)
- Implemented V0/V1 architecture: [EXISTING_ARCHITECTURE.md](EXISTING_ARCHITECTURE.md)
- NUL-X specification: [NUL_X_SPEC.md](NUL_X_SPEC.md)
- Migration plan: [MIGRATION_PLAN.md](MIGRATION_PLAN.md)
- Roadmap: [ROADMAP.md](ROADMAP.md)

## Active baseline and prototype

- ISA baseline: independent NUL CISC V0; see [NUL_ISA_V0.md](NUL_ISA_V0.md).
- Prototype: NUL Hybrid V1 adds a fixed instruction-size map, a two-entry fetch queue, and compact CISC forms while keeping every V0 encoding; see [NUL_ISA_V1.md](NUL_ISA_V1.md).
- V0 core: `Nul_Cpu/rtl/nul_core_top.v`, an in-order, single-issue microsequencer with a ready/valid instruction/data interface, two-address ALU operations, memory operands, branches, and stack operations.
- V1 core: `Nul_Cpu/rtl/nul_core_v1.v` plus the read-only map in `Nul_Cpu/rtl/nul_decode_map.v`. V1 is a parallel RTL/ISS prototype, not yet the QEMU target or a measured replacement for V0. See [NUL_V1_ARCHITECTURE.html](NUL_V1_ARCHITECTURE.html) for a visual block diagram.
- NUL-X: architecture specification only. No NUL-R, NUL-E, NUL-P, vector, neural, dataflow, NoC, EPM, compiler, or NXD-1 RTL exists. See [NUL_X_SPEC.md](NUL_X_SPEC.md) and [ROADMAP.md](ROADMAP.md).
- Physical design: no GDSII or fabricated chip yet. The active deliverable is an Apple-class scoping study; the recommended technical de-risking path is a small SKY130 test chip. See [APPLE_CLASS_SCOPING.md](APPLE_CLASS_SCOPING.md) and [PHYSICAL_DESIGN.md](PHYSICAL_DESIGN.md).
- Test SoCs: `Nul_Cpu/tb/nul_soc.v` for V0 and `Nul_Cpu/tb/nul_soc_v1.v` for V1, both flat 16 KiB instruction/data RAM models with a `tohost` word.
- Harness: `Nul_Cpu/tb/nul_harness.cpp`; directed programs are assembled by `Nul_Cpu/tb/nul_asm.py`.
- Legacy: `glacier_xt_core.v` is retained as a zero-wait adapter for the old word-only port shape; it does not transport NUL byte enables. The RV-format decoder and other historical experimental cores are outside the active NUL baseline.

## Current verification state

The V0 baseline has passed `make lint` with `-Wall` and the Verilator C++ `--trace` build. `make test` ran the directed smoke program against periodic-backpressure flat RAM and matched 105 RTL commits instruction-by-instruction against the Python NUL ISS. A second directed program confirmed unknown opcodes are rejected.

`make lint-v1` and `make test-v1` pass for the V1 core. The V1 directed test covers every new instruction and matched 83 RTL commits against the ISS. The unchanged V0 smoke program also passes on V1 with 105 matching commits, and the illegal-instruction test is rejected after 3 cycles.

`make compare` runs identical V0-compatible images on both RTL models. The smoke program takes 243 V0 cycles versus 220 V1 cycles, a 9.5% simulation-cycle reduction. The straight-line `bench_alu` image takes 139 versus 93 cycles, a 33.1% reduction. These are functional-simulation counts from the flat-memory testbench, not synthesis timing or a general performance claim.

The separate QEMU `nul32` target builds from its upstream source checkout; `make qemu-test` passes arithmetic/branch/image-load/test-exit and illegal-instruction cases. QEMU is an ISA/software model, not an RTL timing, power, or thermal model. It currently models V0 only. QEMU has smoke coverage only and is not Linux-capable. The supplied test ISO was identified as x86 Linux 2.6.34.14 and rejected as illegal NUL code at PC `0x8008`. See [lint_baseline.txt](lint_baseline.txt) and [QEMU_NUL_BRINGUP.md](QEMU_NUL_BRINGUP.md). The checked-in old `commit_trace.csv` and `waves.vcd` are legacy artifacts and are not evidence for this baseline.

## Known gaps

- The V1 implementation and Phase 0 documentation are uncommitted. The working tree is not yet a reproducible release; commit and tag `nul-v1-baseline` before NUL-X work.
- V1 has no QEMU decoder, no randomized RTL/ISS comparison, and only 1- and 2-word forms implemented. The map can express 3- and 4-word macros, but none are defined.
- No per-module unit-test suite, randomized programs, or opcode/structural coverage counters.
- No broad QEMU-vs-ISS comparison or full opcode coverage yet.
- The SoC injects periodic instruction/data backpressure, but more directed wait-state patterns and bus stability assertions are needed.
- No trap vector, interrupts, CSR/privilege model, cache hierarchy, atomics, or multiply/divide.
- No Linux kernel port, NUL toolchain, firmware, timer, interrupt controller, serial console, or storage device. Stock ARM and x86 Linux images do not target this CPU. The QEMU board accepts a raw NUL image only.
- No synthesis/PPA, workload benchmark suite, energy, or thermal measurement. The V1 comparison uses two small directed images, so ARM-level performance and efficiency remain unverified.
- No physical-design database, pad ring, SRAM/ROM subsystem, DRC/LVS signoff, package, board, or silicon measurement. The current 16 KiB flat memory is simulation-only.
- Historical fusion/interconnect and experimental cores are not wired into the active NUL test SoC and may still contain legacy ISA assumptions.

## Power-relevant structure

The V0 baseline has no branch predictor or speculative work, uses an FSM to hold inactive work, isolates the ALU inputs outside execute/memory-ALU phases, and gates register writes with instruction completion. It has no instruction/data cache accesses.

V1 adds a fixed map and a two-entry queue so common one-word instructions can overlap fetch and execute. It stops fetching after a control instruction, does not fetch when the queue is full or the core is halted, writes only the payload words declared by the map into the queue, and qualifies memory-address and compare logic by decoded class. These reduce activity opportunities but do not by themselves prove lower energy.
