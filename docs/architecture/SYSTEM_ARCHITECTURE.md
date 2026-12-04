# NUL-X system architecture

Revision 1.0, 2026-12-02.

This document defines the top-level NUL-X system contract: agents, address
spaces, boot, reset, clocks, interrupts, system control, and the relationship
between the product architecture and NXD-1. Detailed block behaviour is in the
linked architecture and specification documents.

## 1. System goals and constraints

NUL-X must:

- run a RISC-V-compatible control and general-purpose environment,
- support descriptor-driven heterogeneous engines,
- support dataflow graphs with explicit dependencies,
- provide bounded, analysable memory ordering,
- scale from one core to a multi-core product,
- expose power and thermal state to software while enforcing hardware limits,
- remain verifiable block-by-block and at system level.

NUL-X must not assume:

- implicit cache coherence between CPUs and accelerators,
- that all engines implement every precision or operation,
- that DRAM is present,
- that a thermal sensor or DVFS regulator is present,
- that the first demonstrator can fit the product configuration.

## 2. Agents and responsibilities

| Agent | Can initiate memory traffic | Can program NUL-XE | Interrupt role | NXD-1 |
| --- | --- | --- | --- | --- |
| NUL-R | Yes | Yes | Receives M/S interrupts | Yes |
| NUL-E | Yes | No (unless explicitly delegated) | Receives M-mode CLINT interrupts | Yes (NUL-E0) |
| NUL-P | Yes | No | Receives interrupts | No |
| NUL-XE command processor | Yes (descriptor fetch, completion) | Yes (queue control) | Raises completion/error interrupts | Yes |
| NUL-D | Yes (graph/token memory) | No | None; completion via XE | Yes |
| DMA | Yes | No | Raises completion/error interrupts | Yes |
| Debug | Yes (when authenticated) | No (read-only status; authenticated halt/resume) | None | Yes |
| EPM | Limited (counters, control) | No | Raises thermal/error interrupts | Yes |

Only NUL-R M-mode firmware or a secure monitor may program the NUL-XE global
control registers. An authenticated debug agent may read status and halt or
resume a context through the debug module, but it must not program global queue
control or bypass context isolation. NUL-E may submit work only if a future
product explicitly delegates a context to it; NXD-1 does not.

## 3. Execution environments

### 3.1 NUL-R

NUL-R is the RISC-V-compatible control environment. It runs M-mode firmware,
an S-mode operating system, and U-mode applications. It owns boot, interrupt
handling, memory protection, power policy, and NUL-XE queue management.

The NUL-R profile is `NUL-R64GC-1.0`, defined in
[NUL_R_ARCHITECTURE.md](NUL_R_ARCHITECTURE.md). It is RV64GC with M/S/U,
Sv39, PMP, CLINT, PLIC, and RVWMO.

### 3.2 NUL-E and NUL-P

NUL-E is the efficiency CPU class. The product target is an in-order,
cluster-coherent RV64GC core. NUL-P is the performance CPU class: out-of-order,
wider, deeper, and larger-cached. Neither is implemented in Phase 1.

NXD-1 uses **NUL-E0**, a reduced experimental core: RV64IMAC, M-mode only, no
MMU, no FPU, and no data cache. NUL-E0 is a worker/offload core, not a
Linux-capable application core. Its exact pipeline is a Phase 3 decision.

### 3.3 NUL-XE

NUL-XE is a memory-mapped command interface. A context submits 128-byte
descriptors through a submission queue and receives 32-byte completion records.
NUL-XE is not an instruction-set extension in 1.0. The optional custom
instruction path is defined in [HYBRID_ISA.md](HYBRID_ISA.md) and is not
required for correctness.

### 3.4 NUL-D

NUL-D executes directed acyclic graphs of operations. Nodes become eligible
when all input tokens are present, output space exists, an engine is available,
memory dependencies are satisfied, and energy/security constraints permit
execution. NUL-D is described in
[DATAFLOW_ARCHITECTURE.md](DATAFLOW_ARCHITECTURE.md).

## 4. Product configuration

The reference product configuration is:

- four NUL-E cores, clustered with a shared L2,
- two NUL-P cores, each with private L1 and L2,
- a coherent CPU cluster domain,
- NUL-V vector complex,
- NUL-N neural complex,
- NUL-D dataflow complex,
- NUL-G graphics/media complex,
- 8-16 MiB aggregate on-chip SRAM as a research target,
- external LPDDR/HBM-class DRAM,
- NUL-Fabric mesh or hierarchical NoC,
- NUL-EPM with multiple voltage and clock domains.

This configuration is not NXD-1. No area, power, or performance claim is made
for it until models and synthesis exist.

## 5. NXD-1 configuration

NXD-1 contains:

- one NUL-R core (CVA6-based, RV64GC, 16 KiB I-cache, 16 KiB D-cache),
- one NUL-E0 core (RV64IMAC, M-mode, no MMU/FPU/cache),
- one NUL-D tile with four integer MAC PEs and an 8 KiB operand buffer,
- one NUL-XE command processor with four contexts,
- 64 KiB boot ROM,
- 64 KiB NUL-R private SRAM,
- 64 KiB shared SRAM,
- 32 KiB dataflow scratchpad,
- four-channel DMA,
- 4x4 NUL-Fabric crossbar,
- CLINT and 32-source PLIC,
- clock gating and basic EPM,
- JTAG and UART debug.

NXD-1A removes NUL-E0, reduces CPU SRAM to 32 KiB private plus 32 KiB shared,
reduces DMA to two channels, and reduces the fabric to 3x3. The 32 KiB dataflow
scratchpad remains. The final choice is made after synthesis and area
evaluation. See [NXD1_SPEC.md](NXD1_SPEC.md).

## 6. Address spaces

NUL-X has three address concepts:

1. **Physical address (PA).** The address emitted by an agent after translation
   and protection. NXD-1 uses 32-bit PAs. Product NUL-X uses up to 64-bit PAs.
2. **Virtual address (VA).** A NUL-R CPU address translated by Sv39. NUL-E0 in
   NXD-1 has no MMU and uses physical addresses.
3. **Device address (DA).** The address carried in a NUL-XE descriptor. It is a
   virtual address in the submitting context if translation is enabled, or a
   physical address if the context is configured for bare mode.

NUL-XE descriptor addresses are validated against the context's address window
and permissions before any engine access. NXD-1 uses a range/permission checker,
not a full IOMMU. Product NUL-X uses the RISC-V IOMMU architecture.

The NXD-1 physical map is normative in
[`MEMORY_SPEC.md`](../specifications/MEMORY_SPEC.md). Summary:

| Region | Base | Size | Attributes |
| --- | --- | --- | --- |
| Boot ROM | `0x0000_0000` | 64 KiB | Read-only, executable, uncached |
| NUL-R private SRAM | `0x0001_0000` | 64 KiB | Cacheable, NUL-R only |
| Shared SRAM | `0x0002_0000` | 64 KiB | Non-cacheable; firmware-partitioned |
| Dataflow scratchpad | `0x0003_0000` | 32 KiB | Non-cacheable, NUL-D and DMA only |
| CLINT | `0x1000_0000` | 64 KiB | Device, uncached |
| PLIC | `0x1001_0000` | 64 KiB | Device, uncached |
| NUL-XE | `0x1002_0000` | 64 KiB | Device, uncached |
| UART | `0x1003_0000` | 4 KiB | Device, uncached |
| Debug | `0x1004_0000` | 64 KiB | Device, uncached |
| EPM | `0x1005_0000` | 4 KiB | Device, uncached |
| DMA | `0x1006_0000` | 4 KiB | Device, uncached |
| NUL-D control | `0x1007_0000` | 4 KiB | Device, uncached |
| Counters | `0x1008_0000` | 4 KiB | Device, uncached |
| DRAM window | `0x2000_0000` | 256 MiB | Optional, uncached in NXD-1 |
| SPI flash | `0x4000_0000` | 16 MiB | Optional, uncached |

## 7. Boot and reset

### 7.1 Reset sources

- power-on reset,
- external system reset,
- watchdog reset,
- debug reset request,
- EPM thermal-protection reset (product only).

All resets are asynchronous assert and synchronous de-assert. A block must not
emit transactions while its reset is asserted. The reset controller holds
NUL-E0 and NUL-D in reset until NUL-R releases them explicitly.

### 7.2 NXD-1 boot sequence

1. Power-on reset asserts. All blocks except the reset controller, boot ROM,
   and NUL-R are held in reset.
2. NUL-R starts at `0x0000_0000` in M-mode.
3. Boot ROM firmware initializes PMP, CLINT, PLIC, UART, EPM, and the NUL-XE
   global registers.
4. Firmware validates the boot image descriptor and copies or maps the payload
   into NUL-R private SRAM.
5. Firmware configures the shared SRAM windows and NUL-XE context 0. It locks
   the 16 KiB NUL-E0 code/data window in PMP and excludes it from every NUL-XE
   and DMA window.
6. Firmware releases NUL-E0 and sets its boot address, or leaves it in reset if
   the demo does not use it.
7. Firmware enters S-mode at the payload entry point, or remains in M-mode for a
   bare-metal demo.
8. The payload initializes NUL-D through NUL-XE and submits a graph.

The boot ROM is immutable. NXD-1 uses a CRC integrity check, not a
cryptographic secure boot. Production secure boot is defined in
[SECURITY_ARCHITECTURE.md](SECURITY_ARCHITECTURE.md).

### 7.3 Reset values

- NUL-R PC: `0x0000_0000`, M-mode, interrupts disabled, MMU off.
- NUL-E0 PC: value of `NUL_E_BOOT_ADDR`, reset to `0x0002_0000`.
- NUL-XE: disabled, all contexts disabled, queues empty.
- DMA: disabled, no outstanding transactions.
- PLIC: all sources masked, priority 0.
- EPM: all optional clocks enabled, no throttling.

## 8. Clock and reset domains

NXD-1 uses:

| Domain | Source | Blocks |
| --- | --- | --- |
| `clk_sys` | PLL or external clock | NUL-R, NUL-E0, NUL-D, fabric, SRAM, XE, DMA |
| `clk_io` | divided `clk_sys` | UART |
| `clk_debug` | external JTAG clock | Debug transport |
| `clk_rtc` | external 32.768 kHz or divided clock | CLINT reference |

`clk_io` and `clk_debug` are asynchronous to `clk_sys` and cross through
synchronizers or async FIFOs. Product NUL-X has per-domain clocks and DVFS.

Reset domains follow the power domains. A block that is power-gated must be
isolated before its clock or power is removed. The EPM quiesce protocol is in
[`POWER_SPEC.md`](../specifications/POWER_SPEC.md).

## 9. Interrupt architecture

NXD-1 uses:

- CLINT machine timer and software interrupts,
- a 32-source PLIC for external interrupts,
- NUL-XE completion and error interrupts,
- DMA completion and error interrupts,
- EPM thermal/error interrupt (if a sensor is fitted).

Interrupt sources are level-sensitive and active-high at the controller input.
The PLIC gateway converts them to claim/complete transactions. NUL-R handles
interrupts in M-mode; the S-mode payload uses an SBI or a direct delegated
handler.

NUL-E0 receives machine software and timer interrupts from CLINT. It does not
have a PLIC context in NXD-1. NUL-D does not take interrupts; it reports through
NUL-XE completion records.

## 10. System control registers

NXD-1 system control is memory-mapped. The normative register blocks are:

| Block | Base | Purpose |
| --- | --- | --- |
| CLINT | `0x1000_0000` | `msip`, `mtimecmp`, `mtime` |
| PLIC | `0x1001_0000` | priorities, pending, enable, claim/complete |
| NUL-XE | `0x1002_0000` | queues, doorbells, completion, errors |
| UART | `0x1003_0000` | console |
| Debug | `0x1004_0000` | debug module and trace |
| EPM | `0x1005_0000` | clock enables, status, counters |
| DMA | `0x1006_0000` | channel control and status |
| NUL-D | `0x1007_0000` | tile status and performance counters |
| Counters | `0x1008_0000` | system performance counters |

Register layouts are normative in the block specifications. Software must not
assume reserved bits read as zero unless the specification says so.

## 11. Memory ordering and synchronization

NUL-R follows RVWMO. NUL-XE memory operations use explicit acquire/release
semantics. NUL-D graph edges express data dependencies; memory dependencies are
expressed by memory tokens or by descriptor fences. DMA completion is observed
through a completion record plus a fence or cache maintenance operation.

NXD-1 shared SRAM is mapped non-cacheable for all agents. This removes the need
for hardware coherence between NUL-R, NUL-E0, NUL-D, and DMA. NUL-R private SRAM
is cacheable and is not shared with other agents. Product NUL-X adds hardware
coherence for the CPU cluster and an IOMMU for accelerators.

No agent may assume that a store becomes visible to another agent without an
explicit release, fence, doorbell, or completion operation.

## 12. Power and thermal management

NUL-EPM owns clock enables, power states, DVFS requests, and thermal policy.
Software may request a mode; hardware may reject or override a request that
would violate a thermal, voltage, or current limit.

NXD-1 supports clock gating only. It has one core voltage domain and no DVFS,
power gating, retention, or on-die thermal sensor. The EPM register block and
the quiesce protocol are present so that a later product can add those features
without changing the software model.

## 13. Security boundaries

NUL-X has four practical boundaries:

1. U-mode application vs S-mode OS,
2. S-mode OS vs M-mode firmware,
3. NUL-XE context vs NUL-XE context,
4. debug agent vs the rest of the system.

PMP protects NUL-R physical memory. Sv39 protects virtual memory. NUL-XE
context windows protect accelerator accesses. NXD-1 uses a range checker and a
debug-lock strap; it does not implement a full IOMMU or cryptographic secure
boot.

## 14. Software stack

| Layer | Responsibility | Phase 1 status |
| --- | --- | --- |
| Boot ROM | Reset, PMP, clocks, image validation, handoff | Specified |
| M-mode firmware | SBI, platform services, NUL-XE driver, power | Specified |
| S-mode kernel | Linux or bare-metal runtime | Not started |
| U-mode runtime | Queues, graphs, memory allocation, synchronization | Specified API direction |
| Compiler | RISC-V code generation, NUL-XE intrinsics | Not started |
| Tools | Assembler, linker, simulator, profiler, trace | Partial (legacy V0/V1) |

Linux is the first OS target for the product profile. NXD-1 may run a bare-metal
demo or a minimal supervisor payload; Linux enablement is not an NXD-1 exit
criterion.

## 15. Design rules

1. Every block has one clock domain unless its specification says otherwise.
2. Every cross-domain signal is synchronized or carried in an async FIFO.
3. Every memory-mapped block has a documented reset value and error response.
4. Every agent that can initiate DMA has an address-validation boundary.
5. Every queue has a bounded size and a defined overflow behaviour.
6. Every power state has a defined quiesce and restore sequence.
7. Every interrupt source has a defined mask, clear, and claim path.
8. No block may rely on an undocumented ordering assumption.
9. No specification may claim an implementation result.
10. A change to a normative interface requires a decision record and a
    verification update.

## 16. Open system-level issues

- NUL-E0 coherence with NUL-R is avoided in NXD-1 by using non-cacheable shared
  SRAM; product coherence is not yet specified in RTL terms.
- NXD-1 has no IOMMU; descriptor address checking is range-based.
- NXD-1 has no thermal sensor or DVFS; thermal protection is a product feature.
- CVA6 debug support must be audited against RISC-V Debug 1.0.
- The NUL-XE queue memory ownership model must be validated in the functional
  model before RTL.
- The area of the two-core NXD-1 configuration is unknown until synthesis.

These issues are tracked in the
[architecture consistency report](../reports/ARCHITECTURE_CONSISTENCY_REPORT.md)
and [TODO](../TODO.md).
