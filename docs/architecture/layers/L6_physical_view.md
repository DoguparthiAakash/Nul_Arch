# L6: Physical (chip) view: cells and mask layers

What this is: the synthesized core placed with the **real SKY130 HD standard-cell
layouts** (GDS polygons), so you can see the design at mask-layer level. Cell
area of the placed block equals the synthesis area exactly (5,172 um^2
at XLEN=8, 20,844 um^2 at XLEN=32), which cross-checks the PDK geometry
against the liberty data.

## Floorplan, coloured by function

![XLEN=8 floorplan](../images/floorplan_xlen8.png)

The 64 register-file flops (red) take the top of the block; the read-port
multiplexers (orange) sit next to them; ALU, decode and PC logic fill the rest.
XLEN=32 version: [floorplan_xlen32.png](../images/floorplan_xlen32.png).

## Zoom: standard-cell region (about 22 x 16 um)

![region](../images/layers_region_20um.png)

## Zoom: a single flip-flop and a NAND2 neighbourhood

![flip-flop](../images/layers_flipflop_cell.png)
![nand2 area](../images/layers_nand2_cell.png)

Reading the layer colours: **red vertical stripes = polysilicon gates**, green
= diffusion (a gate crossing diffusion is a transistor), black squares =
contacts, orange outline = local interconnect (li1), blue = metal 1 (power
rails run horizontally), pale green/hatched = n-well.

## What this is NOT (read before relating it to manufacturing)

- Placed but **unrouted**: cells are not wired to each other, there is no
  clock tree, no power grid beyond cell rails, no tap/fill cells, no I/O ring.
- Rows are packed with no whitespace, so the block size is bare cell area, not
  a floorplan (a routed design needs roughly 2x or more).
- No DRC, LVS, timing, or power check has been run **on this placed view**. A
  separate routed run exists in CI (OpenLane, DRC/LVS clean for the 8-bit core;
  see `NXD0_PROTOTYPE.md` section 6), but this picture is not it. **This view is
  not mask data.**
- Lithography machines (ASML scanners) are not designed from this file. The
  chip-design hand-off is a verified, routed, DRC/LVS-clean GDSII/OASIS to a
  foundry, which does mask making and exposure. Getting there needs the
  back-end flow in `prototype/openlane/` (not runnable in this workspace).

Files: `prototype/layout/nulmini_8_placed_unrouted.gds` (open with KLayout),
`..._32_...gds`, the placement JSON files, `place_view.py`, `render_view.py`,
`render_floorplan.py`. Needs `pip install klayout matplotlib` and the SKY130 HD
cell GDS from the OpenROAD-flow-scripts sky130hd platform.
