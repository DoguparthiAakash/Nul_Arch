# NUL architecture status

Updated 2026-09-30.

## Active baseline

- ISA: independent NUL CISC V0; see [NUL_ISA_V0.md](NUL_ISA_V0.md).
- Core: `Nul_Cpu/rtl/nul_core_top.v`, an in-order, single-issue microsequencer with a ready/valid instruction/data interface, two-address ALU operations, memory operands, branches, and stack operations.
- Test SoC: `Nul_Cpu/tb/nul_soc.v`, a flat 16 KiB instruction/data RAM model and a `tohost` word.
- Harness: `Nul_Cpu/tb/nul_harness.cpp`; the directed program is assembled by `Nul_Cpu/tb/nul_asm.py`.
- Legacy: `glacier_xt_core.v` is retained as a zero-wait adapter for the old word-only port shape; it does not transport NUL byte enables. The RV-format decoder and other historical experimental cores are outside the active NUL baseline.

## Current verification state

The NUL baseline has passed `make lint` with `-Wall` and the Verilator C++ `--trace` build. `make test` ran the directed smoke program against periodic-backpressure flat RAM and matched 105 RTL commits instruction-by-instruction against the Python NUL ISS. A second directed program confirmed unknown opcodes are rejected. The separate QEMU `nul32` target builds from its upstream source checkout; `make qemu-test` passes arithmetic/branch/image-load/test-exit and illegal-instruction cases. QEMU is an ISA/software model, not an RTL timing, power, or thermal model. QEMU currently has smoke coverage only and is not Linux-capable. The supplied test ISO was identified as x86 Linux 2.6.34.14 and rejected as illegal NUL code at PC `0x8008`. See [lint_baseline.txt](lint_baseline.txt) and [QEMU_NUL_BRINGUP.md](QEMU_NUL_BRINGUP.md). The checked-in old `commit_trace.csv` and `waves.vcd` are legacy artifacts and are not evidence for this baseline.

## Known gaps

- No per-module unit-test suite, randomized programs, or opcode/structural coverage counters.
- No broad QEMU-vs-ISS comparison, randomized programs, or full opcode coverage yet.
- The SoC injects periodic instruction/data backpressure, but more directed wait-state patterns and bus stability assertions are needed.
- No trap vector, interrupts, CSR/privilege model, cache hierarchy, atomics, or multiply/divide.
- No Linux kernel port, NUL toolchain, firmware, timer, interrupt controller, serial console, or storage device. Stock ARM and x86 Linux images do not target this CPU. The QEMU board accepts a raw NUL image only.
- No synthesis/PPA, workload benchmark, energy, or thermal measurement. ARM-level performance and efficiency are unverified.
- Historical fusion/interconnect and experimental cores are not wired into the active NUL test SoC and may still contain legacy ISA assumptions.

## Power-relevant structure

The baseline has no branch predictor or speculative work, uses an FSM to hold inactive work, isolates the ALU inputs outside execute/memory-ALU phases, and gates register writes with instruction completion. It has no instruction/data cache accesses. These reduce activity opportunities but do not by themselves prove lower energy.
