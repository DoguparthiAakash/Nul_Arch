# NUL-X architecture overview

Revision 1.0, 2026-12-02.

Status: **Phase 1 architecture specification**. This document defines the
architecture baseline for simulation and implementation planning. It does not
claim that any NUL-X block is implemented, synthesized, fabricated, or
measured.

## 1. Purpose and scope

NUL-X is an adaptive heterogeneous computing architecture. It combines a
RISC-V-compatible control and general-purpose environment, NUL-R, with a
descriptor-based execution interface, NUL-XE, and a dataflow execution model,
NUL-D. The architecture is intended to scale from a small SKY130 demonstrator to
future product configurations without changing the programming model.

The optimisation target is:

> **useful work per joule under a sustained power and thermal budget.**

NUL-X does not optimise for peak clock frequency, peak TOPS, transistor count,
or synthetic benchmark scores. It treats data movement, scheduling overhead,
and idle power as first-class costs.

This revision is normative for Phase 2 modelling. Where this document and an
older NUL-X concept document disagree, this revision and its linked
specifications take precedence. The Phase 0 document
[`NUL_X_SPEC.md`](../NUL_X_SPEC.md) is retained as historical architecture
input.

## 2. Design principles

1. **Standard control environment.** NUL-R uses ratified RISC-V interfaces so
   that compilers, operating systems, debuggers, and firmware can be reused.
2. **NUL-specific heterogeneity.** NUL-XE and NUL-D define how work is
   described, scheduled, synchronized, and accounted for. They are the
   NUL-specific architecture.
3. **Dataflow-first, not dataflow-only.** A CPU or vector engine remains the
   correct choice for some workloads. The runtime must be able to choose the
   CPU path.
4. **Memory-local computation.** Operands should be consumed close to where
   they are produced. Scratchpads, tiling, and explicit reuse are architectural
   features, not compiler afterthoughts.
5. **Explicit synchronization.** There is no implicit full-system coherence or
   ordering. Every cross-engine dependency is expressed by a descriptor, token,
   fence, or queue operation.
6. **Energy-budgeted dispatch.** Power, thermal, and energy constraints are
   inputs to scheduling, not post-hoc limits.
7. **Evidence before claims.** Specification, model, RTL, verification,
   synthesis, fabrication, and measurement are separate evidence classes.

## 3. System view

```
+--------------------------------------------------------------------------------+
| NUL-X SoC                                                                       |
|                                                                                |
|  NX-01 Control                 NX-02 Compute                                   |
|  +---------------------+       +-------------------------------------------+    |
|  | NUL-R (RV64GC)      |       | NUL-E efficiency cores                    |    |
|  | boot, traps, timers |       | NUL-P performance cores (product only)    |    |
|  | secure monitor      |       | private caches, MMU, coherence            |    |
|  +----------+----------+       +---------------------+---------------------+    |
|             |                                      |                          |
|  +----------v----------+       +---------------------v---------------------+    |
|  | NUL-XE command      |       | NX-03 Vector   | NX-04 Neural            |    |
|  | processor           |       | NX-05 Dataflow | NX-06 Graphics/Media    |    |
|  +----------+----------+       +---------------------+---------------------+    |
|             |                                      |                          |
|  +----------v--------------------------------------v---------------------+    |
|  | NX-08 NUL-Fabric: request/response, QoS, credits, CDC, isolation      |    |
|  +----------+---------------------+---------------------+----------------+    |
|             |                     |                     |                     |
|  +----------v----------+  +-------v--------+  +---------v---------+           |
|  | NX-07 Memory        |  | NX-09 EPM      |  | Debug / test / IO |           |
|  | SRAM, caches, DRAM, |  | DVFS, clocks,  |  | JTAG, UART, trace |           |
|  | DMA, IOMMU, ECC     |  | power, thermal |  |                   |           |
|  +---------------------+  +----------------+  +-------------------+           |
+--------------------------------------------------------------------------------+
```

The CPU complexes are peers of the vector, neural, dataflow, and media engines.
They are not the only agents that can originate work. NUL-XE descriptors and
NUL-D graphs can drive engines independently of the scalar instruction stream,
subject to memory protection and completion rules.

## 4. Execution modes

| Mode | Initiator | Description |
| --- | --- | --- |
| Scalar control | NUL-R | Boot, traps, drivers, security, system management |
| CPU compute | NUL-E / NUL-P | General-purpose threads, scalar and FP code |
| Explicit acceleration | NUL-XE | Vector, matrix, DMA, synchronization commands |
| Dataflow | NUL-D | Graph of dependent operations dispatched on token readiness |

The runtime selects a mode using operation type, precision, data locality,
parallelism, latency, energy budget, thermal state, and engine availability. A
workload must remain correct if an accelerator is unavailable; the CPU fallback
is part of the programming model.

## 5. Major blocks

| Block | Scope | NXD-1 |
| --- | --- | --- |
| NX-01 Control | NUL-R, boot, traps, timers, interrupts, secure monitor, debug | Included, reduced |
| NX-02 Compute | NUL-E and NUL-P CPU classes | One NUL-E0, no NUL-P |
| NX-03 Vector | SIMD/FP/FMA engine | Not included |
| NX-04 Neural | Matrix/tensor engine | Not included |
| NX-05 Dataflow | Graph manager, token/dependency engine, dispatch | Simplified NUL-D |
| NX-06 Graphics/Media | 2D, display, image, video, DSP | Not included |
| NX-07 Memory | SRAM, caches, DRAM, DMA, IOMMU, ECC | Small SRAM, DMA, no IOMMU |
| NX-08 Fabric | Crossbar or NoC | 4x4 crossbar |
| NX-09 System | EPM, clock/reset, thermal, security, test | Clock gating, basic EPM |

Detailed specifications:

- [System architecture](SYSTEM_ARCHITECTURE.md)
- [NUL-R architecture](NUL_R_ARCHITECTURE.md)
- [Hybrid ISA](HYBRID_ISA.md)
- [Dataflow architecture](DATAFLOW_ARCHITECTURE.md)
- [Memory architecture](MEMORY_ARCHITECTURE.md)
- [NoC architecture](NOC_ARCHITECTURE.md)
- [Power architecture](POWER_ARCHITECTURE.md)
- [Security architecture](SECURITY_ARCHITECTURE.md)
- [NXD-1 specification](NXD1_SPEC.md)
- [NUL-XE specification](../specifications/NUL_XE_SPEC.md)
- [ISA specification](../specifications/ISA_SPEC.md)
- [Interface specification](../specifications/INTERFACE_SPEC.md)
- [Memory specification](../specifications/MEMORY_SPEC.md)
- [Power specification](../specifications/POWER_SPEC.md)
- [Verification requirements](../specifications/VERIFICATION_REQUIREMENTS.md)
- [Architecture consistency report](../reports/ARCHITECTURE_CONSISTENCY_REPORT.md)

## 6. Product and demonstrator configurations

The long-term reference product configuration is four NUL-E cores, two NUL-P
cores, a vector complex, a neural complex, a dataflow complex, graphics/media,
a coherent memory hierarchy, and a unified fabric. This is a product target,
not a first-chip commitment.

NXD-1 is the first silicon demonstrator:

- one NUL-R management core,
- one NUL-E0 experimental efficiency core,
- one simplified NUL-D dataflow tile,
- NUL-XE command processor,
- 64 KiB boot ROM, 128 KiB SRAM, 32 KiB dataflow scratchpad,
- four-channel DMA,
- 4x4 crossbar,
- CLINT and PLIC,
- clock gating and basic EPM,
- JTAG/UART debug.

NXD-1A is the reduced fallback: one NUL-R core, one NUL-D tile, 64 KiB CPU SRAM
(32 KiB private plus 32 KiB shared), the 32 KiB dataflow scratchpad, two DMA
channels, a 3x3 crossbar, and debug, with no NUL-E0. The choice is made after
synthesis and area evaluation, not by assumption.

## 7. Evidence labels

Every statement about NUL-X must carry one of these labels:

| Label | Meaning |
| --- | --- |
| Specified | A normative requirement in this document set |
| Modeled | Reproduced by a functional, cycle, or energy model |
| Implemented | RTL exists and passes lint and unit tests |
| Verified | Passes the relevant regression, formal, or equivalence gate |
| Synthesized | Has a gate-level netlist and timing/area report |
| Fabricated | A manufactured die exists |
| Measured | Silicon measurement data exists |

Phase 1 produces **Specified** material only. No NUL-X block is Implemented,
Verified, Synthesized, Fabricated, or Measured.

## 8. Document conventions

- `must` is normative.
- `should` is a requirement unless a documented exception is approved.
- `may` is optional.
- Reserved fields must be written as zero and ignored on read unless a
  specification says otherwise.
- All NUL-X structures are little-endian.
- Addresses are byte addresses.
- A "context" is an isolated NUL-XE execution and address-protection domain.
- A "graph" is a NUL-D dataflow program instance.
- A "descriptor" is a 128-byte NUL-XE command record.

## 9. Current status

| Area | Status |
| --- | --- |
| Phase 1 architecture documents | Specified |
| NUL-R profile | Selected |
| NUL-R implementation strategy | Reuse CVA6 for NXD-1, subject to audit |
| NUL-XE ABI | Defined, revision 1.0 |
| Dataflow semantics | Defined, DAG-only for v0.1 |
| Memory and coherence model | Defined; NXD-1 non-coherent shared SRAM |
| Fabric | Defined; crossbar for NXD-1 |
| Power architecture | Defined; NXD-1 clock gating only |
| Security architecture | Defined; NXD-1 minimal subset |
| NXD-1 / NXD-1A | Defined, area-gated |
| Functional model | Not started |
| RTL | Not started |
| Synthesis / GDSII / silicon | Not started |

Phase 2 begins only after explicit approval of this specification set.
