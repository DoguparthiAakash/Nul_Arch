# NXD-0: early prototype chip design (RTL + synthesis, pre-layout)

Status: Draft 0.1. NXD-0 is the smallest end-to-end slice of NUL-X that can be
carried all the way to silicon. It is **not** NXD-1 (the SoC demonstrator);
it exists to exercise the toolchain, the verification method and the evidence
ladder on a design small enough to finish.

**See the architecture by layer (diagrams): [layers/README.md](layers/README.md).**
Rebuild and re-check everything: `prototype/build_all.sh <sky130 liberty>`.

## 1. Contents

| Part | Where | What |
|---|---|---|
| NUL-mini core (rev 2) | `rtl/nulmini.v` | RV-lite single-cycle core, parameter `XLEN` (8 or 32 verified), external data-memory port |
| Top | `rtl/nxd0_top.v` | core + 64x32 boot ROM (`prototype/prog.hex`) + 32-word data RAM + memory-mapped GPIO (0x80) and cycle counter (0x84) + debug port |
| Top test | `prototype/top_check.py` | MMIO/RAM/counter checks through the full top (XLEN 8 and 32; negative control caught) |
| Physical view | `prototype/layout/` | real-cell placement (unrouted) + renders, see layer L6 |
| Transistor model | `circuits/core.py` | **rev 1 only** (no lw/sw/lui/jal): 5,130 transistors, switch-level simulated. Not yet updated to rev 2 |
| Cross-check | `prototype/rtl_check.py` | RTL (Yosys CXXRTL) vs Python reference semantics |
| Synthesis | `prototype/synth_sky130.sh` | Yosys + ABC to SKY130 HD cells |
| Demo program | `prototype/prog.hex` | Fibonacci loop (2,3,5,8,13,21,34,55,89,144,...) |

ISA subset (not full RISC-V): `add sub and or xor`, `addi andi ori xori`, `beq`,
`lw sw` (word only, address bits 1:0 ignored), `lui`, `jal`.
8 registers (low 3 bits of each 5-bit field), x0 reads zero, immediates
truncated to XLEN. No jalr, CSRs, traps, misalignment checks, or byte/half
access. Instruction fetch is from the on-chip ROM only; data RAM is 64 words.

## 2. Pins (top level)

| Pin | Dir | Width | Meaning |
|---|---|---:|---|
| clk | in | 1 | clock |
| rst | in | 1 | synchronous reset (PC to 0) |
| dbg_sel | in | 3 | register to observe (0 reads 0) |
| pc | out | 8 | program counter |
| dbg_reg | out | 8 | selected register value |
| gpio_out | out | 8 | memory-mapped GPIO register (store to 0x80) |

Total 29 signal pins plus power (XLEN=8). A debug-only port is deliberate: it lets the
chip be checked with no memory interface.

## 3. Evidence so far

| Claim | Label | Basis |
|---|---|---|
| Transistor-level core executes the subset | Modeled | `circuits/test_core.py`: directed + random programs equal the Python reference (zero-delay switch-level) |
| RTL equals the reference (rev 2) | Verified (simulation) | `prototype/rtl_check.py` (`XLEN=8|32`): 5 seeds x 500 cycles per width, 0 mismatches, registers, PC and final data memory compared. Programs mix all 12 instruction types plus a directed odd-offset carry test. Mutation checks: 3 injected RTL bugs (store offset, JAL link, LUI) are all caught |
| RTL synthesizes to SKY130 HD | Synthesized (pre-layout) | Yosys 0.71 + ABC, tt_025C_1v80 liberty, `lpflow`/`probe` cells excluded |
| Synthesized netlist equals RTL (function) | Verified (gate-level simulation, zero delay) | `rtl_check.py <seed> <cycles> gate <liberty>`: SKY130 cell functions from the liberty file; XLEN=8 and 32, 3 seeds x 600 cycles each, 0 mismatches. Random programs alone do not catch every single-gate fault (see formal row) |
| Synthesized netlist equals RTL (formal) | Verified (equivalence) | `prototype/equiv.sh <liberty> <XLEN>`: Yosys `equiv_induct`; XLEN=8 105/105 and XLEN=32 417/417 equivalence points proven. A single corrupted gate is flagged. The ROM top is not checked |
| Timing, power, layout, DRC/LVS | **Not done** | OpenLane could not be installed here: `ghcr.io` and the Nix caches are not on this session's allowed network list. An untested config is in `prototype/openlane/` |

Synthesis results (cell area only, unplaced, no clock tree, no wire load):

| Block | XLEN | Cell area (um^2) | Sequential share |
|---|---:|---:|---:|
| `nulmini` (rev 2) | 8 | 5,172 | 39.9% |
| `nulmini` (rev 2) | 32 | 20,844 | 39.9% |

Rev 1 (no lw/sw/lui/jal) was 4,538 and 17,766 um^2; the load/store, LUI and JAL
logic adds roughly 14-17%. The data RAM is external to the core and not counted.

Do not quote a synthesized `nxd0_top` area: Yosys folds the constant demo ROM
into the logic and removes most of the core with it, so any such number depends
on the program and is not a chip area. The ROM must be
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

- Done in rev 2: load/store, LUI, JAL, data-memory port, XLEN=32 verified. Next: jalr, byte/half access, traps/CSRs, then a pipeline.
- Replace the single-cycle core with the pipelined NUL-E/NUL-R baseline.
- Add NUL-XE command-queue registers behind the same debug port, so
  accelerator descriptors can be exercised before any accelerator exists.
- Fill gate-equivalent estimates in `TRANSISTOR_BUDGET.md` from synthesis
  rather than guesses (the XLEN=32 core above is a first data point).
