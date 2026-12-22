# Extensions Zdiv and Zbi: Division and Compare-Immediate Branches

**Status:** Unratified, version 0.1. Implemented in the reference simulator (`isa/nulisa.py`), the assembler, the browser simulator and the NUL-N1 RTL (`rtl/nulcore.v`). The simulator and the RTL end in identical register and memory state on every example program and on random programs (`tools/cosim_nulcore.py`). **Not synthesized, placed or fabricated.**

These two extensions are the first ones driven by data from a compiler. The NUL C compiler (page Compiler on the site) exposed two gaps when it compiled ordinary C: there was no divide, and nearly every loop test needed a separate load-immediate before the compare-and-branch.

## Zdiv: divide and remainder

Four instructions in format R, function codes 10 to 13 of opcode 0x00. They take the same shifted second operand as `add`.

| Instruction | Result |
|---|---|
| `udiv rd, rs1, rs2` | unsigned `rs1 / X` |
| `sdiv rd, rs1, rs2` | signed `rs1 / X`, rounded toward zero (as C) |
| `urem rd, rs1, rs2` | unsigned `rs1 - (rs1 udiv X) * X` |
| `srem rd, rs1, rs2` | signed remainder, sign follows the dividend (as C) |

**Z-D1.** Division by zero does not trap. `udiv` and `sdiv` return 0. `urem` and `srem` return `rs1`, so `(a udiv b) * b + (a urem b) = a` always holds.

**Z-D2.** The most negative number divided by -1 returns the most negative number from `sdiv` and 0 from `srem`. No exception, no flag.

The NUL-N1 RTL performs the divide in one cycle with a combinational divider. That is a functional baseline, not a design to build: a real divider is iterative and takes several cycles. The modeled energy weight (6.0 against 0.6 for an add) is an assumption.

## Zbi: compare with an immediate and branch

Six instructions in a new format BI: `op[31:26] rs[25:21] imm8[20:13] off13[12:0]`. The offset counts words from the instruction, so a branch reaches 4096 words (16 KiB) each way.

| Instruction | Condition | Immediate | Opcode |
|---|---|---|---|
| `beqi rs, #imm, label` | `signed(rs) == imm` | -128 to 127 | 0x30 |
| `bnei` | `signed(rs) != imm` | -128 to 127 | 0x31 |
| `blti` | `signed(rs) < imm` | -128 to 127 | 0x32 |
| `bgei` | `signed(rs) >= imm` | -128 to 127 | 0x33 |
| `bltui` | `unsigned(rs) < imm` | 0 to 255 | 0x34 |
| `bgeui` | `unsigned(rs) >= imm` | 0 to 255 | 0x35 |

**Z-B1.** `a > k` and `a <= k` have no instruction of their own. A compiler uses `bgei` and `blti` with `k + 1`, and falls back to the register form when `k + 1` is out of range.

**Z-B2.** Without Zbi a test such as `i < 100` costs two instructions (`li` then `blt`). With it, one.

## Where the idea came from

`tools/mine_pairs.js` counts which instruction follows which while the compiled example programs run. A load-immediate directly followed by a compare-and-branch was among the most frequent pairs. The same table shows another candidate that is not built yet: runs of `sw` at function entry and `lw` at exit (saving and restoring registers) make up a large share of recursive code. That points to a multi-register push and pop, which needs a multi-cycle store sequence in the core.

## Evidence

| Claim | Evidence |
|---|---|
| Behavior defined | Specified, this document |
| Reference simulator and browser simulator agree | Verified, `site/test_nulcore.py` (identical registers, memory, counts, energy) |
| RTL matches the simulator | Verified by co-simulation, `tools/cosim_nulcore.py`, including random programs with division edge cases and all six immediate branches; deliberately wrong RTL is caught |
| Saves instructions | Measured in the simulator only: see the Compiler page, with and without the option |
| Area, timing or power in silicon | Not claimed |
