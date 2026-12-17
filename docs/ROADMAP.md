# NUL-X roadmap

Updated 2026-12-04.

This roadmap is evidence-gated. A phase is complete only when its exit criteria
are met, not when a document or placeholder module exists.

## Phase 0: NUL V1 audit

Status: **complete**.

Deliverables:

- repository and RTL audit,
- reproducible V0/V1 baseline,
- architecture description,
- migration plan,
- NUL-X specification,
- status, decisions, and TODO updates.

Evidence:

- `make lint` and `make lint-v1` pass,
- `make test-all` passes,
- `make compare` passes,
- `make qemu-test` passes,
- no NUL-X implementation is claimed.

Baseline evidence:

- commit `430e9f5`, annotated tag `nul-v1-baseline`,
- V0/V1 lint and tests pass,
- `make compare` and `make qemu-test` pass,
- no NUL-X implementation is claimed.

## Phase 1: Architecture specification

Status: **complete pending approval** (revision 1.0).

Deliverables:

- [NUL-X overview](architecture/NUL_X_OVERVIEW.md),
- [system architecture](architecture/SYSTEM_ARCHITECTURE.md),
- [NUL-R profile and implementation strategy](architecture/NUL_R_ARCHITECTURE.md),
- [hybrid ISA model](architecture/HYBRID_ISA.md),
- [dataflow architecture](architecture/DATAFLOW_ARCHITECTURE.md),
- [memory architecture](architecture/MEMORY_ARCHITECTURE.md),
- [NoC architecture](architecture/NOC_ARCHITECTURE.md),
- [power architecture](architecture/POWER_ARCHITECTURE.md),
- [security architecture](architecture/SECURITY_ARCHITECTURE.md),
- [NXD-1 specification](architecture/NXD1_SPEC.md),
- [NUL-XE specification](specifications/NUL_XE_SPEC.md),
- [ISA specification](specifications/ISA_SPEC.md),
- [interface specification](specifications/INTERFACE_SPEC.md),
- [memory specification](specifications/MEMORY_SPEC.md),
- [power specification](specifications/POWER_SPEC.md),
- [verification requirements](specifications/VERIFICATION_REQUIREMENTS.md),
- [architecture consistency report](reports/ARCHITECTURE_CONSISTENCY_REPORT.md).

Exit criteria:

- interfaces are versioned and reviewed,
- performance and energy models have defined inputs,
- open decisions have owners and dates,
- no RTL is written against an unstable encoding,
- the consistency report is reviewed and accepted,
- Phase 1 is explicitly approved.

Phase 1 evidence is **Specified** only. It does not include a model, RTL,
synthesis, FPGA, or silicon result.

## Phase 2: Architecture simulation

Status: not started.

Deliverables:

- functional simulator for NUL-R, NUL-XE, and the heterogeneous engines,
- cycle-level model for the CPU and dataflow tile,
- memory-traffic and energy model,
- design-space exploration of width, depth, cache size, and vector width,
- comparison against a defined conventional baseline.

Exit criteria:

- the model reproduces the intended NUL-X semantics,
- tradeoff studies are reproducible,
- predicted gains are separated from measured gains,
- a workload demonstrates that dataflow or memory-local execution is worth
  implementing.

## Phase 3: CPU and ISA RTL

Status: not started.

Deliverables:

- NUL-R management core integration,
- NUL-E core,
- NUL-XE command interface,
- traps, interrupts, CSRs, and MMU,
- formal properties for critical control,
- unit and randomized tests.

Exit criteria:

- lint and simulation clean,
- formal checks pass,
- Linux-capable privileged profile is validated in a model,
- QEMU or an equivalent software model matches RTL.

## Phase 4: Heterogeneous engines

Status: not started.

Deliverables:

- NUL-V vector engine,
- NUL-N neural engine,
- NUL-D dataflow engine,
- DMA,
- dispatch and completion logic,
- compiler/runtime interface.

Exit criteria:

- each engine has a standalone test suite,
- integration tests cover synchronization and faults,
- measured model results justify the resource cost,
- no unsupported precision is claimed.

## Phase 5: Memory, NoC, and EPM

Status: not started.

Deliverables:

- cache hierarchy and coherence,
- SRAM/ROM subsystem,
- NoC or crossbar,
- synchronization and memory ordering,
- clock gating and power domains,
- thermal and power control,
- performance counters.

Exit criteria:

- system tests pass under backpressure and faults,
- coherence and ordering tests pass,
- power-state transitions are verified,
- memory traffic is measured.

## Phase 6: FPGA demonstrator

Status: not started.

Deliverables:

- FPGA port,
- software bring-up,
- workload execution,
- throughput and power measurement,
- runtime and driver validation.

Exit criteria:

- real workloads run,
- measurements are reproducible,
- results are reported with the FPGA platform and toolchain,
- limitations are documented.

## Phase 7: SKY130 physical demonstrator

Status: not started. Tools and PDK are not installed.

Deliverables:

- NXD-1 SoC top,
- SRAM/ROM and pad integration,
- synthesis and timing,
- floorplan, placement, CTS, routing,
- DRC/LVS/antenna/IR-drop,
- GDSII if all checks pass,
- package and board,
- bring-up.

Exit criteria:

- clean synthesis and STA at the target clock,
- clean DRC/LVS/antenna,
- gate-level and post-layout simulation pass,
- GDSII is generated and reviewed,
- fabrication is funded and scheduled.

## Phase 8: Commercial preparation

Status: blocked by access, funding, and team prerequisites.

Deliverables:

- product requirements,
- commercial PDK access,
- EDA licenses,
- IP make/buy plan,
- foundry relationships,
- cost model and funding proposal,
- staffing plan.

Exit criteria:

- the decision gates in [COMMERCIAL_SOC_SCOPING.md](COMMERCIAL_SOC_SCOPING.md) are
  satisfied,
- a commercial-node test chip is funded,
- the organization can support the program.

## Phase 9: Product silicon

Status: not started.

Deliverables:

- final architecture,
- complete verification and signoff,
- fabricated samples,
- silicon bring-up,
- power/performance validation,
- manufacturing qualification.

Exit criteria:

- measured silicon meets the defined product requirements,
- software and drivers are production-ready,
- reliability and security validation pass,
- volume manufacturing is qualified.

## Near-term milestones

| Milestone | Owner | Gate |
| --- | --- | --- |
| V1 baseline freeze | Repository owner | Complete: `430e9f5`, tag `nul-v1-baseline` |
| Phase 1 specification set | Architecture | Complete pending approval |
| Approve Phase 1 and DR-01..DR-10 | Program/architecture | Review record and explicit approval |
| Build functional model | Simulation | Reproduces directed semantics |
| Build cycle/energy model | Simulation | Matches baseline trends and declared inputs |
| NXD-1 area experiment | Physical design | Fits shuttle budget or triggers NXD-1A |
| Install SKY130 flow | Physical design | Yosys/OpenROAD/KLayout smoke test |
| CVA6 release/license/debug audit | NUL-R lead | Written audit record |
| NUL-R make/buy decision | Program | License, verification, security review |

## Current recommendation

Approve the Phase 1 specification set, then start Phase 2 with the functional
model. Do not start NUL-X RTL, a compiler, a Linux port, floorplanning, or GDSII
work before approval. The first physical target remains a small SKY130
de-risking chip, not an advanced-node product.

## Phase 2a: pre-approval reference models (2026-12-05)

Status: **complete for the DR-23 model scope only**.

Deliverables:

- NUL-D v0.1 graph admission, scheduling, memory-hazard, fault, and completion
  model,
- NUL-XE 1.0 descriptor, queue, context, register, security, completion, and
  interrupt model,
- NUL-XE plus NUL-D integration and seeded fuzzing,
- NUL-P0/P1 trace-driven cycle model and a 288-row parameter sweep,
- requirement-to-test map and 19-finding specification review.

Evidence:

- `make models-test` equivalent: 354 tests pass,
- `make models-sweep` equivalent: 288 rows, energy and power columns all `0`,
- `models/COVERAGE.md` maps requirements to tests,
- `models/SPEC_FINDINGS.md` records 6 High, 9 Medium, and 4 Low findings.

These are **Modeled (Phase 2a, pre-approval, DR-23)** artifacts, not an approved
Phase 2 baseline and not performance, power, area, thermal, security, or Linux
evidence. Phase 1 approval remains the next gate. After approval, use the models
as review input and discard or revise them if the baseline changes. NUL-X RTL,
compiler, Linux port, floorplanning, and GDSII work remain gated on approval.
