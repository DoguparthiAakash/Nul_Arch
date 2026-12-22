# Extension Zlp: Zero-Overhead Hardware Loops

**Status:** Unratified, version 0.1. Implemented in the reference simulator, the assembler and the browser simulator and checked against an independent machine. Also implemented in the NUL-N1 RTL (`rtl/nulcore.v`) and verified against the simulator by co-simulation. **Not synthesized to a layout or fabricated.**

## Why

A counting loop normally fetches and decodes two extra instructions on every pass, one to count and one to branch back. For a four-instruction body that is a third of the instruction traffic. Zlp removes both: the fetch unit knows where the loop ends and how many times to repeat.

![Hardware loop operation](diagrams/hardware_loop.svg)

## Instructions

| Instruction | Slot | Opcode |
|---|---|---|
| `loop0 rs, end` | 0 (outer) | 0x2C |
| `loop1 rs, end` | 1 (inner) | 0x2D |

Format CB: `op[31:26] rs[25:21] off16[15:0]`, offset in words from the loop instruction to `end`.

## Rules

**Z-01.** The count in `rs` is read once, when the instruction executes. The register is not changed.

**Z-02.** A count of zero skips the body and continues at `end`.

**Z-03.** `end` is after the loop instruction and the body, the instructions between the two, is not empty.

**Z-04.** The loop is entered only by executing the loop instruction and left only by falling through to `end`.

**Z-05.** The body must not contain a call, return, halt or a branch that leaves the body. No branch may target `end` from inside the body.

**Z-06.** When both slots end at the same address, slot 1 (the inner loop) finishes first, then slot 0 repeats.

**Z-07.** A loop-back costs no instruction fetch and no execution slot.

## What the assembler does

- `loop0` and `loop1` check rules Z-03 and Z-05 before the program runs and give errors with the source line.
- With `-O`, the optimizer converts a counting loop to a loop instruction only when the counter is not read afterwards.

## Measured effect on the reference simulator

| Program | Plain instructions | With loops |
|---|---|---|
| Dot product, 64 byte pairs | 190 | 128 |
| Matrix multiply, 4 by 4 | 788 | 733 |
| Fibonacci, 20 numbers | 125 | 86 (with the optimizer) |

Instruction counts are exact. Energy figures use assumed weights ([Assembler Manual](NUL-Assembler-Manual.html)) and have not been measured on silicon.

## Hardware implications (not yet built)

- Two small registers per core: remaining count and end address, with a comparator against the fetch address.
- The loop-back must be resolved in the fetch stage so no bubble appears.
- Trap entry must save and restore both slots ([Volume 2](NUL-ISA-Privileged-Architecture.html), rule P-05).

## Ratification criteria

1. A core design implements Zlp and matches the reference simulator on the conformance suite.
2. Gate-level activity shows the energy benefit is real, or the extension is withdrawn.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | Defined with the assembler and simulator. |
