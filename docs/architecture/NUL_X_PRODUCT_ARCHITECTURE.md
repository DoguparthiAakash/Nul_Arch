# NUL-X Product Architecture: NUL-P Performance Core and Unified SoC

**Status:** Phase 1 Addendum (combined A + B), Draft 0.4. **Not part of the Phase 1 approval baseline.**
**Evidence label for all content: Specified.** Nothing here is Modeled, Implemented, Verified, Synthesized, Fabricated, or Measured. No performance, power, area, security or capability claims.
**Date:** 2026-12-04
**Combines:** Addendum A (NUL-P core, Draft 0.3) and Addendum B (unified SoC accelerator integration, Draft 0.2) into one document. Content is consolidated from those drafts with editorial corrections for baseline consistency; the open-item and decision tables are consolidated in Part III.
**Depends on:** Phase 1 baseline (`SYSTEM_ARCHITECTURE.md`, `MEMORY_ARCHITECTURE.md`, `POWER_ARCHITECTURE.md`, `SECURITY_ARCHITECTURE.md`), NUL-XE, NUL-D, NUL-Fabric, NUL-EPM. Does not change NXD-1.
**Supersedes:** the earlier NUL-P Addendum A draft filed as `NUL_P_ARCHITECTURE.md` (Draft 0.2).
**How to read:** section numbers (`§N`) inside Part I or Part II refer to that Part. References to other documents name the file explicitly.

## Relationship to the Phase 1 baseline

- Part I is an update to Addendum A. It does not change the Phase 1 approval set.
- Part II introduces NUL-T, NUL-M, NUL-S, and NUL-MC proposals. It also re-partitions two Phase 1 product block names: NUL-N (neural) becomes NUL-T + NUL-D, and NUL-G (graphics/media) is narrowed to GPU with media moving to NUL-M. That re-partition requires a `SYSTEM_ARCHITECTURE.md` revision. Until that revision is approved, the Phase 1 names remain normative.
- Part II requires a `POWER_ARCHITECTURE.md` domain-table revision (DR-21), a memory/coherence revision (DR-20), and a security-architecture revision for NUL-S.
- Part II defines product requirements that address CR-23 (IOMMU/page isolation) and CR-24 (secure boot). It does **not** close either finding for NXD-1; both remain open in the Phase 1 consistency report.
- New NUL-XE classes for NUL-T, NUL-G, NUL-M, and NUL-S require a versioned NUL-XE revision or a registered class-extension table. They are not a silent extension of the frozen NUL-XE 1.0 class space.
- No Phase 2 work, RTL, compiler, floorplan, or GDSII may start before the applicable approval gate.

## Contents

- **Part I:** NUL-P performance core (ISA profile, microarchitecture, power, security, verification)
- **Part II:** Unified SoC accelerator integration (NUL-T, NUL-G, NUL-M, NUL-S, common contract)
- **Part III:** Consolidated registers (open items U-17..U-36, decision records DR-11..DR-22)

# Part I: NUL-P Performance Core

## 1. Mission and charter

- Target: an open, royalty-free RISC-V performance core class that **targets** competitive perf/W and perf/mm² **at equal process node** versus a representative commercial client-class model built from public data.
- No superiority claim is permitted without Measured evidence, and then only node-normalized.
- Openness: RTL, models, specs and benchmarks public. Proposed licenses in DR-11 (Apache-2.0 or CERN-OHL-P hardware; CC-BY-4.0 docs).
- No custom ISA encodings in v1.0.

## 2. Program split

| Class | Target | Purpose |
|---|---|---|
| **NUL-P0** | 4-wide, 128-192 ROB, 32 KiB L1I/L1D, 512 KiB private L2 | Phase 2 reference model; FPGA-feasible subset |
| **NUL-P1** | 6-wide (8-wide as sweep point), 256-512 ROB, 64-128 KiB L1, 1 MiB private L2 | Flagship; gated on Phase 2 sweeps and advanced-node access (U-22) |

All numbers are **exploration targets**, not commitments.

## 3. ISA profiles

**`NUL-P64-1.0`** (scalar; vector lives in NUL-V, see DR-12):

- RV64GC, M/S/U, Sv39, PMP
- Zba, Zbb, Zbs, Zbc, Zicond
- Zicbom, Zicboz, Zihintpause, Zihpm, **Sscofpmf** (counter-overflow interrupts for `perf` sampling, DR-17), Svpbmt, Svnapot
- Crypto, AES/SHA-2 subset (exact list): Zbkb, Zbkc, Zknd, Zkne, Zknh
- Address/cache parameters (proposed; must match NUL-R64GC-1.0 and `MEMORY_ARCHITECTURE.md`, U-18): physical address width 48 bits; cache-line and Zicbom/Zicboz block size 64 B; PMP 16 entries
- Interrupts: **PLIC 1.0.0** (matches platform plan; AIA deferred to NUL-P 1.1, DR-13)
- Debug: RISC-V Debug 1.0

**Variants (separate profiles, not optional features):** `NUL-P64-1.0-Sv48`; `NUL-P64GV` (scalar + integrated RVV) reserved, not specified.

## 4. Vector ownership

NUL-P 1.0 is scalar plus FP (D). Vector execution belongs to the separate **NUL-V** complex per `SYSTEM_ARCHITECTURE.md` §4 and Phase 4. NUL-P issues no RVV instructions in 1.0. Whether NUL-V becomes an integrated `NUL-P64GV` variant is U-27.

## 5. Core microarchitecture (exploration ranges)

| Block | P0 | P1 |
|---|---|---|
| Decode/rename width | 4 | 6 (sweep 8) |
| Fetch | 16-32 B/cycle, decoupled FTQ | 32 B/cycle, decoupled FTQ |
| Branch prediction | TAGE-class, BTB, RAS, indirect | TAGE-SC-L class, multi-level BTB, loop pred. |
| µop cache | optional | ~4K µops (sweep) |
| Macro-op fusion | lui+addi, shift+add (Zba), compare+branch | same plus load-address patterns |
| ROB | 128-192 | 256-512 |
| Issue | distributed schedulers | distributed schedulers |
| Integer ALU | 3-4 | 4-6 |
| FP pipes | 1-2 | 2 |
| LSU | 2 load AGU, 1 store AGU | 2-3 load, 1-2 store |
| Phys. regfile | ~128 int / ~96 FP | ~192-288 int / ~192 FP |
| L1I / L1D | 32 KiB, 8-way | 64-128 KiB, 8-way |
| L2 | **512 KiB private per core**, NINE w.r.t. L1 | **1 MiB private per core**, NINE w.r.t. L1 |
| L3 | shared L3 slice per `MEMORY_ARCHITECTURE.md` §5; victim-fill policy (U-23) | same |
| Prefetch | stride + stream | stride + stream + spatial |

**Cache policy:** L2 is non-inclusive non-exclusive (NINE) relative to L1. L3 victim behavior is defined separately (U-23).

## 6. Pipeline, frequency and timing (parameters to be set in Phase 2)

- Pipeline depth, target frequency, voltage and FO4 budget: **TBD, set by cycle/energy model** (U-21 cannot be evaluated until set).
- Rename width, wakeup/select and ROB are the expected critical structures.
- Initial P0 modeling assumption: 10-12 stage front-to-retire; P1 assumption set after P0 sweeps.

## 7. Rename and recovery

- Free list plus RAT checkpoints at branches (checkpoint count: sweep parameter).
- Mispredict recovery: checkpoint restore; fallback to ROB walk for exceptions and checkpoint exhaustion.
- Precise exceptions at commit; recovery latency recorded as a model output.

## 8. Load/store subsystem

- Separate load queue and store queue; sizes are sweep parameters (initial P0 32/24).
- Store-to-load forwarding with partial-overlap replay.
- Memory disambiguation predictor for speculative loads past unknown-address stores.
- Memory model: RVWMO; Ztso not supported.
- Speculation policy for loads is constrained by §14.

## 9. Address translation

- L1 I/D TLBs, shared L2 TLB, page-walk caches, hardware walker (parallel walks: parameter).
- ASID supported; VMID reserved (no H extension in 1.0).
- TLB shootdown via SBI IPI plus `sfence.vma`; hardware broadcast is not provided in 1.0.

## 10. Coherence and cluster topology

- **Product NUL-P is a coherent agent** in the CPU cluster coherent domain (`SYSTEM_ARCHITECTURE.md` §4).
- Protocol (directory vs. snoop) and L3 organization: **U-20**.
- Cluster: the reference product has **2 NUL-P cores** per cluster (`SYSTEM_ARCHITECTURE.md` §4); 4 cores is a scaling-study parameter only. Cluster L3 slice; QoS classes defined at the fabric interface.
- NXD-1 contains no NUL-P; nothing here changes NXD-1.

## 11. Power and clocking (aligned to `POWER_ARCHITECTURE.md` §2.2)

- NUL-P sits in **`PD_CPU_P`**, a **domain-level** (per-cluster) DVFS and power-gating domain.
- No per-core DVFS and no NUL-P retention state unless the domain table is revised (DR-14).
- Fine-grained clock gating (DR-07), operand isolation, banked register files and structure-level gating of large predictor/µop-cache arrays are in scope.
- Voltage-frequency pairs: **U-09**.
- Race-to-idle policy and energy telemetry counters exposed to firmware.

## 12. PMU, debug and trace

- Zihpm + Sscofpmf: event set (cycles, instret, branch mispredicts, cache/TLB misses, stalls by class), 64-bit counters; counter overflow is signaled by the hart-local counter-overflow interrupt (LCOFI, not routed through PLIC), enabling `perf` sampling.
- RISC-V Debug 1.0: halt/resume, abstract commands, triggers (count: 4).
- Trace transport and encoding: U-24.

## 13. Core boundary interfaces

- Reset, clock, power-domain and isolation controls from NUL-EPM.
- Fabric port with per-request context and security metadata (`NUL-Fabric`).
- Interrupt inputs from PLIC; timer from CLINT-style mtime/mtimecmp.
- Debug module attachment, trace port, DFT ports.

## 14. Speculation security

- Threat model: Spectre-class transient execution, cache and predictor side channels, cross-privilege and cross-context leakage.
- Required baseline: predictor/BTB state flush or partition on privilege and context switch; cache way or set partitioning option for secure contexts; no speculative forwarding across privilege boundary.
- **Speculation-barrier mechanism:** RISC-V has no ratified speculation-barrier instruction, so NUL-P defines a documented software sequence: `fence`, then a write to a predictor-flush CSR in the vendor-defined CSR space, then `fence`. This adds no new instruction encodings. U-25 fixes the CSR address, semantics and cost. The CSR is implementation-defined and must be discoverable; a portable software fallback remains required.
- Final posture must be reconciled with `SECURITY_ARCHITECTURE.md` before any security claim. **No security claim is made for NUL-P.**

## 15. RAS

- Parity on L1; SECDED ECC on L2/L3 and register files (register-file ECC vs. parity: U-26).
- Error reporting via local interrupts and status CSRs; cache scrub policy defined with NUL-EPM.

## 16. DFT

- Full scan, MBIST for all SRAMs, test wrappers, clock controllability for scan. Details with the physical-design plan.

## 17. Evaluation plan (Phase 2 onward, after approval)

1. Functional model: scalar RV64GC golden model (Spike/Sail).
2. Cycle model: parameterized OoO model (gem5 or custom); sweep width, ROB, caches, predictors, starting with NUL-P0.
3. Energy model: per-structure tables from open-PDK data, labeled **Modeled**.
4. Workloads: suite per **U-16** (e.g., Embench, CoreMark-Pro, STREAM, pointer-chasing, mixed traces).
5. Baselines at equal node: CVA6, SonicBOOM, and a representative commercial client-class model from public data.
6. Metrics (node-normalized): IPC, perf/W, perf/mm², energy per instruction, power density (W/mm²), temperature, mispredict-energy share.
7. Evidence labels advance only with reproducible artifacts.

## 18. Verification strategy

- riscv-arch-test, riscv-tests; randomized co-simulation against the golden model (riscv-dv style).
- **Memory ordering:** herd7 litmus tests, bounded model checking of ordering rules, randomized co-simulation. Full formal RVWMO proof is out of scope.
- Formal checks on privilege transitions and LSU invariants where tractable.
- Fabric deadlock proof is a CR-22 obligation that this document does not discharge.

## 19. Next step on approval

Phase 2: NUL-P0 cycle and energy model alongside NUL-R/NUL-XE/NUL-D functional models. No NUL-P RTL until sweeps and U-19 justify a design point.

# Part II: Unified SoC Accelerator Integration

## 1. Goal

One open SoC family: CPU (NUL-P/E/R), tensor, dataflow, vector, GPU, media and security blocks sharing one memory system, one command interface, one power manager.

## 2. Block map (no duplicate engines)

| Requested | NUL-X block | Notes |
|---|---|---|
| CPU big/little | NUL-P / NUL-E | Addendum A |
| TPU (dense matrix) | **NUL-T** (new): systolic/tensor array | GEMM, conv, attention; INT8/FP8/BF16/FP16 (formats: U-31) |
| NPU | **NUL-T + NUL-D** as a system-level "NPU" | NPU is a name for the combination, not a third engine (DR-18) |
| Irregular dataflow, DSP-like | NUL-D (specified) | guarded DAG v0.1 |
| SIMD/vector, DSP | NUL-V (planned, Phase 4) | |
| GPU | **NUL-G** (proposed) | compute first, graphics later (DR-19) |
| Video/ISP/display | **NUL-M** (new) | encode/decode, ISP, display controller; AV1/VP9 first (open, royalty-free) |
| Security | **NUL-S** (new) | root of trust, secure boot, key store; product counterpart of CR-24, NXD-1 remains open |
| Memory | NUL-MC | LPDDR/DDR controller, SLC |

**Block-name reconciliation:** Phase 1 defines **NUL-N** as the neural complex and **NUL-G** as the graphics/media complex. Part II proposes NUL-N = NUL-T + NUL-D and NUL-G = GPU with media moved to NUL-M. This is a re-partition requiring a `SYSTEM_ARCHITECTURE.md` revision; until approved, the Phase 1 names remain normative.

## 3. Common integration contract

- **Command path:** every accelerator is driven through **NUL-XE** (128-byte descriptor, 32-byte completion, per-context queues and address windows). No final NUL-XE instruction encodings (existing constraint). Class-specific payloads ride in descriptor opcodes defined per block. NUL-XE 1.0 defines the common descriptor/queue ABI, not block-specific opcodes; adding NUL-T/G/M/S classes requires a versioned NUL-XE revision or a registered class-extension table.
- **Memory:** unified physical memory behind a shared system-level cache. CPU cluster is cache-coherent; accelerators are **I/O-coherent or non-coherent via explicit sync** (CPU coherence protocol: U-20; accelerator coherence mode: U-30; DR-20).
- **Isolation:** an **IOMMU/SMMU is required** for every accelerator with DMA in the product SoC. This defines the product requirement that addresses CR-23. RISC-V IOMMU spec as baseline. NXD-1 CR-23 remains open.
- **Fabric:** NUL-Fabric carries context ID and security metadata on every request; QoS classes per block.
- **Power:** one power domain per block (`PD_T`, `PD_G`, `PD_M`, `PD_S`, etc.), domain-level DVFS and gating under NUL-EPM; table revision DR-21.
- **Interrupts:** PLIC 1.0.0 (DR-13); AIA revisit in 1.1.
- **Software:** single runtime and graph-compiler front end (MLIR-based, U-32); open driver model per block.

## 4. Block outlines (exploration level)

**NUL-T (tensor):** parameterized MAC array (sweep 16x16 to 128x128), local SRAM scratchpad with double buffering, DMA descriptors submitted through NUL-XE (system DMA or a local DMA engine), sparsity and quantization support (U-31). Descriptor-driven; no instruction stream.

**NUL-G (GPU):** two-stage plan.
- *G1, GPGPU:* RISC-V-based SIMT compute (Vortex-style ideas; build vs. adopt: U-33), OpenCL/Vulkan-compute target.
- *G2, graphics:* tile-based raster, texture units, Vulkan via Mesa. Gated on G1 and team capacity; not required for the first unified tape-out candidate.

**NUL-M (media):** decode first (AV1, VP9, H.264 baseline), then encode, ISP, display. H.265/VVC deferred (patent pools; DR-22).

**NUL-S (security):** immutable boot ROM, measured/secure boot, key storage, crypto offload. Defines the product counterpart of CR-24; NXD-1 remains open. Required before any security claim.

## 5. Constraints and honest scoping

- Unified SoC area and power are **not evaluated**; U-34 requires per-block area/energy models before any integration decision.
- SKY130 can demonstrate methodology for small blocks only. A unified SoC is an advanced-node target, blocked on U-22.
- The software stack (compiler, runtime, drivers, Vulkan/OpenCL) is likely the largest effort, larger than RTL.
- Recommended build order: NUL-P0 model, then NUL-T, then NUL-S, then NUL-G1, then NUL-M, then NUL-G2.

## 6. Phase placement

- Addendum review: this document, spec only.
- Phase 2: NUL-P0 and NUL-D baseline models first; a NUL-T model is a Phase 2b candidate after the NUL-XE class extension and U-29 work partition are defined. No RTL.
- Do not start Phase 2, RTL, compiler, floorplan or GDSII before Phase 1 and this addendum are approved.

# Part III: Consolidated Registers

## III.1 Open items

Phase 1 owns U-01..U-16. Part I owns U-17..U-27. Part II owns U-28..U-36. CR-22..CR-25 carry over from the consistency report.

| ID | Item |
|---|---|
| U-17 | Final open-source licenses and contribution model |
| U-18 | Confirm PA width, cache-line/block size and PMP entry count against NUL-R64GC-1.0 and `MEMORY_ARCHITECTURE.md` |
| U-19 | Build vs. extend: evaluate SonicBOOM/XiangShan as starting point vs. clean-sheet RTL; **resolve before freezing the profile** |
| U-20 | Coherence protocol (directory vs. snoop) and L3 organization |
| U-21 | Timing feasibility of wide rename/ROB on available nodes (needs §6 parameters) |
| U-22 | Team, funding, PDK access (blocks advanced node) |
| U-23 | L3 victim-fill policy |
| U-24 | Trace transport and encoding |
| U-25 | Predictor/BTB flush or partition mechanism |
| U-26 | Register-file ECC vs. parity |
| U-27 | NUL-V integration: separate vs. `NUL-P64GV` |
| U-28 | NUL-T array size and number format set |
| U-29 | NUL-T vs. NUL-D work partition and compiler split |
| U-30 | Accelerator coherence mode (I/O-coherent vs. non-coherent) |
| U-31 | Quantization/sparsity formats |
| U-32 | Compiler/runtime stack (MLIR-based) and driver model |
| U-33 | NUL-G build vs. adopt (open SIMT GPU cores) |
| U-34 | Per-block area/energy budgets for unified SoC |
| U-35 | NUL-M codec scope and patent exposure |
| U-36 | NUL-S root of trust design |
| Carried | CR-22..CR-25 from the consistency report |

## III.2 Decision records (to add to `DECISIONS.md`)

Phase 1 owns DR-01..DR-10. Part I owns DR-11..DR-17. Part II owns DR-18..DR-22.

### Part I decisions (DR-11..DR-17)

**DR-11: Open-source licensing**
- Context: program goal is an open CPU avoiding vendor lock-in.
- Decision: Apache-2.0 or CERN-OHL-P for RTL; CC-BY-4.0 for docs (final choice U-17).
- Alternatives: GPL-style copyleft; source-available.
- Consequences: permissive reuse; limits upstream-code compatibility (check U-19).
- Status: Proposed.

**DR-12: Scalar NUL-P with separate NUL-V**
- Context: Phase 1 defines NUL-V as a separate vector complex.
- Decision: `NUL-P64-1.0` has no RVV; `NUL-P64GV` reserved.
- Alternatives: integrated RVV in NUL-P.
- Consequences: smaller core, clean interface; vector perf depends on NUL-V.
- Status: Proposed.

**DR-13: PLIC for NUL-P 1.0, AIA deferred to 1.1**
- Context: DR-01 excludes AIA from NUL-R64GC-1.0; platform uses PLIC 1.0.0.
- Decision: one interrupt architecture per SoC; revisit AIA for 1.1 together with NUL-R.
- Alternatives: revise NUL-R and platform for AIA now.
- Consequences: simpler, consistent; lower multi-core/virtualization scalability.
- Status: Proposed.

**DR-14: Cluster-level power domain**
- Context: `POWER_ARCHITECTURE.md` §2.2 defines `PD_CPU_P` at domain level; retention only for `PD_AON`, `PD_CPU_E`, `PD_MEM`.
- Decision: per-cluster DVFS/gating; no per-core domains and no NUL-P retention.
- Alternatives: per-core domains (requires domain-table revision).
- Consequences: lower power-delivery complexity; coarser energy control.
- Status: Proposed.

**DR-15: Parameter governance**
- Context: §5 values are untested targets.
- Decision: all microarchitecture values are exploration bounds; final values are set only by Phase 2 model results.
- Alternatives: freeze values now.
- Consequences: avoids premature commitment; delays RTL parameters.
- Status: Proposed.

**DR-16: Node-normalized evidence rule**
- Context: process node dominates cross-vendor comparisons.
- Decision: every comparison is node-normalized and evidence-labeled; no superiority claim without Measured evidence.
- Alternatives: absolute comparisons.
- Consequences: defensible claims; weaker headline numbers.
- Status: Proposed.

**DR-17: Include Sscofpmf in `NUL-P64-1.0`**
- Context: Linux `perf` sampling requires counter-overflow interrupts; polling is inadequate for a performance-core charter.
- Decision: add ratified Sscofpmf; overflow via hart-local LCOFI.
- Alternatives: polled overflow (Zihpm only), defer to 1.1.
- Consequences: small CSR/interrupt cost; much better profiling. Must be reflected in the platform interrupt plan.
- Status: Proposed.

### Part II decisions (DR-18..DR-22)

**DR-18: NPU is NUL-T plus NUL-D, not a separate engine.**
- Context: avoid duplicate matrix hardware; Phase 1 leaves NUL-N unspecified.
- Decision: one tensor engine (NUL-T) and the existing dataflow complex (NUL-D) form the NPU. NUL-N is retired as a separate block.
- Alternatives: separate NPU and TPU blocks; keep NUL-N as a third engine.
- Consequences: less area and a shared compiler, but requires a `SYSTEM_ARCHITECTURE.md` rename and a NUL-T/NUL-D work partition (U-29).
- Status: Proposed.

**DR-19: GPU delivered in two stages (G1 compute, G2 graphics).**
- Context: the graphics software stack is very large. Phase 1 defines NUL-G as a graphics/media complex; this decision narrows NUL-G to GPU and moves media to NUL-M, requiring a `SYSTEM_ARCHITECTURE.md` revision.
- Decision: build G1 SIMT compute first; G2 graphics is gated on G1 and team capacity and is not required for the first unified tape-out candidate.
- Alternatives: full graphics GPU at once; no GPU.
- Consequences: earlier useful compute block; graphics delayed. U-33 decides build vs. adopt.
- Status: Proposed.

**DR-20: Unified accelerator contract: NUL-XE command path, IOMMU isolation, and explicit coherence.**
- Context: one command and memory model is required for a unified SoC; full hardware coherence for every accelerator is expensive.
- Decision: every DMA-capable accelerator is driven through NUL-XE and protected by an IOMMU. The CPU cluster is coherent; accelerators are I/O-coherent or non-coherent with explicit synchronization. New accelerator classes require a versioned NUL-XE revision.
- Alternatives: full coherence for all blocks; per-block command interfaces; no IOMMU.
- Consequences: simpler verification and explicit sync cost; NUL-XE and IOMMU architecture work is required. Does not close CR-23 for NXD-1.
- Status: Proposed.

**DR-21: One power domain per accelerator block; domain-level DVFS only.**
- Context: the Phase 1 power table has CPU, GPU, NPU, fabric, memory, and I/O domains, not per-block accelerator domains.
- Decision: add `PD_T`, `PD_G`, `PD_M`, `PD_S` and related domains; use domain-level DVFS and gating. Requires a `POWER_ARCHITECTURE.md` table revision.
- Alternatives: share existing `PD_NPU`/`PD_GPU` domains; per-core DVFS.
- Consequences: independent block power control; more domain crossings and isolation verification.
- Status: Proposed.

**DR-22: Royalty-free codecs first (AV1/VP9); patent-pool codecs deferred.**
- Context: media codec patent exposure is a program risk.
- Decision: implement AV1 and VP9 decode first, with H.264 baseline as a compatibility target; defer H.265/VVC. Legal review is U-35.
- Alternatives: H.265/VVC first; no media block.
- Consequences: lower patent risk and a codec coverage gap.
- Status: Proposed.
