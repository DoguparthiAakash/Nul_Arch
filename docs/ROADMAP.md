# NUL-X roadmap

Updated 2026-12-02.

This roadmap is evidence-gated. A phase is complete only when its exit criteria
are met, not when a document or placeholder module exists.

## Phase 0: NUL V1 audit

Status: **complete except version-control freeze**.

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

Open item:

- commit and tag `nul-v1-baseline`.

## Phase 1: Architecture specification

Status: **started** (NUL-X revision 0.1 exists).

Deliverables:

- pinned NUL-R RV64 profile and ABI,
- NUL-XE descriptor and command ABI,
- NUL-E and NUL-P microarchitecture targets,
- memory hierarchy and coherence model,
- NoC specification,
- EPM modes and hardware enforcement,
- security threat model and architecture,
- verification plan,
- benchmark plan,
- NXD-1 draft specification.

Exit criteria:

- interfaces are versioned and reviewed,
- performance and energy models have defined inputs,
- open decisions have owners and dates,
- no RTL is written against an unstable encoding.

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

- the decision gates in [APPLE_CLASS_SCOPING.md](APPLE_CLASS_SCOPING.md) are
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
| Commit/tag V1 baseline | Repository owner | Clean tree, tests pass |
| Pin NUL-R profile | Architecture | Ratified spec review |
| Write NUL-XE ABI v0.1 | Architecture/compiler | Runtime and compiler review |
| Build functional model | Simulation | Reproduces directed semantics |
| Build cycle/energy model | Simulation | Matches baseline trends |
| NXD-1 area experiment | Physical design | Fits shuttle budget or triggers NXD-1A |
| Install SKY130 flow | Physical design | Yosys/OpenROAD/KLayout smoke test |
| NUL-R make/buy decision | Program | License, verification, security review |

## Current recommendation

Complete the V1 baseline freeze, then finish Phase 1. Do not start NUL-X RTL
until the NUL-R profile, NUL-XE ABI, memory model, and performance model are
reviewed. The first physical target remains a small SKY130 de-risking chip, not
an advanced-node product.
