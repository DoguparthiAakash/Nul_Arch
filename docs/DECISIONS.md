# Architecture decisions

## Phase 1 structured decision records

These records define the Phase 1 architecture baseline. They are **proposed**
until the Phase 1 specification set is approved. Approval freezes them for
Phase 2 modeling; a later change requires a new record and a version bump.

### DR-01: NUL-R profile

**Context:** NUL-R needs a standard control environment that can reuse
compilers, operating systems, debuggers, and firmware. The profile must be
stable enough to build a model and later an RTL integration against.

**Decision:** Adopt `NUL-R64GC-1.0`: RV64I 2.1, M 2.0, A 2.1, F 2.2, D 2.2,
C 2.0, Zicsr 2.0, Zifencei 2.0, Zicntr 2.0, Zihpm 2.0, M/S/U privilege,
Sv39, 16-entry PMP with 4 KiB granularity, RVWMO 2.0, CLINT, PLIC 1.0.0,
RISC-V Debug 1.0 (compliance to be audited), and LP64D.

**Alternatives:** RV64IMAC only; RV64GC without Sv39; RV32; a NUL-specific
scalar ISA; a commercial application core.

**Consequences:** Standard toolchains and Linux are viable. The profile is
larger than a microcontroller core and requires a Linux-capable verification
effort. Optional extensions such as V, B, Sv48, H, Sstc, AIA, Zicbom, and
Zicboz are excluded from v1.0 and require a profile revision.

**Status:** Proposed. Owner: NUL-R lead. Review: Phase 1 approval.

### DR-02: NUL-R implementation strategy

**Context:** A from-scratch RV64GC application core would consume the program's
limited verification budget and delay the NUL-specific work.

**Decision:** Reuse a pinned CVA6 release for NUL-R in NXD-1 and the first FPGA
prototype. Keep a NUL-owned wrapper for reset, clock, PMP, interrupt, fabric,
and debug adaptation. Do not track CVA6 `main`. Audit the license, debug
compliance, cache configuration, and SKY130 area before RTL integration.

**Alternatives:** Rocket Chip; BOOM; an independent NUL RV64 core; a commercial
core.

**Consequences:** Faster bring-up and a proven Linux-capable core. The program
depends on an external codebase and must accept its verification and license
obligations. If CVA6 fails a documented requirement, the fallback is Rocket
Chip or an independent core, with a new decision record.

**Status:** Proposed, conditional on the audit. Owner: NUL-R lead. Review:
before Phase 3 RTL integration.

### DR-03: NUL-XE command ABI

**Context:** NUL-specific heterogeneous work needs a stable interface that does
not require a custom compiler backend before the semantics are proven.

**Decision:** NUL-XE 1.0 is a memory-mapped interface with a 128-byte
descriptor, a 32-byte completion record, 32-bit free-running SQ/CQ indices,
doorbell and completion registers, four address windows per context, and a
versioned class/opcode space. NXD-1 uses four contexts and 16-entry queues.
There is no CPU instruction encoding in v1.0.

**Alternatives:** A custom instruction-set extension; a CPU trap-handler
interface; a packet-based NoC command format; variable-length descriptors.

**Consequences:** The interface works with any NUL-R implementation and can be
modeled before RTL. Descriptor fetch and doorbell overhead are unmeasured and
must be evaluated in Phase 2. The ABI is frozen for Phase 2; changes require a
version bump.

**Status:** Proposed. Owner: architecture/compiler leads. Review: Phase 1
approval.

### DR-04: NUL-D execution model

**Context:** The dataflow complex is the primary architectural research
subsystem. An unconstrained dataflow model would be difficult to verify and
could deadlock or starve.

**Decision:** NUL-D v0.1 executes guarded, directed acyclic graphs of
token-based operations. A node fires only when inputs, outputs, an engine,
memory dependencies, and energy/security constraints permit. The model uses
static admission, dynamic readiness scheduling, declared memory ranges, and
explicit fences. Cyclic graphs and mutable shared tokens are deferred.

**Alternatives:** A cyclic dataflow machine; a pure von Neumann accelerator; a
systolic array with a fixed schedule; a dynamically compiled graph model.

**Consequences:** The model is analyzable and testable. It may serialize some
memory-conflicting work and may not cover iterative workloads. Phase 2 must
compare it with a matched CPU implementation before claiming an advantage.

**Status:** Proposed. Owner: dataflow lead. Review: Phase 1 approval.

### DR-05: Memory and coherence model

**Context:** Hardware coherence between CPUs and accelerators is expensive to
verify and is not required for a small demonstrator.

**Decision:** NXD-1 has no hardware coherence. NUL-R private SRAM is cacheable
and not shared; shared SRAM and the NUL-D scratchpad are non-cacheable. Every
cross-agent dependency uses a release/acquire fence, doorbell, completion
record, token, or explicit memory edge. Product NUL-X adds CPU-cluster
coherence and an IOMMU in a later phase.

**Alternatives:** A fully coherent NXD-1; a snooping cluster; a directory
protocol; cacheable shared SRAM with software maintenance.

**Consequences:** NXD-1 is simpler to verify but has higher shared-memory
latency and no cache reuse for shared data. Product coherence remains an open
Phase 2 decision.

**Status:** Proposed. Owner: memory lead. Review: Phase 1 approval.

### DR-06: NUL-Fabric topology

**Context:** NXD-1 has four masters and four slaves. A mesh would add routing,
virtual-channel, and deadlock-proof burden without a demonstrated need.

**Decision:** NXD-1 uses a 4x4 crossbar with separate request/response channels,
per-slave arbitration, QoS hints, and response-space reservation. The
agent-facing protocol is topology-independent. Product NUL-X may use a
hierarchical crossbar or a 2D mesh after modeling.

**Alternatives:** A ring; a 2D mesh; a shared bus; a packet-switched NoC.

**Consequences:** The crossbar is simple and verifiable for NXD-1. It may not
scale to the product's bandwidth or wiring needs. Product topology and virtual
channels are Phase 2 decisions.

**Status:** Proposed. Owner: fabric lead. Review: Phase 1 approval.

### DR-07: Power management

**Context:** NXD-1 needs a software-visible power model but cannot afford DVFS,
power gating, retention, or thermal instrumentation.

**Decision:** NXD-1 implements per-block clock gating, a quiesce protocol, a
watchdog, activity counters, and the EPM register ABI. It does not implement
DVFS, power gating, retention, a thermal sensor, or calibrated energy
measurement. Product domains and DVFS pairs are deferred.

**Alternatives:** Clock gating only with no EPM block; full DVFS on NXD-1;
power gating without retention; no power management.

**Consequences:** Software and verification can be developed before the product
power features exist. NXD-1 must not be described as low-power or thermally
managed.

**Status:** Proposed. Owner: power lead. Review: Phase 1 approval.

### DR-08: NXD-1 security baseline

**Context:** A production security stack requires a root of trust, OTP, crypto,
IOMMU, lifecycle management, and side-channel work that NXD-1 cannot support.

**Decision:** NXD-1 provides M/S/U privilege, PMP, Sv39, NUL-XE range windows,
DMA context checking, a debug-lock strap, and a CRC boot-image check. It does
not provide cryptographic secure boot, an IOMMU, attestation, secure update, or
side-channel mitigation. Product NUL-X uses a signed boot chain, OTP key store,
RISC-V IOMMU, and authenticated debug.

**Alternatives:** A full secure boot chain on NXD-1; no security features; a
separate secure element.

**Consequences:** NXD-1 demonstrates isolation mechanics but is not a secure
product. Contexts must not share writable windows because range checking is
coarser than page protection.

**Status:** Proposed. Owner: security lead. Review: Phase 1 approval.

### DR-09: NXD-1 scope and area gate

**Context:** The two-core NXD-1 configuration may exceed a small SKY130
shuttle. The shared-SRAM budget also limits queue depth and graph metadata.

**Decision:** NXD-1 baseline is one NUL-R, one NUL-E0, one NUL-D tile, four
NUL-XE contexts with 16-entry queues, 64 KiB boot ROM, 64 KiB NUL-R private
SRAM, 64 KiB shared SRAM, 32 KiB scratchpad, four DMA channels, and a 4x4
crossbar. NUL-D supports 96 nodes, 192 edges, and 192 tokens. NXD-1A removes
NUL-E0, uses 32 KiB private plus 32 KiB shared SRAM, two DMA channels, and a 3x3
crossbar. The choice is made after synthesis and area evaluation.

**Alternatives:** Commit to two cores without an area gate; start with NXD-1A;
use external DRAM for graph metadata; reduce NUL-XE to two contexts.

**Consequences:** The baseline fits the calculated SRAM budget with about 20 KiB
of shared SRAM left for buffers. The queue depth is the ABI minimum. If
synthesis shows the two-core design does not fit, NXD-1A is the documented
fallback and the lost experiment is the second-core interaction.

**Status:** Proposed, area-gated. Owner: program/physical design leads. Review:
Phase 7 entry, after synthesis.

### DR-10: No final NUL-XE instruction encodings in Phase 1

**Context:** The descriptor ABI and runtime are not stable enough to justify a
custom opcode allocation. A premature encoding would freeze an interface that
may change after modeling.

**Decision:** NUL-XE v1.0 has no CPU instruction encoding. A future revision may
add optional custom instructions in the RISC-V custom opcode space for
doorbells, completion, descriptor prefetch, or scratchpad access. Any such
instruction must have a memory-mapped fallback, be discoverable, be disabled by
default, and be verified against the fallback.

**Alternatives:** Define custom instructions now; use a vendor-specific
co-processor interface; use only MMIO.

**Consequences:** The compiler backend stays standard and the model can be built
first. Doorbell overhead may be material; Phase 2 must measure it before a
custom instruction is justified.

**Status:** Proposed. Owner: architecture/compiler leads. Review: Phase 2
results, then Phase 3 encoding decision.

### DR-11: NUL-P open-source licensing

**Context:** The NUL-P charter requires publicly released RTL, models,
specifications, and benchmarks. The license must permit commercial reuse while
remaining compatible with upstream open-source components that NUL-P may extend.

**Decision:** Release NUL-P RTL under Apache-2.0 or CERN-OHL-P, and documentation
under CC-BY-4.0. The final hardware license and the contribution model are
selected in U-17 after the U-19 build-versus-extend review.

**Alternatives:** GPL-style copyleft; source-available licensing; a dual
open/commercial license.

**Consequences:** Permissive licensing encourages adoption and FPGA use. It
provides no copyleft protection for derivatives and may be incompatible with
copyleft upstream RTL, so U-19 must include a license-compatibility check.
Patent grants, RISC-V trademark use, and compliance-test obligations must be
reviewed before release.

**Status:** Proposed. Owner: program lead. Review: before the first public RTL
release.

### DR-12: Scalar NUL-P with a separate NUL-V complex

**Context:** Phase 1 defines NUL-V as a separate vector complex in the product
configuration. Integrating RVV into NUL-P would duplicate vector ownership and
complicate the core's rename, register-file, and power design.

**Decision:** `NUL-P64-1.0` is scalar RV64GC plus D and issues no RVV
instructions. Vector execution belongs to NUL-V. `NUL-P64GV`, an integrated
scalar-plus-vector variant, is reserved and not specified. U-27 decides whether
NUL-V remains separate or becomes integrated in a later product generation.

**Alternatives:** Integrate RVV 1.0 into NUL-P now; provide vector only through
NUL-V; omit vector from the product entirely.

**Consequences:** NUL-P stays smaller and has a cleaner verification boundary.
Vector performance depends on NUL-V and on the fabric path between the core
cluster and NUL-V. Software must treat vector as a separate capability.

**Status:** Proposed. Owner: CPU/vector leads. Review: Phase 2 modeling.

### DR-13: PLIC for NUL-P 1.0, AIA deferred to 1.1

**Context:** DR-01 excludes AIA from `NUL-R64GC-1.0`, and the NXD-1 platform
uses PLIC 1.0.0. Adopting AIA for NUL-P alone would create two interrupt
architectures in one SoC.

**Decision:** NUL-P 1.0 uses PLIC 1.0.0 and CLINT-style timer interrupts. AIA
(APLIC/IMSIC) is deferred to a coordinated NUL-P/NUL-R 1.1 profile revision.

**Alternatives:** Revise NUL-R and the platform for AIA now; give NUL-P a
private interrupt architecture; defer interrupts to the platform.

**Consequences:** One interrupt architecture is simpler to verify and to support
in firmware. Multi-core and virtualization interrupt scalability is lower until
the 1.1 revision.

**Status:** Proposed. Owner: architecture/interrupt leads. Review: Phase 2.

### DR-14: Cluster-level power domain

**Context:** `POWER_ARCHITECTURE.md` §2.2 defines `PD_CPU_P` at domain level and
lists retention only for `PD_AON`, `PD_CPU_E`, and `PD_MEM`.

**Decision:** NUL-P uses per-cluster (domain-level) DVFS and power gating; no
per-core voltage domains and no NUL-P retention state unless the domain table is
revised.

**Alternatives:** Per-core DVFS and retention, which requires a power-domain
table revision and additional power-delivery verification.

**Consequences:** Lower power-delivery and verification complexity, but coarser
energy control and no fast per-core retention.

**Status:** Proposed. Owner: power/architecture leads. Review: Phase 2 modeling.

### DR-15: NUL-P parameter governance

**Context:** The NUL-P0 and NUL-P1 width, ROB, cache, and queue values are
untested exploration targets. Freezing them now would prejudge the Phase 2
design-space exploration.

**Decision:** All NUL-P microarchitecture values are exploration bounds. Final
values are set only by Phase 2 model results, and any change is recorded with the
model evidence that justified it.

**Alternatives:** Freeze a single design point now; let RTL implementation choose
values without a model.

**Consequences:** Avoids premature commitment and preserves exploration freedom.
It delays fixed RTL parameters and requires disciplined model bookkeeping.

**Status:** Proposed. Owner: architecture lead. Review: Phase 2 results.

### DR-16: Node-normalized evidence rule

**Context:** Process node dominates cross-vendor performance, power, and area
comparisons. An absolute comparison across nodes is not defensible.

**Decision:** Every NUL-P comparison is node-normalized and evidence-labeled. No
superiority claim is permitted without Measured evidence.

**Alternatives:** Absolute comparisons; marketing-style headline claims.

**Consequences:** Claims are defensible but headline numbers are weaker. The
program must record the normalization method and input data for every comparison.

**Status:** Proposed. Owner: performance lead. Review: Phase 2.

### DR-17: Include Sscofpmf in `NUL-P64-1.0`

**Context:** Linux `perf` sampling requires counter-overflow interrupts. Polling
Zihpm counters is inadequate for a performance-core charter.

**Decision:** Add ratified Sscofpmf to `NUL-P64-1.0`. Counter overflow is
signaled by the hart-local counter-overflow interrupt (LCOFI), not through the
PLIC.

**Alternatives:** Polled overflow with Zihpm only; defer Sscofpmf to NUL-P 1.1.

**Consequences:** Small CSR and interrupt cost, much better profiling. The
platform interrupt plan must include LCOFI delivery and the OS must support it.

**Status:** Proposed. Owner: architecture/performance leads. Review: Phase 2.

### DR-18: NPU is NUL-T plus NUL-D, not a separate engine

**Context:** Phase 1 leaves the NUL-N neural complex unspecified. A separate
NPU plus a tensor engine plus NUL-D would duplicate matrix hardware.

**Decision:** The product NPU is NUL-T (tensor engine) plus NUL-D (dataflow
complex). NUL-N is retired as a separate block. The NUL-T/NUL-D work partition
is U-29.

**Alternatives:** Separate NPU and TPU blocks; keep NUL-N as a third engine.

**Consequences:** Less area and a shared compiler, but requires a
`SYSTEM_ARCHITECTURE.md` rename and a clear work partition between dense tensor
work and irregular dataflow.

**Status:** Proposed. Owner: ML architecture lead. Review: Part II approval.

### DR-19: GPU delivered in two stages (G1 compute, G2 graphics)

**Context:** The graphics software stack is very large and would delay a useful
compute block. Phase 1 defines NUL-G as a graphics/media complex; narrowing it
to GPU and moving media to NUL-M requires a `SYSTEM_ARCHITECTURE.md` revision.

**Decision:** Build G1 SIMT compute first (Vortex-style build-vs-adopt decision:
U-33), targeting OpenCL/Vulkan compute. G2 graphics is gated on G1 and team
capacity and is not required for the first unified tape-out candidate.

**Alternatives:** Full graphics GPU at once; no GPU.

**Consequences:** An earlier useful compute block, with graphics delayed.
U-33 decides whether to build or adopt an open SIMT core.

**Status:** Proposed. Owner: GPU lead. Review: Part II approval.

### DR-20: Unified accelerator contract: NUL-XE, IOMMU, explicit coherence

**Context:** A unified SoC needs one command and memory model. Full hardware
coherence for every accelerator is expensive and unproven for this program.

**Decision:** Every DMA-capable accelerator is driven through NUL-XE and
protected by an IOMMU. The CPU cluster is coherent; accelerators are
I/O-coherent or non-coherent with explicit synchronization. New accelerator
classes require a versioned NUL-XE revision or a registered class-extension
table, not a silent extension of NUL-XE 1.0.

**Alternatives:** Full coherence for all blocks; per-block command interfaces; no
IOMMU.

**Consequences:** Simpler verification and explicit synchronization cost.
NUL-XE and IOMMU architecture work is required. This addresses the product
counterpart of CR-23; NXD-1 CR-23 remains open.

**Status:** Proposed. Owner: system architecture/security leads. Review: Part II
approval and a memory-architecture revision.

### DR-21: One power domain per accelerator block; domain-level DVFS

**Context:** The Phase 1 power table has CPU, GPU, NPU, fabric, memory, and I/O
domains, not per-block accelerator domains.

**Decision:** Add `PD_T`, `PD_G`, `PD_M`, `PD_S`, and related domains; use
domain-level DVFS and gating. Requires a `POWER_ARCHITECTURE.md` table revision.

**Alternatives:** Share the existing `PD_NPU`/`PD_GPU` domains; per-core DVFS.

**Consequences:** Independent block power control, but more domain crossings and
isolation verification.

**Status:** Proposed. Owner: power lead. Review: Part II approval.

### DR-22: Royalty-free codecs first (AV1/VP9); patent-pool codecs deferred

**Context:** Media codec patent exposure is a program risk.

**Decision:** Implement AV1 and VP9 decode first, with H.264 baseline as a
compatibility target; defer H.265/VVC. Legal review is U-35.

**Alternatives:** H.265/VVC first; no media block.

**Consequences:** Lower patent risk and a codec coverage gap.

**Status:** Proposed. Owner: media lead. Review: Part II approval and U-35.

### DR-23: Start Phase 2a before formal Phase 1 approval

**Context:** The owner authorized executable reference models of NUL-D, NUL-XE,
their integration, and the NUL-P0 cycle model before the Phase 1 specification
set is formally approved. The models are needed to find specification defects
and to make the Phase 2 plan concrete.

**Decision:** Start Phase 2a immediately. Every Phase 2a artifact is labeled
"Phase 2a, pre-approval" and may be discarded if Phase 1 review changes the
baseline. All Phase 1 hard constraints remain in force: no NUL-X RTL, no
compiler, no Linux port, no floorplan or GDSII, no custom ISA encodings, and no
performance, power, area, thermal, or security claims. CR-22 through CR-25 remain
open.

**Alternatives:** Wait for formal Phase 1 approval; build only paper models.

**Consequences:** Specification defects surface earlier and the Phase 2 plan is
testable. The models are not an approved baseline, and any result may be
invalidated by a Phase 1 change.

**Status:** Accepted (owner decision, 2026-12-04).

## 2026-12-02: NUL-X is a new parallel program, not a V1 rewrite

- Preserve NUL CISC V0 and Hybrid V1 as the working compatibility and research baseline. Do not modify their encodings or delete their test paths during NUL-X work.
- Start NUL-X as a separate architecture program with its own specification, models, RTL tree, verification, software, and physical-design gates. See [NUL_X_SPEC.md](NUL_X_SPEC.md), [MIGRATION_PLAN.md](MIGRATION_PLAN.md), and [ROADMAP.md](ROADMAP.md).
- Do not write NUL-X RTL before the Phase 1 NUL-R profile, NUL-XE descriptor ABI, memory/coherence model, and performance/energy model are reviewed. A specification is not an implementation.
- Keep the V0/V1 Makefile targets working. Freeze the V1 baseline with a commit and tag before the first NUL-X commit.

## 2026-12-02: NUL-R uses RISC-V compatibility; NUL-XE is the differentiator

- NUL-R is the RISC-V-compatible control and general-purpose execution environment. Pin a ratified RV64 profile, privilege architecture, ABI, memory model, and debug specification in Phase 1. Do not invent incompatible replacements for ratified RISC-V instructions.
- NUL-XE is the NUL-specific descriptor-based interface for graph, dataflow, vector, matrix, memory, power, synchronization, and debug operations. It is not a replacement for NUL-R and does not reuse ARM encodings.
- Do not force the independent NUL V0/V1 CISC ISA into RV64 compatibility. V0/V1 remain the legacy baseline; NUL-X software targets NUL-R and NUL-XE.
- Keep NUL-XE encodings unfinalized until the execution model, runtime, and compiler interface are stable. A provisional command ABI must be versioned.

## 2026-12-02: NXD-1 is area-gated and SKY130-based

- The first physical NUL-X demonstrator is NXD-1: one NUL-R management core, one NUL-E core, a simplified NUL-D dataflow engine, NUL-XE command interface, small SRAM, basic DMA, simple NoC/crossbar, interrupt controller, clock gating, basic power experiments, and debug/test.
- Do not commit to the full NXD-1 block set until a synthesis/area experiment proves it fits the selected SKY130 shuttle. If it does not fit, use the documented NXD-1A reduction and record the decision.
- Defer the full NUL-P cluster, large NPU, GPU, production multimedia, high-speed LPDDR/HBM PHY, and advanced packaging.
- Do not treat SKY130 area, timing, or power as representative of an advanced-node product.

## 2026-12-02: Documentation truth reset

- Legacy Glacier marketing pages, die viewers, board renderings, and conceptual RTL are historical artifacts, not evidence of a product, chip, layout, or performance result.
- No document may claim production readiness, TOPS, process node, die area, competitiveness with commercial products, or silicon results without a fabricated and measured device.
- The current evidence is limited to the V0/V1 functional tests and QEMU V0 smoke tests recorded in [NUL_BASELINE.md](NUL_BASELINE.md).
- Update [STATUS.md](STATUS.md), [TODO.md](TODO.md), and the affected legacy pages when a claim is corrected.

## 2026-12-02: Physical design is gated by an commercial-class scoping study

- Treat "commercial-class" as a long-term product ambition, not the next engineering step. commercial-class SoCs require advanced-node PDKs, commercial EDA, custom libraries, SRAM/PHY IP, packaging, validation, software, volume manufacturing, and a large team.
- Make the active deliverable a scoping study: product requirements, funding case, foundry/PDK access, EDA and IP strategy, verification/DFT, packaging, software, staffing, and go/no-go gates. See [COMMERCIAL_SOC_SCOPING.md](COMMERCIAL_SOC_SCOPING.md).
- Keep a small open SKY130 test chip as the recommended technical de-risking path, not as an commercial-class substitute. It would prove RTL-to-GDSII, pads, memory integration, packaging, and board bring-up with open tools. See [PHYSICAL_DESIGN.md](PHYSICAL_DESIGN.md).
- Do not start advanced-node layout until commercial PDK/EDA/IP access, funding, team, and product requirements exist. A GDSII without those prerequisites is not a credible product milestone.
- Do not describe simulation cycles, estimated area, or a test-chip result as commercial-class performance, power, or silicon evidence.

## 2026-12-02: Add NUL Hybrid V1 as a parallel prototype

- Keep the independent NUL CISC V0 ISA and core as the compatibility baseline. V1 preserves every V0 encoding and behaviour instead of switching to an ARM-style fixed-width mode or a CISC-only variable-length mode.
- Use one instruction stream with 32-bit word granularity. A read-only 256-entry opcode map returns instruction length, execution class, control-barrier status, and legality immediately from the first word. V1.0 implements 1- and 2-word forms; the map reserves encodings for 3- and 4-word macros.
- Add a two-entry instruction queue so fetch can overlap execution for ordinary instructions. Stop fetching after a control instruction and resume only when it redirects the PC. Do not add speculation, branch prediction, a cache, or a reorder buffer.
- Fetch only the words named by the map, leave unused queue entries and execution units idle, isolate ALU operands outside active phases, and qualify address/compare logic by decoded operation. These are activity-reduction choices, not measured power claims.
- Add compact CISC forms that do more per fetch: `CMPBR`/`CMPBRL`, `LDWX`/`STWX`, `RMEM`, `LEA`, and `CMOV`. Keep their semantics explicit and use reserved NUL opcode space, not ARM or RISC-V encodings.
- Run V1 as a parallel RTL/ISS target. QEMU continues to model V0 until a V1 translation is implemented. Simulation-cycle comparisons on two small directed images do not establish synthesis timing, general IPC, energy, thermal behaviour, or ARM-level performance.

## 2026-09-30: Replace the RISC-V baseline with NUL CISC V0

- The active baseline ISA is the independent NUL CISC V0 described in [NUL_ISA_V0.md](NUL_ISA_V0.md). The previous RISC-V-oriented decoder/core is not the active architecture.
- Use eight 32-bit general registers and a two-address instruction model. `R7` is the stack pointer by convention; `R0` is writable.
- Keep the first implementation single-issue and microsequenced. The core performs no speculative fetch, has no branch predictor, and sends memory requests only for explicit loads/stores or stack operations. This removes pipeline forwarding and flush complexity from the bring-up baseline.
- Use 32-bit base instruction words and a 64-bit `LDIL` form. PC-relative displacements are scaled in words. This gives extended immediates and memory operands without a variable-byte fetch boundary in V0.
- Use a ready/valid request interface where data transfers on `valid && ready`; the flat test RAM responds in the same cycle. A request stays asserted with stable fields until accepted.
- Use synchronous enables and ALU operand isolation. Do not create a derived gated clock. The core has no cache in V0, so it cannot cause cache tag/data-array activity.
- Reserve opcodes `70`-`7F` for future NUL-specific extensions. Do not reuse another ISA's custom opcode slots.
- Baseline misalignment and illegal-instruction behavior is sticky `illegal_instr` plus halt. A trap vector, interrupts, and recovery are deferred until the execution baseline is stable.

## Evidence limits

These are design choices intended to reduce unnecessary switching and implementation area. They do not establish lower energy, lower temperature, higher throughput, or an ARM replacement. Those claims require a synthesizable implementation, comparable process/clock constraints, representative software, and power/performance/thermal measurements. The microsequenced baseline is selected for correctness and low activity first; its one-instruction-at-a-time execution may reduce throughput compared with a pipelined ARM core.

## 2026-09-30: QEMU is a software execution model for NUL

- Keep the QEMU port in its own upstream checkout at `Nul_Cpu/qemu-upstream`, on branch `nul-cisc-v0`; do not vendor the full QEMU tree into the NUL RTL commit.
- Implement the custom CPU as a TCG system-emulation target. QEMU validates instruction/software behavior; it does not model NUL RTL cycle timing, switching activity, power, or temperature.
- Name the QEMU target `nul32` and the initial machine `nul32-sim`. Windows reserves `nul` as a device path, so the longer build-target name keeps the QEMU source editable in this workspace.
- The bring-up machine loads a flat NUL image at address zero, maps RAM from zero, and provides a test-exit MMIO register at `0x10000000`. This is a development board contract, not a Linux boot ABI.
- A stock ARM or x86 Linux ISO is not compatible with NUL. Linux needs a NUL compiler/toolchain, a kernel architecture port and a NUL boot protocol; a bootable ISO can be packaged after those pieces exist.
- NUL V0 lacks privilege levels, recoverable traps, interrupts, CSRs, and virtual memory. Select and document these in a later privileged-architecture spec before attempting a standard Linux kernel port.

## 2026-12-05: Phase 2a reference models (status record, DR-23)

This is a status record under DR-23, not a new Phase 1 decision.

- Stages 1-7 built executable Python models of NUL-D v0.1, NUL-XE 1.0, their
  integration, seeded fuzzing, and a NUL-P0/P1 trace-driven cycle model on
  branch `phase2a-models`.
- Every artifact is labeled **Modeled (Phase 2a, pre-approval, DR-23)**. The
  models are not an approved baseline and may be discarded if Phase 1 review
  changes the baseline. CR-22 through CR-25 remain open.
- The suite has 354 passing tests. The NUL-P sweep has 288 rows; every energy
  and power field is `0`. No performance, power, energy, area, thermal,
  security, or Linux result is claimed.
- `models/SPEC_FINDINGS.md` records 19 specification findings: 6 High,
  9 Medium, 4 Low. The Phase 1 documents were reviewed but not edited.
- No NUL-X RTL, compiler, Linux port, floorplan, GDSII, custom ISA encoding, or
  final NUL-XE instruction encoding was created.
- See `models/PHASE2A_REPORT.md`, `models/COVERAGE.md`, `models/PROGRESS.md`,
  and `models/SPEC_GAPS.md`.

## 2026-12-20: NUL stays its own architecture

Decided by the project owner. NUL-ISA remains the instruction set of all NUL cores. ARM, x86, RISC-V and other architectures are studied as references, and their good ideas are re-designed into NUL. No second hardware decoder is planned. Cross-checking against RISC-V in QEMU stays as a verification tool. This replaces the open question about adopting a RISC-V subset as the mainline ISA. See `architecture/NUL_SOC.md`.

## 2026-12-22: NUL-N1 and NUL-ISA are the primary core; NUL-mini is frozen

Decided by the project owner ("modify the architecture for our own, like ARM does"). NUL-mini (RV-lite, 8 registers, 8 bits) stays as the frozen bring-up core that produced the real NXD-0 netlist and the gate-level viewer. New work goes into NUL-N1 (NUL-ISA in RTL), the compiler and extensions. New instructions are chosen from mined instruction-pair statistics of compiled programs (`tools/mine_pairs.js`), then specified, put in the simulators and the RTL, and co-simulated.

## 2026-12-25: NUL is a RISC design with its own encoding; we build all supporting software ourselves

Decided by the project owner ("like ARM, let's use only the RISC [style], let us design all the other supports for NUL"). NUL-ISA keeps its own encoding and extensions; it does not become RISC-V plus custom instructions. The cost is accepted: NUL needs its own ABI, object format, assembler, linker, compiler back end, C library and kernel port before any Linux distribution can run (see `NUL_ABI.md`, `NUL_PACKAGING.md`, `NUL_LINUX_PORT.md`). First step: an ELF32 object format (`tools/nulelf.py`, machine number 0x4E55 private until assigned).

## 2026-12-25: NUL mixes RISC with CISC-style extensions

Decided by the project owner: the hybrid is not only RISC. NUL keeps a RISC base (fixed 32-bit, load-store) and adds CISC-style complex instructions as measured extensions (multi-register push/pop first), plus ideas from other families (`NUL_HYBRID_PLAN.md`). Rule unchanged: no instruction without evidence from compiled programs, simulators, RTL and co-simulation.
