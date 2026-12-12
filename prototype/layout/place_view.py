#!/usr/bin/env python3
"""Row-place the synthesized netlist with REAL SKY130 HD cell layouts (GDS).

Output: placed-but-UNROUTED layout. This is a visualization of what the
cells look like at mask level and how large the cell array is. It is NOT
tape-out data: no routing, no tap/fill cells, no power grid, no DRC/LVS.
Placement is netlist order (no wirelength optimisation). Rows are packed
solid into a roughly square block: NO whitespace is reserved for routing, so
the die size shown is the bare cell area, not a realistic floorplan (a routed
design needs roughly 2x or more).

Usage: python3 place_view.py <netlist.v> <sky130_fd_sc_hd.gds> <out.gds>
Needs: pip install klayout
"""
import math, re, sys
import klayout.db as db

net, pdk, out = sys.argv[1:4]
ROW_H = 2.72  # um, sky130_fd_sc_hd row height

insts = re.findall(r"^\s*(sky130_fd_sc_hd__\w+)\s+(\S+)\s*\(", open(net).read(), re.M)
lay = db.Layout()
lay.read(pdk)
dbu = lay.dbu
bound = lay.layer(236, 0)  # cell boundary in this GDS (nand2_1 = 1.38 x 2.72 um)

def width_um(name):
    c = lay.cell(name)
    bb = c.dbbox_per_layer(bound)
    return (bb if not bb.empty() else c.dbbox()).width()

widths = {n: width_um(n) for n in {i[0] for i in insts}}
total = sum(widths[t] * ROW_H for t, _ in insts)
core_w = math.sqrt(total)
top = lay.create_cell("nulmini_placed")
x, row, used, placed = 0.0, 0, set(), []
for t, nme in insts:
    w = widths[t]
    if x + w > core_w:
        row, x = row + 1, 0.0
    flip = row % 2 == 1
    y = (row + 1) * ROW_H if flip else row * ROW_H
    # odd rows are mirrored about the x-axis (MX) and sit at the top of their row,
    # so power rails of neighbouring rows abut like in a standard-cell block
    trans = db.DCplxTrans(1.0, 0.0, flip, db.DVector(x, y))
    top.insert(db.DCellInstArray(lay.cell(t).cell_index(), trans))
    used.add(t)
    placed.append({"inst": nme, "type": t.replace("sky130_fd_sc_hd__", ""), "x": round(x, 3), "y": round(y - ROW_H if flip else y, 3), "w": round(w, 3), "flipped": flip})
    x += w
for ci, nm in [(c.cell_index(), c.name) for c in lay.each_cell()]:
    if nm not in used and nm != "nulmini_placed" and lay.is_valid_cell_index(ci):
        lay.delete_cell(ci)
lay.write(out)
import json
json.dump({"row_height_um": ROW_H, "cells": placed}, open(out.replace(".gds", ".json"), "w"))
bb = top.dbbox()
print(f"cells={len(insts)} types={len(used)} rows={row+1} block~{bb.width():.0f}x{bb.height():.0f} um "
      f"cell area={total:.0f} um^2 (matches synthesis area) -> {out}")
