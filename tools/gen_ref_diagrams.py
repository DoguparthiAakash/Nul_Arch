"""Generates the SVG diagrams used by the NUL Reference Manual (docs/reference/diagrams/*.svg).
Run: python3 tools/gen_ref_diagrams.py"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "docs/reference/diagrams"
INK, BLUE, MUT, LINE = "#14213d", "#003AAB", "#5b6578", "#8a97b0"
FILLS = {"core": "#dbe6ff", "accel": "#e4f3e9", "mem": "#fdf0d5", "pwr": "#fde2e2", "io": "#eceff4", "sec": "#ece4f7", "white": "#ffffff"}

class Svg:
    def __init__(s, w, h, title):
        s.w, s.h, s.t, s.p = w, h, title, []
    def box(s, x, y, w, h, text, kind="white", sub=None, bold=False, dash=False):
        s.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{FILLS[kind]}" stroke="{BLUE if kind!="white" else LINE}" stroke-width="1.3"{" stroke-dasharray=\"5 3\"" if dash else ""}/>')
        lines = text.split("\n"); n = len(lines) + (1 if sub else 0)
        y0 = y + h / 2 - (n - 1) * 8 + 1
        for i, l in enumerate(lines):
            s.p.append(f'<text x="{x+w/2}" y="{y0+i*16}" text-anchor="middle" font-size="13" font-weight="{700 if bold or i==0 else 400}" fill="{INK}">{l}</text>')
        if sub: s.p.append(f'<text x="{x+w/2}" y="{y0+len(lines)*16}" text-anchor="middle" font-size="11" fill="{MUT}">{sub}</text>')
    def label(s, x, y, text, size=12, anchor="start", color=MUT, bold=False):
        s.p.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{text}</text>')
    def arrow(s, x1, y1, x2, y2, both=False, dash=False):
        s.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BLUE}" stroke-width="1.6"{" stroke-dasharray=\"5 3\"" if dash else ""} marker-end="url(#a)"{" marker-start=\"url(#b)\"" if both else ""}/>')
    def group(s, x, y, w, h, text):
        s.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{LINE}" stroke-width="1" stroke-dasharray="6 4"/>')
        s.label(x + 10, y + 17, text, 12, bold=True)
    def save(s, name):
        defs = f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="{BLUE}"/></marker><marker id="b" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{BLUE}"/></marker></defs>'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" font-family="IBM Plex Sans, DejaVu Sans, Arial, sans-serif" role="img" aria-label="{s.t}"><title>{s.t}</title>{defs}<rect width="{s.w}" height="{s.h}" fill="#ffffff"/>{"".join(s.p)}</svg>'
        (OUT / name).write_text(svg)

# 1. NXS-1 system on chip
d = Svg(900, 560, "NXS-1 system-on-chip block diagram")
d.group(20, 12, 860, 74, "Always-on island")
for i, (t, k) in enumerate([("NUL-PHM\npower and health", "pwr"), ("Root of trust\nsecure boot", "sec"), ("Timers and\nwake logic", "io"), ("Thermal and\nfault sensors", "pwr")]):
    d.box(40 + i * 210, 30, 190, 48, t, k)
d.arrow(450, 86, 450, 112); d.label(462, 106, "power, clock, reset and fault bus")
d.box(40, 120, 180, 76, "NUL-mini x2", "core", "control and real time")
d.box(240, 120, 220, 76, "NUL-P cluster x4", "core", "+ NUL-V vector unit")
d.box(480, 120, 190, 76, "NUL-G", "accel", "graphics, parallel work")
d.box(690, 120, 170, 76, "NUL-T tiles", "accel", "tensor and neural")
for x in (130, 350, 575, 775): d.arrow(x, 196, x, 232, both=True)
d.box(40, 236, 820, 44, "Network on chip   (coherent for cores, explicit for accelerators)", "io", bold=True)
for x in (130, 350, 575, 775): d.arrow(x, 280, x, 316, both=True)
d.box(40, 320, 190, 70, "Shared cache", "mem", "way-gated, ECC")
d.box(250, 320, 190, 70, "Memory controller", "mem", "external memory, ECC")
d.box(460, 320, 190, 70, "DMA engines", "io")
d.box(670, 320, 190, 70, "I/O", "io", "PCIe-class, USB, Ethernet, serial")
d.group(20, 410, 860, 130, "Cross-cutting")
d.box(40, 436, 190, 90, "Security", "sec", "protection, IOMMU, boot")
d.box(250, 436, 190, 90, "Debug and trace", "io", "scan, access port, counters")
d.box(460, 436, 190, 90, "RAS", "pwr", "ECC, scrub, fault map")
d.box(670, 436, 190, 90, "Test", "io", "self-test, fuses, binning")
d.save("nxs1_soc.svg")

# 2. cluster and power manager
d = Svg(860, 400, "NUL cluster with power and health manager")
d.box(20, 150, 170, 110, "NUL-PHM", "pwr", "demand, keep, hot,\nfault, heartbeat in", bold=True)
cores = [("core 0", "high"), ("core 1", "medium"), ("core 2", "medium"), ("core 3", "low")]
for i, (n, c) in enumerate(cores):
    y = 20 + i * 90
    d.box(330, y, 150, 70, n, "core", f"class {c}")
    d.arrow(190, 205, 330, y + 35)
    d.box(520, y, 110, 70, "clock gate\nand isolation", "white")
    d.arrow(480, y + 35, 520, y + 35, both=True)
d.box(670, 20, 170, 150, "Job scheduler", "accel", "dispatches to on, healthy,\nidle, not-hot cores")
d.box(670, 200, 170, 160, "Job pool", "mem", "a failed core's job\nreturns here")
d.arrow(755, 170, 755, 200, both=True)
d.arrow(630, 55, 670, 80, dash=True)
d.label(20, 300, "Inputs to the manager:", 12, bold=True, color=INK)
d.label(20, 320, "heartbeat from every core", 12); d.label(20, 338, "fault, over-temperature, keep, demand", 12)
d.label(20, 366, "Outputs: power switch, isolation, clock enable,", 12); d.label(20, 384, "healthy mask, on mask, leader index", 12)
d.save("cluster_phm.svg")

# 3. NUL-P1 pipeline
d = Svg(900, 250, "NUL-P1 five-stage pipeline")
st = [("IF", "fetch"), ("ID", "decode,\nregister read"), ("EX", "ALU, branch\ncompare"), ("MEM", "data access"), ("WB", "register write")]
for i, (n, s_) in enumerate(st):
    d.box(30 + i * 172, 60, 150, 80, n, "core", s_.replace("\n", " "))
    if i: d.arrow(30 + i * 172 - 22, 100, 30 + i * 172, 100)
d.arrow(675, 150, 675, 190); d.arrow(675, 190, 225, 190); d.arrow(225, 190, 225, 142)
d.label(450, 208, "forwarding from MEM and WB to EX", 12, "middle")
d.label(30, 40, "Pipeline registers sit between every pair of stages. A taken branch flushes the stages behind it.", 12)
d.label(30, 238, "Specified and simulated. The clock-speed regression of version 3 is tracked in the update log.", 11)
d.save("pipeline_p1.svg")

# 4. instruction formats
d = Svg(900, 380, "NUL-ISA instruction formats")
fm = [("R", [("op", 6), ("rd", 5), ("rs1", 5), ("rs2", 5), ("st", 2), ("sh", 5), ("fn", 4)]),
      ("R4", [("op", 6), ("rd", 5), ("rs1", 5), ("rs2", 5), ("rc", 5), ("fn", 6)]),
      ("I", [("op", 6), ("rd", 5), ("rs1", 5), ("imm16", 16)]),
      ("B", [("op", 6), ("rsA", 5), ("rsB", 5), ("off16", 16)]),
      ("CB", [("op", 6), ("rs", 5), ("(0)", 5), ("off16", 16)]),
      ("BI", [("op", 6), ("rs", 5), ("imm8", 8), ("off13", 13)]),
      ("J", [("op", 6), ("off26", 26)])]
for r, (n, fields) in enumerate(fm):
    y = 30 + r * 48; d.label(10, y + 22, n, 13, bold=True, color=INK)
    x = 60; hi = 31
    for name, w in fields:
        px = w * 25
        d.box(x, y, px, 30, name, "core" if name == "op" else "white")
        d.label(x + 3, y - 3, str(hi), 9); hi -= w; x += px
    d.label(x - 3, y - 3, "0", 9, "end")
d.label(60, 322, "Bit 31 on the left. All instructions are 32 bits. Branch offsets count words from the branch.", 11)
d.save("formats.svg")

# 5. PHM per-core state machine
d = Svg(780, 250, "Per-core power state machine")
for i, n in enumerate(["OFF", "WAKE", "ON", "DRAIN"]):
    d.box(30 + i * 190, 80, 130, 56, n, "core", bold=True)
    if i: d.arrow(30 + i * 190 - 60, 108, 30 + i * 190, 108)
d.label(95, 70, "not chosen", 11, "middle"); d.label(255, 70, "power, then clock", 11, "middle"); d.label(445, 70, "chosen", 11, "middle")
d.label(635, 70, "no longer chosen", 11, "middle")
d.arrow(685, 136, 685, 190); d.arrow(685, 190, 95, 190); d.arrow(95, 190, 95, 138)
d.label(390, 208, "isolation released only after wake completes; sleep hold time delays DRAIN", 11, "middle")
d.box(285, 14, 210, 0, "", "white") if False else None
d.label(30, 234, "Any state: fault or missed heartbeat sets FAILED (sticky). A failed core stays off and is never chosen.", 11)
d.save("phm_states.svg")

# 6. design flow
d = Svg(900, 220, "RTL to GDSII flow")
steps = ["RTL and\ntestbench", "Simulate\nand lint", "Synthesize\n(Yosys)", "Check\nequivalence", "Place and\nroute", "DRC, LVS,\nantenna", "GDSII"]
for i, s_ in enumerate(steps):
    x = 15 + i * 127
    d.box(x, 70, 108, 66, s_, "core" if i < 4 else ("accel" if i < 6 else "mem"))
    if i: d.arrow(x - 19, 103, x, 103)
d.label(15, 40, "Every stage reads the output of the one before and records a result with an evidence label.", 12)
d.label(15, 175, "Tools in this repository: Icarus Verilog, Verilator, Yosys, OpenLane 2 (OpenROAD, Magic, KLayout, Netgen).", 12)
d.save("design_flow.svg")

# 7. hardware loop
d = Svg(860, 260, "Hardware loop operation")
d.label(20, 24, "Software loop", 13, bold=True, color=INK)
rows = ["body", "addi cnt, cnt, -1", "bnez cnt, top"]
for i, r_ in enumerate(rows): d.box(20, 36 + i * 36, 220, 30, r_, "white" if i == 0 else "pwr")
d.label(260, 80, "two extra instructions fetched", 12); d.label(260, 98, "and decoded on every pass", 12)
d.label(460, 24, "Hardware loop", 13, bold=True, color=INK)
d.box(460, 36, 220, 30, "loop0 cnt, end", "accel"); d.box(460, 72, 220, 30, "body", "white")
d.box(460, 108, 220, 30, "end:  next instruction", "white")
d.arrow(690, 87, 690, 87)
d.arrow(680, 87, 700, 87); d.arrow(700, 87, 700, 56); d.arrow(700, 56, 682, 56)
d.label(720, 70, "loop-back inside", 11); d.label(720, 85, "the fetch unit", 11)
d.label(20, 180, "Rules: count register is not changed; count 0 skips the body; the loop is entered only through the loop instruction", 12)
d.label(20, 198, "and left only by falling through to its end; no call, return, halt or escaping branch inside the body.", 12)
d.label(20, 232, "Status: assembler and simulator only. No hardware implements it yet.", 12, color=INK, bold=True)
d.save("hardware_loop.svg")

# 8. memory hierarchy
d = Svg(860, 330, "NXS-1 memory hierarchy")
d.box(30, 20, 150, 56, "Registers", "core"); d.box(30, 100, 150, 56, "L1 per core", "mem", "parity or ECC")
d.box(30, 180, 150, 56, "Shared cache", "mem", "way-gated, ECC")
d.box(30, 260, 150, 56, "External memory", "mem", "ECC, scrubbed")
for y in (76, 156, 236): d.arrow(105, y, 105, y + 24, both=True)
d.box(280, 20, 250, 80, "Tightly coupled memory", "mem", "NUL-mini, fixed latency, ECC")
d.box(280, 130, 250, 80, "Accelerator scratchpads", "accel", "NUL-G, NUL-T, explicit transfer by DMA")
d.box(280, 240, 250, 76, "Always-on retention RAM", "pwr", "state kept while domains are off")
d.label(570, 40, "Coherence: cores only.", 13, color=INK, bold=True)
d.label(570, 62, "Accelerators use scratchpads", 12); d.label(570, 80, "and one-way snoop ports,", 12); d.label(570, 98, "so a miss in a tensor tile", 12); d.label(570, 116, "does not wake the core caches.", 12)
d.label(570, 160, "Cache ways can be switched off", 12); d.label(570, 178, "by the power manager after", 12); d.label(570, 196, "dirty lines are written back.", 12)
d.save("memory_hierarchy.svg")

# 9. specification lifecycle
d = Svg(860, 170, "Specification lifecycle")
for i, (n, k, s_) in enumerate([("Idea", "white", "issue filed"), ("Unratified\ndraft", "pwr", "in the manual,\nnot frozen"), ("Candidate", "mem", "model + tests\nexist"), ("Ratified", "accel", "frozen version,\nconformance passes")]):
    x = 20 + i * 210; d.box(x, 40, 170, 76, n, k, s_.replace("\n", " "))
    if i: d.arrow(x - 40, 78, x, 78)
d.label(20, 150, "Ratified means approved by the NUL project owner with passing conformance tests. It is not approval by any outside standards body.", 12)
d.save("spec_lifecycle.svg")

# 10. NXD-0 prototype
d = Svg(760, 280, "NXD-0 prototype chip")
d.box(20, 40, 160, 70, "Program ROM", "mem", "64 words")
d.box(240, 40, 180, 100, "NUL-mini core", "core", "single cycle, 8 registers")
d.box(480, 20, 160, 60, "Data RAM", "mem", "32 words")
d.box(480, 100, 160, 60, "GPIO out, cycle counter", "io")
d.arrow(180, 75, 240, 75); d.arrow(420, 70, 480, 50, both=True); d.arrow(420, 110, 480, 130, both=True)
d.box(20, 190, 620, 50, "Pins: clk, rst, debug select in; pc, debug register, GPIO out", "white")
d.label(20, 265, "Memory map: 0x00 to 0x7F data RAM, 0x80 GPIO output, 0x84 cycle counter.", 12)
d.save("nxd0_blocks.svg")
print("diagrams:", len(list(OUT.glob("*.svg"))))
