# Glossary

| Term | Meaning |
|---|---|
| ALU | Arithmetic logic unit: adds, subtracts and does logic on values |
| Antenna violation | A layout rule about charge building up on long wires during manufacture |
| CMOS | The common transistor technology for digital chips |
| Core class | High, medium or low: the performance role given to a core in a cluster |
| CPI | Cycles per instruction |
| DRC | Design rule check: does the layout obey the foundry's drawing rules |
| ECC | Error-correcting code on memory, to fix or detect flipped bits |
| Evidence label | Specified, Modeled, Implemented, Verified, Synthesized, Fabricated or Measured: how well a claim is backed |
| Forwarding | Passing a result straight to the next instruction instead of waiting for write-back |
| GDSII | The file format for a chip layout |
| Heartbeat | A regular pulse a core sends to show it is alive |
| Isolation clamp | Holds a powered-down block's outputs at safe values so it does not disturb neighbours |
| Leader | The core that coordinates a cluster; medium class first |
| LDO | Low-dropout regulator: lowers a voltage to a steady level; needs headroom |
| LVS | Layout versus schematic: does the drawn layout match the gate netlist |
| Mature node | An older, cheaper process, such as 130 to 180 nm |
| Netlist | The design written as gates and wires |
| NUL-ISA | NUL's own instruction set |
| NUL-mini | Single-cycle NUL core |
| NUL-P1 | Five-stage pipelined NUL core |
| NUL-PHM | Power and health manager |
| NUL-X / NXD-0 | The chip family / its first prototype |
| PDK | Process design kit: the foundry's rules and cell libraries for a process |
| Power gating | Cutting power to a block that is not needed |
| QEMU | A software machine emulator, used to cross-check programs |
| RTL | The register-transfer-level description of a design, in Verilog |
| Setup slack | How much spare time a signal path has before the next clock edge; negative means too slow |
| SDC | The file that states a design's clock and input/output timing assumptions |
| Slow corner | Worst-case conditions for speed: low voltage, high temperature, slow silicon |
| Wake latency | Time for a sleeping core to become usable |
| XLEN | The data width of a core in bits |
