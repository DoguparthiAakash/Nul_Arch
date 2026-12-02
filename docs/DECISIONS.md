# Architecture decisions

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
- No document may claim production readiness, TOPS, process node, die area, Apple/NVIDIA competitiveness, or silicon results without a fabricated and measured device.
- The current evidence is limited to the V0/V1 functional tests and QEMU V0 smoke tests recorded in [NUL_BASELINE.md](NUL_BASELINE.md).
- Update [STATUS.md](STATUS.md), [TODO.md](TODO.md), and the affected legacy pages when a claim is corrected.

## 2026-12-02: Physical design is gated by an Apple-class scoping study

- Treat "Apple-like" as a long-term product ambition, not the next engineering step. Apple-class SoCs require advanced-node PDKs, commercial EDA, custom libraries, SRAM/PHY IP, packaging, validation, software, volume manufacturing, and a large team.
- Make the active deliverable a scoping study: product requirements, funding case, foundry/PDK access, EDA and IP strategy, verification/DFT, packaging, software, staffing, and go/no-go gates. See [APPLE_CLASS_SCOPING.md](APPLE_CLASS_SCOPING.md).
- Keep a small open SKY130 test chip as the recommended technical de-risking path, not as an Apple-class substitute. It would prove RTL-to-GDSII, pads, memory integration, packaging, and board bring-up with open tools. See [PHYSICAL_DESIGN.md](PHYSICAL_DESIGN.md).
- Do not start advanced-node layout until commercial PDK/EDA/IP access, funding, team, and product requirements exist. A GDSII without those prerequisites is not a credible product milestone.
- Do not describe simulation cycles, estimated area, or a test-chip result as Apple-class performance, power, or silicon evidence.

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
