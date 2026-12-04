# NUL-X memory architecture

Revision 1.0, 2026-12-02.

This document defines the memory hierarchy, locality strategy, coherence scope,
ordering rules, DMA model, and protection architecture. The normative address
map and attribute encodings are in
[`MEMORY_SPEC.md`](../specifications/MEMORY_SPEC.md).

## 1. Principles

1. **Data movement is a cost.** Every transfer consumes energy and bandwidth.
2. **Locality is explicit.** Scratchpads, tiling, and operand buffers are
   architectural features.
3. **Coherence is bounded.** Not every agent is coherent.
4. **Ordering is explicit.** No implicit global ordering is assumed.
5. **Isolation is mandatory.** Every accelerator and DMA agent has an address
   validation boundary.
6. **Capacity follows area.** The 8-16 MiB product SRAM target is not an NXD-1
   commitment.

## 2. Hierarchy

```
NUL-R / NUL-E / NUL-P
  registers
  L1 I-cache / L1 D-cache
  private L2 (product)
        |
  cluster L2 / shared L3 (product)
        |
  NUL-Fabric
        |
  on-chip SRAM + accelerator scratchpads + memory controller
        |
  external DRAM
```

Accelerators have their own local operand storage:

- NUL-V vector register file and optional vector scratchpad,
- NUL-N weight/activation buffers,
- NUL-D token queues and operand buffers,
- DMA staging buffers.

The hierarchy is not a single uniform cache. A scratchpad is addressed
explicitly and has no tag check, replacement policy, or implicit coherence.

## 3. Scratchpad versus cache

| Property | Scratchpad | Cache |
| --- | --- | --- |
| Address check | Range/window | Tag |
| Replacement | Software-managed | Hardware |
| Latency | Deterministic | Variable |
| Energy | Lower per access if reused well | Tag/compare overhead |
| Coherence | None by default | Protocol-dependent |
| Programming | Explicit DMA/copy | Transparent |
| Failure mode | Software must manage | Conflict misses |

NUL-X uses both:

- CPU cores use caches for general-purpose code and data.
- NUL-D uses a scratchpad for tokens, operands, and tile buffers.
- NUL-N uses weight/activation SRAM with explicit DMA.
- NUL-V uses a register file plus an optional streaming buffer.

The choice is workload-dependent. Phase 2 must compare a scratchpad path with a
cache path on the same workload before claiming an advantage.

## 4. NXD-1 memory system

NXD-1 has:

- 64 KiB boot ROM,
- 64 KiB NUL-R private SRAM,
- 64 KiB shared SRAM,
- 32 KiB NUL-D scratchpad,
- optional external DRAM window,
- no L2/L3,
- no hardware coherence between agents,
- no IOMMU.

NUL-R private SRAM is cacheable and accessible only to NUL-R. Shared SRAM is
non-cacheable for all agents. NUL-D scratchpad is accessible only to NUL-D and
the DMA engine acting on its behalf. The NUL-XE address checker enforces these
windows.

The non-cacheable shared model is deliberate: it makes the first demonstrator
verifiable without a coherence protocol. The cost is higher latency and no
cache reuse for shared data. Product NUL-X replaces this with a coherent CPU
cluster and IOMMU-protected accelerators.

## 5. Product memory system

The product target:

- private L1 I/D per CPU core,
- private L2 per NUL-P core,
- cluster L2 shared by NUL-E cores,
- shared L3 slice,
- 8-16 MiB aggregate SRAM,
- external LPDDR/HBM-class DRAM,
- memory controller with ECC,
- IOMMU for accelerator and DMA traffic,
- QoS and bandwidth monitoring.

These are targets. Capacity, associativity, and bandwidth are selected after
modelling and synthesis.

## 6. Coherence

### 6.1 NXD-1

- No hardware coherence.
- NUL-R private SRAM is not shared.
- Shared SRAM is mapped non-cacheable.
- NUL-E0 has no data cache.
- DMA and NUL-D access shared SRAM and the NUL-D scratchpad through the
  fabric.
- Software uses ownership rules, release/acquire fences, doorbells, and
  completion records.

### 6.2 Product

- CPU cores in a cluster are hardware-coherent.
- The coherence protocol is a Phase 2 decision. Candidates are a snooping
  cluster protocol and a directory-based protocol.
- Accelerators are non-coherent by default. They use explicit acquire/release
  and IOMMU isolation.
- A future coherent accelerator domain requires a protocol extension and a
  verification plan; it is not assumed.
- DMA is non-coherent unless the platform explicitly supports I/O coherence.
  Cache maintenance or uncached buffers are required.

No software may assume that a write by one agent is visible to another without
an explicit synchronization operation.

## 7. Memory ordering

NUL-R follows RVWMO. NUL-XE uses:

- release semantics before a doorbell,
- acquire semantics after completion observation,
- descriptor `FENCE_BEFORE`/`FENCE_AFTER`,
- `NSY` fence/barrier descriptors for cross-engine ordering.

NUL-D uses token dependencies and explicit memory edges. DMA completion is
observed through a completion record and a fence. MMIO is strongly ordered
within a device unless the device specifies otherwise.

The fabric may reorder requests and responses. Ordering is established at the
endpoints by fences and completion rules, not by the fabric alone.

## 8. ECC and RAS

Product:

- SECDED ECC on SRAM and DRAM,
- error counters and thresholds,
- uncorrectable error reporting to EPM and NUL-R,
- scrub and cache-line retirement policy,
- parity or ECC on descriptor queues.

NXD-1:

- boot ROM integrity check (CRC),
- optional SECDED if the selected SRAM macros support it,
- otherwise parity or no ECC, documented as a demonstrator limitation,
- error reporting through the EPM/error registers.

ECC is not a substitute for verification. A correctable error must be counted
and reported; an uncorrectable error must not be silently consumed.

## 9. DMA

- NXD-1: four channels, 32-bit address, 64-bit data, up to 16-beat bursts.
- Product: multiple channels, 64-bit addresses, scatter-gather, IOMMU.
- A DMA descriptor includes source, destination, length, direction, completion
  slot, and security context.
- DMA writes must be visible before a completion record is published.
- DMA must not access memory outside its context window.
- A canceled DMA must report `bytes_done` and leave the destination in a
  defined state.
- Concurrent CPU and DMA access to the same buffer requires explicit
  synchronization.

## 10. IOMMU and accelerator isolation

NXD-1 uses a range checker for NUL-XE, NUL-D, and DMA traffic:

- four windows per NUL-XE context,
- the request's `ctx` field selects the window set,
- read/write/execute permissions,
- privilege and security domain,
- upper-address-bit zero check,
- overflow check on base + length.

NUL-R and NUL-E0 are checked by PMP and the firmware-locked partition, not by
the NUL-XE window table.

The range checker is weaker than page-level translation. It cannot isolate
individual pages within a window. This is acceptable for a demonstrator and
must be documented.

Product NUL-X uses the RISC-V IOMMU architecture:

- per-device context,
- two-stage translation,
- page-level permissions,
- fault reporting,
- IOTLB invalidation,
- interaction with the CPU page-table walker.

The IOMMU is on the critical path for accelerator DMA. Its latency and
throughput must be modelled.

## 11. Banking and bandwidth

- SRAM banks are selected to match the access granularity of the agents.
- NUL-R private SRAM and shared SRAM are separate banks.
- NUL-D scratchpad has enough banks to feed the PE array without serializing
  every operand.
- The fabric provides arbitration and QoS; it does not guarantee bandwidth.
- Bandwidth targets are workload-specific and must be measured.
- A memory-bandwidth counter is required at each fabric slave.

No bandwidth number is claimed in Phase 1.

## 12. Cacheability and bypass

NXD-1 attributes:

| Region | Cacheable | Executable | Shared |
| --- | --- | --- | --- |
| Boot ROM | No | Yes | Yes (read-only) |
| NUL-R private SRAM | Yes | Yes | No |
| Shared SRAM | No | Yes | Yes |
| NUL-D scratchpad | No | No | NUL-D/DMA |
| MMIO | No | No | Device |
| DRAM window | No | Yes | Yes |

Product attributes are programmed through the platform memory attributes
(PMA) mechanism and, where available, page-table attributes. Cache bypass is
used for:

- device MMIO,
- descriptor queues,
- DMA buffers that are not coherent,
- streaming data with no reuse.

## 13. Data reuse

NUL-X requires:

- tiling and blocking in the graph compiler,
- explicit scratchpad allocation,
- operand reuse within a PE array,
- weight/activation buffering,
- DMA scheduling that overlaps transfer with compute,
- cache bypass for streaming data,
- memory compression only where the format and verification exist.

Every performance claim must report memory traffic alongside compute
throughput. A compute engine that stalls on memory movement does not meet the
energy target.

## 14. Address translation summary

| Agent | NXD-1 | Product |
| --- | --- | --- |
| NUL-R | Sv39 + PMP | Sv39/Sv48 + PMP |
| NUL-E0 | Physical only | Sv39 + PMP |
| NUL-E/P | N/A | Sv39 + PMP |
| NUL-XE | Range windows | IOMMU |
| DMA | Range windows | IOMMU |
| NUL-D | Context windows | IOMMU |

## 15. Verification requirements

- Address decode and permission tests for every region.
- PMP and page-table permission tests.
- Descriptor address-window and overflow tests.
- DMA isolation and cancellation tests.
- Cacheability and ordering litmus tests.
- ECC injection and reporting tests.
- Bank-conflict and bandwidth tests.
- Coherence tests for the product cluster (Phase 3+).
- IOMMU fault and invalidation tests (product).

## 16. Open issues

- Product coherence protocol is not selected.
- NXD-1 has no IOMMU; range checking is coarser than page protection.
- NXD-1 ECC depends on available SKY130 SRAM macros.
- Product SRAM capacity and banking are not synthesized.
- DRAM type and controller are not selected.
- Cache geometry for NUL-E/NUL-P is a modelling target, not a final choice.
