# NUL-X memory specification

Revision 1.0, 2026-12-02.

This document is normative for NUL-X address maps, memory attributes, address
validation, ordering, cache maintenance, ECC, and boot memory. The
architectural rationale is in
[`MEMORY_ARCHITECTURE.md`](../architecture/MEMORY_ARCHITECTURE.md).

## 1. Address widths

| Platform | Physical address | Virtual address | Notes |
| --- | ---: | ---: | --- |
| NXD-1 | 32 bits | 39 bits (NUL-R Sv39) | Upper PA bits must be zero |
| Product | 48 bits (target) | 39/48 bits | Sv48 optional in a later profile |

NUL-XE descriptor address fields are 64 bits so that the same ABI can be used
on both platforms. On NXD-1, bits 63:32 must be zero for every descriptor
address. A non-zero upper field returns `BAD_ADDRESS`.

## 2. NXD-1 physical map

| Start | End | Size | Region | Type | Permissions |
| --- | --- | ---: | --- | --- | --- |
| `0x0000_0000` | `0x0000_FFFF` | 64 KiB | Boot ROM | ROM | RX, read-only |
| `0x0001_0000` | `0x0001_FFFF` | 64 KiB | NUL-R private SRAM | Normal, cacheable | RWX, NUL-R only |
| `0x0002_0000` | `0x0002_FFFF` | 64 KiB | Shared SRAM | Normal, non-cacheable | RWX; partitioned by firmware |
| `0x0003_0000` | `0x0003_7FFF` | 32 KiB | NUL-D scratchpad | Normal, non-cacheable | RW, NUL-D/DMA |
| `0x0003_8000` | `0x0003_FFFF` | 32 KiB | Reserved | Device | Fault |
| `0x1000_0000` | `0x1000_FFFF` | 64 KiB | CLINT | Device | RW |
| `0x1001_0000` | `0x1001_FFFF` | 64 KiB | PLIC | Device | RW |
| `0x1002_0000` | `0x1002_FFFF` | 64 KiB | NUL-XE | Device | RW |
| `0x1003_0000` | `0x1003_0FFF` | 4 KiB | UART | Device | RW |
| `0x1004_0000` | `0x1004_FFFF` | 64 KiB | Debug | Device | RW |
| `0x1005_0000` | `0x1005_0FFF` | 4 KiB | EPM | Device | RW |
| `0x1006_0000` | `0x1006_0FFF` | 4 KiB | DMA | Device | RW |
| `0x1007_0000` | `0x1007_0FFF` | 4 KiB | NUL-D control | Device | RW |
| `0x1008_0000` | `0x1008_0FFF` | 4 KiB | Counters | Device | RW |
| `0x2000_0000` | `0x2FFF_FFFF` | 256 MiB | DRAM window | Normal, non-cacheable | RWX, optional |
| `0x4000_0000` | `0x40FF_FFFF` | 16 MiB | SPI flash | Device | RX, optional |

Any address not decoded by this table returns `DECERR`. A reserved region must
not be used as scratch space.

Shared SRAM is not one undifferentiated pool. Firmware partitions it into a
16 KiB NUL-E0 code/data window, NUL-XE queue rings, NUL-D graph metadata, and
shared buffers. The NUL-E0 window is locked by PMP and excluded from every
NUL-XE context and DMA window before NUL-E0 is released. The partition is
software policy, not a fixed hardware decode, but it must respect the total
64 KiB capacity and the queue alignment rules.

## 3. Product physical map

The product map is a target, not a fixed ABI:

| Region | Base (indicative) | Notes |
| --- | --- | --- |
| Boot ROM | `0x0000_0000` | Immutable |
| On-chip SRAM | `0x0001_0000` | Multiple banks |
| MMIO | `0x1000_0000` | Per-device windows |
| DRAM | `0x8000_0000` | Memory controller |
| High MMIO/PCIe | `0x1_0000_0000` | 64-bit window |

The final product map is fixed before the first product firmware release.

## 4. Memory types

| Type | Cacheable | Coherent | Ordering | Use |
| --- | --- | --- | --- | --- |
| `NORMAL_WB` | Yes | CPU cluster | RVWMO | CPU code/data |
| `NORMAL_WT` | Yes | CPU cluster | RVWMO | Shared CPU data |
| `NON_CACHEABLE` | No | No | Weak, fenced | Shared SRAM, DMA |
| `DEVICE` | No | No | Strong within device | MMIO |
| `ROM` | No | No | Read-only | Boot |
| `RESERVED` | No | No | Fault | — |

NXD-1 has a fixed map; software cannot change memory types at runtime. Product
NUL-X uses PMA configuration registers and, where available, page-table
attributes. A device region must never be mapped cacheable.

## 5. Page tables and PMP

- NUL-R uses Sv39 with 4 KiB pages, 2 MiB superpages, and 1 GiB gigapages.
- `satp.MODE` is Bare or Sv39.
- PMP applies to both physical and translated accesses.
- PMP entries are 4 KiB granularity in NUL-R.
- M-mode firmware locks the boot ROM and firmware PMP entries before S-mode.
- A page-table walk is a memory access and is subject to PMP.
- The page-table walker must not speculate into a page the hardware cannot
  permission-check.

## 6. NUL-XE address validation

For every descriptor:

1. `descriptor_len` must be 128.
2. Every field that the class semantics define as an address (`src0_addr`,
   `src1_addr`, `dst0_addr`, `dst1_addr`, or `dep_list_addr`) must be within a
   context window with the required permission when its associated length,
   count, or dimension is non-zero. Fields reused as patterns or scalar values
   are not address-checked; unused address fields must be zero.
3. `base + length` and `base + (dim-1)*stride + element_size` must not overflow
   the 64-bit address space.
4. Dimensions, strides, rank, and element size must be consistent.
5. `dep_count` must not exceed 64.
6. The descriptor itself must be in the SQ window.
7. `completion_slot` must be zero in v1.0; the CQ slot is assigned by NUL-XE.
8. The engine mask must be a subset of the context mask.
9. The security domain and privilege must be allowed.
10. For `NDP LAUNCH`, the graph header, node/edge/token tables, each node
    config block, and the completion record must be within the context windows
    with the required permissions. NUL-XE performs this check before dispatch;
    NUL-D is not the isolation boundary.

A failure returns `BAD_ADDRESS` or `BAD_PERMISSION` and no engine access occurs.

## 7. Ordering

### 7.1 NUL-R

RVWMO 2.0. `fence` orders memory; `fence.i` orders instruction fetch. MMIO
accesses are strongly ordered within a device. A release fence is required
before a NUL-XE doorbell; an acquire fence is required after completion.

### 7.2 NUL-XE

- Descriptor writes are ordered before the doorbell by a release fence.
- Engine writes are ordered before the completion record by a release fence.
- Software observes completion with an acquire fence.
- `FENCE_BEFORE` and `FENCE_AFTER` add device-side ordering.
- `ORDERED` descriptors in the same stream execute in order.
- Different streams may overlap.

### 7.3 DMA

- A DMA write is visible after its completion record and a fence.
- A CPU must not read a DMA destination buffer before completion.
- A CPU must not write a DMA source buffer while a transfer is in flight.
- A canceled DMA reports `bytes_done`; the destination may be partially
  written.

### 7.4 NUL-D

- Token edges order data dependencies.
- Memory edges or declared ranges order memory hazards.
- A `FENCE` node orders prior memory operations in the graph.
- A graph completion is visible after the CQ record and an acquire fence.

## 8. Cache maintenance

NXD-1:

- Shared SRAM and NUL-D scratchpad are non-cacheable.
- NUL-R private SRAM is cacheable but not shared.
- No cache maintenance is required for NUL-XE or DMA in NXD-1.
- `fence.i` is required after NUL-R modifies code.

Product:

- Non-coherent DMA requires clean/invalidate by VA or PA.
- The `Zicbom`/`Zicboz` extensions are candidates for a profile revision.
- IOMMU IOTLB invalidation is required after page-table changes.
- A cache maintenance operation must be ordered before the DMA doorbell.

## 9. ECC and error reporting

Product:

- SECDED on SRAM and DRAM.
- Corrected errors increment a counter; uncorrectable errors raise a fatal
  fault.
- ECC syndrome and address are logged.
- A poisoned cache line must not be consumed silently.

NXD-1:

- Boot ROM CRC.
- Optional SECDED if the SRAM macro supports it.
- Otherwise parity or no ECC; this must be recorded in the NXD-1 test report.
- No ECC claim is made until the macro and RTL exist.

## 10. Boot memory

- Boot ROM is read-only, executable, and uncached.
- The ROM image is part of the chip; it cannot be updated in the field.
- The boot image header is defined in
  [`NXD1_SPEC.md`](../architecture/NXD1_SPEC.md).
- The payload is copied to NUL-R private SRAM or executed from SPI/DRAM if the
  platform supports it.
- The boot ROM must not jump to an unverified image in a production device.

## 11. Memory-mapped register rules

- Registers are 32-bit unless specified otherwise.
- Reserved bits read as zero and ignore writes unless specified.
- A write to a read-only register has no effect or raises a bus error,
  per the device specification.
- Read-modify-write of a register with write-one-to-clear bits is forbidden.
- MMIO accesses must not be speculative or reordered across a device fence.
- A device must return a response for every access; a timeout is an error.

## 12. Verification requirements

- Address decode for every region and boundary.
- Unmapped access returns `DECERR`.
- PMP and page permission negative tests.
- Descriptor window, overflow, alignment, and upper-bit tests.
- Ordering litmus tests for doorbell, completion, DMA, and graph edges.
- Cache maintenance and `fence.i` tests.
- ECC injection and reporting tests.
- Boot ROM read-only and CRC failure tests.

## 13. Open issues

- Product memory map and DRAM type are not fixed.
- NXD-1 ECC depends on macro availability.
- Product cache maintenance extension is not selected.
- IOMMU page-table format and invalidation are not implemented.
- The 48-bit product physical address width is a target.
