#!/usr/bin/env python3
"""Floorplan-style picture of a placed block, coloured by cell function.
Usage: render_floorplan.py <placement.json> <out.png> <title>   (needs matplotlib)
"""
import json, re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(sys.argv[1])); H = d["row_height_um"]


def cat(c):
    if re.match(r"e?dfxtp|dfrtp|dlx", c): return "flip-flops"
    if c.startswith("mux"): return "multiplexers"
    if re.match(r"x(n)?or", c): return "XOR / XNOR"
    if re.match(r"(a|o)\d|maj", c): return "AND-OR-INVERT"
    if re.match(r"(n?and|n?or)\d", c): return "NAND / NOR / AND / OR"
    return "inverters / other"


COL = {"flip-flops": "#e53935", "multiplexers": "#fb8c00", "XOR / XNOR": "#8e24aa",
       "AND-OR-INVERT": "#1e88e5", "NAND / NOR / AND / OR": "#43a047", "inverters / other": "#9e9e9e"}
fig, ax = plt.subplots(figsize=(9, 9), dpi=130)
xmax = ymax = 0
for c in d["cells"]:
    ax.add_patch(Rectangle((c["x"], c["y"]), c["w"], H, fc=COL[cat(c["type"])], ec="white", lw=0.15))
    xmax, ymax = max(xmax, c["x"] + c["w"]), max(ymax, c["y"] + H)
ax.set_xlim(0, xmax); ax.set_ylim(0, ymax); ax.set_aspect("equal")
ax.set_xlabel("um"); ax.set_ylabel("um"); ax.set_title(sys.argv[3], fontsize=10)
ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=v, label=k) for k, v in COL.items()],
          loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3, fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(sys.argv[2]); print("wrote", sys.argv[2])
