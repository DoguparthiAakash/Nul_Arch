# Reading the layout: why it looks random, and what is (not) on the chip

![blocks](images/nulp1_blocks_32.png)
![map](images/nulx_chip_map.png)

## Why the GDS looks random
- The layouts we produce are **standard-cell, automatically placed and routed** (OpenLane/OpenROAD). The tool places
  about 3,000 small gates (NAND/NOR/flip-flop cells of equal height, in rows) to minimize wire length, so the cells of
  one function are mixed, not grouped. That looks like noise at the cell level. It is normal for synthesized logic, and
  commercial chips look the same inside their logic blocks.
- The evenly spaced vertical stripes are **tap cells and power straps** (well/substrate contacts and VDD/VSS),
  not logic. The horizontal lines in the metal view are the power rails of each cell row and signal wires.
- What makes big commercial chips look structured is: **memory macros** (SRAM arrays are visible as regular
  grids), **hand- or tool-arranged datapaths** (bit-sliced ALUs and register files), and a **hierarchical floorplan** that
  keeps each block (core, cache, NPU, GPU) in its own region. We do not do any of that yet. Everything is one flat soup
  except RAM and registers built from flip-flops.
- So the random look is expected for what we built; it is not a defect. Structure is a floorplanning task (next step below).

## What is in the chip today
Only a **CPU**. `nulp1` (5-stage) and `nulmini` / `nxd0_chip` (single-cycle with small RAM, ROM and GPIO) are the hardened
designs. The first picture splits NUL-P1 into its real blocks from the synthesized netlist (colors = cell types). There is
**no GPU, TPU or NPU in any GDS**; they are plans and models in the docs. The only ML-related hardware is the `sdot4`
instruction in NUL-ISA, which is simulated, not built. `Nul_Cpu/rtl/` holds RTL for many more units (AI, vector, crypto, ...)
that has not been verified or hardened in this flow, so it cannot be called part of the chip.

## Next steps for readable, structured layouts
1. Hierarchical floorplan in OpenLane (macro placement per block: regfile, execute unit, control) with block-level
   regions, and label them in the GDS/KLayout view (text layers).
2. Use a real SRAM macro (OpenRAM/sky130 SRAM) for memories so they appear as regular arrays and save area.
3. Hand-structure the datapath (bit-sliced ALU and register file) where timing needs it.
4. Add NPU / TPU-style matrix and a GPU-style parallel unit as separate RTL blocks, verify, then harden each with its own region.
