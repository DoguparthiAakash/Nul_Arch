# Task-specific engines

Each engine does exactly one job and is as small as that job allows. All use the same register bus: `sel`, `we`, 4-bit word-aligned `addr`, 32-bit `wdata`, `rdata`. Status: **Specified, RTL implemented, simulated** (`rtl/tb/tb_nul_asic.v`). OpenLane runs for area and power are configured (`prototype/openlane/nul_*_config.json`); results are reported in `NUL_SCORECARD.md` when read.

| Engine | Job | Registers | Notes |
|---|---|---|---|
| `nul_crc32` | CRC-32 (IEEE 802.3) for data-transfer integrity | CTRL 0x0, DATA32 0x4, RESULT 0x8, DATA8 0xC | one 32-bit CRC register, flat XOR update per write; check value of "123456789" is CBF43926 (tested) |
| `nul_wdt` | watchdog for fault tolerance | CTRL 0x0, LOAD 0x4, KICK 0x8, STATUS 0xC | 24-bit down counter; requests a reset if not kicked; kicked every 8 cycles never fires (tested) |
| `nul_dma` | memory-to-memory word copy without the CPU | SRC 0x0, DST 0x4, LEN 0x8, CTRL/STATUS 0xC | master port in the core's data-port style, 2 cycles per word, `irq` when done; no arbitration with the core yet |
| `nul_phm` (existing) | power and thermal management | see `NUL_RESILIENCE_POWER.md` | tested by `tb_nul_phm.v`, `tb_nul_phm_hyst.v` |

Not yet built: arbitration between the core and the DMA on one memory port, a timer engine separate from the core's compare register, an interrupt controller, UART and SPI. Address assignment in the SoC (planned): engines at 0x40010000 + 0x100 each.

## NUL-MAC4 (tensor tile engine)
Multiplies two 4x4 int8 matrices into a 4x4 int32 matrix: four parallel int8 multipliers, 3 cycles per output, 48 cycles per tile, own memory master (moves only while the DMA is idle). A = 4 row words, B = 4 column words (stored transposed), C = 16 words. Registers: `A`, `B`, `C` addresses and `CTRL/STATUS` (bit0 start/busy, bit1 done). Evidence: Implemented and simulated: the NXD-1 demo runs one tile on the engine and compares all 16 results with a software loop (prints 1). This is the first step toward the GPU/AI side of the roadmap (S5); it is tiny (one tile), not a GPU. OpenLane entry `asic-mac4` (10 ns) added; no area or power numbers yet.
