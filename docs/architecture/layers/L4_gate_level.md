# L4: Gate level (Yosys + ABC to SKY130 HD)

Synthesized, pre-layout, unplaced. Cell area only: no clock tree, no wires,
no timing, no power.

```mermaid
pie showData title Cell area by category, XLEN=32 (um^2)
  "flip-flops / latches" : 8311
  "multiplexers" : 4668
  "AND-OR-INVERT / majority" : 3415
  "NAND / NOR / AND / OR" : 2243
  "XOR / XNOR" : 1991
  "inverters / buffers" : 218
```

| Category (XLEN=32) | Area (um^2) | Share |
|---|---:|---:|
| flip-flops / latches | 8,311 | 39.9% |
| multiplexers | 4,668 | 22.4% |
| AND-OR-INVERT / majority | 3,415 | 16.4% |
| NAND / NOR / AND / OR | 2,243 | 10.8% |
| XOR / XNOR | 1,991 | 9.5% |
| inverters / buffers | 218 | 1.0% |

Total: **20,844 um^2** (XLEN=32, about 5,553 NAND2 gate equivalents) and
**5,172 um^2** (XLEN=8, about 1,378 GE). 1 GE = nand2_1 = 3.7536 um^2.

Largest cells (XLEN=32):

| Cell | Count | Area (um^2) |
|---|---:|---:|
| `edfxtp_1` | 256 | 7,690 |
| `mux4_2` | 192 | 4,320 |
| `xnor2_1` | 163 | 1,430 |
| `a21oi_1` | 153 | 766 |
| `nand2_1` | 192 | 721 |
| `o21ai_0` | 134 | 671 |
| `dfxtp_1` | 31 | 621 |
| `nor2_1` | 151 | 567 |

Verification at this layer: gate-level simulation (`rtl_check.py ... gate`) and
formal equivalence (`prototype/equiv.sh`) against the RTL.
Source data: `prototype/synth_nulmini_*.stat`. Diagram: [L4_gates.svg](../diagrams/L4_gates.svg)
