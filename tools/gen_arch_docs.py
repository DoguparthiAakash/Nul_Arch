#!/usr/bin/env python3
"""Generate the layered NXD-0 architecture docs from the design data.

Writes docs/architecture/layers/*.md and docs/architecture/diagrams/*.{mmd,svg}.
Numbers come from prototype/synth_nulmini_*.stat and circuits/ (nothing typed
by hand except the structural descriptions, which mirror rtl/nulmini.v).
Usage: python3 tools/gen_arch_docs.py [--no-svg]
SVG export needs mermaid-cli (mmdc) with Chromium; the .mmd and the embedded
```mermaid blocks render on GitHub without it.
"""
import json, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "circuits"))
import blocks as B  # noqa: E402
import core as C  # noqa: E402

LAY = os.path.join(ROOT, "docs/architecture/layers")
DIA = os.path.join(ROOT, "docs/architecture/diagrams")
os.makedirs(LAY, exist_ok=True); os.makedirs(DIA, exist_ok=True)
NAND2_UM2 = 3.7536
diagrams = {}


def stat(xlen):
    cells, area = {}, None
    for line in open(os.path.join(ROOT, f"prototype/synth_nulmini_{xlen}.stat")):
        m = re.match(r"\s+(\d+)\s+([\d.E+-]+)\s+(sky130_fd_sc_hd__\S+)", line)
        if m:
            cells[m.group(3).replace("sky130_fd_sc_hd__", "")] = (int(m.group(1)), float(m.group(2)))
        m = re.search(r"Chip area for module.*: ([\d.]+)", line)
        if m:
            area = float(m.group(1))
    return cells, area


def category(c):
    if re.match(r"e?dfxtp|dfrtp|dlx", c): return "flip-flops / latches"
    if c.startswith("mux"): return "multiplexers"
    if re.match(r"x(n)?or", c): return "XOR / XNOR"
    if re.match(r"(a|o)\d", c) or re.match(r"maj", c): return "AND-OR-INVERT / majority"
    if re.match(r"(n?and|n?or)\d", c): return "NAND / NOR / AND / OR"
    if re.match(r"(clk)?inv|buf|clkbuf", c): return "inverters / buffers"
    return "other"


def mmd(name, text):
    diagrams[name] = text.strip() + "\n"


def block(name):
    return f"```mermaid\n{diagrams[name]}```"


# ------------------------------------------------------------------ diagrams
mmd("L0_context", """
flowchart TB
  subgraph NULX["NUL-X family (specified in docs/architecture, mostly not built)"]
    direction TB
    R["NUL-R  RV64GC application core"]
    E["NUL-E  efficiency core"]
    P["NUL-P  out-of-order performance core"]
    XE["NUL-XE  accelerator command front end"]
    D["NUL-D  dataflow engine"]
    F["NUL-Fabric / NUL-EPM"]
    R --- F
    E --- F
    P --- F
    XE --- F
    D --- F
  end
  NXD0["NXD-0 prototype slice\\nNUL-mini RV-lite core + ROM + RAM + debug port\\n(RTL, synthesized, simulated)"]
  NXD1["NXD-1 SoC demonstrator\\n(planned)"]
  NXD0 -. "toolchain and verification method proven first" .-> NXD1
  NXD1 -. "implements a subset of" .-> NULX
  style NXD0 fill:#cfe8cf,stroke:#2b7a2b
  style NULX fill:#f2f2f2,stroke:#999
""")
mmd("L1_chip", """
flowchart LR
  clk([clk]) --> TOP
  rst([rst]) --> TOP
  sel([dbg_sel 3b]) --> TOP
  subgraph TOP["nxd0_top"]
    direction LR
    ROM["Boot ROM\\n64 x 32 bit"]
    CORE["NUL-mini core\\n(nulmini)"]
    RAM["Data RAM\\n64 words"]
    ROM -- "inst[31:0]" --> CORE
    CORE -- "pc" --> ROM
    CORE -- "dmem_addr, wdata, we" --> RAM
    RAM -- "dmem_rdata" --> CORE
  end
  TOP --> pc([pc])
  TOP --> dbg([dbg_reg])
""")
mmd("L2_core", """
flowchart TB
  subgraph FETCH["1 Fetch"]
    PC["PC register"]
    PC4["pc + 4"]
    BRT["pc + offset"]
    NPC{"Next-PC mux"}
    PC --> PC4
    PC --> BRT
    PC4 --> NPC
    BRT --> NPC
    NPC --> PC
  end
  subgraph DECODE["2 Decode and register read"]
    DEC["Decode\\nopcode, funct3, rd, rs1, rs2"]
    IMM["Immediate generator\\nI, S, B, U, J"]
    RF["Register file\\n8 x XLEN, x0 = 0\\n2 read ports, 1 write port"]
  end
  subgraph EXEC["3 Execute"]
    OPB{"opb mux"}
    ALU["ALU\\nadd sub and or xor"]
    AGU["Address add\\nr1 + imm_i or imm_s"]
    CMP["Equality compare\\nr1 == r2"]
  end
  subgraph MEM["4 Memory"]
    DM[("Data RAM")]
  end
  subgraph WBK["5 Write-back"]
    WB{"Write-back mux"}
  end
  ROM[("Boot ROM")]
  PC -- pc --> ROM
  ROM -- inst --> DEC
  ROM -- inst --> IMM
  DEC --> RF
  RF -- r1 --> ALU
  RF -- r2 --> OPB
  IMM -- imm_i --> OPB
  OPB --> ALU
  RF --> AGU
  IMM --> AGU
  RF --> CMP
  AGU -- dmem_addr --> DM
  RF -- "r2 = dmem_wdata" --> DM
  DM -- dmem_rdata --> WB
  ALU --> WB
  IMM -- imm_u --> WB
  PC4 -- link --> WB
  WB -- "rd (write)" --> RF
  CMP -- taken --> NPC
  IMM -- "imm_b / imm_j" --> BRT
""")
mmd("L3_rtl", """
flowchart TB
  subgraph nxd0_top
    rom["rom[0:63]  (initial $readmemh)"]
    ram["ram[0:63]  (sync write, async read)"]
    subgraph nulmini["nulmini #(XLEN)"]
      dec["decode: is_op is_imm is_br is_lw is_sw is_lui is_jal"]
      immg["imm_i imm_s imm_b imm_u imm_j"]
      rf["rf[0:7]  (entry 0 never written)"]
      alu["s1 s0 select, sub, sum, y"]
      wbm["wb mux  (lw / lui / jal / alu)"]
      pcn["pc_next  (taken / jal / pc+4)"]
    end
  end
  rom -->|inst| dec
  dec --> immg
  dec --> rf
  rf --> alu
  alu --> wbm
  wbm --> rf
  dec --> pcn
  immg --> pcn
  nulmini -->|dmem_*| ram
""")


def gate_diagram(cells, area):
    cats = {}
    for c, (n, a) in cells.items():
        cats[category(c)] = cats.get(category(c), 0) + a
    lines = ["pie showData title Cell area by category, XLEN=32 (um^2)"]
    for k, v in sorted(cats.items(), key=lambda kv: -kv[1]):
        lines.append(f'  "{k}" : {v:.0f}')
    return "\n".join(lines), cats


def transistor_breakdown(n=8, regs=8):
    a = 3
    parts = [
        ("Register file storage (64 flops + write muxes)", regs * n * (B.mux2().count + B.tg_dff(True).count)),
        ("Register write decode (3-to-8 + load gating)", B.decoder(a).count + regs * 6),
        ("Read ports (2 x mux8 per bit + x0 mask)", 2 * n * (B.mux_tree(a).count + B.and2().count)),
        ("Operand B select + subtract XOR", n * (B.mux2().count + B.xor2().count)),
        (f"ALU ({n}-bit)", B.alu(n).count),
        ("Branch equality comparator", B.equal_comparator(n).count),
        ("PC adders (pc+4, pc+offset)", 2 * B.ripple_adder(n).count),
        ("PC next-select, reset gate, PC flops", n * (B.mux2().count + B.and2().count + B.tg_dff(True).count)),
    ]
    total = C.build_core(n, regs).count
    rest = total - sum(c for _, c in parts)
    parts.append(("Instruction decode and control", rest))
    return parts, total


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def main():
    cells32, area32 = stat(32)
    cells8, area8 = stat(8)
    pie, cats = gate_diagram(cells32, area32)
    mmd("L4_gates", pie)
    parts, total_t = transistor_breakdown()
    tl = ["flowchart TB", f'  CORE["nulmini rev 1, 8-bit: {total_t:,} transistors"]']
    for i, (nme, cnt) in enumerate(parts):
        tl.append(f'  CORE --> P{i}["{nme}\\n{cnt:,} T"]')
    mmd("L5_transistors", "\n".join(tl))

    for name, text in diagrams.items():
        write(f"{DIA}/{name}.mmd", text)
    if "--no-svg" not in sys.argv:
        pp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump({"args": ["--no-sandbox"]}, pp); pp.close()
        for name in diagrams:
            r = subprocess.run(["mmdc", "-q", "-p", pp.name, "-i", f"{DIA}/{name}.mmd",
                                "-o", f"{DIA}/{name}.svg", "-b", "white"], capture_output=True, text=True)
            if r.returncode:
                print("svg failed for", name, r.stderr[-300:])

    seq = sum(a for c, (n, a) in cells32.items() if category(c) == "flip-flops / latches")
    top_cells = sorted(cells32.items(), key=lambda kv: -kv[1][1])[:8]

    write(f"{LAY}/L0_program_context.md", f"""# L0: Program context (where NXD-0 sits)

Layer purpose: show how the prototype relates to the NUL-X family. Everything
outside the green box is specified or planned, **not built**.

{block("L0_context")}

Evidence: NUL-X blocks are *Specified* (docs/architecture). NXD-0 is *Verified
in simulation* and *Synthesized pre-layout*; see [L1](L1_chip.md).
Diagram: [L0_context.svg](../diagrams/L0_context.svg)
""")
    write(f"{LAY}/L1_chip.md", f"""# L1: Chip level (`nxd0_top`)

{block("L1_chip")}

| Pin | Dir | Width | Meaning |
|---|---|---:|---|
| clk | in | 1 | clock |
| rst | in | 1 | synchronous reset (PC to 0) |
| dbg_sel | in | 3 | register to observe (0 reads 0) |
| pc | out | XLEN | program counter |
| dbg_reg | out | XLEN | selected register value |

Memories: boot ROM 64 x 32 bit (`prototype/prog.hex`), data RAM 64 words.
Source: `rtl/nxd0_top.v`. Diagram: [L1_chip.svg](../diagrams/L1_chip.svg)
""")
    write(f"{LAY}/L2_core_microarchitecture.md", f"""# L2: Core microarchitecture (NUL-mini rev 2)

Single-cycle, non-pipelined: every instruction fetches, decodes, executes,
accesses memory and writes back in one clock. Simple on purpose; it is the
verification vehicle, not the performance design (that is NUL-P).

{block("L2_core")}

## Instruction set (subset, not full RISC-V)

| Instruction | Encoding class | Writes rd | Write-back source | Memory | Next PC |
|---|---|---|---|---|---|
| add sub and or xor | R (opcode 0110011) | yes | ALU | none | pc+4 |
| addi andi ori xori | I (0010011) | yes | ALU | none | pc+4 |
| lw | I (0000011) | yes | data RAM | read `r1+imm_i` | pc+4 |
| sw | S (0100011) | no | none | write `r2` to `r1+imm_s` | pc+4 |
| lui | U (0110111) | yes | `imm_u` | none | pc+4 |
| jal | J (1101111) | yes | pc+4 (link) | none | pc+imm_j |
| beq | B (1100011) | no | none | none | pc+imm_b if r1==r2 else pc+4 |

Limits: 8 registers (3-bit fields), x0 reads zero, word access only (address
bits 1:0 ignored), no jalr/CSR/traps. Source: `rtl/nulmini.v`.
Diagram: [L2_core.svg](../diagrams/L2_core.svg)
""")
    write(f"{LAY}/L3_rtl_structure.md", f"""# L3: RTL structure

{block("L3_rtl")}

Module list: `nxd0_top` (ROM, RAM, wiring) and `nulmini` (all logic).
`XLEN` is a parameter; 8 and 32 are verified.

Verification at this layer: `prototype/rtl_check.py` compares registers, PC
and final data memory with a Python reference (`XLEN=8|32`, random programs,
directed carry test, mutation-checked). Source: `rtl/`.
Diagram: [L3_rtl.svg](../diagrams/L3_rtl.svg)
""")
    rows = "\n".join(f"| `{c}` | {n} | {a:,.0f} |" for c, (n, a) in top_cells)
    catrows = "\n".join(f"| {k} | {v:,.0f} | {100*v/area32:.1f}% |" for k, v in sorted(cats.items(), key=lambda kv: -kv[1]))
    write(f"{LAY}/L4_gate_level.md", f"""# L4: Gate level (Yosys + ABC to SKY130 HD)

Synthesized, pre-layout, unplaced. Cell area only: no clock tree, no wires,
no timing, no power.

{block("L4_gates")}

| Category (XLEN=32) | Area (um^2) | Share |
|---|---:|---:|
{catrows}

Total: **{area32:,.0f} um^2** (XLEN=32, about {area32/NAND2_UM2:,.0f} NAND2 gate equivalents) and
**{area8:,.0f} um^2** (XLEN=8, about {area8/NAND2_UM2:,.0f} GE). 1 GE = nand2_1 = {NAND2_UM2} um^2.

Largest cells (XLEN=32):

| Cell | Count | Area (um^2) |
|---|---:|---:|
{rows}

Verification at this layer: gate-level simulation (`rtl_check.py ... gate`) and
formal equivalence (`prototype/equiv.sh`) against the RTL.
Source data: `prototype/synth_nulmini_*.stat`. Diagram: [L4_gates.svg](../diagrams/L4_gates.svg)
""")
    prow = "\n".join(f"| {n} | {c:,} | {100*c/total_t:.1f}% |" for n, c in parts)
    write(f"{LAY}/L5_transistor_level.md", f"""# L5: Transistor level (rev 1 model)

Static complementary CMOS built and simulated at switch level in
`circuits/`. This model is **rev 1** (no lw/sw/lui/jal) and 8-bit. Zero-delay,
logic function only: no timing, power, or sizing.

{block("L5_transistors")}

| Block | Transistors | Share |
|---|---:|---:|
{prow}
| **Total** | **{total_t:,}** | |

Reusable blocks (all switch-level verified): see `circuits/blocks.py`
(gates, full adder, ripple and Kogge-Stone adders, array multiplier, ALU,
decoder, mux tree, barrel shifter, comparator, latch, flip-flop, clock gate,
register file) and `docs/architecture/TRANSISTOR_BUDGET.md`.
Diagram: [L5_transistors.svg](../diagrams/L5_transistors.svg)
""")
    write(f"{LAY}/L6_physical_view.md", f"""# L6: Physical (chip) view: cells and mask layers

What this is: the synthesized core placed with the **real SKY130 HD standard-cell
layouts** (GDS polygons), so you can see the design at mask-layer level. Cell
area of the placed block equals the synthesis area exactly ({area8:,.0f} um^2
at XLEN=8, {area32:,.0f} um^2 at XLEN=32), which cross-checks the PDK geometry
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
""")
    write(f"{LAY}/README.md", f"""# NXD-0 architecture, by layer

Generated by `python3 tools/gen_arch_docs.py` from the design files; do not
edit by hand. Diagrams render on GitHub; SVG copies are in `../diagrams/`.

| Layer | Question it answers | Evidence |
|---|---|---|
| [L0 Program context](L0_program_context.md) | How does the prototype relate to NUL-X? | Specified / built |
| [L1 Chip](L1_chip.md) | What are the pins and memories? | RTL |
| [L2 Core microarchitecture](L2_core_microarchitecture.md) | How does an instruction flow? | RTL, simulated |
| [L3 RTL structure](L3_rtl_structure.md) | How is the Verilog organized? | RTL, simulated |
| [L4 Gate level](L4_gate_level.md) | What does it cost in SKY130 cells? | Synthesized, formally equivalent |
| [L5 Transistor level](L5_transistor_level.md) | What is it made of at transistor level? | Modeled (rev 1) |
| [L6 Physical view](L6_physical_view.md) | What do the cells and mask layers look like? | Placed, unrouted, no DRC |

Not covered: timing, power, routing, DRC/LVS (no back-end run yet; see
`docs/architecture/NXD0_PROTOTYPE.md`).
""")
    print("wrote", len(diagrams), "diagrams and 8 docs; seq share %.1f%%" % (100 * seq / area32))


main()
