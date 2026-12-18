#!/usr/bin/env python3
"""Labelled block floorplan of the hierarchically synthesized NUL-P1 (real SKY130 cell widths, cell colours by function).
Cells inside each block are row-packed; blocks are separated so they can be told apart. This is a *visualization of
the synthesized netlist* (no routing, no wirelength-driven placement), not the OpenLane layout.
Usage: render_blocks.py <netlist.v> <out.png> <title>"""
import re, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0, __import__("os").path.dirname(__file__))
import klayout.db as db

net, out, title = sys.argv[1:4]
PDK = __import__("os").environ.get("SKY130_GDS", "")
ROW = 2.72
lay = db.Layout(); lay.read(PDK); bound = lay.layer(236, 0)
def width(t):
    c = lay.cell("sky130_fd_sc_hd__" + t); bb = c.dbbox_per_layer(bound); return (bb if not bb.empty() else c.dbbox()).width()

mods = {}
for m in re.finditer(r"^module (\S+)\s*\(.*?^endmodule", open(net).read(), re.M | re.S):
    cells = re.findall(r"^\s*sky130_fd_sc_hd__(\w+)\s+\S+\s*\(", m[0], re.M)
    mods[m[1]] = cells
LABEL = {"nulp1_rf": "Register file\n8 x XLEN flops + 2 read ports", "nulp1_exu": "Execute unit\nALU, compare, branch, targets",
         "nulp1": "Control, hazard + forwarding,\npipeline registers (IF/ID, ID/EX, EX/MEM, MEM/WB)"}
def key(n):
    for k in ("nulp1_rf", "nulp1_exu"):
        if k in n: return k
    return "nulp1"
def cat(c):
    if re.match(r"e?dfxtp|dfrtp|dlx", c): return "flip-flops"
    if c.startswith("mux"): return "multiplexers"
    if re.match(r"x(n)?or", c): return "XOR / XNOR"
    if re.match(r"(a|o)\d|maj", c): return "AND-OR-INVERT"
    if re.match(r"(n?and|n?or)\d", c): return "NAND / NOR / AND / OR"
    return "inverters / other"
COL = {"flip-flops": "#e53935", "multiplexers": "#fb8c00", "XOR / XNOR": "#8e24aa", "AND-OR-INVERT": "#1e88e5",
       "NAND / NOR / AND / OR": "#43a047", "inverters / other": "#9e9e9e"}
blocks = []
for n, cells in mods.items():
    if not cells: continue
    ws = [width(c) for c in cells]; area = sum(ws) * ROW
    blocks.append((key(n), cells, ws, area))
blocks.sort(key=lambda b: -b[3])
total = sum(b[3] for b in blocks)
fig, ax = plt.subplots(figsize=(11, 9), dpi=130)
GAP = 25.0
x0, y0 = 0.0, 0.0
# two columns: biggest block left, the other two stacked on the right
def draw(b, ox, oy, aspect=1.0):
    key_, cells, ws, area = b
    w = math.sqrt(area * aspect); x = y = 0.0; rows = 0
    for c, cw in zip(cells, ws):
        if x + cw > w: x, y, rows = 0.0, y + ROW, rows + 1
        ax.add_patch(Rectangle((ox + x, oy + y), cw, ROW, fc=COL[cat(c)], ec="white", lw=0.1)); x += cw
    h = y + ROW
    ax.add_patch(Rectangle((ox, oy), w, h, fc="none", ec="black", lw=1.2))
    ax.text(ox + w / 2, oy + h + 6, f"{LABEL[key_]}\n{len(cells):,} cells, {area:,.0f} um^2 ({100 * area / total:.0f}%)",
            ha="center", va="bottom", fontsize=8.5, weight="bold")
    return w, h
w0, h0 = draw(blocks[0], 0, 0)
y = 0.0; xr = w0 + GAP; wmax = 0
for b in blocks[1:]:
    w, h = draw(b, xr, y); y += h + 70; wmax = max(wmax, w)
ax.set_xlim(-10, xr + wmax + 10); ax.set_ylim(-20, max(h0, y - 70 + h) + 50); ax.set_aspect("equal")
ax.set_xlabel("um (true cell widths, SKY130 HD)"); ax.set_title(title, fontsize=10)
ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=v, label=k) for k, v in COL.items()], loc="upper center",
          bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(out); print("wrote", out, f"total {total:,.0f} um^2")
