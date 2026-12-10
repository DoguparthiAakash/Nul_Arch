# L5: Transistor level (rev 1 model)

Static complementary CMOS built and simulated at switch level in
`circuits/`. This model is **rev 1** (no lw/sw/lui/jal) and 8-bit. Zero-delay,
logic function only: no timing, power, or sizing.

```mermaid
flowchart TB
  CORE["nulmini rev 1, 8-bit: 5,130 transistors"]
  CORE --> P0["Register file storage (64 flops + write muxes)\n1,792 T"]
  CORE --> P1["Register write decode (3-to-8 + load gating)\n102 T"]
  CORE --> P2["Read ports (2 x mux8 per bit + x0 mask)\n1,440 T"]
  CORE --> P3["Operand B select + subtract XOR\n192 T"]
  CORE --> P4["ALU (8-bit)\n596 T"]
  CORE --> P5["Branch equality comparator\n124 T"]
  CORE --> P6["PC adders (pc+4, pc+offset)\n448 T"]
  CORE --> P7["PC next-select, reset gate, PC flops\n272 T"]
  CORE --> P8["Instruction decode and control\n164 T"]
```

| Block | Transistors | Share |
|---|---:|---:|
| Register file storage (64 flops + write muxes) | 1,792 | 34.9% |
| Register write decode (3-to-8 + load gating) | 102 | 2.0% |
| Read ports (2 x mux8 per bit + x0 mask) | 1,440 | 28.1% |
| Operand B select + subtract XOR | 192 | 3.7% |
| ALU (8-bit) | 596 | 11.6% |
| Branch equality comparator | 124 | 2.4% |
| PC adders (pc+4, pc+offset) | 448 | 8.7% |
| PC next-select, reset gate, PC flops | 272 | 5.3% |
| Instruction decode and control | 164 | 3.2% |
| **Total** | **5,130** | |

Reusable blocks (all switch-level verified): see `circuits/blocks.py`
(gates, full adder, ripple and Kogge-Stone adders, array multiplier, ALU,
decoder, mux tree, barrel shifter, comparator, latch, flip-flop, clock gate,
register file) and `docs/architecture/TRANSISTOR_BUDGET.md`.
Diagram: [L5_transistors.svg](../diagrams/L5_transistors.svg)
