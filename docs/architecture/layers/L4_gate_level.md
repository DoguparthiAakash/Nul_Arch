# L4: Gate level (Yosys + ABC to SKY130 HD)

Synthesized, pre-layout, unplaced. Cell area only: no clock tree, no wires,
no timing, no power.

```mermaid
pie showData title Cell area by category, XLEN=32 (um^2)
  "flip-flops / latches" : 8311
  "AND-OR-INVERT / majority" : 4372
  "multiplexers" : 4093
  "NAND / NOR / AND / OR" : 2654
  "XOR / XNOR" : 2098
  "inverters / buffers" : 315
```

| Category (XLEN=32) | Area (um^2) | Share |
|---|---:|---:|
| flip-flops / latches | 8,311 | 38.1% |
| AND-OR-INVERT / majority | 4,372 | 20.0% |
| multiplexers | 4,093 | 18.7% |
| NAND / NOR / AND / OR | 2,654 | 12.2% |
| XOR / XNOR | 2,098 | 9.6% |
| inverters / buffers | 315 | 1.4% |

Total: **21,840 um^2** (XLEN=32, about 5,818 NAND2 gate equivalents) and
**5,497 um^2** (XLEN=8, about 1,464 GE). 1 GE = nand2_1 = 3.7536 um^2.

Largest cells (XLEN=32):

| Cell | Count | Area (um^2) |
|---|---:|---:|
| `edfxtp_1` | 256 | 7,690 |
| `mux4_2` | 160 | 3,600 |
| `xnor2_1` | 165 | 1,450 |
| `a21oi_1` | 206 | 1,030 |
| `o21ai_0` | 173 | 866 |
| `nand2_1` | 216 | 811 |
| `nor2_1` | 181 | 679 |
| `xor2_1` | 74 | 648 |

Verification at this layer: gate-level simulation (`rtl_check.py ... gate`) and
formal equivalence (`prototype/equiv.sh`) against the RTL.
Source data: `prototype/synth_nulmini_*.stat`. Diagram: [L4_gates.svg](../diagrams/L4_gates.svg)
