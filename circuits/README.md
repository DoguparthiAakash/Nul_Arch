# circuits: transistor-level CPU building blocks (Modeled)

- `cmos.py`: netlist builder (static complementary CMOS from expressions,
  transmission gates), ternary switch-level simulator, SPICE and
  switch-level Verilog export.
- `blocks.py`: gates, mux, full adder, ripple adder, ALU, decoder, mux tree,
  Kogge-Stone adder, array multiplier, barrel shifter, comparator, TG latch/flop, clock gate, enable register,
  flop register file, 6T/8T/1T storage cells.
- `budget.py`: NXD-1 transistor counts. See `docs/architecture/TRANSISTOR_BUDGET.md`.
- `test_circuits.py`: `python3 -m unittest discover -s circuits -p "test_*.py"`

## What is verified
Logic function (exhaustive for small blocks, random vectors for wide ones),
transistor counts, and clocked behavior of latch, flop, clock gate, register
and register file in a zero-delay model.

## Limits (read before relying on anything)
- No delay, power, drive strength, noise margin, charge sharing, or layout.
- SRAM/RF/ROM cells are structural only; write paths rely on ratioed fights
  the simulator does not model.
- SPICE widths are placeholders; not checked against the SKY130 PDK or DRC.
- Verilog export is not run through a simulator here (none installed).
- Not a PPA result and not a Verified/Synthesized label.
