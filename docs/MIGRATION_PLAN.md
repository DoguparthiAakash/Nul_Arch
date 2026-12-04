# NUL-X migration plan

Updated 2026-12-04.

This plan moves the project from the NUL V0/V1 prototype to NUL-X without
destroying the working baseline. It is deliberately incremental. No existing
RTL or test path is removed until a replacement has passed its evidence gates.

## 1. Principles

1. **Preserve V0/V1.** The independent NUL CISC baseline stays buildable and
   testable for the life of the program.
2. **Parallel development.** NUL-X lives in a separate tree until its
   interfaces and tests are stable.
3. **Specify before implementing.** No NUL-X RTL before the Phase 1
   specification and models are reviewed.
4. **Measure before claiming.** Simulation, synthesis, and silicon results are
   separate evidence classes.
5. **No fabricated artifacts.** Conceptual diagrams, legacy marketing pages,
   and unverified RTL are not product evidence.
6. **One change, one gate.** Each phase has explicit exit criteria and a
   rollback path.

## 2. What must not change during migration

- V0 and V1 instruction encodings and architectural behavior.
- The `valid && ready` memory contract and stable-request rule.
- The V0/V1 Makefile targets and directed tests.
- The ISS trace format and comparison method.
- The QEMU V0 model until a verified V1 or NUL-X model replaces it.

## 3. Baseline freeze

Before the first NUL-X commit:

1. Review the V1 working-tree diff.
2. Remove or ignore generated build outputs, `__pycache__`, and the QEMU
   checkout.
3. Commit the V1 RTL, tests, and documentation.
4. Tag `nul-v1-baseline`.
5. Record the tag in [NUL_BASELINE.md](NUL_BASELINE.md).

This is a prerequisite, not an optional cleanup. The current V1 work is
uncommitted and therefore not a reproducible release.

## 4. Target repository layout

The long-term layout is:

```
NUL/
  README.md
  STATUS.md
  DECISIONS.md
  ROADMAP.md
  docs/
    architecture/
    specifications/
    physical-design/
    verification/
    benchmarks/
    reports/
  rtl/
    nul_control/
    nul_cpu/
      nul_e/
      nul_p/
    nul_vector/
    nul_neural/
    nul_dataflow/
    nul_graphics/
    nul_memory/
    nul_noc/
    nul_epm/
    nul_security/
    nul_soc/
  sim/
    functional/
    cycle_model/
    system/
    power/
  verification/
    unit/
    integration/
    formal/
    regression/
  software/
    compiler/
    assembler/
    runtime/
    firmware/
    linux/
    sdk/
  physical/
    sky130/
    constraints/
    floorplan/
    scripts/
    reports/
  benchmarks/
    cpu/
    vector/
    ai/
    dataflow/
    memory/
    power/
  tools/
    nul-sim/
    nul-asm/
    nul-profiler/
    nul-trace/
```

Do not create empty directories to look complete. Create each directory when
it has a reviewed deliverable.

## 5. Current-to-target mapping

| Current path | Target path | Migration rule |
| --- | --- | --- |
| `Nul_Cpu/rtl/nul_core_top.v` | `rtl/nul_cpu/legacy/v0/` | Keep as baseline; copy only when the legacy tree is created |
| `Nul_Cpu/rtl/nul_core_v1.v` | `rtl/nul_cpu/legacy/v1/` | Keep as baseline; do not modify for NUL-X |
| `Nul_Cpu/rtl/nul_decode_map.v` | `rtl/nul_cpu/legacy/v1/` | Keep; NUL-X gets a new, reviewed map |
| `Nul_Cpu/tb/` | `verification/legacy/v0_v1/` | Keep working Makefile targets until replacement |
| `Nul_Cpu/qemu-upstream/` | `software/qemu/` | Keep external checkout; do not vendor by default |
| `Nul_Cpu/rtl/core/glacier_*` | `rtl/legacy/glacier/` | Quarantine; reuse only after independent verification |
| `Nul_Cpu/rtl/core/nul_*` | `rtl/legacy/conceptual/` | Quarantine; not computing mechanisms |
| `Nul_Cpu/rtl/gates/` | `rtl/legacy/gates/` | Quarantine; educational blocks with testbenches |
| `Nul_Cpu/rtl/tiny_gpu/`, `simple_tpu/` | `rtl/legacy/accelerators/` | Candidate experiments; require new interfaces and tests |
| `Nul_Cpu/board/`, `layouts/`, `docs/` | `docs/legacy/` | Keep as history, clearly marked non-evidence |
| `docs/` | `docs/` | Keep as the current program documentation root |

The mapping is a destination, not an instruction to move files now.

## 6. New NUL-X tree

Until the legacy tree is retired, create new work under a separate root, for
example:

```
Nul_Cpu/nul_x/
  rtl/
  sim/
  verification/
  software/
  physical/
  benchmarks/
  tools/
```

This keeps the existing `make lint`, `make test`, `make test-v1`, and
`make compare` targets unchanged. When NUL-X is stable, promote `nul_x/*` to
the top-level target layout in one reviewed migration.

## 7. Version-control strategy

Recommended branches:

| Branch | Purpose |
| --- | --- |
| `main` | Reviewed, reproducible baseline and NUL-X integration |
| `baseline/nul-v1` | Frozen V0/V1 reference; tags only |
| `nul-x/phase1-spec` | Architecture, models, and interface specifications |
| `nul-x/phase2-models` | Functional and cycle models |
| `nul-x/phase3-rtl` | NUL-R/NUL-E/NUL-XE RTL |
| `nul-x/phase4-engines` | Vector, neural, and dataflow engines |
| `nul-x/phase5-soc` | Memory, NoC, EPM, and SoC integration |
| `nul-x/phase7-sky130` | NXD-1 physical implementation |

Rules:

- Rebase or merge only after the relevant gate passes.
- Tag every released specification and every verified RTL milestone.
- Never force-push a shared branch.
- Keep generated outputs out of commits.

## 8. Workstreams

### 8.1 Architecture and modeling

- NUL-R profile and ABI.
- NUL-XE descriptor semantics and command ABI.
- CPU microarchitecture targets for NUL-E and NUL-P.
- Memory hierarchy and coherence scope.
- NoC topology and QoS.
- EPM modes and hardware enforcement.
- Security architecture.
- Performance and energy models.

### 8.2 RTL

- NUL-R management core integration.
- NUL-E efficiency core.
- NUL-XE command interface.
- NUL-D dataflow tile.
- Vector and neural engines.
- Memory subsystem and NoC.
- EPM and clock/power control.
- SoC top, pads, and test access.

### 8.3 Verification

- Unit tests for every block.
- Randomized instruction and descriptor tests.
- Formal properties for control, ordering, and security invariants.
- Co-simulation against functional and cycle models.
- FPGA prototyping.
- Gate-level and post-layout regression.

### 8.4 Software

- Assembler and linker.
- LLVM backend and runtime.
- Linux port and drivers.
- SDK, profiler, and trace tools.
- Benchmark harness.

### 8.5 Physical design

- SKY130 de-risking flow.
- Synthesis and timing.
- Floorplan, placement, CTS, routing.
- DRC/LVS/antenna/IR-drop.
- GDSII and shuttle.
- Package, board, and bring-up.

## 9. Phase gates

| Phase | Exit gate |
| --- | --- |
| 0 Audit | Baseline tested, deficiencies documented, NUL-X spec reviewed |
| 1 Specification | ISA/ABI, system, memory, power, security, and verification plans approved |
| 2 Models | Functional and cycle models reproduce baseline tests and predicted tradeoffs |
| 3 CPU/ISA RTL | NUL-R and NUL-E pass unit, randomized, and formal checks |
| 4 Engines | Vector/neural/dataflow blocks pass unit and integration tests |
| 5 SoC | Memory, NoC, EPM, and interrupts pass system tests |
| 6 FPGA | Workloads run on FPGA with measured throughput and power |
| 7 SKY130 | NXD-1 passes DRC/LVS/timing and produces GDSII |
| 8 Commercial prep | PDK/EDA/IP/funding/team prerequisites are in place |
| 9 Product silicon | Fabricated samples pass bring-up and validation |

A phase is not complete because a document exists. It is complete when its
exit gate has evidence.

## 10. Compatibility and deprecation

- V0/V1 remain the compatibility baseline until a NUL-X profile explicitly
  replaces them.
- NUL-X software must not silently depend on V0/V1 encodings.
- NUL-XE descriptors are versioned from the first implementation.
- Deprecating a legacy path requires a decision record, a replacement test,
  and a migration note.
- Legacy Glacier modules are not automatically part of NUL-X. Each candidate
  must be re-specified, re-verified, and re-integrated.

## 11. Risks and controls

| Risk | Control |
| --- | --- |
| Scope explosion | Phase gates; NXD-1 is a reduced demonstrator |
| Breaking V0/V1 | Frozen baseline branch; regression on every change |
| Unverified legacy IP | Quarantine; independent specification and tests |
| Unrealistic performance claims | Models first; measured baselines; no cross-class comparisons |
| Memory subsystem complexity | Start with SRAM/ROM and a simple crossbar; add coherence later |
| Physical-design access | SKY130 de-risking track; commercial track gated by PDK/EDA/funding |
| Security gaps | Dedicated threat model and verification plan before product claims |
| Team/budget | Explicit staffing and funding gates; no advanced-node layout before access |

## 12. Rollback

Every phase must be reversible:

- New RTL lives in a separate tree.
- Existing Makefile targets remain valid.
- Legacy files are not deleted during migration.
- A failed phase can be abandoned without changing the V0/V1 baseline.
- Tags identify the last known-good specification and RTL.

## 13. Immediate next steps

1. Review and approve the Phase 1 specification set in
   [`architecture/`](architecture/) and [`specifications/`](specifications/).
2. Resolve the open decisions U-01 through U-16 in the
   [architecture consistency report](reports/ARCHITECTURE_CONSISTENCY_REPORT.md).
3. Build the functional and cycle models before RTL.
4. Record the CVA6 release, license, debug, and area audit; confirm or replace
   the proposed NUL-R implementation strategy.
5. Define the NXD-1 area budget with a synthesis experiment before committing
   to two CPU cores plus a dataflow tile on SKY130.

See [ROADMAP.md](ROADMAP.md) and the
[Phase 1 consistency report](reports/ARCHITECTURE_CONSISTENCY_REPORT.md).
