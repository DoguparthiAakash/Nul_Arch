#!/usr/bin/env python3
"""Build site/public/assets/chipdata.json for the gate-level chip viewer (/chip).

Input : prototype/synth_nulmini_8.v   (real Yosys->SKY130 HD netlist of the NXD-0 NUL-mini core, 471 cells)
        prototype/layout/nulmini_8_placed_unrouted.json (real SKY130 cell widths)
Output: cells, nets, pads, and drawn geometry.

The GEOMETRY is produced here by a small placer (quadratic placement + row legalisation) and a left-edge channel router,
only to draw the netlist like a chip. It is NOT the OpenROAD result, not DRC-clean, not a GDS. The LOGIC (cell functions,
connectivity) is the real netlist; tools/check_cell_models.py proves the cell table against rtl/nulmini.v.
"""
import json, math, pathlib, re, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sky130_cells as C

ROOT = pathlib.Path(__file__).resolve().parent.parent
NETLIST = ROOT / "prototype/synth_nulmini_8.v"
LAYOUT = ROOT / "prototype/layout/nulmini_8_placed_unrouted.json"
OUT = ROOT / "site/public/assets/chipdata.json"
UNIT = 0.46            # um per drawing unit (met2 pitch of SKY130 is 0.46 um)
ROW_H = 6              # 2.72 um / 0.46

def norm(n):
    n = n.strip()
    return re.sub(r"\s+", "", n.replace("\\", ""))

def parse():
    txt = NETLIST.read_text()
    txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    ports = {}
    for m in re.finditer(r"^\s*(input|output)\s*(?:\[(\d+):(\d+)\])?\s*(\w+);", txt, re.M):
        d, hi, lo, name = m.groups()
        w = 1 if hi is None else int(hi) - int(lo) + 1
        ports[name] = (d, w)
    insts = []
    for m in re.finditer(r"sky130_fd_sc_hd__(\w+)\s+(\S+)\s*\((.*?)\);", txt, re.S):
        t, name, body = m.groups()
        pins = {p: norm(n) for p, n in re.findall(r"\.(\w+)\(([^)]*)\)", body)}
        insts.append((t, name, pins))
    assigns = [(norm(a), norm(b)) for a, b in re.findall(r"assign\s+(.*?)\s*=\s*(.*?);", txt)]
    return ports, insts, assigns

def main():
    ports, insts, assigns = parse()
    widths = {}
    for c in json.loads(LAYOUT.read_text())["cells"]:
        widths[c["type"]] = c["w"]
    # the stored placement JSON predates this netlist revision; these types are missing there, so their widths are
    # ESTIMATED from same-size-class cells (drawing only; logic is unaffected)
    for t, w in {"a32oi_1": 3.22, "nand4bb_1": 3.68, "nor4_1": 2.3, "o21bai_1": 2.76, "o22a_1": 3.22, "o311a_1": 3.68, "o31a_1": 3.22, "o32a_1": 3.68}.items():
        widths.setdefault(t, w)
    # ---- nets
    nets, nid = {}, {}
    def net(name):
        if name not in nid:
            nid[name] = len(nets); nets[name] = {"id": nid[name], "name": name, "drv": None, "sinks": []}
        return nid[name]
    net("1'h0"); net("1'h1")
    in_ports, out_ports = [], []
    for p, (d, w) in ports.items():
        for b in range(w):
            nm = p if w == 1 else f"{p}[{b}]"
            net(nm); (in_ports if d == "input" else out_ports).append(nm)
    cells = []
    for t, name, pins in insts:
        if t in C.CELLS:
            ins, o, e = C.CELLS[t]; flop = False; outp = o; inps = ins
        elif t in C.FLOPS:
            inps, outp = C.FLOPS[t]; flop = True; inps = list(inps)
        else:
            raise SystemExit(f"unknown cell type {t}")
        ci = len(cells)
        cell = {"n": name, "t": t, "f": flop, "ins": [(p, net(pins[p])) for p in inps], "out": (outp, net(pins[outp]))}
        if flop: cell["clk"] = net(pins["CLK"])
        cells.append(cell)
        nets[pins[outp]]["drv"] = ("c", ci)
        for p, n in cell["ins"]: nets[norm(pins[p])]["sinks"].append(("c", ci, p))
    ties = []
    for a, b in assigns:
        assert b in ("1'h0", "1'h1"), f"unsupported assign {a} = {b}"
        net(a); nets[a]["drv"] = ("tie", int(b[-1])); ties.append((nid[a], int(b[-1])))
    for nm in in_ports: nets[nm]["drv"] = ("in", nm)
    # ---- topological order of combinational cells
    comb = [i for i, c in enumerate(cells) if not c["f"]]
    names = list(nets)
    ready = {nid["1'h0"], nid["1'h1"]} | {nid[n] for n in in_ports} | {n for n, _ in ties}
    for c in cells:
        if c["f"]: ready.add(c["out"][1])
    order, pend = [], set(comb)
    while pend:
        prog = [i for i in sorted(pend) if all(n in ready for _, n in cells[i]["ins"])]
        if not prog: raise SystemExit("combinational loop in netlist")
        for i in prog:
            order.append(i); ready.add(cells[i]["out"][1]); pend.discard(i)
    # ---- placement
    cw = [widths[c["t"]] / UNIT for c in cells]
    total = sum(cw)
    best = None
    for R in range(6, 40):
        rowW = total / R * 1.18
        # estimate tracks per channel ~ nets*fraction / (R+1); crude height
        H = R * ROW_H + (R + 1) * (len(nets) * 0.42 / (R + 1) + 2)
        asp = max(rowW, H) / min(rowW, H)
        if best is None or asp < best[0]: best = (asp, R)
    R = best[1]
    nin, nout = len(in_ports), len(out_ports)
    # fixed pad nodes in normalised coordinates: inputs on top, outputs on bottom
    pad_nets = {}
    for k, nm in enumerate(in_ports): pad_nets[nm] = ((k + .5) / nin, 0.0)
    for k, nm in enumerate(out_ports): pad_nets[nm] = ((k + .5) / nout, 1.0)
    big = {nid["1'h0"], nid["1'h1"]}
    sel = []
    for nm, n in nets.items():
        pins = ([("c", s[1]) for s in n["sinks"]] + ([n["drv"]] if n["drv"] and n["drv"][0] == "c" else []))
        pins = [p[1] for p in pins]
        # outputs that are also read internally are in out_ports; their pad counts as a fixed pin
        if n["id"] in big or nm == "clk" or nm == "rst": continue
        if len(set(pins)) + (1 if nm in pad_nets else 0) < 2 or len(set(pins)) > 40: continue
        sel.append((nm, sorted(set(pins))))
    nc, nn = len(cells), len(sel)
    A = np.zeros((nc + nn, nc + nn)); bx = np.zeros(nc + nn); by = np.zeros(nc + nn)
    for k, (nm, pins) in enumerate(sel):
        s = nc + k
        w = 1.0 / max(1, len(pins))
        for c in pins:
            A[c, c] += w; A[s, s] += w; A[c, s] -= w; A[s, c] -= w
        if nm in pad_nets:
            px, py = pad_nets[nm]; w2 = 1.5
            A[s, s] += w2; bx[s] += w2 * px; by[s] += w2 * py
    A += np.eye(nc + nn) * 1e-6
    X = np.linalg.solve(A, bx)[:nc]; Y = np.linalg.solve(A, by)[:nc]
    # row legalisation by rank
    idx = sorted(range(nc), key=lambda i: Y[i] + 1e-4 * X[i])
    rows = [[] for _ in range(R)]; acc = 0.0
    for i in idx:
        r = min(R - 1, int(acc / (total / R))); rows[r].append(i); acc += cw[i]
    # light refinement: a few barycentric sweeps within fixed row membership (x only)
    rowof = {i: r for r, rr in enumerate(rows) for i in rr}
    xs = {i: X[i] for i in range(nc)}
    rowW = max(sum(cw[i] for i in rr) for rr in rows)
    place_x = {}
    for rr in rows:
        rr.sort(key=lambda i: xs[i])
        gap = (rowW - sum(cw[i] for i in rr)) / (len(rr) + 1)
        x = gap
        for i in rr:
            place_x[i] = x; x += cw[i] + gap
    # ---- routing (left-edge channel router). channel k is above row k; channel R below the last row.
    pinpos = {}   # (cell, pin) -> (x, rowidx)
    cell_pins = []
    for i, c in enumerate(cells):
        names_ = [p for p, _ in c["ins"]] + [c["out"][0]]
        cell_pins.append(names_)
        n = len(names_)
        for k, p in enumerate(names_):
            pinpos[(i, p)] = (place_x[i] + (k + 1) * cw[i] / (n + 1), rowof[i])
    # pads: x positions sorted by desired x
    def pad_x(group, nets_):
        want = []
        for nm in nets_:
            n = nets[nm]
            xsn = [pinpos[(s[1], s[2])][0] for s in n["sinks"] if s[0] == "c"]
            if n["drv"] and n["drv"][0] == "c": xsn.append(pinpos[(n["drv"][1], cells[n["drv"][1]]["out"][0])][0])
            want.append((np.mean(xsn) if xsn else rowW / 2, nm))
        want.sort()
        pitch = max(7.0, (rowW - 8) / max(1, len(want)))
        res, last = {}, -1e9
        for wx, nm in want:
            x = max(wx, last + pitch); res[nm] = x; last = x
        over = last - (rowW - 4)
        if over > 0:   # shift left if overflowing
            for nm in res: res[nm] -= over
        return res
    px_in = pad_x("in", in_ports); px_out = pad_x("out", out_ports)
    # per-net pins: (x, 'row' r | 'top' | 'bot')
    chan_nets = [[] for _ in range(R + 1)]
    netpins = {}
    for nm, n in nets.items():
        pins = []
        for s in n["sinks"]:
            pins.append(pinpos[(s[1], s[2])])
        if n["drv"] and n["drv"][0] == "c":
            pins.append(pinpos[(n["drv"][1], cells[n["drv"][1]]["out"][0])])
        if nm in px_in: pins.append((px_in[nm], -1))
        if nm in px_out: pins.append((px_out[nm], R))
        netpins[nm] = pins
        if nm in ("1'h0", "1'h1") or len(pins) < 2: continue
        mean_r = np.mean([p[1] if 0 <= p[1] < R else (0 if p[1] < 0 else R - 1) for p in pins])
        k = int(round(mean_r + 0.5)); k = max(0, min(R, k))
        xs_ = [p[0] for p in pins]
        chan_nets[k].append((min(xs_), max(xs_), nm))
    trackof, chtracks = {}, []
    for k in range(R + 1):
        iv = sorted(chan_nets[k]); ends = []
        for a, b, nm in iv:
            for t, e in enumerate(ends):
                if e < a - 0.6: ends[t] = b; trackof[nm] = (k, t); break
            else:
                ends.append(b); trackof[nm] = (k, len(ends) - 1)
        chtracks.append(len(ends))
    chh = [max(3, t + 2) for t in chtracks]
    pad_h = 14
    margin = 10
    ytop_row, y = [], pad_h + margin
    chtop = []
    for k in range(R + 1):
        chtop.append(y); y += chh[k]
        if k < R: ytop_row.append(y); y += ROW_H
    core_h = y; H = core_h + margin + pad_h
    W = rowW + 2 * (pad_h + margin)
    ox = pad_h + margin
    def pin_xy(p):
        x, r = p
        if r == -1: return (x + ox, pad_h * 0.5)
        if r == R: return (x + ox, H - pad_h * 0.5)
        return (x + ox, ytop_row[r] + 3.0)
    segs_by_net = {}
    for nm, pins in netpins.items():
        if nm in ("1'h0", "1'h1") or len(pins) < 2: continue
        k, t = trackof[nm]; ty = chtop[k] + 1.0 + t
        xs_ = [p[0] + ox for p in pins]
        s = [[min(xs_), ty, max(xs_), ty, 3]]
        for p in pins:
            x, py = pin_xy(p); s.append([x, py, x, ty, 2])
        segs_by_net[nm] = s
    # ---- output
    out_cells = []
    for i, c in enumerate(cells):
        r = rowof[i]; names_ = cell_pins[i]
        pins = []
        for k, p in enumerate(names_):
            x, y_ = pin_xy(pinpos[(i, p)])
            if p == c["out"][0]: nidp = c["out"][1]; d = "o"
            else: nidp = dict(c["ins"])[p]; d = "i"
            pins.append([p, nidp, round(x, 2), round(y_, 2), d])
        out_cells.append({"n": c["n"], "t": c["t"], "f": 1 if c["f"] else 0, "x": round(place_x[i] + ox, 2), "y": ytop_row[r], "w": round(cw[i], 2), "h": ROW_H,
                          "flip": r % 2, "row": r, "pins": pins, "o": c["out"][1]})
    pads = []
    for nm in in_ports:
        pads.append({"n": nm, "net": nid[nm], "x": round(px_in[nm] + ox, 2), "y": pad_h * 0.5, "side": "t", "d": "i"})
    for nm in out_ports:
        pads.append({"n": nm, "net": nid[nm], "x": round(px_out[nm] + ox, 2), "y": round(H - pad_h * 0.5, 2), "side": "b", "d": "o"})
    netlist = []
    for nm in names:
        n = nets[nm]
        netlist.append({"n": nm, "s": [[round(v, 2) for v in s[:4]] + [s[4]] for s in segs_by_net.get(nm, [])]})
    # evaluation program
    expr = []
    for i in order:
        c = cells[i]; ins, o, e = C.CELLS[c["t"]]
        pm = dict(c["ins"]); js = C.js_expr(e)
        js = re.sub(r"\b[A-Z][A-Z0-9_]*\b", lambda m: f"v[{pm[m.group(0)]}]", js)
        expr.append([c["out"][1], js])
    flops = [[c["out"][1], dict(c["ins"])["D"], dict(c["ins"]).get("DE", -1), i] for i, c in enumerate(cells) if c["f"]]
    data = {
        "unit_um": UNIT, "W": round(W, 1), "H": round(H, 1), "pad_h": pad_h, "core": [ox, pad_h + margin, round(rowW + ox, 1), core_h],
        "rows": [{"y": ytop_row[r], "h": ROW_H, "flip": r % 2} for r in range(R)],
        "cells": out_cells, "nets": netlist, "pads": pads, "expr": expr, "flops": flops,
        "ties": ties, "inputs": {n: nid[n] for n in in_ports}, "outputs": {n: nid[n] for n in out_ports},
        "stats": {"cells": len(cells), "nets": len(nets), "flops": len(flops), "rows": R, "types": len({c["t"] for c in cells}),
                  "die_um": [round(W * UNIT, 1), round(H * UNIT, 1)], "tracks": chtracks},
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    s = data["stats"]
    print(f"{s['cells']} cells, {s['nets']} nets, {s['flops']} flops, {s['rows']} rows, die {s['die_um'][0]} x {s['die_um'][1]} um (drawing), "
          f"{len(segs_by_net)} routed nets, tracks/channel max {max(chtracks)}; wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size//1024} KiB)")

if __name__ == "__main__":
    main()
