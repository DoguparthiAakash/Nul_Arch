# NUL-X architecture specification

Revision 0.1, 2026-12-02.

Status: **architecture specification only**. No NUL-X RTL, model, compiler,
FPGA build, layout, or silicon exists yet. Every capability in this document
is a requirement or a design target until it passes the evidence gates in
[ROADMAP.md](ROADMAP.md).

This is the Phase 0 concept document, revision 0.1. The Phase 1 set in
[`architecture/`](architecture/) and [`specifications/`](specifications/) is
normative where it differs; this document is retained as the original concept
and decision history.

## 1. Purpose

NUL-X is a new heterogeneous computing architecture derived from the lessons of
the NUL V0/V1 prototype, not a small extension of it.

The intended differentiation is:

> **Dataflow-first execution + memory-local computation + energy-budgeted
> heterogeneous processing.**

The optimization target is useful work per joule, not peak clock frequency,
transistor count, core count, or synthetic TOPS. Sustained performance inside a
controlled thermal and power envelope is the primary system metric.

## 2. Goals

NUL-X must eventually support:

- laptops, desktops, and workstations,
- local AI training and inference,
- scientific and technical computing,
- computer vision,
- graphics and multimedia,
- embedded, edge, and industrial systems,
- high-performance parallel workloads.

The architecture must scale across products without requiring a different
programming model for every configuration.

## 3. Non-goals for the first implementation

The first silicon demonstrator, NXD-1, will not include:

- a full performance CPU cluster,
- a large neural accelerator,
- a complete GPU,
- production multimedia IP,
- a high-speed LPDDR/HBM PHY,
- advanced packaging,
- a full operating-system ecosystem,
- commercial-class or leading-edge-node performance.

NUL-X is also not an ARM-compatible architecture. NUL-R uses RISC-V compatibility
for the management and general-purpose execution environment. NUL-XE is the
NUL-specific heterogeneous interface. NUL V0/V1 remains an independent legacy
baseline.

## 4. Evidence rules

Every claim must be labeled as one of:

| Label | Meaning |
| --- | --- |
| Specified | Written requirement or interface |
| Modeled | Reproduced in a functional or performance model |
| Implemented | RTL exists and passes lint/unit tests |
| Verified | Passes the relevant regression, formal, or equivalence gate |
| Synthesized | Has a gate-level netlist and timing/area report |
| Fabricated | Has a manufactured die |
| Measured | Has silicon measurement data |

A lower label must never be presented as a higher one. Simulation cycles are
not timing. Estimated power is not measured power. A GDSII is not a product.

## 5. System overview

```
+--------------------------------------------------------------------------------+
|                              NUL-X SoC                                         |
|                                                                                |
|  +----------------------+   +----------------------------------------------+  |
|  | NX-01 Control        |   | NX-02 Compute                                |  |
|  |  NUL-R management    |   |  NUL-E efficiency cores                      |  |
|  |  boot / interrupts   |   |  NUL-P performance cores                     |  |
|  |  timers / watchdog   |   |  register files, caches, MMU                 |  |
|  |  secure boot / debug |   +----------------------------------------------+  |
|  +----------------------+                                                       |
|                                                                                |
|  +----------------------+   +----------------------------------------------+  |
|  | NX-03 Vector         |   | NX-04 Neural                                 |  |
|  |  SIMD / FP / FMA     |   |  matrix, quantize, activations, DMA           |  |
|  +----------------------+   +----------------------------------------------+  |
|                                                                                |
|  +----------------------+   +----------------------------------------------+  |
|  | NX-05 Dataflow       |   | NX-06 Graphics / Media                       |  |
|  |  graph, tokens,      |   |  2D, display, image, video, DSP               |  |
|  |  dependency, dispatch|   |  shader engine later                          |  |
|  +----------------------+   +----------------------------------------------+  |
|                                                                                |
|  +----------------------+   +----------------------------------------------+  |
|  | NX-07 Memory         |   | NX-08 Unified Fabric                         |  |
|  |  L1/L2/L3, SRAM,     |   |  packet NoC, QoS, credits, CDC                |  |
|  |  DRAM, IOMMU, ECC    |   |  request/response channels                    |  |
|  +----------------------+   +----------------------------------------------+  |
|                                                                                |
|  +----------------------------------------------------------------------------+ |
|  | NX-09 System: EPM, clock/reset, thermal, security, crypto, RNG, debug, I/O | |
|  +----------------------------------------------------------------------------+ |
+--------------------------------------------------------------------------------+
```

The CPU complexes are not the only compute engines. NUL-X treats scalar CPUs,
vector units, matrix engines, and dataflow tiles as peers that receive work
through a common command and memory system.

## 6. NX-01: NUL Control Complex

Responsibilities:

- RISC-V-compatible management processor (NUL-R),
- boot ROM and boot controller,
- interrupt controller,
- timers and watchdog,
- configuration and capability registers,
- performance counters,
- secure boot and root of trust,
- system management,
- hardware error reporting,
- debug and trace access.

The control complex must remain available when the compute, vector, neural,
and graphics domains are clock-gated or power-gated.

### 6.1 NUL-R profile

NUL-R is the RISC-V-compatible control and general-purpose architecture. The
exact ratified profile must be pinned in Phase 1. The candidate for the first
implementation is:

- RV64GC: base integer, multiply/divide, atomics, single/double floating point,
  compressed instructions,
- `Zicsr` and `Zifencei`,
- a ratified privileged architecture with machine and supervisor modes,
- Sv39 virtual memory for the Linux-capable profile,
- LP64D ABI.

The profile must document:

- supported and unsupported extensions,
- privilege levels and CSR set,
- exception and interrupt behavior,
- memory ordering and fences,
- virtual-memory and protection model,
- debug architecture,
- ABI and calling convention,
- boot and firmware interface,
- compatibility and versioning policy.

Do not invent incompatible replacements for ratified RISC-V instructions. If a
NUL-specific operation is needed, place it in a documented custom extension or
in NUL-XE, not in an altered standard encoding.

### 6.2 Management core scope

The NUL-R management core may be a compact in-order implementation. It does not
need to be the highest-performance core. Its jobs are boot, system management,
interrupt handling, secure services, and control of the heterogeneous engines.

The make-or-buy decision for NUL-R is open:

- independently develop a small RV64 core, or
- license/integrate a proven open-source RV64 core and focus NUL engineering on
  NUL-XE, memory locality, and the heterogeneous fabric.

The decision must record license, verification, security, and long-term
maintenance consequences.

## 7. NX-02: NUL Compute Complex

NUL-X defines two CPU classes.

### 7.1 NUL-E efficiency core

Requirements:

- RV64-compatible execution environment,
- in-order execution initially,
- short pipeline,
- low switching activity,
- efficient branch handling,
- compact register and execution structures,
- small private caches,
- low-power modes,
- efficient background and latency-tolerant execution.

Candidate targets, to be validated by modeling and synthesis:

| Parameter | Candidate |
| --- | --- |
| Issue width | 1-2 instructions per cycle |
| Pipeline | 8-12 stages |
| L1 instruction cache | 32-64 KiB |
| L1 data cache | 32-64 KiB |
| Private L2 | 256-512 KiB |
| Floating point | RV64 D, optional vector later |
| MMU | Sv39 |
| Coherence | Cluster-coherent L1 |

These are targets, not commitments. Area, timing, and energy must decide the
final configuration.

### 7.2 NUL-P performance core

Requirements:

- RV64-compatible execution environment,
- out-of-order execution,
- register renaming,
- dynamic scheduling,
- branch prediction,
- multiple execution pipelines,
- larger caches,
- high single-thread throughput,
- energy-aware and thermal-aware execution.

Candidate targets:

| Parameter | Candidate |
| --- | --- |
| Issue width | 4-6 instructions per cycle |
| Reorder capacity | 128-256 entries |
| Load/store ports | 2-4 per cycle |
| L1 instruction cache | 64 KiB |
| L1 data cache | 64 KiB |
| Private L2 | 1-2 MiB |
| Branch prediction | TAGE-style plus return stack |
| MMU | Sv39/Sv48 |
| Coherence | Cluster-coherent L1 |

NUL-P is a multi-year engineering effort. It must be modeled before RTL and
must not be promised for NXD-1.

### 7.3 Product configuration

The long-term product target is four NUL-E cores and two NUL-P cores. This
configuration is not the first chip. NXD-1 uses a reduced set determined by
synthesis area and macro availability.

## 8. NX-03: NUL Vector Complex

The vector engine is configurable and targets energy efficiency over maximum
width.

Required capabilities:

- SIMD integer operations,
- configurable vector width,
- FP16, BF16, and FP32,
- fused multiply-add,
- vector reductions,
- masked execution,
- saturating arithmetic,
- permutation and shuffle,
- vector memory operations,
- efficient streaming.

Candidate width: 128-512 bits per vector register, configurable per product.
The first implementation should start narrow and prove the compiler and memory
path before widening.

Do not claim support for a format until its arithmetic, rounding, exception,
and verification behavior are implemented.

## 9. NX-04: NUL Neural Complex

The neural complex is a programmable matrix and tensor accelerator.

Required components:

- matrix multiplication engine,
- accumulator registers,
- weight buffers,
- activation SRAM,
- quantization engine,
- dequantization engine,
- activation functions,
- sparse computation support,
- DMA interface,
- programmable operation scheduling.

Precision roadmap:

| Format | Status rule |
| --- | --- |
| INT4 | Implement and verify before claiming |
| INT8 | First useful target |
| INT16 | Implement and verify before claiming |
| FP16 | Implement and verify before claiming |
| BF16 | Implement and verify before claiming |
| FP32 | Selected operations only; do not claim full-rate FP32 |

The architecture prioritizes local data reuse and reduced external-memory
traffic. A matrix engine that stalls on memory movement does not deliver the
energy target.

## 10. NX-05: NUL Dataflow Complex

The dataflow complex is the primary architectural research subsystem.

### 10.1 Components

- graph manager,
- dependency tracker,
- token manager,
- operand buffers,
- execution dispatcher,
- local data buffers,
- completion manager,
- synchronization engine,
- energy-aware dispatch controller.

### 10.2 Firing rule

An operation may execute when all of the following are true:

1. Required operands are available.
2. Dependencies are satisfied.
3. A suitable execution resource is available.
4. Memory requirements are satisfied.
5. Power, thermal, and safety constraints permit execution.

This is a guarded dataflow model, not an unconstrained "fire when ready" model.
Resource and energy constraints are part of correctness and safety.

### 10.3 Execution model

A program may be represented as a graph of operations with explicit or
compiler-inferred dependencies. The graph manager maps nodes to execution
resources, the token manager tracks operand readiness, and the dispatcher
issues ready nodes to local buffers and execution units.

The model must support:

- streaming and tiled execution,
- local scratchpad operands,
- explicit synchronization,
- bounded out-of-order execution inside a graph,
- deterministic completion and error reporting,
- context switching and isolation.

### 10.4 Comparison with CPU execution

Dataflow is not automatically more efficient. The program must measure:

- scheduler overhead versus instruction issue overhead,
- operand-buffer and token traffic,
- local-memory reuse,
- utilization of execution resources,
- energy per completed operation,
- latency and throughput on real workloads.

If a CPU or vector engine is better for a workload, the runtime must be able to
choose it.

## 11. NX-06: NUL Graphics and Media Complex

Roadmap:

1. 2D rendering.
2. Display controller.
3. Image processing.
4. Video decode.
5. Video encode.
6. Signal processing.
7. Parallel graphics computation.
8. Shader-capable engine in a future revision.
9. Camera and image-signal-processing interfaces.

The first implementation must not attempt a complete high-end GPU. Graphics
and media are separate product phases, not NXD-1 requirements.

## 12. NX-07: NUL Memory Complex

### 12.1 Hierarchy

- registers,
- execution-local buffers and scratchpads,
- L1 instruction and data caches,
- cluster-local L2 caches,
- shared L3 cache,
- accelerator scratchpad SRAM,
- external DRAM.

### 12.2 Requirements

- cache hierarchy with defined inclusion and coherence rules,
- memory protection,
- address translation,
- cache coherence for selected CPU agents,
- DMA,
- IOMMU or equivalent isolation,
- ECC where appropriate,
- configurable prefetching,
- cache maintenance operations,
- memory-bandwidth monitoring,
- memory-access optimization.

### 12.3 Coherence scope

The first implementation should define a bounded coherence domain:

- CPU cores in a cluster are coherent,
- accelerators use explicit acquire/release synchronization and IOMMU
  isolation unless they are brought into the coherent domain,
- DMA is fenced and IOMMU-protected,
- the NoC provides ordering only where the architecture requires it.

Do not claim full-system coherence until the protocol, directory, and
verification exist.

### 12.4 Capacity targets

The long-term product target is 8-16 MiB of aggregate on-chip SRAM, subject to
area, power, macro availability, and fabrication feasibility. This is not an
NXD-1 target. NXD-1 uses a small SRAM/ROM configuration supported by SKY130.

## 13. NX-08: NUL Unified Fabric

Requirements:

- packet-based communication,
- hierarchical routing,
- request and response channels,
- credit-based flow control,
- quality of service,
- address-based routing,
- virtual channels where justified,
- clock-domain crossing,
- power-domain isolation,
- error detection,
- deadlock-free routing.

Start with a simple hierarchical crossbar or ring for NXD-1. Evaluate a mesh
only when the number of agents and bandwidth requirements justify it. A NoC
that is not measured against a simpler interconnect is not automatically an
improvement.

## 14. NX-09: NUL System Complex

### 14.1 NUL-EPM energy and power manager

Responsibilities:

- dynamic voltage and frequency scaling,
- clock gating,
- power gating,
- independent voltage and clock domains,
- retention memory,
- thermal monitoring,
- thermal-aware task placement,
- power-aware execution scheduling,
- workload migration,
- memory-traffic control,
- inactive accelerator shutdown,
- power-state transition management.

Operating modes:

1. Deep Idle.
2. Standby.
3. Efficiency.
4. Balanced.
5. Performance.
6. Thermal Protection.

Hardware must enforce safety constraints independently of the operating
system. The OS may request a mode; it may not override a thermal or electrical
limit.

The approximate dynamic-power relationship is:

```
P_dynamic = alpha * C * V^2 * f
```

Optimize switching activity, capacitance, voltage, frequency, leakage, and data
movement together. Lowering clock frequency alone does not guarantee lower
energy per task.

### 14.2 Security

Required architecture:

- secure boot and root of trust,
- cryptographic acceleration,
- random number generation,
- debug authentication,
- isolation between security domains,
- attestation,
- fault and tamper reporting,
- secure firmware update.

NXD-1 may implement only a minimal subset. Do not claim a security property
until it has a threat model, implementation, and verification.

### 14.3 Debug, trace, reset, and I/O

- debug access with authentication,
- trace and performance counters,
- reset management,
- error reporting,
- external I/O and test interfaces.

## 15. Hybrid instruction architecture

NUL-X has two software-visible instruction families.

### 15.1 NUL-R

NUL-R is the RISC-V-compatible control and general-purpose architecture
described in Section 6.1. It provides the ecosystem path: compilers, operating
systems, debuggers, and standard software.

### 15.2 NUL-XE

NUL-XE is the NUL execution interface for descriptor-based heterogeneous
execution. It is not a replacement for NUL-R. It is the command and
synchronization layer for engines that do not fit a scalar instruction stream.

#### Operation classes

| Class | Name | Purpose |
| --- | --- | --- |
| NGR | Graph operations | Create, connect, launch, and query dataflow graphs |
| NDP | Dataflow operations | Token production, consumption, firing, and completion |
| NVX | Vector operations | Vector arithmetic, permutation, masks, reductions |
| NMX | Matrix operations | GEMM, convolution, attention, and tensor primitives |
| NMT | Memory operations | DMA, prefetch, scratchpad copy, fences |
| NPR | Power operations | Budgets, hints, mode requests, energy accounting |
| NSY | Synchronization | Barriers, semaphores, events, acquire/release |
| NDB | Debug and trace | Markers, timestamps, counters, fault injection |

#### Descriptor semantics

A NUL-XE command is a versioned descriptor. The exact bit encoding is
**deliberately not finalized** in this revision. The semantic fields are:

- header: version, class, opcode, flags, descriptor length,
- identity: context/ASID, graph or stream ID, sequence number,
- operands: address-space ID, base addresses, dimensions, strides, element
  type, precision,
- dependencies: producer/consumer tokens, barriers, fences,
- resources: target engine mask, priority/QoS, scratchpad hints,
- energy: power budget, deadline, DVFS hint,
- completion: completion-queue slot, error/fault record,
- security: privilege, isolation domain, access rights.

The first implementation may use a fixed-size command record and an MMIO
doorbell. That is an implementation ABI, not a final ISA encoding. The ABI must
be versioned and documented before software depends on it.

#### Execution and synchronization

- Commands are submitted to a queue and acknowledged by a doorbell.
- Completion is reported through a completion queue or event.
- Operations are asynchronous unless explicitly synchronous.
- Memory ordering uses explicit acquire/release fences; no implicit
  full-system ordering is assumed.
- IOMMU or an equivalent isolation unit validates descriptor addresses.
- A fault produces a fault record and stops the affected context without
  corrupting unrelated contexts.
- Context switches quiesce or save the queue state, flush/invalidate
  translation caches, and restore the new context.

#### Versioning

- The descriptor header carries a version.
- Capability registers advertise supported classes and formats.
- Unknown classes or versions fail safely.
- A compiler intrinsic or runtime API must not emit a descriptor unless the
  target capability is present.

#### Compiler interface

NUL-XE should be exposed through:

- runtime APIs for command queues and synchronization,
- compiler intrinsics for vector and matrix operations,
- graph-building APIs for dataflow,
- profiling and trace hooks.

The first compiler target is LLVM. NUL-XE integration is incremental; it must
not block NUL-R bring-up.

## 16. NUL-X programming and execution model

The system executes work in four modes:

1. **Scalar control:** NUL-R runs the OS, drivers, and control code.
2. **CPU compute:** NUL-E and NUL-P run general-purpose threads.
3. **Explicit acceleration:** the runtime submits NUL-XE commands to vector,
   neural, or graphics engines.
4. **Dataflow execution:** the graph manager dispatches ready operations to
   local resources under energy and dependency constraints.

The runtime chooses a mode based on:

- operation type and precision,
- data locality and reuse,
- parallelism and dependency structure,
- latency and throughput requirements,
- energy budget and thermal state,
- availability of the target engine.

The compiler and runtime must be able to fall back to a CPU path. A workload
must not require a specific accelerator to be correct.

## 17. Memory-local computation

NUL-X treats data movement as a first-class cost.

Required mechanisms:

- software-managed scratchpads,
- data reuse and tiling,
- memory compression where justified,
- DMA scheduling,
- cache bypass,
- memory banking,
- near-memory computation research,
- prefetching,
- local operand storage,
- SRAM power management.

The measurable goal is to reduce energy per useful operation by keeping
operands close to execution units and eliminating redundant transfers. Every
claim must report memory traffic alongside compute throughput.

## 18. NXD-1 first silicon demonstrator

NXD-1 is the reduced physical demonstrator. Its scope is intentionally smaller
than the NUL-X product vision.

### 18.1 Baseline contents

- one NUL-R management core,
- one experimental NUL-E core,
- a simplified NUL-D dataflow execution engine,
- NUL-XE command interface,
- small SRAM,
- basic DMA,
- simple NoC or crossbar,
- interrupt controller,
- clock gating,
- basic power-control experiments,
- debug and test interfaces.

### 18.2 Deferred

- full NUL-P performance cluster,
- large NPU,
- full GPU,
- production multimedia IP,
- high-speed external LPDDR/HBM PHY,
- advanced packaging,
- full security stack,
- Linux product enablement.

### 18.3 Area and feasibility gate

A full RV64 core plus a second core plus a dataflow tile plus SRAM may exceed a
small SKY130 shuttle die. Before committing to NXD-1, run a synthesis and area
experiment.

If the baseline does not fit, use a documented reduced variant:

- NXD-1A: one RV64 core, one dataflow tile, small SRAM, DMA, crossbar, debug.
- NUL-R management functions run on an FPGA or host during bring-up.
- The full two-core NXD-1 moves to a larger shuttle or a later node.

Do not silently shrink the architecture without recording the decision.

### 18.4 NXD-1 deliverables

- synthesizable SoC top,
- SRAM/ROM subsystem with wait states,
- clock/reset/pad architecture,
- NUL-XE command interface,
- basic DMA and crossbar,
- interrupt controller and timer,
- debug/test access,
- lint, simulation, formal checks for critical control,
- synthesis area/timing report,
- floorplan, placement, CTS, routing,
- DRC/LVS/antenna/IR-drop checks,
- GDSII if all checks pass,
- package and board design,
- bring-up program and measurement plan.

## 19. Software ecosystem

Planned components:

| Component | Purpose | Current status |
| --- | --- | --- |
| NUL-SIM | Functional and cycle simulation | Not started |
| NUL-ASM | Assembler and linker | V0/V1 assembler exists; no linker |
| NUL-LLVM | LLVM backend and intrinsics | Not started |
| NUL-RUNTIME | Command queues, graphs, synchronization | Not started |
| NUL-EPM-SW | Power and thermal policy | Not started |
| NUL-KERNEL | Linux port and drivers | Not started |
| NUL-SDK | Developer tools and libraries | Not started |
| NUL-PROFILER | Performance and energy profiling | Not started |
| NUL-TRACE | Trace capture and analysis | Not started |
| NUL-TEST | Test framework and benchmarks | Partial: directed V0/V1 tests |

Linux is the first operating-system target. Required work:

- boot firmware,
- device tree,
- interrupt controller and timer drivers,
- memory management and MMU support,
- cache maintenance,
- DMA and IOMMU,
- accelerator runtime,
- power-management interfaces.

A native NUL operating environment is a later project.

## 20. Performance and energy benchmarking

### 20.1 Categories

- single-thread CPU,
- multithread CPU,
- integer computation,
- floating-point computation,
- matrix multiplication,
- AI inference,
- computer vision,
- memory bandwidth,
- networking,
- graphics,
- idle power,
- sustained power,
- thermal stability.

### 20.2 Reference workloads

Use suitable, clearly licensed workloads such as:

- CoreMark,
- SPEC-style benchmarks where licensing permits,
- GEMM,
- STREAM-style memory benchmarks,
- MLPerf Tiny-style workloads.

### 20.3 Recorded metrics

- execution time,
- energy per operation,
- energy per task,
- average power,
- peak power,
- sustained throughput,
- temperature,
- memory traffic,
- area,
- timing,
- compiler settings.

### 20.4 Baseline policy

The baseline must be defined before measurement:

- same process or a documented process difference,
- same clock and power constraints,
- same workload and input size,
- same compiler and optimization level where applicable,
- same measurement boundary and cooling conditions,
- same inclusion of memory, I/O, and idle power.

The stretch objective is at least 2x performance per watt against a selected,
clearly defined conventional baseline on at least one target workload. This is a
research target, not an existing result or a universal guarantee.

Do not compare simulated NUL results directly against measured commercial silicon
results. Do not compare a small prototype against a product SoC without
matching workloads, measurement boundaries, and implementation maturity.

## 21. Development phases

| Phase | Name | Main output |
| --- | --- | --- |
| 0 | NUL V1 audit | Baseline, audit, migration plan, NUL-X spec |
| 1 | Architecture specification | ISA/ABI, system, memory, power, security, verification plans |
| 2 | Architecture simulation | Functional model, cycle model, energy model, tradeoff studies |
| 3 | CPU and ISA RTL | NUL-R, NUL-E, NUL-XE, exceptions/interrupts, formal checks |
| 4 | Heterogeneous engines | Vector, neural, dataflow, DMA, dispatch |
| 5 | Memory, NoC, EPM | Caches, SRAM, NoC, synchronization, clock/power domains |
| 6 | FPGA demonstrator | RTL port, workloads, measured throughput and power |
| 7 | SKY130 demonstrator | NXD-1 synthesis, place-and-route, DRC/LVS, GDSII |
| 8 | Commercial preparation | PDK/EDA/IP access, cost model, funding, foundry relationships |
| 9 | Product silicon | Fabrication, bring-up, validation, qualification |

Phases may overlap in research, but a phase cannot be declared complete without
its exit evidence.

## 22. Open decisions

The following decisions are unresolved and must be recorded before the
affected implementation:

1. Exact RV64 profile and privileged-architecture version for NUL-R.
2. Whether NUL-R is independently developed or based on a licensed/open-source
   RV64 core.
3. NUL-XE descriptor size, encoding, and queue ABI.
4. Whether the first NUL-XE implementation is hardware-interpreted or
   CPU-emulated.
5. Coherence domain and accelerator cacheability rules.
6. NUL-D graph programming model and compiler representation.
7. NUL-E and NUL-P pipeline/width/cache targets after modeling.
8. On-chip SRAM capacity and macro strategy.
9. NXD-1 scope and area budget after synthesis.
10. Security threat model and NXD-1 security subset.
11. Commercial PDK, EDA, IP, foundry, and funding access.
12. Product definition: initial market, performance/power envelope, and cost.

## 23. Current status

| Area | Status |
| --- | --- |
| NUL V0 ISA/core | Implemented; directed tests pass |
| NUL V1 ISA/core | Implemented; directed tests pass |
| V0 QEMU | Implemented; smoke tests pass |
| V1 QEMU | Not started |
| NUL-X specification | This document; revision 0.1 |
| NUL-X functional model | Not started |
| NUL-X cycle/energy model | Not started |
| NUL-R RTL | Not started |
| NUL-E/NUL-P RTL | Not started |
| NUL-XE RTL | Not started |
| Vector/neural/dataflow RTL | Not started |
| Memory/NoC/EPM RTL | Not started |
| FPGA demonstrator | Not started |
| SKY130 NXD-1 | Not started; flow not installed |
| Commercial PDK/EDA/IP | Blocked: no access |
| GDSII/silicon | Not started |
| Compiler/Linux/SDK | Not started |

## 24. Revision history

| Revision | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-12-02 | Initial Phase 0 architecture specification; no implementation claimed |
