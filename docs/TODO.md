# Prioritized TODO

Updated 2026-12-04.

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
- Baseline freeze: reviewed V1 changes, removed generated artifacts from Git,
  committed `430e9f5`, and tagged `nul-v1-baseline`.
- Phase 1 architecture set: overview, system, NUL-R, hybrid ISA, dataflow,
  memory, NoC, power, security, NXD-1, NUL-XE, ISA, interface, memory, power,
  verification, and consistency report.
- Phase 1 cross-document consistency corrections: NUL-XE register map and class
  semantics, descriptor `graph_id` width, NUL-D record size and limits, NXD-1
  SRAM budget, NUL-E0 boot-window protection, debug restrictions, and
  cancellation/preemption rules.

## Open: Phase 1 approval

1. Review the Phase 1 specification set and the
   [architecture consistency report](reports/ARCHITECTURE_CONSISTENCY_REPORT.md).
2. Approve or reject the proposed decision records DR-01 through DR-10 in
   [DECISIONS.md](DECISIONS.md).
3. Resolve or explicitly accept the open questions U-01 through U-16 in the
   consistency report.
4. Freeze the NUL-XE 1.0 ABI and NUL-D v0.1 graph format for Phase 2 modeling.
5. Do not start Phase 2 or NUL-X RTL before approval.

## Open: NUL-P and unified SoC addenda (outside the Phase 1 baseline)

- Review
  [NUL_X_PRODUCT_ARCHITECTURE.md](architecture/NUL_X_PRODUCT_ARCHITECTURE.md),
  Draft 0.4.
- Approve or reject DR-11 through DR-22 in [DECISIONS.md](DECISIONS.md).
- Resolve U-17 through U-36, starting with U-19 (build vs. extend), U-22 (team,
  funding, PDK access), and U-29 (NUL-T/NUL-D partition). Do not freeze the
  NUL-P profile before U-19.
- Separately gate Part II: approve the NUL-N/NUL-G re-partition and a versioned
  NUL-XE class extension before treating NUL-T/G/M/S as baseline blocks.
- Do not write NUL-P or accelerator RTL until Phase 2 sweeps justify a design
  point.

## Open: Phase 2 models

6. Build a functional model for NUL-R, NUL-XE, and the reduced NUL-D tile.
7. Build a software reference model for descriptor validation, queue ownership,
   completion records, and graph execution.
8. Build a cycle-level CPU/dataflow model and a memory-traffic/energy model.
9. Define the model input set: pipeline width/depth, cache geometry, PE count,
   buffer sizes, queue depth, fabric latency/bandwidth, memory latency, clock,
   voltage, technology, and activity factors.
10. Compare candidate widths, depths, cache sizes, queue depths, and vector
    widths against a defined conventional baseline.
11. Demonstrate at least one workload where dataflow or memory-local execution
    has a modeled energy or performance benefit.
12. Measure descriptor-fetch, validation, and doorbell overhead; decide whether
    a custom instruction is justified.
13. Select the product coherence protocol and IOMMU integration approach.
14. Select the benchmark suite and baseline workloads.

## Open: Phase 3-5 RTL

15. Integrate the pinned CVA6 release with the NUL wrapper; audit license,
    debug, PMP, cache configuration, and interrupts.
16. Implement NUL-XE descriptor fetch, validation, queues, contexts, completion,
    errors, and register block.
17. Implement the NUL-D graph manager, token engine, scheduler, memory-range
    checker, and completion path.
18. Implement NUL-E0 and the product NUL-E/NUL-P roadmap.
19. Implement the memory subsystem, NUL-Fabric, EPM, and security subset.
20. Add unit, randomized, formal, and integration tests.
21. Add CDC/RDC checks, assertion coverage, and gate-level simulation.

## Open: physical and product

22. Install and validate the SKY130 open-source flow: Yosys, OpenROAD/ORFS,
    KLayout, Magic, Netgen, and the PDK.
23. Run the NXD-1 synthesis/area experiment and decide between NXD-1 and
    NXD-1A.
24. Select SRAM macros, ECC support, and the boot ROM implementation.
25. Complete the NUL-mini SKY130 test chip: SRAM/ROM, pads, floorplan,
    placement, CTS, routing, DRC/LVS, GDSII.
26. Build the package and board, then bring up silicon.
27. Complete the commercial-class scoping study: product requirements, funding,
    PDK/EDA/IP access, staffing, and go/no-go gates.
28. Do not start advanced-node layout until the commercial prerequisites and a
    de-risking test chip exist.

## Open: software

29. Extend the assembler with a linker and relocatable output.
30. Build the LLVM backend, runtime, and NUL-XE intrinsics.
31. Bring up Linux on the NUL-R profile in QEMU.
32. Build the SDK, profiler, trace, and benchmark harness.
33. Write the NUL-XE kernel driver and userspace runtime reference
    implementation.

## Open decisions and owners

| Decision | Owner (proposed) | Target |
| --- | --- | --- |
| CVA6 release, license, debug audit | NUL-R lead | 2026-12-16 |
| NUL-E0 pipeline and area | CPU lead | Phase 2 |
| NUL-D PE count and buffer size | Dataflow lead | Phase 2 |
| Product coherence protocol | Memory lead | Phase 2 |
| IOMMU integration | Security/memory lead | Phase 3 |
| DVFS pairs and thermal thresholds | Power lead | Phase 5 |
| Secure-boot root of trust | Security lead | Phase 3 |
| FPGA board and toolchain | Prototype lead | Phase 6 entry |
| SKY130 shuttle and pad ring | Physical design lead | Phase 7 entry |
| Benchmark suite and baseline | Performance lead | Phase 2 |

These dates are planning targets. A missed target is a status update, not a
silent slip.

## Evidence rules

- Do not claim an instruction is supported without implementation and tests.
- Do not claim a power reduction without a defined baseline and measurement.
- Do not claim a GDSII is tapeout-ready without the required physical checks.
- Do not present simulation cycles, estimates, or conceptual diagrams as
  silicon results.
- Do not claim NXD-1 security, Linux capability, low power, or area until the
  relevant evidence exists.

## Phase 2a follow-ups (2026-12-05)

- Resolve the 19 findings in `models/SPEC_FINDINGS.md` with the specification
  owners. Do not edit Phase 1 documents from model work.
- Review `GAP-70` through `GAP-77` and either specify the missing behavior or
  keep the documented model choice.
- Add NUL-P load/store queue capacities and a pipeline-depth parameter when the
  U-21 timing assumptions are fixed (`GAP-77`).
- Add Spike trace conversion when `spike` is available (`GAP-69`); synthetic
  traces remain the only exercised input.
- Re-run `make models-test` and `make models-sweep` if the Phase 1 baseline
  changes, and discard or revise the models if DR-23 no longer applies.
- Keep NUL-X RTL, compiler, Linux port, floorplan, and GDSII work gated on Phase
  1 approval.

## Open: class extension and review addendum (2026-12-06)

- Review [reports/SPEC_REVISION_REVIEW.md](reports/SPEC_REVISION_REVIEW.md): five
  differences against the Stage 10 proposal (SF-4, SF-11, SF-13, SF-14, SF-19)
  and proposed text for the four Low findings.
- Review [architecture/NUL_XE_CLASS_EXTENSION_ANNEX.md](architecture/NUL_XE_CLASS_EXTENSION_ANNEX.md)
  (proposal, DR-24..DR-28): decide NUL-N/NUL-G naming first, then the class
  registry, isolation layering, and the NUL-XE block interface.
- New open items from the annex: U-37 product NUL-E, U-38 NUL-MC owner/spec,
  U-39 VP9 patent status, U-40 NUL-XE block interface.
