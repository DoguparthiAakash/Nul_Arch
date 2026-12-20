# System Architecture: Network on Chip, DMA and Accelerators

**Status:** Unratified, draft 0.0.1. Specified only.

## Network on chip

- One fabric connects cores, accelerators, memory controller, DMA and I/O.
- The coherent part carries core traffic only. The accelerator part carries explicit transfers.
- Every link has a check code; a link that fails reports through the fault bus and traffic is rerouted when a second path exists.
- Every master has an address-range filter (the IOMMU in the [security architecture](NUL-Security-Architecture.html)).
- Each region of the fabric belongs to a power domain; an idle region can be gated.

## DMA

- Descriptor-based copy and fill engines with their own interrupts.
- A transfer that hits an access fault stops and reports; it never writes outside its permitted ranges.
- Scratchpad transfers are the normal way to feed tensor tiles.

## Accelerator contract

Every accelerator (NUL-G, NUL-T, others) shall:

**A-01.** Expose a standard block of control registers: control, status, descriptor queue, interrupt, fault.
**A-02.** Report liveness to the power manager the same way a core does.
**A-03.** Accept a reset that returns it to a known idle state, so a failed job can be re-submitted.
**A-04.** Be removable: the system must keep working with the accelerator disabled, using software on cores, at lower speed.
**A-05.** Not issue memory requests outside ranges granted to it.

## NUL-G (graphics and parallel work) — concept

Many simple threads in groups that share instruction fetch. Divergence is handled by lane compaction and its cost is visible to the programmer. Texture, raster and display blocks are optional tiles.

## Open questions

Fabric topology and width, quality-of-service rules, and the descriptor format.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
