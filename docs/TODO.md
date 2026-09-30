# Prioritized TODO

Completed: clean `-Wall` lint baseline, traced Verilator build, directed backpressure smoke, unknown-opcode test, 105-commit Python ISS comparison, and the first QEMU NUL32 build/smoke run.

## Open TODOs

1. Expand QEMU coverage beyond the arithmetic/branch/illegal smoke tests and keep instruction semantics matched to RTL and Python ISS.
2. Specify a privileged NUL architecture: trap/return, interrupts, timer, CSRs, ABI, and a NOMMU or MMU profile.
3. Develop NUL assembler/linker and compiler support; run freestanding C tests on QEMU and RTL.
4. Add per-module self-checking tests for ALU, register state, decoder/illegal encodings, and LSU byte lanes.
5. Add more wait-state patterns plus assertions that every ready/valid request remains stable and every store/RMW has exactly one side effect.
6. Expand stack-boundary, negative displacement, and misalignment tests; add loop-oriented software tests.
7. Add seeded random instruction generation and opcode/branch/memory coverage counters.
8. Add QEMU timer, interrupt, console, firmware, and storage devices; port Linux under `arch/nul` and boot a NUL-built kernel/initramfs. See [QEMU_NUL_BRINGUP.md](QEMU_NUL_BRINGUP.md).
9. Measure synthesis area, critical path, switching activity, benchmark throughput, energy per instruction, and thermal behavior against an ARM baseline under matched conditions.
10. Evaluate a throughput pipeline only after measured power/performance tradeoffs are available.
