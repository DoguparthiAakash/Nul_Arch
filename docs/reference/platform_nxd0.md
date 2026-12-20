# Platform Specification: NXD-0

**Status:** Ratified, version 0.1. This is the prototype chip: a small, real design that has been through simulation, synthesis, layout and design-rule checks. It has not been fabricated.

## Overview

![NXD-0 prototype](diagrams/nxd0_blocks.svg)

| Item | Definition |
|---|---|
| Core | NUL-mini revision 3: single-cycle, 8 registers, word access only. A parameter `XLEN` sets the data width (8 or 32 bits). |
| Instruction set | A small RISC-style subset (add, sub, logic, immediates, six branches, lw, sw, lui, jal, jalr). This is **not** NUL-ISA. |
| Program memory | 64 words of 32 bits, ROM loaded from `prototype/prog.hex` |
| Data memory | 32 words (`rtl/nxd0_soc.v`) |
| I/O | A GPIO output register and a free-running cycle counter |
| Pins | `clk`, `rst`, debug register select in; `pc`, debug register value, GPIO out |

## Memory map (data space)

| Address | Use |
|---|---|
| 0x00 to 0x7F | Data RAM, 32 words. The two low address bits are ignored. |
| 0x80 | GPIO output, store only, 8 bits |
| 0x84 | Cycle counter, read |

## Behavior rules

**N-01.** Reset sets the program counter to 0 and clears registers.
**N-02.** Register 0 reads zero.
**N-03.** Data access is word only; the address low two bits are ignored.
**N-04.** There are no traps, no interrupts and no misalignment checks.

## Evidence

| Claim | Label | Where |
|---|---|---|
| RTL matches a software reference over random programs, both widths | Verified | `prototype/rtl_check.py` |
| Chip-level test in two simulators plus lint | Verified | `flow/stage1_sim.sh` |
| Netlist equals RTL | Verified | `prototype/equiv.sh` |
| Gate-level simulation matches | Verified | `prototype/rtl_check.py ... gate` |
| Place and route, timing, design-rule, layout-versus-schematic, antenna at stated periods | Implemented (tool-reported clean) | CI runs; published layout releases named in the [GDS ledger](/docs/GDS_LEDGER.html) |
| Same RTL on a second process (GF180MCU) | Implemented | `.github/workflows/openlane_gf180.yml` |
| Silicon works | **Not claimed** | No chip exists |

Timing constraints used in the layout runs are assumptions, listed in `prototype/openlane/chip.sdc`.

## Detail

See the [prototype document](/docs/architecture/NXD0_PROTOTYPE.html) and the [layout map](/docs/architecture/CHIP_MAP.html).

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | Recorded as the first ratified platform. |
