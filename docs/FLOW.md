# NUL design flow (RTL to GDSII), stage by stage

One flow, one command per stage, each with a pass criterion and an evidence label. Run from the repo root.
(I read "pdf" in the request as **PDK**, the process design kit.)

| # | Stage | Tools | Command | Pass criterion | Status today (XLEN=8/32 NUL-mini rev 3 / nxd0_chip) |
|---|---|---|---|---|---|
| 1 | RTL simulation + lint | Icarus Verilog, Verilator, (Yosys CXXRTL for reference checks) | `flow/stage1_sim.sh`, `prototype/rtl_check.py`, `qemu/cosim.py` | self-checking testbench PASS, 0 mismatches vs reference, QEMU agrees | Verified (PASS on both simulators; negative control fails as it should) |
| 2 | Logic synthesis to netlist | Yosys + ABC, liberty of the PDK | `prototype/synth_sky130.sh nulmini 32 <lib>` | netlist, cell area/GE report | Synthesized (SKY130 HD) |
| 3 | Netlist checks | Yosys formal equivalence, gate-level sim | `prototype/equiv.sh`, `rtl_check.py ... gate` | RTL == netlist proven; gate sim 0 mismatches | Verified |
| 4 | Place and route | OpenLane 2 (OpenROAD, Yosys, Magic, KLayout) | CI: `.github/workflows/openlane.yml` | timing met at stated corners, no routing errors | Implemented for `nulmini` (XLEN=8) and `nxd0_chip` (XLEN=8); rev 3 core not re-hardened yet |
| 5 | Physical verification | Magic DRC, KLayout DRC, Netgen LVS, antenna check | inside OpenLane | DRC 0, LVS 0, antenna 0 | Tool-reported clean for the runs in `NXD0_PROTOTYPE.md` section 6 |
| 6 | GDSII | OpenLane writes `final/gds/*.gds`; view with KLayout | download the CI artifact | GDS opens, matches LVS-clean netlist | Produced in CI artifacts; I could not download or inspect them from my workspace |
| 7 | Shuttle/foundry hand-off | foundry precheck, padring, sealring, density/fill, MPW rules | not started | foundry precheck PASS | Not started |

Rules that keep it traceable: every stage reads the previous stage's output, results are recorded in
`docs/UPDATES.md` with the evidence label, and nothing is called Fabricated or Measured until silicon exists.

## PDK choice: what "lowest nm" can honestly mean
| PDK | Node | Can be fabricated? | Open DRC/LVS decks | Flow support | Use for NUL |
|---|---|---|---|---|---|
| SKY130 (SkyWater) | 130 nm | yes, through open shuttles (check current availability) | yes (Magic, KLayout, Netgen) | OpenLane 2, ORFS | **Primary, real-silicon path** (used so far) |
| IHP SG13G2 | 130 nm BiCMOS | yes, through IHP open MPW (check current availability) | yes (KLayout) | ORFS (OpenROAD) | Second real-silicon option |
| GF180MCU | 180 nm | yes, through open shuttles | yes | OpenLane 2 | Fallback, larger and slower |
| FreePDK45 / Nangate45 | 45 nm (academic) | **no** | partial | ORFS | Scaling study only |
| ASAP7 | 7 nm (predictive, academic) | **no** | partial | ORFS | Scaling study only: PPA trend, not signoff |

Honest limits:
- There is no open, manufacturable PDK below 130 nm. Advanced nodes (28 nm and below) need a foundry NDA and
  commercial signoff; the foundry process data cannot be reproduced or invented by us, so "our own PDK" is not
  possible for a real chip. We can write our own **standard-cell library or design rules inside a PDK's rules**,
  which is a later optimization, not a smaller node.
- ASAP7 shows how the same RTL scales (area, timing, power trends) but its results are predictions for a
  teaching process. They must be labelled Modeled and never compared with silicon numbers.
- Density gain is real on paper: transistor density roughly scales with 1/(node)^2 between ASAP7 and SKY130,
  but only the 130 nm path can lead to a chip we can actually get made.

## Recommended plan
1. Finish NUL-mini rev 3 through stages 4 to 6 on SKY130 (re-run CI with the rev 3 RTL).
2. Add an ORFS job for ASAP7 and Nangate45 on the same RTL to produce a scaling table (Modeled).
3. Build the NUL-ISA core (RTL) and put it through the same seven stages.
4. Pick a shuttle (stage 7) once the core is stable and clock/IO are fixed.
