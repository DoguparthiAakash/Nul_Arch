# NXS-2: reference floorplan and the matrix-engine interface

Status: **Specified** (floorplan) and **Modeled** (engine interface, in `tools/nulsoc.py`). Nothing here is synthesized or fabricated. Only the NUL-N1 core's instruction set exists as RTL.

The floorplan follows a block diagram the project owner supplied as a reference for a phone/laptop-class system chip: four CPU cores each with an L2 cache, four graphics clusters, a system level cache, an interconnect, two LPDDR5 controllers, display, PCIe-class I/O, and two matrix engines. NXS-2 is the NUL version of that arrangement. It extends the older [NXS-1 plan](NUL_SOC.md); where the two differ, this page is the newer idea.

![NXS-2 floorplan](images/nxs2_floorplan.svg)

| Block (reference name) | NUL block | Status |
|---|---|---|
| CPU 0-3 | NUL-P1 cores (NUL-ISA, privileged mode, Zmm, Zp) | ISA in RTL (`rtl/nulcore.v`, single core); cluster, coherence not started |
| L2 cache 0-3 | per-core L2, ECC | not started |
| 8 MB system level cache | shared cache, way-gated, ECC (target size only) | not started |
| High-speed AXI crossbar | NUL-XB (NoC, see [NoC](NOC_ARCHITECTURE.md)); an open, documented bus is chosen later | not started |
| GPU clusters 0-3 | NUL-G | not started |
| TPU systolic array + memory | NUL-T | interface and latency modeled here |
| NPU MAC engine + SRAM | NUL-U | same interface, a different array size |
| LPDDR5 x2, display, PCIe | memory, display, I/O | not started; licensed PHY IP likely needed |

Honest limits: no frequency, power, area, cache size or bandwidth number is claimed for any block. "Target 8 MiB" is the reference's figure, not ours.

## Address map (physical)

Core RAM stays at `0x80000000` as in NUL-ISA v0.1. Checked for overlap and page alignment by `tools/nulsoc.py`.

| Region | Base | Size |
|---|---|---|
| boot ROM | 0x00001000 | 64 KiB |
| NUL-T engine registers | 0x40000000 | 4 KiB |
| NUL-U engine registers | 0x40001000 | 4 KiB |
| display registers | 0x40002000 | 4 KiB |
| PCIe config and windows | 0x50000000 | 256 MiB |
| DRAM | 0x80000000 | 1 GiB |

## Engine interface (NUL-T and NUL-U)

No new CPU instruction. The core builds a descriptor in memory and stores its address to the doorbell (`0x40000000` for NUL-T), then polls the status word.

| Word | Field |
|---|---|
| 0 | op: 1 = int8 matrix multiply, `C = A x B`, int32 accumulate, A and B row-major int8, C row-major int32 |
| 1, 2, 3 | addresses of A, B, C (C word aligned) |
| 4, 5, 6 | M, N, K (each 1..256) |
| 7 | status, written by the engine: 1 done, `0xE0000001` bad op, `0xE0000002` bad size, `0xE0000003` bad address |

Latency model: the array works one `dim x dim` output tile at a time, each tile taking `K + 2*dim - 2` cycles (fill, accumulate, drain). Modeled only.

Result in the model (`python3 tools/nulsoc.py`), 8x8x8 int8 matmul, checked against an independent computation: scalar NUL-ISA loops take 7,775 instructions; the engine path takes 6 instructions plus 56 modeled engine cycles on a 4x4 array. This shows why the engine exists; it is not a measurement of hardware.

Not decided yet: interrupts on completion (poll only for now), engine DMA coherence with the caches, scatter-gather descriptors, bf16/fp16 and int4 modes, how NUL-U differs from NUL-T beyond array size.

## Next

Cluster of four NUL-P1 cores with a coherence protocol model; interrupt controller; boot ROM; then the engine in RTL once the interface above stops changing.
