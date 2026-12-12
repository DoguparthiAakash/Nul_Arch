#!/usr/bin/env python3
"""Render mask-layer views of a GDS with KLayout (headless).
Usage: render_view.py <layout.gds> <cell> <out.png> [x1 y1 x2 y2 (um)] [px=1400]
Layers drawn (SKY130 GDS numbers): nwell 64/20, diff 65/20, poly 66/20,
licon 66/44, li1 67/20, mcon 67/44, met1 68/20, via 68/44, met2 69/20.
"""
import sys
import klayout.lay as lay
import klayout.db as db

gds, cell, out = sys.argv[1:4]
box = list(map(float, sys.argv[4:8])) if len(sys.argv) >= 8 else None
px = int(sys.argv[8]) if len(sys.argv) > 8 else 1400
LAYERS = [  # name, layer/datatype, fill RGB
    ("nwell", "64/20", 0xC8E6C9), ("diff", "65/20", 0x4CAF50), ("poly", "66/20", 0xE53935),
    ("licon", "66/44", 0x212121), ("li1", "67/20", 0xFFB74D), ("mcon", "67/44", 0x6D4C41),
    ("met1", "68/20", 0x42A5F5), ("via", "68/44", 0x1A237E), ("met2", "69/20", 0xAB47BC),
]
v = lay.LayoutView()
idx = v.load_layout(gds, True)
for name, src, rgb in LAYERS:
    n = lay.LayerPropertiesNode()
    n.name, n.source = name, f"{src}@1"
    n.fill_color = n.frame_color = rgb
    # diffusion and poly solid; contacts solid; metal/li as outlines so layers beneath stay visible
    n.dither_pattern = {"nwell": 1, "diff": 0, "poly": 0, "licon": 0, "li1": 1, "mcon": 0, "met1": 1, "via": 0, "met2": 1}[name]
    n.width = 2 if name in ("li1", "met1", "met2", "nwell") else 1
    v.insert_layer(v.end_layers(), n)
v.set_config("background-color", "#ffffff")
v.set_config("grid-visible", "false")
v.set_config("text-visible", "false")
cv = v.active_cellview()
cv.cell_name = cell
v.max_hier()
if box:
    v.zoom_box(db.DBox(*box))
else:
    v.zoom_fit()
h = int(px * 0.75)
v.save_image(out, px, h)
print("wrote", out)
