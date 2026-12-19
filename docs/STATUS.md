> **Outdated (2026-12-19).** This page predates the RTL, layout and cluster work. Current state: `docs/index.md` and `docs/VERIFICATION.md`.

# NUL architecture status

Updated 2026-12-04.

## Program phase

Phase 0 (NUL V1 audit and baseline freeze) is complete. Phase 1 (NUL-X
architecture specification) is complete as a **specification baseline** and is
awaiting approval. Phase 2 (architecture simulation) has not started.

There is no NUL-X RTL, functional model, compiler, Linux port, FPGA build,
floorplan, GDSII, or silicon. The only implemented and tested CPU is the legacy
NUL CISC V0/V1 baseline.

- Audit: [NUL_V1_AUDIT.md](NUL_V1_AUDIT.md)
- Reproducible baseline: [NUL_BASELINE.md](NUL_BASELINE.md)
- Implemented V0/V1 architecture: [EXISTING_ARCHITECTURE.md](EXISTING_ARCHITECTURE.md)
- Phase 0 NUL-X concept: [NUL_X_SPEC.md](NUL_X_SPEC.md)
- Migration plan: [MIGRATION_PLAN.md](MIGRATION_PLAN.md)
- Roadmap: [ROADMAP.md](ROADMAP.md)
- Phase 1 consistency review: [reports/ARCHITECTURE_CONSISTENCY_REPORT.md](reports/ARCHITECTURE_CONSISTENCY_REPORT.md)

## Baseline and prototype

- Baseline commit: `430e9f5`; annotated tag: `nul-v1-baseline`. The V0/V1 RTL,
  tests, and Phase 0 documentation are frozen in that commit.
- ISA baseline: independent NUL CISC V0; see [NUL_ISA_V0.md](NUL_ISA_V0.md).
- Prototype: NUL Hybrid V1 adds a fixed instruction-size map, a two-entry fetch
  queue, and compact CISC forms while keeping every V0 encoding; see
  [NUL_ISA_V1.md](NUL_ISA_V1.md).
- V0 core: `Nul_Cpu/rtl/nul_core_top.v`, an in-order, single-issue
  microsequencer with a ready/valid instruction/data interface, two-address ALU
  operations, memory operands, branches, and stack operations.
- V1 core: `Nul_Cpu/rtl/nul_core_v1.v` plus the read-only map in
  `Nul_Cpu/rtl/nul_decode_map.v`. V1 is a parallel RTL/ISS prototype, not the
  QEMU target and not a measured replacement for V0.
- QEMU: `qemu-system-nul32` models V0 only; it is not Linux-capable.
- Test SoCs: `Nul_Cpu/tb/nul_soc.v` for V0 and `Nul_Cpu/tb/nul_soc_v1.v` for
  V1, both flat 16 KiB simulation RAM models with a `tohost` word.
- Legacy: `glacier_xt_core.v` is retained as a zero-wait adapter for the old
  word-only port shape. Legacy Glacier product/die claims remain historical
  artifacts, not evidence.

## Phase 1 architecture set

| Document | Status |
| --- | --- |
| [NUL-X overview](architecture/NUL_X_OVERVIEW.md) | Specified, revision 1.0 |
| [System architecture](architecture/SYSTEM_ARCHITECTURE.md) | Specified, revision 1.0 |
| [NUL-R architecture](architecture/NUL_R_ARCHITECTURE.md) | Specified, profile `NUL-R64GC-1.0` |
| [Hybrid ISA](architecture/HYBRID_ISA.md) | Specified, no custom instruction in v1.0 |
| [Dataflow architecture](architecture/DATAFLOW_ARCHITECTURE.md) | Specified, NUL-D v0.1 |
| [Memory architecture](architecture/MEMORY_ARCHITECTURE.md) | Specified, NXD-1 non-coherent |
| [NoC architecture](architecture/NOC_ARCHITECTURE.md) | Specified, NUL-Fabric 1.0 |
| [Power architecture](architecture/POWER_ARCHITECTURE.md) | Specified, NXD-1 clock gating only |
| [Security architecture](architecture/SECURITY_ARCHITECTURE.md) | Specified, NXD-1 baseline |
| [NXD-1 specification](architecture/NXD1_SPEC.md) | Specified, area-gated |
| [NUL-XE specification](specifications/NUL_XE_SPEC.md) | Specified, NUL-XE 1.0 |
| [ISA specification](specifications/ISA_SPEC.md) | Specified, compliance index |
| [Interface specification](specifications/INTERFACE_SPEC.md) | Specified, signal conventions |
| [Memory specification](specifications/MEMORY_SPEC.md) | Specified, normative map |
| [Power specification](specifications/POWER_SPEC.md) | Specified, EPM 1.0 |
| [Verification requirements](specifications/VERIFICATION_REQUIREMENTS.md) | Specified, Phase 1 plan |
| [Consistency report](reports/ARCHITECTURE_CONSISTENCY_REPORT.md) | Phase 1 review complete |

All Phase 1 documents carry the **Specified** label only. No NUL-X block is
Modeled, Implemented, Verified, Synthesized, Fabricated, or Measured.

## Phase 1 Addenda: NUL-P and unified SoC (outside the approval baseline)

- [NUL-X product architecture](architecture/NUL_X_PRODUCT_ARCHITECTURE.md) is
  **Draft 0.4, Specified**. Part I defines the NUL-P0 reference model, the
  NUL-P1 flagship target, the scalar `NUL-P64-1.0` profile, Sscofpmf, PLIC
  interrupts, and cluster-level power. Part II proposes NUL-T, NUL-G, NUL-M,
  NUL-S, NUL-MC, and a unified NUL-XE/IOMMU accelerator contract.
- The addenda add DR-11 through DR-22 and open items U-17 through U-36. They do
  not change the Phase 1 acceptance assessment or the 17-document baseline.
- Part II re-partitions the Phase 1 NUL-N and NUL-G names and requires
  `SYSTEM_ARCHITECTURE.md`, `POWER_ARCHITECTURE.md`, memory, and security
  revisions. It addresses the product counterparts of CR-23 and CR-24; neither
  finding is closed for NXD-1.
- No NUL-P, NUL-T, NUL-G, NUL-M, or NUL-S RTL is authorized. Phase 2 starts
  with the NUL-P0 and NUL-D baseline models; NUL-T modeling is a Phase 2b
  candidate after the NUL-XE class extension and U-29 work partition.

## Current verification state

The V0 baseline passed `make lint` with `-Wall` and the Verilator C++ `--trace`
build. `make test` ran the directed smoke program against periodic-backpressure
flat RAM and matched 105 RTL commits instruction-by-instruction against the
Python NUL ISS. A second directed program confirmed unknown opcodes are
rejected.

`make lint-v1` and `make test-v1` pass for the V1 core. The V1 directed test
covers every new instruction and matched 83 RTL commits against the ISS. The
unchanged V0 smoke program also passes on V1 with 105 matching commits, and the
illegal-instruction test is rejected after 3 cycles.

`make compare` runs identical V0-compatible images on both RTL models. The smoke
program takes 243 V0 cycles versus 220 V1 cycles, a 9.5% simulation-cycle
reduction. The straight-line `bench_alu` image takes 139 versus 93 cycles, a
33.1% reduction. These are functional-simulation counts from the flat-memory
testbench, not synthesis timing or a general performance claim.

The separate QEMU `nul32` target builds from its upstream source checkout;
`make qemu-test` passes arithmetic/branch/image-load/test-exit and
illegal-instruction cases. QEMU is an ISA/software model, not an RTL timing,
power, or thermal model. It currently models V0 only. QEMU has smoke coverage
only and is not Linux-capable. The supplied test ISO was identified as x86 Linux
2.6.34.14 and rejected as illegal NUL code at PC `0x8008`. See
[lint_baseline.txt](lint_baseline.txt) and
[QEMU_NUL_BRINGUP.md](QEMU_NUL_BRINGUP.md). The checked-in old
`commit_trace.csv` and `waves.vcd` are legacy artifacts and are not evidence for
this baseline.

## Known gaps

- Phase 1 is not approved yet. Phase 2 modeling must not start until approval.
- No NUL-X functional model, cycle model, or energy model exists.
- No NUL-X RTL, compiler, runtime, firmware, Linux port, or FPGA build exists.
- CVA6 release selection, license review, debug compliance, and SKY130 area are
  unresolved.
- NUL-E0 pipeline and area are undefined.
- NUL-D PE count, buffer size, and scheduling cost are unmodeled.
- NXD-1 shared-SRAM and graph budgets are calculated from field sizes, not
  synthesis. The two-core configuration may not fit a small SKY130 shuttle.
- NXD-1 has no IOMMU, cryptographic secure boot, DVFS, power gating, retention,
  thermal sensor, or side-channel mitigation.
- No synthesis/PPA, workload benchmark suite, calibrated energy, or thermal
  measurement exists.
- No physical-design database, pad ring, SRAM/ROM subsystem, DRC/LVS signoff,
  package, board, or silicon measurement exists.
- The 16 KiB flat memory is simulation-only and must not be treated as chip
  memory.
- V1 has no QEMU decoder, randomized RTL/ISS comparison, or 3-/4-word forms.
- Historical fusion/interconnect and experimental cores are not wired into the
  active NUL test SoC and may contain legacy ISA assumptions.

## Evidence boundaries

- Simulation cycles are not timing.
- Estimated area or power is not a measurement.
- A specification is not an implementation.
- NXD-1 is a demonstrator, not a product SoC.
- NXD-1 must not be described as secure, low-power, Linux-capable, or
  commercial-class.
- No NUL-X performance, energy, area, or thermal claim is made in Phase 1.

## Next gate

Review and approve the Phase 1 specification set, including the consistency
report. On approval, Phase 2 may begin with a functional model of NUL-R,
NUL-XE, and NUL-D. Until then, do not start NUL-X RTL, a compiler, a Linux port,
floorplanning, or GDSII work.

## Phase 2a model status (2026-12-05)

DR-23 authorized a pre-approval Phase 2a modeling pass. Stages 1-7 are complete
on branch `phase2a-models`; this is not Phase 1 approval and does not replace an
approved Phase 2 baseline.

- Executable Python reference models exist for NUL-D v0.1, NUL-XE 1.0, their
  integration, seeded fuzzing, and a NUL-P0/P1 trace-driven cycle model.
- The suite has 354 passing tests. The NUL-P sweep has 288 rows; all energy and
  power fields are `0`.
- `models/SPEC_FINDINGS.md` records 19 specification findings (6 High,
  9 Medium, 4 Low). Phase 1 documents were not edited.
- `models/COVERAGE.md` maps requirements to tests and lists model limits.
  `models/SPEC_GAPS.md` records unspecified behavior and model choices.
- These are **Modeled (Phase 2a, pre-approval, DR-23)** artifacts. They are not
  performance, power, energy, area, thermal, security, or Linux evidence and
  may be discarded if the Phase 1 baseline changes.
- The earlier statement that Phase 2 has not started remains correct for
  approved Phase 2 work. Phase 2a is the pre-approval exception authorized by
  DR-23. No NUL-X RTL, compiler, Linux port, floorplan, or GDSII work exists.
