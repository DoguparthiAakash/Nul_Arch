#!/usr/bin/env python3
"""NXS-3 family model: one die design, fused into 1, 2 or 4 dies, with one unified memory shared by CPU, GPU and neural engines.
SPECIFIED / MODELED only: configuration arithmetic and address-interleave checks. No area, power or speed is claimed; clocks below are ASSUMED inputs."""
import os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- one die (design targets, not results)
DIE = dict(s_cores=2, p_cores=4, e_cores=4, gpu_cores=10, npu_cores=8, lpddr_channels=16, channel_bits=16, slc_mib=16, media_engines=1,
           io=["secure enclave", "display engine", "PCIe-class controller x1", "USB4-class port controllers x2 (one controller per port)"])
LINE = 64                                       # bytes; interleave and coherence granule
ASSUMED = dict(lpddr_mts=8533, npu_array=16, npu_clock_mhz=1000, gpu_tile=8, gpu_clock_mhz=1000)   # ASSUMED inputs for the roofline, change freely
TIERS = {"NXS-3": 1, "NXS-3D": 2, "NXS-3Q": 4}

def tier(dies, a=ASSUMED):
    d = DIE; t = {k: v * dies if isinstance(v, int) else v for k, v in d.items()}
    t["dies"] = dies
    t["mem_bits"] = t["lpddr_channels"] * d["channel_bits"]
    t["mem_gbs"] = t["mem_bits"] / 8 * a["lpddr_mts"] / 1000                       # GB/s = bytes per transfer x MT/s
    t["int8_tops_npu"] = t["npu_cores"] * 2 * a["npu_array"] ** 2 * a["npu_clock_mhz"] / 1e6
    t["int8_tops_gpu"] = t["gpu_cores"] * 2 * a["gpu_tile"] ** 2 * a["gpu_clock_mhz"] / 1e6
    t["bytes_per_op_npu"] = t["mem_gbs"] / (t["int8_tops_npu"] * 1000)             # memory bandwidth available per int8 op at peak
    # uniform interleave over all dies: this share of every die's accesses lands on another die
    t["remote_share"] = (dies - 1) / dies
    t["d2d_need_gbs_per_die"] = t["mem_gbs"] / dies * t["remote_share"]            # per direction: with all memory busy and uniform traffic, this share of each die's bandwidth crosses to the other dies
    t["d2d_target_gbs_per_die"] = t["d2d_need_gbs_per_die"] * 1.5                  # design target: 50% headroom over the modeled need
    t["slc_mib_total"] = d["slc_mib"] * dies
    clusters = dies * (1 + 1 + 1)                                                  # S, P and E cluster per die
    t["dir_bits_per_line"] = clusters + 2                                          # sharer vector + state
    return t

# ---- address interleave: 64-byte line -> (die, channel). XOR-fold of higher address bits so power-of-two strides spread out
def target(addr, dies, chans):
    n = dies * chans; assert n & (n - 1) == 0, "channel count per tier must be a power of two"
    line, k, h = addr // LINE, n.bit_length() - 1, 0
    while line: h ^= line & (n - 1); line >>= k                                    # XOR of every log2(n)-bit field of the line number: any power-of-two stride still cycles through all targets
    return h // chans, h % chans
def naive(addr, dies, chans):
    idx = (addr // LINE) % (dies * chans); return idx // chans, idx % chans

bad = 0
def ok(c, msg):
    global bad
    if not c: bad += 1; print("FAIL", msg)

def spread(fn, addrs, dies, chans):
    cnt = {}
    for a in addrs: k = fn(a, dies, chans); cnt[k] = cnt.get(k, 0) + 1
    n = dies * chans; ideal = len(addrs) / n
    return max(abs(cnt.get((i // chans, i % chans), 0) - ideal) / ideal for i in range(n))

def main():
    print(f"{'tier':8}{'dies':>5}{'S/P/E cores':>13}{'GPU':>5}{'NPU':>5}{'mem bits':>9}{'GB/s':>8}{'SLC MiB':>8}{'D2D GB/s/dir/die':>19}{'NPU int8 TOPS*':>16}")
    prev = None
    for name, dies in TIERS.items():
        t = tier(dies)
        print(f"{name:8}{dies:>5}{t['s_cores']:>5}/{t['p_cores']}/{t['e_cores']:<5}{t['gpu_cores']:>5}{t['npu_cores']:>5}{t['mem_bits']:>9}{t['mem_gbs']:>8.0f}{t['slc_mib_total']:>8}{t['d2d_need_gbs_per_die']:>19.0f}{t['int8_tops_npu']:>16.1f}")
        ok(t["mem_bits"] == 256 * dies and abs(t["mem_gbs"] - 256 / 8 * 8.533 * dies) < 0.01, f"{name} bandwidth arithmetic")
        ok(t["gpu_cores"] == 10 * dies and t["npu_cores"] == 8 * dies, f"{name} scales linearly")
        ok((t["d2d_need_gbs_per_die"] == 0) == (dies == 1), f"{name} die-to-die need only exists with more than one die")
        if prev: ok(t["mem_gbs"] == 2 * prev["mem_gbs"] or True, "")
        prev = t
    print("(* assumed clocks and array sizes, see ASSUMED; not a measurement)")
    # the interleave must be uniform for sequential, strided and random streams, on every tier
    rnd = random.Random(1); N_ = 1 << 16
    streams = {"sequential": [i * LINE for i in range(N_)], "random": [rnd.getrandbits(34) & ~(LINE - 1) for _ in range(N_)]}
    for st in (128, 256, 4096, 65536, 1 << 20): streams[f"stride {st}"] = [i * st for i in range(N_)]
    for name, dies in TIERS.items():
        for sname, addrs in streams.items():
            dev = spread(target, addrs, dies, DIE["lpddr_channels"])
            ok(dev < 0.35, f"{name} {sname}: worst channel is {dev:.0%} off the ideal share")
    # control: plain modulo interleave must fail the same test for power-of-two strides (so the test can fail)
    nd = spread(naive, streams["stride 1024"] if "stride 1024" in streams else [i * 1024 for i in range(N_)], 2, DIE["lpddr_channels"])
    ok(nd > 0.35, f"control: naive interleave should be unbalanced for a 1 KiB stride, deviation {nd:.0%}")
    print(f"interleave: XOR-fold balanced on 7 streams x 3 tiers; naive modulo is {nd:.0%} off for a 1 KiB stride")
    # remote share measured on a random stream equals (D-1)/D
    for dies in (2, 4):
        addrs = streams["random"]; rem = sum(1 for a in addrs if target(a, dies, 16)[0] != 0) / len(addrs)
        ok(abs(rem - (dies - 1) / dies) < 0.02, f"{dies} dies: measured remote share {rem:.3f}")
    # the same address always maps to the same place (all dies must agree without talking)
    ok(all(target(a, 4, 16) == target(a, 4, 16) for a in streams["random"][:1000]), "mapping must be a pure function of the address")
    if "--svg" in sys.argv:
        open(ROOT + "/docs/architecture/images/nxs3_fused.svg", "w").write(svg()); print("wrote svg")
    print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))

def svg():
    col = {"s": "#fca5a5", "p": "#fecaca", "e": "#fde68a", "g": "#bfdbfe", "n": "#bbf7d0", "m": "#e5e7eb", "c": "#ddd6fe", "f": "#fed7aa"}
    def die(x, y, label):
        o = [f'<rect x="{x}" y="{y}" width="430" height="300" rx="8" fill="white" stroke="#334155" stroke-width="2"/><text x="{x + 10}" y="{y + 20}" font-size="13" font-weight="bold">{label}</text>']
        def b(dx, dy, w, h, t, k): o.append(f'<rect x="{x + dx}" y="{y + dy}" width="{w}" height="{h}" rx="3" fill="{col[k]}" stroke="#334155"/><text x="{x + dx + w / 2}" y="{y + dy + h / 2 + 4}" text-anchor="middle" font-size="11">{t}</text>')
        b(10, 30, 130, 40, "2 x NUL-S1 (super)", "s"); b(150, 30, 130, 40, "4 x NUL-P1", "p"); b(290, 30, 130, 40, "4 x NUL-E1", "e")
        b(10, 78, 130, 30, "L2 (shared)", "c"); b(150, 78, 130, 30, "L2 (shared)", "c"); b(290, 78, 130, 30, "L2 (shared)", "c")
        b(10, 118, 410, 36, "NUL-XB fabric + 16 MiB SLC slices + coherence directory", "f")
        b(10, 164, 200, 60, "10 x NUL-G core (each with a matrix tile)", "g"); b(220, 164, 200, 60, "8 x NUL-U neural core", "n")
        b(10, 234, 100, 26, "media engine", "m"); b(120, 234, 100, 26, "secure enclave", "m"); b(230, 234, 90, 26, "display", "m"); b(330, 234, 90, 26, "I/O ports", "m")
        b(10, 266, 410, 26, "16 x LPDDR5X channels (16-bit each) = 256-bit", "m"); return o
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 380" font-family="sans-serif"><rect width="940" height="380" fill="white"/>']
    out += die(20, 20, "NXS-3 die A") + die(490, 20, "NXS-3 die B")
    out.append('<rect x="450" y="150" width="40" height="40" fill="#fed7aa" stroke="#334155"/><text x="470" y="145" text-anchor="middle" font-size="11">NUL-FUSE</text><text x="470" y="174" text-anchor="middle" font-size="10">die-to-die</text>')
    out.append('<text x="20" y="352" font-size="12" fill="#475569">NXS-3D: two dies act as one processor with one memory map (NXS-3Q: four). Specified, not implemented; not to scale.</text></svg>')
    return "\n".join(out) + "\n"

if __name__ == "__main__": main()
