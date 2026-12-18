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
| Place-and-route, DRC, LVS, antenna (core only) | Implemented through P&R; checks tool-reported | OpenLane 2.3.10 on GitHub Actions (`.github/workflows/openlane.yml`), SKY130A, XLEN=8 core `nulmini`: Magic DRC 0, KLayout DRC 0, LVS 0 differences, antenna clean at 20, 10 and 6 ns; full chip top `nxd0_chip` hardened at 20/10/6/4 ns with a real SDC, same clean checks (section 6b). See section 6 for numbers and caveats. I have not opened the GDS myself (artifact host blocked from my workspace) |
| Timing | Tool-reported, nominal corner closes at 6 ns; slow corner needs about 11 ns | See section 6. Fallback generic SDC, so I/O constraints are generic; not a sign-off |
| Power | Tool estimate only | Vectorless default switching activity; not measured, not comparable across nodes |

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

## 6. Back-end results (OpenLane 2.3.10, SKY130A, `nulmini` XLEN=8, run 2026-12-12)

Run in CI (GitHub Actions run 48959351655 and an earlier 20 ns run). Numbers are
copied from the job logs. Clock-period sweep:

| Clock period | Setup worst slack (all corners) | Typical corner (tt, 25C, 1.8V) | Slow corner (ss, 100C, 1.6V) | Hold worst slack | Flow |
|---:|---:|---:|---:|---:|---|
| 20 ns (50 MHz) | +4.34 ns | +8.1 ns | +4.4 ns | +0.13 ns | complete, DRC/LVS/antenna pass |
| 10 ns (100 MHz) | -0.54 ns | +2.5 ns | -0.49 ns | +0.13 ns | complete, DRC/LVS/antenna pass |
| 6 ns (167 MHz) | -2.54 ns | +0.49 ns | -2.49 ns | +0.13 ns | complete, DRC/LVS/antenna pass |
| 4 ns (250 MHz) | n/a | **fails** | n/a | n/a | flow stopped: setup violations at the typical corner |

Reading it: the design closes timing at the typical corner down to about 6 ns
and at the slow corner (the one that matters for a conservative claim) at about
11 ns. "Flow complete" at 10 and 6 ns only means the typical corner met timing;
the slow corner has negative slack there.

Layout and size at 20 ns: die 19,879 um^2, core 15,258 um^2, standard-cell
instance area 7,214 um^2 (includes tap cells, clock buffers and timing-repair
buffers; synthesis alone was 5,172 um^2), 927 instances before fill. Instance
area grows as the clock tightens (7,844 um^2 at 6 ns).

Estimated power at 20 ns: 0.438 mW total (OpenLane vectorless estimate;
about 0.9 mW at 10 ns, 1.5 mW at 6 ns). Not measured; do not compare with
published chips.

**Caveats (all of these matter):**
- No real timing constraints: OpenLane used its generic fallback SDC
  (`PNR_SDC_FILE` not set), so input/output delays are generic. The
  register-to-register setup metric was reported as `inf`, which I have not
  explained, so the worst-slack figures may be dominated by I/O paths.
- Max-slew violations in the slow corners (6 to 19 per run); the flow's checker
  only enforces some corners.
- No IR-drop sign-off (`VSRC_LOC_FILES` not given), no wire-length check, 5 lint
  warnings, 5 input pins without antenna-gate information.
- This is one 8-bit toy core, not the NXD-0 top with ROM/RAM, and not a padring
  or shuttle-ready chip. Nothing here is Fabricated or Measured.
- Artifacts (GDS, reports) are in the Actions run; I could only read the logs.

### 6b. Full chip top `nxd0_chip` (XLEN=8, core + compiled ROM + RAM + MMIO), run 2026-12-16

CI run 49803260723, real SDC (`prototype/openlane/chip.sdc`). Numbers copied from job logs.

| Clock period | Setup ws (all corners) | r2r setup ws | tt corner | ss corner (100C, 1.6V) | Hold ws | DRC (Magic/KLayout), LVS, antenna | Instance area | Power (est.) |
|---:|---:|---:|---:|---:|---:|---|---:|---:|
| 20 ns | +9.29 ns | +11.21 ns | +10.6 | +9.31 | +0.115 | 0/0, 0, 0 | 3,366 um^2 | 0.36 mW |
| 10 ns | +1.16 ns | +1.16 ns | +4.6 | +1.22 | +0.114 | 0/0, 0, 0 | 3,383 um^2 | 0.73 mW |
| 6 ns | -1.28 ns | -1.28 ns | +2.15 | -1.25 | +0.120 | 0/0, 0, 0 | 3,488 um^2 | 1.22 mW |
| 4 ns | -3.32 ns | -3.32 ns | +0.14 | -3.29 | +0.113 | 0/0, 0, 0 | 3,749 um^2 | 1.93 mW |

Reading it: with real clock/IO constraints the chip meets setup at all corners
at 10 ns (100 MHz) and fails the slow corner at 6 ns; the typical corner still
passes at 4 ns. Register-to-register slack is now reported (it was `inf` for the
core run). Die area 9,723 um^2 in all runs; max-slew violations 0.

Caveats: SDC values are my assumptions (see `chip.sdc`); power is a vectorless
estimate; results are tool-reported, not measured. The chip's instance area is
smaller than the earlier core-only run (3.4k vs 7.2k um^2). I have not
confirmed why; the likely cause is synthesis pruning of logic that the fixed
compiled ROM program can never exercise, so do not treat this as the area of
a general 8-bit core. I have not opened the GDS.

### 6c. Rev 3 re-run (adds bne/blt/bge/bltu/bgeu/jalr), XLEN=8, CI run 50105697169, commit c248298

| Design | Period | Setup ws (all corners) | ss corner | tt corner | Hold ws | DRC / LVS / antenna | Instance area | Power (est.) |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| core `nulmini` | 20 ns | +4.60 | +4.65 | +8.29 | +0.23 | 0 / 0 / 0 | 7,614 um^2 | 0.45 mW |
| core | 10 ns | -0.62 | -0.59 | +2.50 | +0.23 | 0 / 0 / 0 | 7,691 um^2 | 0.90 mW |
| core | 6 ns | -2.58 | -2.51 | +0.50 | +0.24 | 0 / 0 / 0 | 8,549 um^2 | 1.62 mW |
| chip `nxd0_chip` | 20 ns | +9.31 | +9.33 | +10.59 | +0.11 | 0 / 0 / 0 | 3,291 um^2 | 0.36 mW |
| chip | 10 ns | +1.87 | +1.92 | +4.58 | +0.11 | 0 / 0 / 0 | 3,264 um^2 | 0.69 mW |
| chip | 6 ns | -0.88 | -0.82 | +2.21 | +0.11 | 0 / 0 / 0 | 3,461 um^2 | 1.20 mW |
| chip | 4 ns | -2.64 | -2.61 | +0.48 | +0.11 | 0 / 0 / 0 | 3,660 um^2 | 1.81 mW |

Compared with rev 2 (6b): the chip still closes setup at all corners at 10 ns (+1.87 vs +1.16 ns); the core's
20 ns slack is +4.60 (was +4.34). Core instance area grew about 6% (7,214 to 7,614 um^2 at 20 ns), in line with the
synthesis growth. Same caveats as 6b (assumed SDC, vectorless power, tool-reported, GDS not inspected by me). The
chip's ROM program does not use the new instructions, so it exercises less of the rev 3 logic than the core run.

### 6d. NUL-P1 (5-stage pipeline) first hardening, CI run 50242464194, commit a8f23fd

| Design | Period | Setup ws (all corners) | ss corner | tt corner | Hold ws | DRC / LVS | Antenna viol. | Instance area | Power (est.) |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `nulp1` XLEN=32 | 10 ns | -3.15 | -2.87 | +3.24 | +0.08 | 0 / 0 | 1 | 52,336 um^2 | 10.4 mW |
| `nulp1` XLEN=32 | 7 ns | -6.06 | -5.83 | +0.26 | +0.11 | 0 / 0 | 5 | 53,192 um^2 | 15.0 mW |
| `nulp1` XLEN=8 | 5 ns | -3.96 | -3.85 | +0.28 | +0.12 | 0 / 0 | 0 | 17,126 um^2 | 5.9 mW |
(XLEN=32 at 5 ns and XLEN=8 at 3 ns: the flow stopped on timing, no metrics.)

Reading it: the first pipelined version does **not** run faster than the single-cycle core. XLEN=32 needs about
13 ns at the slow corner (about 75 MHz) and XLEN=8 about 9 ns, versus the single-cycle chip closing at 10 ns for
XLEN=8. Typical-corner numbers look better (XLEN=32 meets 10 ns at tt) but the slow corner is the one I quote. The
critical path is not yet known: the probe workflow (`openlane_probe.yml`) prints it. The likely suspects are the
EX stage (forwarding mux, 32-bit add, branch compare, redirect into the PC) and the combinational I/O to external
memory, but that is a hypothesis until the path report is read. Power here is a vectorless estimate and grows with
area and frequency. Antenna violations (1 and 5) are reported at XLEN=32 and still need a fix.

### 6e. NUL-P1 v2 (forwarding selects precomputed, redirect off wide registers), CI run 50285615425, commit 0fc1ebc

| Design | Period | Setup ws | ss corner | tt corner | Hold ws | DRC / LVS | Antenna viol. | Instance area | Power (est.) | v1 ss corner |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `nulp1` XLEN=32 | 10 ns | -1.18 | -0.94 | +3.86 | +0.12 | 0 / 0 | 4 | 50,547 um^2 | 11.5 mW | -2.87 |
| `nulp1` XLEN=32 | 7 ns | -3.40 | -3.23 | +1.68 | +0.12 | 0 / 0 | 2 | 52,067 um^2 | 16.7 mW | -5.83 |
| `nulp1` XLEN=8 | 5 ns | -2.82 | -2.77 | +0.96 | +0.06 | 0 / 0 | 0 | 16,438 um^2 | 6.5 mW | -3.85 |

Progress: the slow-corner path shortened by about 1.9 ns (XLEN=32 now about 11 ns, roughly 90 MHz; XLEN=8 about
7.8 ns). Still no timing closure at the slow corner and nowhere near GHz. At the typical corner XLEN=32 closes at
10 ns and nearly at 7 ns. The 5 ns (XLEN=32) and 3 ns (XLEN=8) jobs still stop in the flow. Antenna violations
remain at XLEN=32 (2 to 4). Same caveats as 6b (assumed SDC, vectorless power, tool-reported).

## 4. Path to silicon (plan, nothing here has been run)

1. Gate-level check: done for function (see section 3). The formal
   equivalence check (`prototype/equiv.sh`) also passes for XLEN=8.
2. Back end: done for the core in CI (section 6). Still to do: real SDC
   (clock and I/O constraints), harden the full top (ROM/RAM as macros or
   flops), fix slow-corner slew/setup, IR drop, padring/shuttle wrapper.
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
