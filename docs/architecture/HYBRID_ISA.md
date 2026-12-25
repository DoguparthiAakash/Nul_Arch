# NUL-X hybrid ISA model

Revision 1.0, 2026-12-02.

> **Note (2026-12-25):** the RISC-V control environment (NUL-R) in this document is superseded by the decision that NUL keeps its own ISA (`DECISIONS.md`). The heterogeneous-engine interface (NUL-XE) still applies as an idea. See `NUL_HYBRID_PLAN.md`.

NUL-X has two software-visible execution interfaces:

1. **NUL-R**, a ratified RISC-V RV64 environment.
2. **NUL-XE**, a memory-mapped descriptor and queue interface for heterogeneous
   engines.

This document defines how they coexist, what is standard, what is NUL-specific,
and what is deliberately deferred. It does not define final NUL-XE instruction
encodings, because NUL-XE 1.0 is not an instruction-set extension.

## 1. Why a hybrid model

A conventional CPU instruction stream is efficient for scalar control and
general-purpose code but inefficient for describing large, parallel, or
dataflow computations. A pure accelerator command interface is efficient for
large operations but poor at control, traps, and operating-system interaction.

NUL-X combines:

- a standard RISC-V control environment for boot, OS, drivers, and scalar code,
- a descriptor interface for work that is too large or too structured for
  scalar instructions,
- a dataflow graph model for dependency-driven execution,
- an optional custom instruction path for low-overhead doorbells, if later
  measurements justify it.

The combination is a layered architecture, not a modified RISC-V ISA.

## 2. Layer 1: NUL-R

NUL-R is defined by `NUL-R64GC-1.0` in
[NUL_R_ARCHITECTURE.md](NUL_R_ARCHITECTURE.md):

- RV64GC with Zicsr, Zifencei, Zicntr, Zihpm,
- M/S/U privilege,
- Sv39 translation,
- PMP,
- CLINT and PLIC,
- RVWMO,
- LP64D ABI.

NUL-R instructions are standard RISC-V instructions. NUL does not repurpose
standard opcodes, change CSR behaviour, or require a non-standard compiler
backend for scalar code. A standard RV64GC toolchain must be able to generate
NUL-R code.

## 3. Layer 2: NUL-XE

NUL-XE is a memory-mapped command interface. Its normative definition is
[`NUL_XE_SPEC.md`](../specifications/NUL_XE_SPEC.md).

A NUL-XE command is a 128-byte descriptor placed in a submission queue. The
producer writes the descriptor, executes a release fence, and rings a doorbell.
The NUL-XE command processor validates the descriptor, dispatches it to the
target engine, and writes a 32-byte completion record to a completion queue.

NUL-XE operation classes:

| Class | Purpose |
| --- | --- |
| NGR | Graph creation, destruction, and metadata |
| NDP | Dataflow graph launch, query, and cancellation |
| NVX | Vector operations |
| NMX | Matrix and neural operations |
| NMT | Memory copy, fill, prefetch, and fences |
| NPR | Power and energy hints |
| NSY | Barriers, semaphores, events |
| NDB | Debug markers, timestamps, counters |

NUL-XE is not a replacement for NUL-R. It does not execute scalar control flow,
handle traps, or provide an OS ABI. It is the command and synchronization layer
for engines that do not fit a scalar instruction stream.

## 4. Hybrid execution model

A typical NUL-X program has four layers:

```
application
  -> runtime / graph builder
    -> NUL-XE descriptors and queues
      -> NUL-D graph manager and engine dispatch
        -> NUL-E / NUL-P / NUL-V / NUL-N / NUL-D execution
```

The NUL-R core may also execute the same work through a scalar fallback. The
runtime must choose a path based on:

- operation type and precision,
- data size and reuse,
- dependency structure,
- latency and throughput requirements,
- energy budget and thermal state,
- engine availability and capability.

A program is correct only if the CPU fallback produces the same result within
the defined numerical tolerances. Accelerator-specific precision or rounding
must be documented and tested.

## 5. Instruction-set extension policy

### 5.1 1.0 policy

NUL-XE 1.0 has **no CPU instruction encoding**. All control is memory-mapped.
This has several advantages:

- no custom opcode allocation is required before the semantics are stable,
- the same interface works with any NUL-R implementation,
- the functional model can be built before RTL,
- the interface is easier to version and validate,
- a standard compiler can emit doorbell stores without a custom backend.

The cost is doorbell and queue-management overhead. Phase 2 must measure
whether that overhead matters for the target workloads.

### 5.2 Optional custom instructions

A future revision may add a small custom instruction set for:

- queue tail doorbell with release semantics,
- completion head doorbell with acquire semantics,
- descriptor prefetch,
- local scratchpad address translation,
- vector/matrix register access.

If added, the instructions must use the RISC-V custom opcode space
(`custom-0`, `custom-1`, `custom-2`, or `custom-3`) and must not overlap
standard encodings. They must be:

- disabled by default,
- discoverable through a capability CSR or device-tree property,
- optional for correctness,
- specified with exact encodings, exceptions, and ordering,
- verified against the memory-mapped fallback.

No custom instruction is defined in Phase 1. The encoding space and exact
instruction formats are Phase 3 work, after the descriptor ABI and runtime are
stable.

### 5.3 No standard-encoding changes

NUL must not:

- change the meaning of a ratified RISC-V instruction,
- reuse a standard opcode for a NUL operation,
- require a non-standard CSR number for standard functionality,
- change the page-table format or trap model,
- make standard software depend on a NUL-only instruction.

NUL-specific functionality belongs in NUL-XE, a custom instruction space, or a
platform device.

## 6. ABI boundary

NUL-R uses the standard LP64D ABI. NUL-XE uses a separate command ABI:

| Item | NUL-R | NUL-XE |
| --- | --- | --- |
| Argument passing | Registers and stack per psABI | Descriptor fields in memory |
| Synchronization | Fences, atomics, syscalls | Doorbells, completion records, fences |
| Error reporting | Traps and return codes | Completion status and fault records |
| Isolation | PMP, page tables | Context windows, IOMMU (product) |
| Versioning | ISA profile | Descriptor version and capability registers |

The runtime library is responsible for translating application requests into
descriptors, allocating queues, pinning buffers, and handling completion. The
kernel driver owns queue creation and context isolation.

## 7. Memory and synchronization contract

- Descriptor memory is owned by the producer until the doorbell write.
- The command processor owns the descriptor after the doorbell.
- Completion memory is owned by the consumer after the completion record is
  visible.
- A release fence is required before a doorbell write.
- An acquire fence is required after observing a completion.
- Descriptor buffers must remain mapped and pinned until completion or
  cancellation.
- Shared buffers must follow the platform cacheability rules. In NXD-1, shared
  SRAM is non-cacheable.
- The command processor must not read a descriptor more than once after
  validation; a descriptor is immutable while in flight.

## 8. Toolchain model

Phase 2-3 toolchain work:

- standard RV64GC compiler for NUL-R,
- assembler and linker for NUL-R,
- NUL-XE runtime library with queue and graph APIs,
- descriptor builder and validator,
- graph compiler from a high-level representation,
- simulator with NUL-R, NUL-XE, and NUL-D models,
- profiler and trace tools.

The first compiler target is LLVM. NUL-XE intrinsics are optional; the initial
runtime uses ordinary loads, stores, and fences to the memory-mapped interface.
This keeps the compiler backend standard and reduces bring-up risk.

## 9. Compatibility rules

- A NUL-XE descriptor carries a major and minor version.
- A major-version mismatch is rejected with `BAD_VERSION`.
- A minor-version mismatch is accepted if the consumer supports the older
  minor version and all required fields.
- Unknown classes or opcodes return `NOT_SUPPORTED`; they must not be silently
  ignored.
- Capability registers advertise supported classes, precisions, and queue
  features.
- A compiler or runtime must not emit a descriptor for an unsupported
  capability.
- NUL-R profile changes require a new profile revision and a compiler/OS
  compatibility note.

## 10. What is deliberately not defined

- Final NUL-XE instruction encodings.
- A NUL-specific scalar ISA.
- A custom calling convention for NUL-XE.
- Vector or matrix register files visible to NUL-R.
- A unified virtual address space across all engines.
- Implicit cache coherence between CPUs and accelerators.
- A binary graph format beyond the v0.1 simulator format.

These are deferred until the functional model and runtime demonstrate a need.

## 11. Open issues

- Doorbell overhead versus a custom instruction must be measured.
- The runtime API shape is not final.
- Graph binary format versioning is not final.
- The capability CSR/device-tree discovery mechanism is not selected.
- The compiler's numerical contract for reduced precision is not defined.
