# Prioritized TODO

Updated 2026-12-02.

## Completed

- Clean `-Wall` lint baseline for V0 and V1.
- Traced Verilator build, directed backpressure smoke, illegal-opcode test, and
  105-commit Python ISS comparison.
- QEMU `nul32` V0 build and smoke tests.
- NUL Hybrid V1 prototype: fixed 256-entry length/class map, two-entry fetch
  queue, compact CISC forms, directed RTL/ISS coverage, unchanged V0
  regression, illegal-instruction check, and two V0/V1 simulation-cycle
  comparisons.
- Phase 0 audit: baseline, existing architecture, deficiencies, reusable
  components, migration plan, and NUL-X architecture specification.

## Open: baseline freeze

1. Review the V1 working-tree diff and remove generated build outputs from
   version control.
2. Commit the V1 RTL, tests, and documentation.
3. Tag `nul-v1-baseline` and record it in [NUL_BASELINE.md](NUL_BASELINE.md).

## Open: Phase 1 architecture

4. Pin the NUL-R RV64 profile, privilege architecture, ABI, memory model, and
   debug specification.
5. Define NUL-XE descriptor semantics and a versioned command ABI.
6. Define the NUL-E and NUL-P microarchitecture targets and their measurement
   plan.
7. Define the memory hierarchy, coherence domain, IOMMU, ECC, and SRAM macro
   strategy.
8. Define the NoC topology, QoS, flow control, CDC, and power-isolation rules.
9. Define NUL-EPM modes, hardware-enforced limits, and thermal policy.
10. Write the security threat model and the NXD-1 security subset.
11. Write the verification plan and benchmark plan.
12. Decide whether NUL-R is independently developed or based on a licensed or
    open-source RV64 core.

## Open: Phase 2 models

13. Build a functional simulator for NUL-R, NUL-XE, and the reduced engines.
14. Build a cycle-level CPU/dataflow model and a memory-traffic/energy model.
15. Compare candidate widths, depths, cache sizes, and vector widths against a
    defined baseline.
16. Demonstrate at least one workload where dataflow or memory-local execution
    has a modeled energy or performance benefit.

## Open: Phase 3-5 RTL

17. Implement NUL-R bring-up, traps, interrupts, CSRs, and MMU.
18. Implement NUL-E and the NUL-XE command interface.
19. Implement the NUL-D dataflow tile, vector engine, and neural engine.
20. Implement the memory subsystem, NoC, EPM, and security subset.
21. Add unit, randomized, formal, and integration tests.

## Open: physical and product

22. Install and validate the SKY130 open-source flow: Yosys, OpenROAD/ORFS,
    KLayout, Magic, and Netgen.
23. Run the NXD-1 synthesis/area experiment and decide between NXD-1 and
    NXD-1A.
24. Complete the NUL-mini SKY130 test chip: SRAM/ROM, pads, floorplan,
    placement, CTS, routing, DRC/LVS, GDSII.
25. Build the package and board, then bring up silicon.
26. Complete the Apple-class scoping study: product requirements, funding,
    PDK/EDA/IP access, staffing, and go/no-go gates.
27. Do not start advanced-node layout until the commercial prerequisites and a
    de-risking test chip exist.

## Open: software

28. Extend the assembler with a linker and relocatable output.
29. Build the LLVM backend, runtime, and NUL-XE intrinsics.
30. Bring up Linux on the NUL-R profile in QEMU.
31. Build the SDK, profiler, trace, and benchmark harness.

## Evidence rules

- Do not claim an instruction is supported without implementation and tests.
- Do not claim a power reduction without a defined baseline and measurement.
- Do not claim a GDSII is tapeout-ready without the required physical checks.
- Do not present simulation cycles, estimates, or conceptual diagrams as
  silicon results.
