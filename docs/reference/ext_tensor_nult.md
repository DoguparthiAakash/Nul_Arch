# Extension NUL-T: Tensor and Neural Operations

**Status:** Unratified, concept 0.0.1. The scalar form (`sdot4`) is Ratified in [Volume 1](NUL-ISA-Unprivileged-Manual.html). Tiles are not implemented.

## Purpose

Run dense matrix and neural-network work at low energy per operation, and keep it working when a tile fails.

## Tile model

- An int8 multiply-accumulate array with int32 accumulation, with int4 and int16 modes.
- A local scratchpad and its own DMA engine. Data stays in the tile between layers, because moving data costs more energy than the arithmetic.
- Tiles are identical and replaceable. A failed tile is removed from the pool and its job runs on another, like a core in the cluster simulation.
- Commands are queued by a core through memory-mapped registers. Completion is an interrupt or a status bit.

## Programming model

1. A core writes a descriptor: source and destination in scratchpad or memory, sizes, data type, activation.
2. The tile runs the descriptor and reports done or fault.
3. If the tile faults, the runtime re-submits the descriptor to another tile.

Irregular and sparse work stays on NUL-V or the cores; tiles are for dense work only.

## Scalar form today

`sdot4 rd, rs1, rs2, rc` computes four signed 8-bit products and adds them to `rc`. On the reference simulator a 64-pair int8 dot product takes 190 instructions with `sdot4` and 128 with hardware loops added. An earlier hand-written-versus-compiled comparison showed 735 instructions for compiled RV32IM+Zbb code; that was not a fair test and is not a performance claim. `sdot4` is the building block a tile repeats in parallel.

## Open questions

1. Array size and scratchpad size per tile, found by synthesis of one tile.
2. Quantization formats and rounding rules.
3. Reference model: a Python model of one tile must exist before RTL.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | Concept recorded. |
