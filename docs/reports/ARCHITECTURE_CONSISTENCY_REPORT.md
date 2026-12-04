# NUL-X architecture consistency report

Revision 1.1, 2026-12-04.

Status: **Phase 1 architecture review**. This report checks the NUL-X
specification set for internal consistency. It is not an implementation review,
a verification result, or a synthesis report. No NUL-X RTL, model, compiler,
FPGA build, layout, or silicon exists.

Revision 1.1 repeats the link, numeric, and cross-reference audit after the
first correction pass and adds CR-26 through CR-69. The architecture baseline
is unchanged; only specification text and record definitions were corrected.

## 1. Scope and method

Reviewed documents:

- [NUL-X overview](../architecture/NUL_X_OVERVIEW.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [NUL-R architecture](../architecture/NUL_R_ARCHITECTURE.md)
- [Hybrid ISA](../architecture/HYBRID_ISA.md)
- [Dataflow architecture](../architecture/DATAFLOW_ARCHITECTURE.md)
- [Memory architecture](../architecture/MEMORY_ARCHITECTURE.md)
- [NoC architecture](../architecture/NOC_ARCHITECTURE.md)
- [Power architecture](../architecture/POWER_ARCHITECTURE.md)
- [Security architecture](../architecture/SECURITY_ARCHITECTURE.md)
- [NXD-1 specification](../architecture/NXD1_SPEC.md)
- [NUL-XE specification](../specifications/NUL_XE_SPEC.md)
- [ISA specification](../specifications/ISA_SPEC.md)
- [Memory specification](../specifications/MEMORY_SPEC.md)
- [Power specification](../specifications/POWER_SPEC.md)
- [Interface specification](../specifications/INTERFACE_SPEC.md)
- [Verification requirements](../specifications/VERIFICATION_REQUIREMENTS.md)

Method:

1. Build a document dependency graph.
2. Trace twelve cross-block interactions end to end.
3. Check address maps, field widths, queue ownership, completion paths, reset
   and power transitions, interrupt causes, and privilege boundaries.
4. Check resource budgets against the NXD-1 memory sizes.
5. Record every inconsistency, its severity, and its resolution.
6. Repeat the link and numeric audit after corrections and record any new
   findings.
7. Separate confirmed facts, proposals, estimates, and unresolved questions.

A finding marked **Resolved** means the specification text was corrected during
this review. It does not mean the design is verified.

## 2. Document dependency graph

```
NUL_X_OVERVIEW
  |
  +--> SYSTEM_ARCHITECTURE
  |      |
  |      +--> NUL_R_ARCHITECTURE ---> ISA_SPEC
  |      +--> HYBRID_ISA
  |      +--> DATAFLOW_ARCHITECTURE ---> NUL_XE_SPEC
  |      +--> MEMORY_ARCHITECTURE ---> MEMORY_SPEC
  |      +--> NOC_ARCHITECTURE ---> INTERFACE_SPEC
  |      +--> POWER_ARCHITECTURE ---> POWER_SPEC
  |      +--> SECURITY_ARCHITECTURE
  |      +--> NXD1_SPEC
  |
  +--> VERIFICATION_REQUIREMENTS
  |
  +--> ARCHITECTURE_CONSISTENCY_REPORT (this document)
```

Authority rules:

- `SYSTEM_ARCHITECTURE.md` owns the top-level block and address-space contract.
- `NUL_XE_SPEC.md` owns the descriptor, queue, completion, and register ABI.
- `DATAFLOW_ARCHITECTURE.md` owns graph and token semantics.
- `MEMORY_SPEC.md` owns the physical map and memory attributes.
- `POWER_SPEC.md` owns the EPM register ABI and transition protocol.
- `INTERFACE_SPEC.md` owns signal-level conventions and interrupt assignments.
- `NXD1_SPEC.md` owns the demonstrator configuration.
- A lower-level document must not contradict a higher-level one. When it does,
  the higher-level document is corrected or the lower-level document records an
  explicit exception.

## 3. Interaction checks

### 3.1 Descriptor submission and queue ownership

**Question:** Can software publish a descriptor without a race, and can NUL-XE
consume it without overwriting producer-owned memory?

**Documents:** NUL-XE spec sections 5.1-5.4; system architecture section 11;
memory spec section 7.2.

**Check:**

- SQ producer owns `[head, tail)`, consumer owns `[tail, head)`.
- Descriptor write, release fence, doorbell write.
- Doorbell is accepted only when global enable, freeze clear, and context enable
  allow it; it is idempotent, and an out-of-range tail is rejected.
- SQ/CQ base alignment and power-of-two size are defined.
- NXD-1 queues reside in non-cacheable shared SRAM.

**Result:** Consistent. The ownership rule, fence, and doorbell sequence are
defined in one place and referenced by the memory and system documents.

**Residual risk:** The hardware cost of descriptor fetch and validation is not
modeled. A producer that ignores the release fence can still publish a torn
descriptor; this is a software contract, not a hardware guarantee.

### 3.2 Graph launch and descriptor completion

**Question:** Does an NDP LAUNCH descriptor complete exactly once, and do the
graph completion record and the NUL-XE completion record agree?

**Documents:** NUL-XE spec sections 4.8, 5.4, 6; dataflow architecture sections
3.1, 6.1.

**Check:**

- NUL-XE validates the descriptor and dispatches to NUL-D.
- NUL-D writes the 32-byte graph completion record to the graph header's
  `completion_addr`.
- NUL-D signals NUL-XE; NUL-XE writes the 32-byte descriptor completion record
  to the CQ.
- `NO_COMPLETION` suppresses only the CQ success record; the graph record is
  always written.
- A graph fault appears in both records.

**Result:** Consistent after correction. The original text did not say which
component writes which record; the NUL-XE and dataflow documents now define the
split.

**Residual risk:** A graph that completes after its context is disabled must
still have a valid CQ slot. The context teardown rule requires cancel-and-drain
before disabling, which closes this case for NXD-1.

### 3.3 Memory map and address validation

**Question:** Do the NUL-R, NUL-E0, DMA, NUL-XE, and NUL-D address views agree
on the NXD-1 map?

**Documents:** Memory spec sections 2-6; system architecture section 6; NXD-1
spec sections 4-5; NUL-XE spec section 7.1.

**Check:**

- Boot ROM, private SRAM, shared SRAM, scratchpad, MMIO, DRAM, and SPI regions
  have one base and size.
- NUL-XE descriptor addresses are 64-bit but NXD-1 requires upper bits zero.
- NUL-XE checks base + length and base + (dim-1)*stride + element size.
- NUL-XE validates the graph header, tables, config blocks, and completion
  address for `NDP LAUNCH`; NUL-D is not the isolation boundary.
- Every NUL-XE, NUL-D, and DMA request carries `ctx`, which selects the window
  set; `sec` and `priv` are checked in addition to the window permissions.
  NUL-R and NUL-E0 use PMP instead.
- NUL-E0 has no MMU and uses physical addresses.
- NUL-R uses Sv39 plus PMP.
- DMA uses context windows.

**Result:** Consistent after correction. The map is repeated in the system,
memory, and NXD-1 documents; the values match. The NUL-XE register map was
missing and has been added. Graph-internal addresses originally had no
validation owner; NUL-XE now performs that check before dispatch. The fabric
originally carried no context identifier, so the per-context checker could not
select a window set; `ctx` is now a request field.

**Residual risk:** The NXD-1 range checker is coarser than page protection. A
context that shares a writable window with another context can access it; the
security document forbids shared writable windows. NUL-XE's graph-address walk
duplicates NUL-D's admission reads and adds launch latency; Phase 2 must measure
that cost and may justify a shared validated-range table.

### 3.4 Coherence and ordering

**Question:** Is there any path where software can assume implicit coherence or
ordering that the architecture does not provide?

**Documents:** Memory architecture sections 6-7; memory spec section 7; NUL-R
architecture section 7; NUL-XE spec section 9.

**Check:**

- NXD-1 has no hardware coherence.
- Shared SRAM and scratchpad are non-cacheable.
- NUL-R private SRAM is not shared.
- Doorbell uses release; completion uses acquire.
- NUL-D uses tokens, memory edges, ranges, and FENCE nodes.
- DMA completion is observed through a completion record and a fence.
- Product CPU cluster coherence is a Phase 2 decision, not assumed.

**Result:** Consistent. Every cross-agent path has an explicit synchronization
point. No document claims implicit coherence.

**Residual risk:** Product coherence protocol, IOMMU interaction, and cache
maintenance are not selected. NXD-1 avoids them by construction, but the product
path is not yet specified in RTL terms.

### 3.5 DMA isolation and completion

**Question:** Can DMA access memory outside its context, and is completion
visible before software reads the destination?

**Documents:** Memory architecture section 9; memory spec sections 6-7; security
architecture section 6; NUL-XE spec section 4.8; NXD-1 spec section 10.

**Check:**

- DMA descriptors carry a context ID, and DMA requests carry it in the fabric
  `ctx` field.
- Source and destination are checked against context windows.
- DMA cannot access NUL-R private SRAM or the NUL-E0 code window.
- DMA writes are visible before the completion record.
- Cancellation reports `bytes_done` and a defined partial state.
- NXD-1 has four channels and 16-beat bursts.

**Result:** Consistent after correction. The NUL-E0 code window is now explicitly
excluded from DMA and NUL-XE windows.

**Residual risk:** Range checking cannot isolate pages within a window. A
malicious context that shares a writable window can access another context's
data. NXD-1 must not share writable windows between contexts.

### 3.6 NoC arbitration and backpressure

**Question:** Can a master or slave cause deadlock, starvation, or response
loss through the crossbar?

**Documents:** NoC architecture sections 3-9; interface spec sections 2-3;
NXD-1 spec section 3.

**Check:**

- Request and response channels are separate.
- Request metadata carries `ctx`, `sec`, and `priv`; the range checker selects
  the window set from `ctx`.
- Same-ID transactions are ordered; different IDs may complete out of order.
- A slave returns exactly one response per request.
- Response space is reserved before a request is accepted, or a response is
  guaranteed.
- Arbitration is fixed priority for debug/error plus round-robin with aging.
- NUL-R I/D ports are merged into one master; NUL-XE and NUL-D share a port
  through an arbiter with descriptor-fetch priority.

**Result:** Consistent after correction. The shared NUL-XE/NUL-D master port was
ambiguous; the arbiter and priority rule are now stated.

**Residual risk:** QoS is a hint, not a latency bound. Product mesh routing and
virtual channels require a Phase 2 model and a deadlock proof.

### 3.7 Power transitions and quiesce

**Question:** Can a block lose clock or power while it still has architectural
state or outstanding transactions?

**Documents:** Power architecture sections 4-6; power spec sections 3-5; NXD-1
spec section 6; interface spec section 1.6.

**Check:**

- NXD-1 has one core voltage domain and clock gating only.
- Quiesce request/acknowledge is defined.
- A block must have no outstanding requests or responses before acknowledge.
- Power gating and retention are product-only.
- Thermal trip has priority over software.
- Safety registers are lockable.

**Result:** Consistent. NXD-1 does not claim DVFS, power gating, retention, or a
thermal sensor. The EPM register block is present for software development.

**Residual risk:** NXD-1 has no calibrated energy counter. Clock-gate wake
latency and energy savings are not measured.

### 3.8 Interrupts and completion

**Question:** Is every interrupt source mapped, maskable, clearable, and
consistent with the completion path?

**Documents:** System architecture section 9; NUL-R architecture section 6;
NXD-1 spec section 7; interface spec section 11; NUL-XE spec section 5.6.

**Check:**

- CLINT provides machine software and timer interrupts.
- PLIC has 32 sources and M/S contexts for NUL-R.
- NUL-XE completion and error interrupts are level-sensitive.
- DMA completion and error interrupts are level-sensitive.
- NUL-D descriptor errors go through NUL-XE error; source 8 is a fatal hardware
  error.
- Interrupt status is W1C; the handler must clear the source.

**Result:** Consistent after correction. The NUL-D error source was duplicated;
the fatal-versus-descriptor split is now explicit.

**Residual risk:** A level-sensitive source that is not cleared causes an
interrupt storm. Software must clear the device cause before completing the
PLIC claim.

### 3.9 Context switching and teardown

**Question:** Can a context be switched or destroyed without leaving in-flight
DMA, graph, or queue state behind?

**Documents:** NUL-XE spec section 7.3; memory architecture section 9; security
architecture section 5; NXD-1 spec section 8.

**Check:**

- Disable doorbells.
- Wait for `STATUS.BUSY=0` and `INFLIGHT_COUNT=0`, or issue cancel and drain.
- Drain or acknowledge CQ records.
- Ensure no in-flight DMA remains.
- Release pinned buffers.
- Program the new context, including `CTRL.RESET_QUEUES=1`.
- Flush the range checker.
- Re-enable.

**Result:** Consistent. NXD-1 does not support switching with an in-flight
descriptor; the driver must cancel and drain first.

**Residual risk:** A stuck engine can prevent drain. The timeout and engine-reset
path is the escape hatch; it must be verified.

### 3.10 Reset and boot

**Question:** Do reset values, boot order, and memory protection agree across
NUL-R, NUL-E0, NUL-D, NUL-XE, DMA, and EPM?

**Documents:** System architecture sections 7-8; NUL-R architecture section 9;
NXD-1 spec sections 5-6; power spec section 2.7.

**Check:**

- NUL-R starts at `0x0000_0000` in M-mode.
- NUL-E0 is held in reset until released by NUL-R.
- NUL-XE is disabled with empty queues.
- DMA is disabled with no outstanding transactions.
- PLIC sources are masked.
- EPM enables optional clocks.
- The NUL-E0 code window is locked and excluded from DMA/NUL-XE before release.

**Result:** Consistent after correction. The NUL-E0 boot region was previously
an unprotected part of shared SRAM; the lock rule is now explicit.

**Residual risk:** NUL-E0 runs M-mode firmware from shared SRAM. It is a trusted
worker in NXD-1, not a security boundary. A compromised NUL-E0 is outside the
NXD-1 threat model.

### 3.11 Debug and security

**Question:** Can debug or a malicious agent bypass PMP, Sv39, context windows,
or NUL-XE isolation?

**Documents:** Security architecture sections 4-7; NUL-R architecture section
10; NUL-XE spec section 5.7; NXD-1 spec section 11.

**Check:**

- Debug is locked by a reset-sampled strap.
- Debug memory accesses are subject to PMP and context windows.
- Debug cannot program NUL-XE global control.
- NUL-XE contexts have separate queues, windows, ASID, security domain, and
  engine mask.
- DMA and NUL-D are confined to context windows.
- A fault record must not leak another context's data.

**Result:** Consistent after correction. The original system table allowed an
authenticated debug agent to program NUL-XE global control; this contradicted
the isolation rule and is now restricted to status and halt/resume.

**Residual risk:** NXD-1 has no cryptographic secure boot, no IOMMU, and no
side-channel mitigations. It must not be described as a secure product.

### 3.12 Versioning and capability discovery

**Question:** Can software discover what the implementation supports and fail
safely when a class, opcode, precision, or feature is absent?

**Documents:** NUL-XE spec sections 4.4, 10; ISA spec sections 6-7; hybrid ISA
section 9; NXD-1 spec section 8.

**Check:**

- Descriptor major/minor version.
- Capability registers report classes, engine mask, context count, queue size,
  and features.
- Unknown class/opcode returns `NOT_SUPPORTED`.
- NXD-1 implements a documented subset; NVX/NMX return `NOT_SUPPORTED`.
- The runtime must fall back to the CPU path when an accelerator is missing.
- A major mismatch is rejected; a minor mismatch is accepted only if the
  consumer supports the older minor.

**Result:** Consistent. The NUL-XE register map now includes the capability
registers referenced by the text.

**Residual risk:** Capability discovery for custom instructions and device-tree
properties is not selected. The runtime API shape is provisional.

## 4. Deadlock analysis

### 4.1 Queue and completion deadlock

**Mechanism:** The CQ is full, NUL-XE cannot publish completions, engines stall,
and software waits for a completion before draining the CQ.

**Rule:** NUL-XE must not overwrite unread CQ records. It backpressures
completion and enters `ERROR_STALLED` after the context timeout. The runtime
must drain the CQ before blocking on a completion; a wait call must service the
CQ.

**Status:** Specification rule present. Residual risk is software-induced, not a
hardware deadlock. NXD-1 must test the CQ-full path.

### 4.2 NUL-D graph deadlock

**Mechanism:** A node holds an engine while waiting for output space held by
another node waiting for the same engine.

**Rule:** Output slots are reserved before dispatch. A node is dispatched only
when its inputs and outputs are available. Acyclic admission plus pre-dispatch
resource reservation prevents a dependency cycle from becoming a deadlock.

**Status:** Consistent. No formal proof exists; Phase 2 must model and Phase 3
must prove or exhaustively test the small NXD-1 configuration.

### 4.3 NUL-D memory-conflict priority inversion

**Mechanism:** A high-priority node conflicts with a low-priority in-flight node
and waits; the low-priority node waits for an engine held by the high-priority
node.

**Rule:** The range-conflict check happens before dispatch. A node is not
dispatched while an older in-flight node has a conflicting range. A dispatched
node therefore never waits on a later conflicting node. Aging prevents
starvation among ready nodes.

**Status:** Resolved in the dataflow specification. The rule must be implemented
in the scheduler and verified with conflicting-range tests.

### 4.4 NoC deadlock

**Mechanism:** A request waits for a response that cannot be returned because
the response path is blocked by another request.

**Rule:** Request and response channels are separate. A slave accepts a request
only when it can eventually return a response, or response space is reserved.
A master with a full response queue stops issuing requests. No agent holds a
resource while waiting for a response that requires that resource.

**Status:** Consistent for NXD-1. Product mesh requires XY routing, a fixed turn
model, and a formal or exhaustive deadlock proof.

### 4.5 Power-transition deadlock

**Mechanism:** A block is asked to quiesce while it waits for a response from a
block that is already clock-gated or power-gated.

**Rule:** Quiesce from leaves to root. Do not remove clock or power before
`quiesce_ack`. Do not power-gate a block with outstanding transactions. The EPM
aborts the transition and sets `FAULT_STATUS.NOT_QUIESCENT` on timeout.

**Status:** Consistent. NXD-1 only clock-gates; the quiesce protocol is present
for software development.

### 4.6 Context-switch deadlock

**Mechanism:** The driver waits for `STATUS.BUSY=0` while an engine is stuck and
the CQ is full.

**Rule:** Disable doorbells, cancel, drain, and use the context timeout plus
engine reset. Cancellation is idempotent. NXD-1 does not switch with an in-flight
descriptor.

**Status:** Consistent. The stuck-engine path must be verified with fault
injection.

### 4.7 Interrupt storm

**Mechanism:** A level-sensitive source remains asserted after the handler
completes the PLIC claim, so the interrupt re-pends forever.

**Rule:** The handler must clear the device cause before completing the claim.
NUL-XE and DMA interrupt status is W1C. A source that remains asserted after
completion intentionally re-pends.

**Status:** Consistent. This is a software contract and a required test.

### 4.8 Debug halt deadlock

**Mechanism:** Debug halts a core that holds a lock or a queue resource needed
by the debugger to inspect memory.

**Rule:** Debug memory access uses the system bus and must not require the
halted core to make progress. A halted core's outstanding transactions must
drain or be canceled before debug memory access. Debug must not halt a block
that is mid-transaction without a documented quiesce.

**Status:** Open. NXD-1 debug halt semantics need a Phase 3 audit against the
selected CVA6 debug implementation.

## 5. Race and ordering analysis

| Race | Rule | Residual risk |
| --- | --- | --- |
| Descriptor write vs doorbell | Release fence before `SQ_TAIL` | Software can omit the fence; hardware cannot detect it |
| Completion write vs `CQ_TAIL` | NUL-XE release fence before tail update | None specified; verify with litmus test |
| `CQ_HEAD` return vs producer reuse | Producer must not overwrite unread slots | Software bug can corrupt the ring |
| DMA write vs CPU read | Completion record plus acquire fence | A CPU read before completion is a software bug |
| NUL-D output vs graph completion | `FENCE_AFTER` or explicit memory edge | Declared-range model is conservative |
| Context switch vs in-flight work | Disable, cancel, drain, then reprogram | Stuck engine requires timeout/reset |
| Clock/power removal vs traffic | Quiesce request/acknowledge | NXD-1 clock gating only |
| Interrupt clear vs new event | Device latches cause; W1C status | A clear can race a new event; handler must re-check |
| Debug access vs functional access | PMP, context windows, debug lock | Debug halt semantics open |
| NUL-E0 boot window vs DMA | PMP lock and window exclusion | NUL-R is trusted and can write it |

No race is claimed to be eliminated by hardware alone. Each cross-agent path
has a software-visible synchronization rule.

## 6. Privilege and isolation analysis

| Boundary | Mechanism | NXD-1 status |
| --- | --- | --- |
| U vs S | Sv39 page permissions, `sstatus.SUM`/`MXR` | Specified |
| S vs M | PMP, CSR privilege, `medeleg`/`mideleg` | Specified |
| NUL-R vs NUL-E0 | PMP, separate address windows | Specified; NUL-E0 trusted |
| NUL-XE context vs context | Queue ownership, windows, ASID, security domain | Specified; range-based |
| DMA vs memory | Context ID and window checker | Specified; no IOMMU |
| NUL-D vs memory | Context windows and graph admission | Specified |
| Debug vs system | Reset strap, PMP, context windows | Specified; no cryptographic auth |
| Secure vs non-secure | Security domain field, secure flag | Specified; no secure boot |

Findings:

- NXD-1 has no page-level accelerator isolation. Contexts must not share
  writable windows.
- NXD-1 has no IOMMU. Product NUL-X uses the RISC-V IOMMU architecture.
- NXD-1 has no cryptographic secure boot, OTP key store, attestation, or
  side-channel mitigation.
- NUL-E0 is M-mode and trusted. It is not a sandbox.
- Debug is locked by a strap, not a challenge-response protocol.

## 7. Resource and capacity analysis

The NXD-1 budgets below are calculated from specified field sizes. They are not
synthesis results.

### 7.1 Shared SRAM (64 KiB)

| Use | Calculation | Size |
| --- | --- | ---: |
| NUL-E0 code/data window | Fixed partition | 16 KiB |
| NUL-XE SQ | 4 contexts x 16 entries x 128 B | 8 KiB |
| NUL-XE CQ | 4 contexts x 16 entries x 32 B | 2 KiB |
| NUL-D graph metadata | 96 nodes x 64 B + 192 edges x 32 B + 192 tokens x 32 B | 18 KiB |
| Subtotal | | 44 KiB |
| Remaining for shared buffers, headers, config | 64 - 44 | 20 KiB |

The NUL-D metadata may instead reside in the 32 KiB scratchpad, but the 8 KiB
operand buffer also lives there. The baseline keeps graph metadata in shared
SRAM and the operand buffer in scratchpad.

### 7.2 NUL-D scratchpad (32 KiB)

| Use | Size |
| --- | ---: |
| Operand buffer | 8 KiB |
| Tiling/streaming | 24 KiB |

### 7.3 Other capacities

| Resource | NXD-1 value |
| --- | --- |
| NUL-R private SRAM | 64 KiB |
| Boot ROM | 64 KiB |
| NUL-XE contexts | 4 |
| NUL-XE windows per context | 4 |
| NUL-XE SQ/CQ entries | 16 each |
| Descriptor size | 128 B |
| Completion record | 32 B |
| NUL-D nodes/edges/tokens | 96 / 192 / 192 |
| DMA channels | 4 |
| DMA burst | 16 beats |
| Crossbar | 4x4 |
| PLIC sources | 32 |

### 7.4 Capacity findings

- The original NXD-1 graph limits (256 nodes, 1024 edges, 4096 tokens) required
  about 176 KiB of metadata, far more than the 64 KiB shared SRAM. The limits
  are reduced to 96/192/192.
- The original 64-entry queues required 40 KiB for four contexts, leaving too
  little for NUL-E0 and graph metadata. The queues are reduced to 16 entries,
  the minimum allowed by the ABI.
- The NUL-E0 code window is 16 KiB. A larger worker image requires a larger
  partition or a different boot memory; this is an area/software trade-off.
- NXD-1A has 32 KiB shared SRAM: 18 KiB of NUL-D metadata plus 10 KiB of
  NUL-XE queues leaves 4 KiB for headers and buffers. The metadata may move to
  the 32 KiB scratchpad if that margin is too small.
- No area, timing, or power number is claimed. SRAM macro area and count are
  unknown until synthesis.

## 8. Confirmed facts

These are supported by repository evidence or ratified specifications:

- The V0/V1 baseline is commit `430e9f5`, tagged `nul-v1-baseline`.
- `make lint`, `make test`, `make lint-v1`, `make test-v1`, `make compare`, and
  `make qemu-test` passed at the baseline.
- V0 smoke: 105 ISS commits, 243 cycles; V1: 83 commits, 167 cycles; V0-on-V1:
  105 commits, 220 cycles; illegal opcodes rejected after 3 cycles.
- QEMU models V0 only and passes smoke coverage.
- V1 is a two-entry fetch queue plus multi-cycle execute FSM, not a pipeline.
- The 16 KiB flat RAM is simulation-only.
- No NUL-X RTL, model, compiler, Linux port, FPGA build, layout, GDSII, or
  silicon exists.
- Verilator 5.032 was used for the frozen baseline. The current review
  environment does not have Verilator, Yosys, OpenROAD, KLayout, Magic, Netgen,
  OpenLane, Icarus Verilog, GTKWave, cocotb, or SymbiYosys installed, so the
  baseline tests were not re-run during this review.
- The ratified references used are the RISC-V ISA manual 20260120, privileged
  architecture 1.13, RVWMO 2.0, A 2.1, C 2.0, F/D 2.2, and
  Zicsr/Zifencei/Zicntr/Zihpm 2.0.
- CVA6 is a candidate implementation vehicle, not a verified NUL-R.

## 9. Proposals

These are design proposals, not facts:

- `NUL-R64GC-1.0` as the NUL-R profile.
- CVA6 reuse for NXD-1 and the first FPGA prototype, subject to license, debug,
  security, and area review.
- NUL-XE 1.0 as a memory-mapped 128-byte descriptor and 32-byte completion ABI.
- NUL-D v0.1 as a guarded, acyclic, token-based dataflow model.
- NXD-1 as a two-core demonstrator with one NUL-R, one NUL-E0, one NUL-D tile,
  four NUL-XE contexts, 64 KiB boot ROM, 64 KiB private SRAM, 64 KiB shared
  SRAM, 32 KiB scratchpad, four DMA channels, and a 4x4 crossbar.
- NXD-1A as the area fallback without NUL-E0, with 32 KiB private plus 32 KiB
  shared SRAM, two DMA channels, and a 3x3 crossbar.
- NXD-1 shared SRAM non-cacheable; no hardware coherence.
- NXD-1 clock gating only; no DVFS, power gating, retention, or thermal sensor.
- NXD-1 security baseline: PMP, Sv39, range windows, debug strap, CRC boot
  check; no cryptographic secure boot or IOMMU.

## 10. Estimates

These are calculated or judgment-based, not measured:

- Shared SRAM use: 44 KiB of 64 KiB, leaving 20 KiB, based on specified record
  sizes.
- NUL-D metadata: 18 KiB for 96 nodes, 192 edges, and 192 tokens.
- NUL-XE queue memory: 10 KiB for four contexts at 16 entries each.
- NUL-D scratchpad: 8 KiB operand buffer plus 24 KiB tiling space.
- NXD-1 area risk: high. The two-core configuration may not fit a small SKY130
  shuttle; NXD-1A is the documented fallback.
- CVA6 area and timing on SKY130: unknown.
- NUL-E0 pipeline and area: unknown.
- NUL-D PE count and buffer size: area-gated; a 2-PE variant is permitted.

No performance, energy, frequency, or thermal estimate is made.

## 11. Unresolved questions

| ID | Question | Owner (proposed) | Target |
| --- | --- | --- | --- |
| U-01 | Which exact CVA6 release, configuration, and license terms? | NUL-R lead | 2026-12-16 |
| U-02 | Does CVA6 debug comply with RISC-V Debug 1.0? | Verification lead | 2026-12-16 |
| U-03 | Does NXD-1 fit the selected SKY130 shuttle? | Physical design lead | Phase 7 entry |
| U-04 | What NUL-E0 pipeline and area? | CPU lead | Phase 2 |
| U-05 | What NUL-D PE count and buffer size survive synthesis? | Dataflow lead | Phase 2 |
| U-06 | Which SRAM macros and ECC support are available? | Physical design lead | Phase 7 entry |
| U-07 | Which product coherence protocol? | Memory lead | Phase 2 |
| U-08 | Which IOMMU integration and page-table format? | Security/memory lead | Phase 3 |
| U-09 | Which DVFS pairs and thermal thresholds? | Power lead | Phase 5 |
| U-10 | Which secure-boot root of trust and key hierarchy? | Security lead | Phase 3 |
| U-11 | Which FPGA board and toolchain? | Prototype lead | Phase 6 entry |
| U-12 | Which SKY130 shuttle and pad ring? | Physical design lead | Phase 7 entry |
| U-13 | What is the NUL-XE descriptor-fetch and validation cost? | Architecture lead | Phase 2 |
| U-14 | Is a custom doorbell instruction justified? | Compiler/architecture lead | Phase 2 |
| U-15 | What graph binary format and compiler ABI? | Compiler lead | Phase 3 |
| U-16 | Which benchmark suite and baseline? | Performance lead | Phase 2 |

These dates are planning targets, not commitments. A missed target is a status
update, not a silent slip.

## 12. Findings and resolutions

| ID | Severity | Finding | Resolution | Status |
| --- | --- | --- | --- | --- |
| CR-01 | High | NUL-XE had no normative register map, yet the text referenced `SQ_BASE`, `SQ_TAIL`, `CQ_HEAD`, `CTRL`, and capability registers. | Added global and per-context register maps with access rules. | Resolved |
| CR-02 | High | Descriptor `graph_id` was 16-bit; the NUL-D graph header used 32-bit. | Changed the descriptor field to 32-bit and re-laid the fields at `0x10-0x1F`. | Resolved |
| CR-03 | High | NUL-D node record was declared 64 bytes but the table described 57 bytes. | Reserved the final 8 bytes; record is now 64 bytes. | Resolved |
| CR-04 | High | NXD-1 graph limits required about 176 KiB of metadata but only 64 KiB shared SRAM exists. | Reduced NXD-1 limits to 96 nodes, 192 edges, 192 tokens. | Resolved |
| CR-05 | High | Four 64-entry NUL-XE queues required 40 KiB, leaving no room for NUL-E0 and graph metadata. | Reduced NXD-1 queues to 16 entries; documented the budget. | Resolved |
| CR-06 | High | NUL-E0 booted from shared SRAM with no protection from DMA or NUL-XE. | Added a 16 KiB PMP-locked NUL-E0 window excluded from DMA/NUL-XE. | Resolved |
| CR-07 | High | The system table allowed authenticated debug to program NUL-XE global control, contradicting context isolation. | Restricted debug to status and halt/resume; global control is NUL-R M-mode only. | Resolved |
| CR-08 | Medium | NUL-D errors appeared both as a NUL-XE error and a separate PLIC source. | Defined source 8 as fatal hardware error; descriptor/graph errors use NUL-XE source 3. | Resolved |
| CR-09 | Medium | `completion_slot = 0` was both "none" and a valid CQ slot. | Made `completion_slot` ignored in v1.0; write zero. | Resolved |
| CR-10 | Medium | Cancellation text said both `CANCELED` and `FAULT` for a partial write. | Defined `CANCELED` with `bytes_done`; `FAULT` only if the engine cannot stop safely. | Resolved |
| CR-11 | Medium | A preempted descriptor could be re-queued after partial memory writes. | Re-queue only if memory is unmodified; otherwise `CANCELED` and software retry. | Resolved |
| CR-12 | Medium | NUL-XE and NUL-D shared one fabric master port with no arbitration rule. | Added a shared-port arbiter with descriptor-fetch priority and aging to prevent NUL-D starvation. | Resolved |
| CR-13 | Medium | NUL-R has separate I/D ports but the crossbar had one master port. | Added a wrapper merge rule. | Resolved |
| CR-14 | Medium | Trace was promised unconditionally although CVA6 may not provide it. | Made trace conditional on the selected core; otherwise simulation-only. | Resolved |
| CR-15 | Medium | `mseccfg` and all Zihpm counters were required unconditionally. | Made Smepmp optional; allowed read-only-zero counters with documented count. | Resolved |
| CR-16 | Medium | NUL-R architecture referenced a PLIC source table in the interface spec, but the table was absent. | Added the NXD-1 PLIC source table. | Resolved |
| CR-17 | Medium | NUL-D graph completion and NUL-XE descriptor completion were not explicitly split. | Defined both records and the `NO_COMPLETION` rule. | Resolved |
| CR-18 | Medium | NUL-D memory-range serialization could cause priority inversion. | Added pre-dispatch conflict checking. | Resolved |
| CR-19 | Medium | Dependency-cycle validation was implied but not in the validation list. | Added duplicate-ID and cycle checks. | Resolved |
| CR-20 | Low | `QUEUE_FULL` was listed as a completion status although no descriptor is consumed. | Removed it from completion statuses; reported in `ERROR_STATUS` and the error interrupt instead. | Resolved |
| CR-21 | Low | The NXD-1A description said "64 KiB SRAM" without saying whether scratchpad was included. | Clarified 32 KiB private + 32 KiB shared plus 32 KiB scratchpad. | Resolved |
| CR-22 | Open | No formal deadlock proof for the product mesh. | Phase 2 model and Phase 3 proof. | Open |
| CR-23 | Open | No IOMMU or page-level accelerator isolation in NXD-1. | Documented limitation; product uses RISC-V IOMMU. | Open |
| CR-24 | Open | No cryptographic secure boot in NXD-1. | Documented limitation; production chain is Phase 3+. | Open |
| CR-25 | Open | No area/timing evidence for CVA6, NUL-E0, or NUL-D on SKY130. | Phase 7 area experiment. | Open |
| CR-26 | High | `NDP QUERY`, `NGR QUERY`, and `NPR QUERY_ENERGY` referenced 32-byte records with no defined layout. | Added graph status and energy snapshot records. | Resolved |
| CR-27 | Medium | NUL-XE was version 0.1 in the overview, hybrid ISA, and system architecture but 1.0 in the specification. | Aligned all current references to 1.0. | Resolved |
| CR-28 | Medium | The NUL-D graph header's final reserved field was 28 bits, so the table did not total 96 bytes. | Changed it to a 224-bit (28-byte) reserved field. | Resolved |
| CR-29 | Medium | System architecture restricted the NUL-D scratchpad to NUL-D only, while the memory map allowed DMA. | Aligned all maps to NUL-D and DMA. | Resolved |
| CR-30 | Medium | The system boot sequence released NUL-E0 without the PMP/window lock required by the NXD-1 spec. | Added the lock and exclusion step before release. | Resolved |
| CR-31 | Low | Interface spec exposed trace signals unconditionally although trace is optional. | Marked trace optional with tie-off rules. | Resolved |
| CR-32 | Medium | NUL-XE `STATUS` mixed independent flags with a state field. | Defined bits 7:5 as state and bits 0-4 as decoded flags. | Resolved |
| CR-33 | Medium | NXD-1 does not implement NGR, so an NDP LAUNCH had no graph-ID allocation rule. | Defined software-assigned non-zero graph IDs and duplicate rejection. | Resolved |
| CR-34 | Medium | NXD-1's integer precision subset was not stated in the dataflow document. | Added the INT8/INT32-only rule and `NOT_SUPPORTED` behavior. | Resolved |
| CR-35 | Low | Packed descriptor fields are not naturally aligned, but the access rule was missing. | Added the packed-access requirement. | Resolved |
| CR-36 | Low | Validation checked `completion_slot` even though the field is ignored. | Required zero and removed it from queue-slot validation. | Resolved |
| CR-37 | Medium | Descriptor security domain was not in the validation list. | Added security-domain matching to permission validation. | Resolved |
| CR-38 | Medium | The memory specification still required a valid `completion_slot` CQ window after the field was made ignored. | Required `completion_slot = 0` and assigned the CQ slot in NUL-XE. | Resolved |
| CR-39 | Low | The memory specification required every descriptor address field to be valid for every class, conflicting with fields reused as patterns or scalar values. | Limited the check to fields the class defines as addresses. | Resolved |
| CR-40 | Low | A zero `dep_list_addr` or other unused address field could be rejected as out-of-window. | Required unused address fields to be zero and skipped their window check. | Resolved |
| CR-41 | Medium | Descriptor `sequence` was described as monotonic and `SEQUENCE` stored the last accepted value, but monotonicity was not enforced or given a rejection code. | Defined modulo-2^32 strict monotonicity and `BAD_DEPENDENCY` rejection. | Resolved |
| CR-42 | Low | `GLOBAL_IRQ_STATUS` is writable (W1C) but was omitted from the M-mode-only register list. | Added it to the privileged global-register set. | Resolved |
| CR-43 | Low | The agent table's "Can receive interrupts" column described generators as receivers. | Renamed the column to "Interrupt role" and corrected each entry. | Resolved |
| CR-44 | Medium | Graph, node, and edge `flags` fields had no bit definitions, including the partial-completion control. | Defined `ALLOW_PARTIAL`, node side-effect/retry flags, and edge ordering/poison flags; reserved bits reject. | Resolved |
| CR-45 | Medium | Graph `ALLOW_PARTIAL` and descriptor `ERROR_ABORT` had no precedence rule. | Defined `ERROR_ABORT` as the override that cancels the graph. | Resolved |
| CR-46 | Low | `GLOBAL_CTRL.ENABLE` and `FREEZE` did not distinguish accepted-but-not-dispatched descriptors. | Defined hard-stop and soft-stop behavior. | Resolved |
| CR-47 | Low | The doorbell rule checked only per-context enable, not global enable or freeze. | Required global enable, freeze clear, and context enable. | Resolved |
| CR-48 | High | Every `CTRL` write was gated on `CTRL.ENABLE=0`, so software could never clear the enable bit. | Allowed `ENABLE` to be written at any time and gated only the configuration fields. | Resolved |
| CR-49 | Medium | Context teardown checked `BUSY` but not accepted-but-undispatched SQ entries. | Required `BUSY=0` and `INFLIGHT_COUNT=0` (accepted, not yet completed), or cancel/drain before reprogramming. | Resolved |
| CR-50 | Low | `GLOBAL_CTRL.ENABLE=0` and `FREEZE=1` had no precedence when both were set. | Defined `ENABLE=0` as the higher-priority hard stop. | Resolved |
| CR-51 | Medium | Completion and error interrupt gating across descriptor flags, `CTRL`, and `IRQ_ENABLE` was not defined. | Defined the required AND conditions and the no-interrupt error-record path. | Resolved |
| CR-52 | Low | CQ threshold interrupt gating was not defined. | Required threshold, `CQ_CTRL` enable, and `IRQ_ENABLE` bit 2. | Resolved |
| CR-53 | Low | `NO_COMPLETION` and `COMPLETION_IRQ` could be set together, but no interrupt can follow a suppressed record. | Rejected the combination with `BAD_CONFIG`. | Resolved |
| CR-54 | Low | Context abort-on-error precedence over graph partial completion was not stated. | Made context abort-on-error override `ALLOW_PARTIAL`. | Resolved |
| CR-55 | High | Context creation required resetting `SQ_HEAD` and `CQ_TAIL`, but both were read-only and no reset mechanism existed. | Added the self-clearing `CTRL.RESET_QUEUES` bit, which resets indices and `SEQUENCE` when no work is in flight. | Resolved |
| CR-56 | Low | `SQ_TAIL` and `CQ_HEAD` were grouped as writable only while enabled, conflicting with draining a disabled context. | Made `CQ_HEAD` writable while disabled; `SQ_TAIL` follows the doorbell rule. | Resolved |
| CR-57 | Medium | `SEQUENCE` reset to zero made sequence 0 invalid under strict monotonicity. | Reset `SEQUENCE` to `0xFFFF_FFFF` so sequence 0 is the first valid value. | Resolved |
| CR-58 | Medium | `CTRL.RESET_QUEUES` could orphan in-flight descriptors or active graphs. | Rejected the reset while `INFLIGHT_COUNT` or `ACTIVE_GRAPH_COUNT` is non-zero. | Resolved |
| CR-59 | Low | Successful `NO_COMPLETION` descriptors were not exempted from CQ-full backpressure. | Exempted them from CQ space; errors still require a slot. | Resolved |
| CR-60 | Medium | The graph magic was given as `0x4E554C47` (`NULG`) in a little-endian format, which stores the bytes as `GLUN`. | Corrected the value to `0x474C554E` and stated the ASCII byte order. | Resolved |
| CR-61 | Low | The graph header `version = 0x0001` was not related to the documented v0.1 format. | Defined it as major 0, minor 1. | Resolved |
| CR-62 | Low | `NO_RESOURCE` mentioned queue capacity, which could be confused with the SQ/CQ full path that produces no completion record. | Limited it to engine, buffer, and internal work-queue capacity; SQ/CQ full stays in `ERROR_STATUS`. | Resolved |
| CR-63 | High | The graph header, tables, node config blocks, and completion address were required to be in the context window, but no block owned that check; NUL-D has no window registers. | Made NUL-XE the isolation boundary and required it to validate all graph addresses before dispatch. | Resolved |
| CR-64 | Medium | NUL-XE validates graph metadata before dispatch, but the header, tables, or config blocks could change before NUL-D reads them. | Required them to be immutable from doorbell to completion; the token pool remains NUL-D-owned and mutable. | Resolved |
| CR-65 | High | Fabric requests carried `sec` and `priv` but no context ID, so the four-window per-context range checker could not select a window set. | Added `ctx` to request metadata and the master interface; non-XE masters use 0. | Resolved |
| CR-66 | Medium | A blanket `ctx=0` rule for masters without a NUL-XE context would have denied NUL-E0 access to its PMP-locked window. | Scoped the range checker to NUL-XE, NUL-D, and DMA; NUL-R and NUL-E0 use PMP. | Resolved |
| CR-67 | Medium | The graph header has a `context_id`, but no rule required it to match the launching context. | Required `graph_id` and `context_id` to match the descriptor and launching context. | Resolved |
| CR-68 | Medium | The NUL-D control block appeared in the memory map with no register map. | Added a minimal polled status and counter map; NUL-D still has no interrupt output. | Resolved |
| CR-69 | Low | NXD-1A's "3x3" crossbar did not say which masters and slaves were removed. | Defined three masters and three slaves, with DRAM/SPI folded into MMIO. | Resolved |

CR-26 through CR-69 were found during the final numeric, link, and
cross-reference audit and resolved in the same revision.

## 13. Phase 1 acceptance assessment

| Criterion | Evidence | Status |
| --- | --- | --- |
| NUL-R profile pinned | `NUL-R64GC-1.0` in NUL-R architecture and ISA spec | Met |
| NUL-XE descriptor and queue ABI versioned | NUL-XE 1.0 descriptor, queue, completion, register map | Met |
| No final NUL-XE instruction encodings | Hybrid ISA and ISA spec defer encodings; DR-10 | Met |
| Alternatives and trade-offs documented | DR-01 through DR-10 plus per-document alternatives | Met |
| Facts, proposals, estimates, open questions separated | Report sections 8-11 | Met |
| Dataflow semantics defined | NUL-D v0.1 guarded DAG model | Met |
| Memory and coherence model defined | Memory architecture and spec; NXD-1 non-coherent | Met |
| NoC defined | NUL-Fabric 1.0 protocol, 4x4 NXD-1 crossbar | Met |
| Power architecture defined | EPM modes, quiesce, NXD-1 clock gating | Met |
| Security threat model defined | Security architecture and NXD-1 subset | Met |
| NXD-1 and NXD-1A defined | NXD-1 specification | Met |
| Verification plan defined | Verification requirements | Met |
| Consistency review complete | This report | Met |
| Open decisions have owners and dates | Section 11 table | Met (proposed dates) |
| No NUL-X RTL, compiler, Linux port, floorplan, or GDSII | No NUL-X implementation exists; the repository contains the frozen V0/V1 baseline, legacy artifacts, and Phase 1 documents | Met |
| V0/V1 tests still pass | Baseline evidence in `NUL_BASELINE.md` | Met (baseline, not re-run in this review) |
| Final report and stop for approval | Phase 1 final report accompanies this review; no Phase 2 work started | Met |

Phase 1 is a specification milestone. It does not prove that NXD-1 fits,
works, or meets a power target.

## 14. Recommendation

Approve Phase 1 as a **specification baseline** with the following conditions:

1. Treat the NUL-XE 1.0 ABI and the NUL-D v0.1 graph format as frozen for
   Phase 2 modeling. Changes require a version bump and a new consistency
   review.
2. Resolve U-01 and U-02 (CVA6 release, license, and debug compliance) before
   NUL-R RTL integration.
3. Build the Phase 2 functional model before writing NUL-X RTL. The model must
   reproduce the descriptor, queue, graph, and completion semantics in this
   document set.
4. Run the NXD-1 area experiment before committing to the two-core
   configuration. NXD-1A remains the fallback.
5. Do not claim NXD-1 security, power, performance, or area until the relevant
   evidence label is earned.

Do not start Phase 2, NUL-X RTL, a compiler, a Linux port, floorplanning, or
GDSII work until this report and the Phase 1 specification set are approved.
