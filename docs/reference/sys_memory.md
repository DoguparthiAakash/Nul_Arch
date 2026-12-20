# System Architecture: Memory System and Caches

**Status:** Unratified, draft 0.0.1. Specified only. No cache or memory controller is implemented.

![NXS-1 memory hierarchy](diagrams/memory_hierarchy.svg)

## Requirements

**M-01.** Every storage element that holds data for longer than a few cycles (caches, tightly coupled memory, external memory) is protected by parity or ECC. Single-bit errors are corrected; double-bit errors raise a fault notification.

**M-02.** A background scrubber reads and rewrites memory so single errors do not accumulate.

**M-03.** The shared cache is divided into ways. The power manager may switch off ways when the working set is small. Before a way is powered down, its dirty lines are written back; a powered-down way holds no data.

**M-04.** Coherence is provided among NUL-P and NUL-mini cores only. Accelerators use scratchpads and one-way snoop ports so an accelerator miss does not wake core caches.

**M-05.** Tightly coupled memory on NUL-mini has fixed access time, independent of cache state.

**M-06.** The memory ordering model for more than one core is undefined in version 0.1 and is required before the NUL-A1 profile is ratified.

## Levels

| Level | Per | Notes |
|---|---|---|
| Registers | Core | 32 x 32 bits |
| L1 | Core, instruction and data | Parity or ECC |
| Shared cache | Cluster | Way-gated, ECC |
| Tightly coupled memory | NUL-mini | Fixed latency, ECC |
| Scratchpads | Accelerator tile | Explicit DMA |
| Retention RAM | Always-on island | State kept while domains are off |
| External memory | Chip | Controller with ECC and scrubbing |

## Address map

The simulators and the existing platform use: program at 0x8000_0000, data at 0x8001_0000, stack top at 0x8003_0000. The NXS-1 draft map is in its [platform specification](NUL-Platform-NXS-1.html).

## Open questions

1. Cache line size and associativity (decide with workload traces).
2. Write policy under way-gating.
3. How a cache fault interacts with a running job: re-run or correct in place.
4. Memory model and atomic operations.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
