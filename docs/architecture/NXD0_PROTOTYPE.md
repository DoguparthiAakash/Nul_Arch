# NXD-0: early prototype chip design (RTL + synthesis, pre-layout)

Status: Draft 0.1. NXD-0 is the smallest end-to-end slice of NUL-X that can be
carried all the way to silicon. It is **not** NXD-1 (the SoC demonstrator);
it exists to exercise the toolchain, the verification method and the evidence
ladder on a design small enough to finish.

## 1. Contents

| Part | Where | What |
|---|---|---|
| NUL-mini core | `rtl/nulmini.v` | RV-lite single-cycle core, parameter `XLEN` (default 8) |
| Top | `rtl/nxd0_top.v` | core + 64x32 boot ROM (`prototype/prog.hex`) + debug port |
| Transistor model | `circuits/core.py` | same core as 5,130 transistors, switch-level simulated |
| Cross-check | `prototype/rtl_check.py` | RTL (Yosys CXXRTL) vs Python reference semantics |
| Synthesis | `prototype/synth_sky130.sh` | Yosys + ABC to SKY130 HD cells |
| Demo program | `prototype/prog.hex` | Fibonacci loop (2,3,5,8,13,21,34,55,89,144,...) |

ISA subset (not full RISC-V): `add sub and or xor`, `addi andi ori xori`, `beq`.
8 registers (low 3 bits of each 5-bit field), x0 reads zero, truncated
immediates, no loads/stores/jumps/CSRs/traps. Instruction fetch is from the
on-chip ROM only.

## 2. Pins (top level)

| Pin | Dir | Width | Meaning |
|---|---|---:|---|
| clk | in | 1 | clock |
| rst | in | 1 | synchronous reset (PC to 0) |
| dbg_sel | in | 3 | register to observe (0 reads 0) |
| pc | out | 8 | program counter |
| dbg_reg | out | 8 | selected register value |

Total 21 signal pins plus power. A debug-only port is deliberate: it lets the
chip be checked with no memory interface.

## 3. Evidence so far

| Claim | Label | Basis |
|---|---|---|
| Transistor-level core executes the subset | Modeled | `circuits/test_core.py`: directed + random programs equal the Python reference (zero-delay switch-level) |
| RTL equals the reference | Verified (simulation) | `prototype/rtl_check.py`: 5 random 64-instruction programs, 2,000 cycles, 0 mismatches |
| RTL synthesizes to SKY130 HD | Synthesized (pre-layout) | Yosys 0.71 + ABC, tt_025C_1v80 liberty, `lpflow`/`probe` cells excluded |
| Synthesized netlist equals RTL (function) | Verified (gate-level simulation, zero delay) | `prototype/rtl_check.py <seed> <cycles> gate <liberty>`: SKY130 cell functions from the liberty file, 6 seeds x 600 cycles, 0 mismatches. Negative control: corrupting 49 gates gives 300/300 mismatches; corrupting a single XNOR was NOT caught, so random programs do not cover every single-gate fault (no formal equivalence check yet) |
| Synthesized netlist equals RTL (formal) | Verified (equivalence, XLEN=8) | `prototype/equiv.sh`: Yosys `equiv_induct`, 88 of 88 equivalence points proven. Negative control: the single-XNOR corruption that simulation missed is flagged (1 unproven). Scope: the 8-bit core only; the XLEN=32 variant and the ROM top are not checked |
| Timing, power, layout, DRC/LVS | **Not done** | OpenLane could not be installed here: `ghcr.io` and the Nix caches are not on this session's allowed network list. An untested config is in `prototype/openlane/` |

Synthesis results (cell area only, unplaced, no clock tree, no wire load):

| Block | XLEN | Cell area (um^2) | Sequential share |
|---|---:|---:|---:|
| `nulmini` | 8 | 4,538 | 45.4% |
| `nulmini` | 32 | 17,766 | 46.8% |

Do not quote the synthesized `nxd0_top` area (3,993 um^2): Yosys folds the
constant demo ROM into the logic and removes most of the core with it, so the
number depends on the program and is not a chip area. The ROM must be
synthesized or macro-generated on its own (2,048 bits) before a top-level
area exists.

Neither number is a PPA claim: they are not node-normalized comparisons and
carry no frequency or power. They only bound how big this design is.

## 4. Path to silicon (plan, nothing here has been run)

1. Gate-level check: done for function (see section 3). The formal
   equivalence check (`prototype/equiv.sh`) also passes for XLEN=8.
2. Back end: run `prototype/openlane/config.json` with OpenLane/LibreLane on a
   machine with Docker or Nix (floorplan, place, CTS, route), then STA, DRC
   and LVS. Not possible in this workspace.
3. Pick a shuttle. Check current availability and tile sizes before
   committing; open shuttle programs change (for example Tiny Tapeout), and
   the area above is cell area only, so utilization and I/O ring decide
   whether the 8-bit core fits a small tile.
4. Bring-up plan: clock the chip, read `pc` and `dbg_reg` for each register,
   and compare with the Fibonacci sequence above.

## 5. Next architecture steps (NXD-0 to NXD-1)

- Add a load/store unit and a data memory port, then widen XLEN to 32.
- Replace the single-cycle core with the pipelined NUL-E/NUL-R baseline.
- Add NUL-XE command-queue registers behind the same debug port, so
  accelerator descriptors can be exercised before any accelerator exists.
- Fill gate-equivalent estimates in `TRANSISTOR_BUDGET.md` from synthesis
  rather than guesses (the XLEN=32 core above is a first data point).
