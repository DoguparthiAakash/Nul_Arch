# NXD-1 demonstrator specification

Revision 1.0, 2026-12-02.

NXD-1 is the planned first NUL-X silicon demonstrator. It is intentionally smaller than
the product configuration. This document defines its blocks, memory map, boot,
interrupts, NUL-XE subset, dataflow tile, DMA, debug, FPGA path, area gate, and
the NXD-1A fallback.

No NXD-1 RTL, synthesis result, layout, or silicon exists. All content here is
**Specified**.

## 1. Goals

NXD-1 must demonstrate:

- a RISC-V control core booting and running bare-metal software,
- a second CPU core executing a worker workload,
- a NUL-XE command queue with descriptors and completions,
- a simplified NUL-D graph executing on a small dataflow tile,
- DMA between shared memory and the dataflow scratchpad,
- interrupt-driven completion and error handling,
- clock gating and a quiesce protocol,
- debug access and a reproducible FPGA prototype,
- a path to a SKY130 implementation if area permits.

NXD-1 is not a product SoC. It does not run Linux as an exit criterion, does
not include vector/neural/graphics engines, and does not claim production
security or power management.

## 2. Block diagram

```
+--------------------------------------------------------------------------------+
| NXD-1                                                                          |
|                                                                                |
|  +----------------------+      +----------------------+                        |
|  | NUL-R                |      | NUL-E0               |                        |
|  | CVA6 RV64GC          |      | RV64IMAC, M-mode     |                        |
|  | 16K I / 16K D        |      | no MMU/FPU/cache     |                        |
|  +----------+-----------+      +----------+-----------+                        |
|             |                             |                                    |
|  +----------v-----------------------------v-----------+                        |
|  | NUL-Fabric 4x4 crossbar                            |                        |
|  +----+-------------+-------------+-------------+-----+                        |
|       |             |             |             |                              |
|  +----v----+  +-----v-----+  +----v-----+  +----v-----+                        |
|  | ROM     |  | SRAM      |  | NUL-XE   |  | DMA      |                        |
|  | 64 KiB  |  | 64+64+32K |  | 4 ctx    |  | 4 ch     |                        |
|  +---------+  +-----------+  +----+-----+  +----+-----+                        |
|                                    |             |                              |
|                              +-----v-------------v-----+                        |
|                              | NUL-D tile              |                        |
|                              | 4 MAC PEs, 8K operand   |                        |
|                              +-------------------------+                        |
|                                                                                |
|  CLINT | PLIC | UART | JTAG debug | EPM | counters                             |
+--------------------------------------------------------------------------------+
```

## 3. Configuration

| Block | NXD-1 configuration |
| --- | --- |
| NUL-R | CVA6-based RV64GC, M/S/U, Sv39, PMP, 16 KiB I-cache, 16 KiB D-cache |
| NUL-E0 | RV64IMAC, M-mode only, no MMU, no FPU, no data cache |
| NUL-D | 4 integer MAC PEs, 32-bit accumulator, 8 KiB operand buffer |
| NUL-XE | 4 contexts, 16-entry SQ/CQ, NMT/NDP/NPR/NSY/NDB subset |
| DMA | 4 channels, 32-bit address, 64-bit data, 16-beat bursts |
| Fabric | 4 masters x 4 slaves crossbar |
| ROM | 64 KiB |
| NUL-R private SRAM | 64 KiB |
| Shared SRAM | 64 KiB |
| NUL-D scratchpad | 32 KiB |
| Interrupts | CLINT + 32-source PLIC |
| Debug | JTAG + UART, 2 instruction breakpoints |
| Clocking | `clk_sys`, `clk_io`, `clk_debug`, `clk_rtc` |
| Power | One core voltage domain, per-block clock gating |

The NUL-E0 pipeline, NUL-D PE count, and SRAM macro selection are area-gated.
The table is the baseline, not a synthesis commitment. The NUL-R wrapper merges
the core's instruction and data ports into one fabric master. NUL-XE and NUL-D
share the fourth master port through an arbiter, with NUL-XE descriptor fetch
given priority over NUL-D bulk traffic and aging to prevent NUL-D starvation.

## 4. Memory map

| Start | End | Size | Region | Attributes |
| --- | --- | ---: | --- | --- |
| `0x0000_0000` | `0x0000_FFFF` | 64 KiB | Boot ROM | RX, uncached, immutable |
| `0x0001_0000` | `0x0001_FFFF` | 64 KiB | NUL-R private SRAM | RWX, cacheable, NUL-R only |
| `0x0002_0000` | `0x0002_FFFF` | 64 KiB | Shared SRAM | RWX, non-cacheable; partitioned by firmware |
| `0x0003_0000` | `0x0003_7FFF` | 32 KiB | NUL-D scratchpad | RW, non-cacheable, NUL-D/DMA |
| `0x0003_8000` | `0x0003_FFFF` | 32 KiB | Reserved | — |
| `0x1000_0000` | `0x1000_FFFF` | 64 KiB | CLINT | Device |
| `0x1001_0000` | `0x1001_FFFF` | 64 KiB | PLIC | Device |
| `0x1002_0000` | `0x1002_FFFF` | 64 KiB | NUL-XE | Device |
| `0x1003_0000` | `0x1003_0FFF` | 4 KiB | UART | Device |
| `0x1004_0000` | `0x1004_FFFF` | 64 KiB | Debug | Device |
| `0x1005_0000` | `0x1005_0FFF` | 4 KiB | EPM | Device |
| `0x1006_0000` | `0x1006_0FFF` | 4 KiB | DMA | Device |
| `0x1007_0000` | `0x1007_0FFF` | 4 KiB | NUL-D control | Device |
| `0x1008_0000` | `0x1008_0FFF` | 4 KiB | Counters | Device |
| `0x2000_0000` | `0x2FFF_FFFF` | 256 MiB | DRAM window | Optional, uncached |
| `0x4000_0000` | `0x40FF_FFFF` | 16 MiB | SPI flash | Optional, uncached |

The NUL-XE block uses the first 16 KiB for four contexts and the top 4 KiB for
global registers. The exact register map is in
[`NUL_XE_SPEC.md`](../specifications/NUL_XE_SPEC.md).

Shared SRAM is partitioned by firmware, not by fixed hardware decode. The
baseline partition is a 16 KiB NUL-E0 code/data window, NUL-XE queue rings, and
shared buffers. NUL-E0's window is locked by its PMP and excluded from every
NUL-XE context and DMA window before NUL-E0 is released. NUL-R is the only
other agent permitted to write it.

## 5. Boot

1. Reset asserts; NUL-R starts at `0x0000_0000` in M-mode.
2. Boot ROM initializes PMP, CLINT, PLIC, UART, EPM, and NUL-XE global state.
3. ROM verifies the payload CRC and copies it to NUL-R private SRAM.
4. Firmware configures the shared SRAM and NUL-XE context 0 windows.
5. Firmware locks the 16 KiB NUL-E0 code/data window in shared SRAM, excludes it
   from every NUL-XE context and DMA window, then releases NUL-E0 by writing its
   reset-control register and boot address (`0x0002_0000`).
6. Firmware enters the payload in S-mode or remains in M-mode for a bare-metal
   demo.
7. The payload submits a NUL-XE NDP graph launch to NUL-D.

The boot image format:

| Offset | Field |
| ---: | --- |
| `0x00` | Magic `NULB` |
| `0x04` | Version |
| `0x08` | Payload length |
| `0x0C` | Payload CRC32 |
| `0x10` | Payload entry |
| `0x14` | Flags |
| `0x18` | Build ID |
| `0x1C` | Reserved |
| `0x20` | Payload bytes |

The CRC is an integrity check, not authentication.

## 6. Clocks and reset

| Clock | Source | Frequency |
| --- | --- | --- |
| `clk_sys` | PLL or external oscillator | Board-defined; synthesis target set in Phase 7 |
| `clk_io` | divided `clk_sys` | UART baud divisor |
| `clk_debug` | JTAG TCK | External |
| `clk_rtc` | 32.768 kHz or divided | CLINT reference |

Reset domains:

- `rst_sys_n`: NUL-R, NUL-E0, NUL-D, fabric, SRAM, XE, DMA.
- `rst_io_n`: UART, pads.
- `rst_debug_n`: debug transport.
- `rst_aon_n`: EPM, reset controller, RTC.

NUL-E0 and NUL-D have individual reset controls. They are held in reset until
NUL-R releases them.

## 7. Interrupt map

| PLIC source | Source | Destination |
| ---: | --- | --- |
| 1 | UART | NUL-R M/S |
| 2 | NUL-XE completion | NUL-R M/S |
| 3 | NUL-XE error | NUL-R M |
| 4 | DMA completion | NUL-R M/S |
| 5 | DMA error | NUL-R M |
| 6 | EPM thermal (optional) | NUL-R M |
| 7 | EPM error | NUL-R M |
| 8 | NUL-D fatal hardware error | NUL-R M |
| 9-31 | Reserved | — |

A NUL-D descriptor or graph error is reported through the NUL-XE error source
(3). Source 8 is reserved for a fatal NUL-D hardware error that cannot be
reported through a completion record.

CLINT provides machine software and timer interrupts to NUL-R and NUL-E0.
NUL-E0 has no PLIC context in NXD-1.

## 8. NUL-XE subset

NXD-1 implements:

| Class | Opcodes | Notes |
| --- | --- | --- |
| NMT | COPY, FILL, FENCE | DMA-backed |
| NDP | LAUNCH, CANCEL, QUERY | NUL-D graphs |
| NSY | FENCE, BARRIER, EVENT_SIGNAL | Cross-agent ordering |
| NDB | MARKER, TIMESTAMP | Trace/counters |
| NPR | QUERY_ENERGY | Returns counter snapshot |
| NGR | none | Returns `NOT_SUPPORTED` |
| NVX/NMX | none | Returns `NOT_SUPPORTED` |

Four contexts. Context 0 is reserved for firmware. Each context has 16 SQ
entries, 16 CQ entries, and four address windows. Engine mask `0x0000_0024`
(NUL-D and DMA). The queue depth is a baseline; it may be raised only after the
shared-SRAM budget is rechecked.

## 9. NUL-D tile

NXD-1 NUL-D baseline:

- 4 integer MAC PEs,
- 8-bit multiply, 32-bit accumulate,
- 8 KiB operand buffer,
- graph metadata for up to 96 nodes, 192 edges, and 192 tokens,
- graph manager with DAG admission,
- scratchpad at `0x0003_0000`,
- completion through NUL-XE.

The tile supports ADD, MUL, MAC, RELU, COPY, LOAD, STORE, DMA, BARRIER, SINK,
SOURCE, and FENCE nodes. It supports INT8 and INT32 integer operations only; it
does not support vector, FP16, or FP32 nodes.
The PE count and buffer size are area-gated; a 2-PE variant is permitted if
synthesis requires it, with a recorded decision.

NUL-D control registers at `0x1007_0000`:

| Offset | Register | Access | Description |
| ---: | --- | --- | --- |
| `0x000` | `VERSION` | RO | Block ABI version |
| `0x004` | `CAPABILITIES` | RO | PE count, precision, and graph limits |
| `0x008` | `STATUS` | RO | Bit 0 idle, 1 busy, 2 fault |
| `0x00C` | `ERROR_STATUS` | RW1C | Sticky hardware fault |
| `0x010` | `ERROR_INFO` | RO | Fault detail |
| `0x014` | `ACTIVE_GRAPH_COUNT` | RO | Active graphs |
| `0x018` | `GRAPH_ID` | RO | Current or most recent graph |
| `0x020` | `CYCLES_LO/HI` | RO | Active-cycle counter |
| `0x028` | `NODES_EXECUTED_LO/HI` | RO | Completed node counter |
| `0x030` | `TOKENS_CONSUMED_LO/HI` | RO | Consumed token counter |
| `0x038` | `STALL_CYCLES_LO/HI` | RO | Scheduler stall counter |
| `0x040` | `PE_COUNTER[0]` | RO | Per-PE active cycles |
| `0x044` | `PE_COUNTER[1]` | RO | Per-PE active cycles |
| `0x048` | `PE_COUNTER[2]` | RO | Per-PE active cycles |
| `0x04C` | `PE_COUNTER[3]` | RO | Per-PE active cycles |
| `0x050-0x0FF` | reserved | — | Must read zero |

NUL-D has no interrupt output. Status and counters are polled, or graph
completion is reported through NUL-XE. `ERROR_STATUS` is for a hardware fault
that prevents a completion record; descriptor and graph errors use the NUL-XE
error path.

## 10. DMA

- 4 channels.
- 32-bit source/destination addresses.
- 64-bit data path.
- Up to 16 beats per burst.
- Descriptor in shared SRAM.
- Completion and error interrupts.
- Context ID and address-window validation.
- Cancellation at burst boundaries.

DMA registers:

| Offset | Register |
| ---: | --- |
| `0x000` | `CAPABILITIES` |
| `0x004` | `GLOBAL_STATUS` |
| `0x008` | `GLOBAL_IRQ_STATUS` |
| `0x00C` | `GLOBAL_IRQ_ENABLE` |
| `0x040 + 0x20*ch` | `SRC_LO` |
| `0x044 + 0x20*ch` | `SRC_HI` |
| `0x048 + 0x20*ch` | `DST_LO` |
| `0x04C + 0x20*ch` | `DST_HI` |
| `0x050 + 0x20*ch` | `LEN` |
| `0x054 + 0x20*ch` | `CTRL` |
| `0x058 + 0x20*ch` | `STATUS` |
| `0x05C + 0x20*ch` | `BYTES_DONE` |

## 11. Debug and test

- JTAG DTM with RISC-V Debug 1.0 transport.
- UART console.
- Two instruction breakpoints on NUL-R.
- Optional instruction trace buffer (8 KiB) with a documented format.
- Debug-lock strap sampled at reset.
- NUL-E0 and NUL-D debug access through NUL-R or a debug bridge; no independent
  security bypass.
- DFT/scan insertion is a Phase 7 activity. NXD-1 RTL must be scan-ready, but
  no DFT result is claimed in Phase 1.

## 12. FPGA prototype

Before SKY130, NXD-1 must run on an FPGA:

- CVA6 and NUL-E0 in the FPGA fabric,
- NUL-D tile in the fabric,
- block RAM for ROM/SRAM/scratchpad,
- UART and JTAG,
- clock gating where the FPGA supports it,
- measured throughput and board power.

The FPGA result is labeled FPGA-measured, not silicon-measured. It validates
function and gives an early performance/energy datapoint, not a product claim.

## 13. Area gate

The two-core NXD-1 configuration may exceed a small SKY130 shuttle. Before
committing to layout:

1. synthesize NUL-R, NUL-E0, NUL-D, fabric, and SRAM macros separately,
2. synthesize the integrated SoC,
3. report area by block, timing at the target clock, and SRAM count,
4. compare against the selected shuttle's usable area and pad ring,
5. choose NXD-1 or NXD-1A,
6. record the decision.

If the integrated design does not fit, the documented fallback is NXD-1A.

## 14. NXD-1 versus NXD-1A

| Feature | NXD-1 | NXD-1A |
| --- | --- | --- |
| NUL-R | 1 CVA6 | 1 CVA6 |
| NUL-E0 | 1 | None |
| NUL-D | 4 PE | 4 PE |
| NUL-XE | 4 contexts | 4 contexts |
| ROM | 64 KiB | 64 KiB |
| Private SRAM | 64 KiB | 32 KiB |
| Shared SRAM | 64 KiB | 32 KiB |
| Scratchpad | 32 KiB | 32 KiB |
| DMA | 4 channels | 2 channels |
| Fabric | 4x4 | 3x3 |
| Debug | JTAG/UART | JTAG/UART |
| Demonstrates | Two-core + dataflow | Control + dataflow |
| Area risk | Higher | Lower |

NXD-1A still demonstrates the NUL-XE/NUL-D architecture. It loses the
second-core experiment but is more likely to fit a small shuttle.

The NXD-1 4x4 crossbar has four masters (NUL-R, NUL-E0, DMA, NUL-XE/NUL-D) and
four slaves (ROM, SRAM, MMIO, external DRAM/SPI). The NXD-1A 3x3 crossbar has
three masters (NUL-R, DMA, NUL-XE/NUL-D) and three slaves (ROM, SRAM, MMIO); the
optional DRAM and SPI windows are decoded inside the MMIO slave.

## 15. Deliverables and gates

| Deliverable | Gate |
| --- | --- |
| Functional model | Boots, runs demo, matches RTL traces |
| RTL | Lint clean, unit tests, integrated simulation |
| FPGA | Demo runs, measurements recorded |
| Synthesis | Area/timing report, NXD-1 vs NXD-1A decision |
| Layout | Floorplan, placement, CTS, routing |
| Signoff | DRC, LVS, antenna, IR-drop, gate-level simulation |
| GDSII | Only if all checks pass |
| Package/board | Bring-up plan and measured board |
| Silicon | Fabricated and measured; not part of Phase 1 |

## 16. Open issues

- CVA6 area and timing on SKY130 are unknown.
- NUL-E0 pipeline and area are undefined.
- NUL-D PE count and buffer size are area-gated.
- SRAM macro availability and ECC support are unknown.
- The FPGA board and toolchain are not selected.
- The SKY130 shuttle and pad ring are not selected.
- No thermal sensor or DVFS is present.
- No IOMMU or cryptographic secure boot is present.
