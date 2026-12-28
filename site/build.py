#!/usr/bin/env python3
"""Build the NUL site into site/public (committed, so Vercel needs no build). Usage: python3 site/build.py
Hand-written pages live in this file; docs/*.md are rendered under /docs/ with the same shell."""
import pathlib, re, posixpath, shutil, markdown
here = pathlib.Path(__file__).resolve().parent
repo = here.parent
pub = here/"public"
REPO = "https://github.com/DoguparthiAakash/Nul_Arch"
MARK = '<svg viewBox="80 305 315 230" width="34" height="25" aria-hidden="true"><g fill="var(--blue)"><polygon points="90,375 183,458 183,522 90,522"/><polygon points="88,318 165,318 384,521 300,521"/><polygon points="281,317 370,317 370,460 281,380"/></g></svg>'
import pathlib as _pl
HERE_FRAG = str(_pl.Path(__file__).parent/"frag")+"/"
NAV = [("Overview","index"),("How it works","how-it-works"),("Architecture","architecture"),("SoC","soc"),("Deep dives","deep-dives"),("ISA","isa"),("Assembler","assembler"),("Compiler","compiler"),("Simulator","simulator"),("Chip","chip"),("Quantum","quantum"),("OS","os"),("NUL-OS","nulos"),("Resilience","resilience"),("Silicon","silicon"),("Materials","materials"),("Research","research"),("Reference","reference"),("Docs","docs/index"),("Contribute","contribute")]

def shell(title, rel, body, desc="NUL is an open processor architecture built to keep working when parts of it fail and to power only what it needs."):
    depth = rel.count("/"); pre = "../"*depth
    nav = "".join(f'<a href="{pre}{h}.html"{" aria-current=page" if (h==rel or (h=="docs/index" and rel.startswith("docs/"))) else ""}>{n}</a>' for n,h in NAV)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="icon" href="{pre}favicon.ico" sizes="any"><link rel="icon" href="{pre}favicon-32.png" type="image/png" sizes="32x32"><link rel="icon" href="{pre}icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/site.css"></head><body>
<header class="top"><div class="wrap"><a href="{pre}index.html" style="display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink)" aria-label="NUL home">{MARK}<span style="font:800 1.5rem Archivo,sans-serif;font-stretch:125%;letter-spacing:.02em">NUL</span></a><nav class="main" aria-label="Main">{nav}</nav></div></header>
{body}
<footer><div class="wrap"><div style="max-width:46ch">NUL is an open research architecture. Nothing here has been built in silicon. Every claim carries an evidence label, listed on the <a href="{pre}verification.html">verification page</a>.</div>
<div><a href="{pre}verification.html">Verification</a><br><a href="{pre}roadmap.html">Roadmap</a><br><a href="{REPO}">Source repository</a><br><a href="{pre}docs/REFERENCES_AND_TRADEMARKS.html">References and trademarks</a><br><a href="{pre}docs/UPDATES.html">Update log</a></div></div></footer></body></html>'''

def tag(k):
    return {"V":'<span class="tag v">Verified</span>',"I":'<span class="tag">Implemented</span>',"S":'<span class="tag">Synthesized</span>',
            "P":'<span class="tag m">Specified</span>',"M":'<span class="tag m">Modeled</span>'}[k]

def write(rel, html):
    p = pub/(rel+".html"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(html, encoding="utf-8")

# ---------------------------------------------------------------- pages
home = f'''
<div class="hero"><div class="wrap">
<h1 style="max-width:20ch">A processor that keeps working when parts of it do not.</h1>
<p class="lede">NUL is an open processor architecture with two aims: power only the cores the work needs, and survive damage by electing a new leader and moving work to the cores that remain.</p>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin:22px 0 34px"><a class="btn" href="resilience.html">How it survives damage</a><a class="btn alt" href="silicon.html">See the silicon results</a></div>
<div class="demo" id="demo" aria-label="Interactive model of a four core NUL cluster">
<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:baseline"><h3 style="margin:0">Cut a core and watch the cluster recover</h3><span style="font-size:14px;color:var(--mut)">Click any core. Eight jobs are running.</span></div>
<div class="jobs" aria-hidden="true" style="margin:12px 0"></div>
<div class="cores">
{"".join(f'<button class="core" data-s="off"><span class="lead" style="display:none">leader</span><b>Core {i}</b><small></small><span class="st" style="font-size:14px"></span><span class="bar"><i></i></span></button>' for i in range(4))}
</div>
<div class="stats"><span><b data-k="done">0 / 8</b>jobs done</span><span><b data-k="alive">4 / 4</b>cores healthy</span><span><b data-k="pc">0</b>core-ticks powered</span><span><b data-k="base">0</b>if all cores stayed on</span></div>
<pre class="log" aria-live="polite"></pre>
<div class="row"><button class="btn alt" data-a="reset">Restart</button><button class="btn alt" data-a="pause">Pause</button></div>
<p style="font-size:13.5px;color:var(--mut);margin:12px 0 0;max-width:none">This is a JavaScript model of the power manager policy, for explanation. The hardware version is simulated in Verilog and its results are on the <a href="resilience.html">resilience page</a>.</p>
</div></div></div>

<section><div class="wrap grid">
<div class="c5"><h2>Use only what the work needs</h2></div>
<div class="c7"><p>Most chips keep every core powered and clocked whether or not there is work. In NUL a power manager turns on as many cores as there are jobs, puts the strongest cores on the heaviest work, and cuts power to the rest. A sleeping core draws no dynamic power and almost no leakage.</p><p>In our four core simulation, six short jobs used 328 powered core-cycles against 364 for an always-on cluster. The saving is small on short jobs and grows when load is light. Measured silicon numbers do not exist yet.</p></div>
</div></section>

<section><div class="wrap grid">
<div class="c5"><h2>Durable before comfortable</h2></div>
<div class="c7"><p>Every core reports a heartbeat and fault flags to the manager. A silent core is isolated and powered down. If the leader fails, a medium performance core takes over coordination and the high performance cores take the heavy jobs. The surviving cores finish the work.</p>
<div class="tw"><table><thead><tr><th>Simulated scenario</th><th class="num">Cycles</th><th>Results</th></tr></thead><tbody>
<tr><td>All four cores healthy</td><td class="num">91</td><td>6 of 6 correct</td></tr>
<tr><td>High core cut mid-job</td><td class="num">134</td><td>6 of 6 correct</td></tr>
<tr><td>Leader cut mid-job</td><td class="num">111</td><td>6 of 6 correct</td></tr>
<tr><td>Three of four cores cut</td><td class="num">203</td><td>6 of 6 correct</td></tr></tbody></table></div>
<p>Failed jobs restart from scratch, and shared parts such as the memory controller are still single points of failure. <a href="resilience.html">The limits are listed in full.</a></p></div>
</div></section>

<section><div class="wrap grid">
<div class="c5"><h2>Research under way: carbon and silicon</h2></div>
<div class="c7"><p>We are researching carbon and silicon in different combinations, ratios and structures (silicon carbide, carbon nanotubes, silicon-germanium with carbon, diamond-like films) as a way to reduce dependence on rare-earth materials and to build parts that last in heat. So far this is a literature review with sources. Device modeling is the next step, and every result will be labelled as modeled until a real chip exists.</p>
<p><a href="research.html">Read the research</a> or <a href="contribute.html">help with it</a>.</p></div>
</div></section>

<section><div class="wrap">
<h2>Where the project stands</h2>
<div class="tw"><table><thead><tr><th>Part</th><th>What exists</th><th>Evidence</th></tr></thead><tbody>
<tr><td><b>NXD-0</b> prototype chip</td><td>8-bit core, ROM, RAM and GPIO; laid out in the open SKY130 130 nm process; DRC and LVS clean; 100 MHz at the slow corner</td><td>{tag("V")}{tag("S")}</td></tr>
<tr><td><b>NUL-P1</b> pipelined core</td><td>Five stages, forwarding, branch prediction; matches the reference model on every committed instruction; about 90 MHz at the slow corner</td><td>{tag("V")}{tag("S")}</td></tr>
<tr><td><b>NUL-ISA v0.1</b></td><td>Own 32-bit instruction set with assembler, simulator and QEMU cross-check</td><td>{tag("P")}{tag("I")}</td></tr>
<tr><td><b>NUL-PHM</b> power and health manager</td><td>Verilog, 8 scenarios pass, synthesizes</td><td>{tag("I")}</td></tr>
<tr><td>Voltage regulation, GPU, NPU, compiler</td><td>Planned</td><td>{tag("P")}</td></tr></tbody></table></div>
<p>No NUL chip has been made. All timing and power figures come from open-source tools with an assumed clock constraint and are not measurements.</p>
</div></section>'''
write("index", shell("NUL: a processor architecture built to survive", "index", home+'<script src="assets/demo.js"></script>'))

arch = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:16ch">Architecture</h1><p class="lede">NUL-X is the chip family. NXD-0 is its first prototype. NUL-mini and NUL-P1 are the cores inside it. NUL-ISA is the instruction set the family is moving to.</p></div></div>
<section><div class="wrap">
<h2>Names</h2>
<div class="tw"><table><thead><tr><th>Name</th><th>What it is</th></tr></thead><tbody>
<tr><td>NUL-X</td><td>The architecture and chip family: heterogeneous cores with demand-driven power and fault tolerance</td></tr>
<tr><td>NXD-0</td><td>The first prototype chip: one core, 128-byte RAM, program ROM, GPIO and a cycle counter. This is the design in the published layouts</td></tr>
<tr><td>NUL-mini</td><td>Single-cycle core that runs a small RISC-V subset (add, sub, logic, branches, load, store, jal, jalr). Used to learn the full design flow</td></tr>
<tr><td>NUL-P1</td><td>Five-stage pipelined core with forwarding, load-use stall and a static branch predictor</td></tr>
<tr><td>NUL-PHM</td><td>Power and health manager: power sequencing, heartbeats, leader election</td></tr>
<tr><td>NUL-ISA v0.1</td><td>NUL's own instruction set, not compatible with RISC-V or ARM</td></tr></tbody></table></div>
<p>An earlier NUL instruction set (NUL CISC V0 and V1) and its core in <code>Nul_Cpu/</code> also exist in the repository. Choosing which one becomes the mainline is an open decision for the project owner.</p>
</div></section>
<section><div class="wrap">
<h2>Core classes</h2>
<p>A NUL cluster mixes three kinds of core. The class is set by configuration and decides the role a core is given.</p>
<div class="tw"><table><thead><tr><th>Class</th><th>Role in a cluster</th></tr></thead><tbody>
<tr><td>Medium</td><td>First choice for leader: coordinates, schedules and watches health at modest power</td></tr>
<tr><td>High</td><td>First choice for heavy jobs; becomes leader only if no medium core is healthy</td></tr>
<tr><td>Low</td><td>Background work and last-resort leader</td></tr></tbody></table></div>
</div></section>
<section><div class="wrap">
<h2>NUL-P1 pipeline</h2>
<div class="grid"><div class="c7"><figure><img src="assets/img/nulp1_blocks_32.png" alt="Labelled block floorplan of the NUL-P1 pipelined core"><figcaption>Block areas of NUL-P1 at 32 bits after synthesis: control and pipeline registers 44 percent, register file 35 percent, execute unit 20 percent. Total 37,358 µm² in SKY130 cells.</figcaption></figure></div>
<div class="c5"><p>Fetch, decode, execute, memory and write-back. Results are forwarded from memory and write-back to the execute stage. A load followed by a use stalls one cycle. Jumps resolve in decode. Backward branches are predicted taken and a wrong guess costs two cycles.</p><p>Every committed instruction and every store is compared against a reference model across random and directed programs. Eight deliberately broken variants were all caught.</p></div></div>
</div></section>
<section><div class="wrap"><h2>What is on the chip today</h2><p>Only a CPU. There is no GPU, NPU or TPU hardware yet. The layouts look random inside because the open flow places small gates automatically. The vertical stripes are power and substrate contacts. <a href="docs/architecture/CHIP_MAP.html">The chip map explains how to read it.</a></p>
<figure><img src="assets/img/nulx_chip_map.png" alt="Map of the planned NUL-X chip blocks"><figcaption>Planned block map of NUL-X. Only the CPU is implemented.</figcaption></figure></div></section>'''
write("architecture", shell("Architecture: NUL", "architecture", arch))

isa = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:14ch">NUL-ISA v0.1</h1><p class="lede">A 32-bit fixed-width instruction set designed around what small, power-limited cores do most: indexed memory access, shifted operands, conditional select and byte dot products.</p></div></div>
<section><div class="wrap grid">
<div class="c5"><h2>Design points</h2><p>Thirty-two registers. Register 0 reads as zero, register 30 holds the return address and register 31 is the stack pointer. Every instruction is four bytes.</p></div>
<div class="c7"><div class="tw"><table><thead><tr><th>Feature</th><th>Why it is there</th></tr></thead><tbody>
<tr><td>Shifted second operand on ALU ops</td><td>Folds a shift and an add into one instruction</td></tr>
<tr><td><code>lwx</code> <code>swx</code> scaled-index load and store</td><td>Array access in one instruction</td></tr>
<tr><td><code>lwp</code> <code>swp</code> post-increment</td><td>Pointer walks without a separate add</td></tr>
<tr><td><code>cbz</code> <code>cbnz</code> compare and branch</td><td>Fewer instructions in loops</td></tr>
<tr><td><code>loop0</code> <code>loop1</code> hardware loops</td><td>Repeat a block with no counting or branching instructions. Simulator and assembler only so far</td></tr>
<tr><td><code>csel</code></td><td>Removes short unpredictable branches</td></tr>
<tr><td><code>madd</code> and <code>sdot4</code></td><td>Multiply-add and four 8-bit products summed, for small neural network kernels</td></tr>
<tr><td><code>clz</code> <code>ctz</code> <code>popcnt</code> <code>bswap</code> <code>ubfx</code> <code>sbfx</code></td><td>Bit and field work in one step</td></tr></tbody></table></div></div>
</div></section>
<section><div class="wrap"><h2>A loop in NUL assembly</h2>
<pre><code>loop:   lwp   r4, [r1], 4          ; load a word, then r1 += 4
        sdot4 r7, r4, r5, r7       ; r7 += four int8 products
        cbnz  r6, loop             ; branch while r6 is not zero
        ret</code></pre>
<p>Programs are hand-written today. There is an <a href="assembler.html">assembler</a>, an instruction-set simulator and a translator to RISC-V so every program can be cross-checked in QEMU. There is no compiler yet.</p></div></section>
<section><div class="wrap"><h2>Instruction counts against compiled RISC-V</h2>
<div class="tw"><table><thead><tr><th>Program</th><th class="num">NUL (hand asm)</th><th class="num">RISC-V RV32IM+Zbb (compiler -O2)</th></tr></thead><tbody>
<tr><td>Fibonacci</td><td class="num">125</td><td class="num">125</td></tr><tr><td>Bubble sort</td><td class="num">2,622</td><td class="num">1,531</td></tr>
<tr><td>Matrix multiply</td><td class="num">788</td><td class="num">748</td></tr><tr><td>Dot product (int8)</td><td class="num">190</td><td class="num">735</td></tr></tbody></table></div>
<div class="callout">Hand-written NUL against compiler output is not a fair comparison, and instruction count is not speed. The only clear win is <code>sdot4</code>. Treat the table as a sanity check.</div>
<p><a href="docs/architecture/NUL_ISA.html">Read the full ISA reference</a> or the <a href="docs/PROGRAMMERS_GUIDE.html">programmer's guide</a>.</p></div></section>'''
write("soc", shell("NXS-1 system on chip: NUL", "soc", open(HERE_FRAG+"soc.html").read()))
write("simulator", shell("Chip simulator: NUL", "simulator", open(HERE_FRAG+"simulator.html").read()))
write("chip", shell("Gate-level chip viewer: NXD-0", "chip", open(HERE_FRAG+"chip.html").read()))
write("compiler", shell("C compiler: NUL", "compiler", open(HERE_FRAG+"compiler.html").read()))
write("quantum", shell("NUL-Q: quantum support", "quantum", open(HERE_FRAG+"quantum.html").read()))
write("os", shell("Run an OS: NUL", "os", open(HERE_FRAG+"os.html").read()))
write("nulos", shell("NUL-OS: shell and packages", "nulos", open(HERE_FRAG+"nulos.html").read()))
shutil.copyfile(repo/"iso"/"nul-os-0.1.iso", pub/"assets"/"nul-os-0.1.iso")
shutil.copyfile(repo/"isa"/"programs_ext"/"kernel_rr.nul", pub/"assets"/"kernel_rr.nul")   # the kernel source shown on the OS page
write("assembler", shell("The NUL assembler", "assembler", open(HERE_FRAG+"assembler.html").read()))
write("isa", shell("NUL-ISA: instruction set", "isa", isa))

res = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:16ch">Resilience and power</h1><p class="lede">Three mechanisms: a power manager that wakes only the cores in use, a health and leader system that routes around failed cores, and a voltage regulator that smooths a poor supply.</p></div></div>
<section><div class="wrap grid">
<div class="c5"><h2>The power manager (NUL-PHM)</h2></div>
<div class="c7"><p>For each core the manager runs a sequence: power on, hold the isolation clamp while the core settles, release the clamp and start the clock. To sleep a core it stops the clock, clamps the outputs and cuts power. A demand count from the scheduler says how many cores the work needs.</p>
<p>A core is marked failed, permanently, if a monitor raises a fault or if its heartbeat stops for too long. A failed core is clamped, unclocked and unpowered.</p>
<p><b>Leader rule.</b> The leader is a healthy medium core if there is one, otherwise a high core, otherwise a low core. Extra capacity goes to high cores first.</p></div>
</div></section>
<section><div class="wrap"><h2>Cluster simulation</h2>
<p>Four cores (high, medium, medium, low), the power manager and a hardware job scheduler run six jobs that each sum the numbers 1 to n. Killed cores lose their job, which returns to the pool and restarts on a survivor.</p>
<div class="tw"><table><thead><tr><th>Scenario</th><th class="num">Cycles</th><th>Results</th><th>Failed cores</th><th class="num">Powered core-cycles</th></tr></thead><tbody>
<tr><td>Normal</td><td class="num">91</td><td>6 of 6</td><td>0</td><td class="num">328 (364 always-on)</td></tr>
<tr><td>High core killed mid-job</td><td class="num">134</td><td>6 of 6</td><td>1</td><td class="num">363 (536)</td></tr>
<tr><td>Leader killed mid-job</td><td class="num">111</td><td>6 of 6</td><td>1</td><td class="num">321 (444)</td></tr>
<tr><td>Three of four killed</td><td class="num">203</td><td>6 of 6</td><td>3</td><td class="num">398 (812)</td></tr></tbody></table></div>
<p>Two injected bugs (a failed job not returned to the pool; a running core powered down) are caught by this test, which is how we know it can fail. {tag("I")}</p></div></section>
<section><div class="wrap grid">
<div class="c5"><h2>Voltage regulation</h2></div>
<div class="c7"><p>The plan is one on-die low-dropout regulator per power domain plus a droop detector that tells the manager to slow or gate cores. This is a specification only; no analog design exists yet. {tag("P")}</p>
<p>A regulator of this kind can only lower a voltage and needs headroom above the output. It cannot rescue a supply that falls below that headroom, and it cannot absorb arbitrarily fast load steps. Board decoupling still matters. The open OpenFASOC project has a SKY130 regulator generator we intend to use, with SPICE checks across process, voltage and temperature.</p></div>
</div></section>
<section><div class="wrap"><h2>What this does not cover yet</h2>
<div class="callout"><b>Be careful with the word durable.</b> The current design removes a dead core and finishes the work elsewhere. It does not yet protect against these:</div>
<div class="tw"><table><thead><tr><th>Gap</th><th>What is needed</th></tr></thead><tbody>
<tr><td>Work in progress is lost when a core dies</td><td>Checkpointing, or paired cores checking each other</td></tr>
<tr><td>A core that keeps running but computes wrongly</td><td>Parity, ECC, lockstep or signature checks</td></tr>
<tr><td>Memory controller, interconnect, clock, reset, the manager itself</td><td>Duplication and voting, spare links</td></tr>
<tr><td>Real power gating</td><td>Power-switch cells, which the open SKY130 library does not have, and a power-intent flow</td></tr>
<tr><td>Wake-up thrash</td><td>Hold time built and simulated; tuning to real workloads still needed</td></tr></tbody></table></div>
<p>Core disabling, power gating and redundancy exist in other products. NUL's goal is to make them part of the base architecture, and we will compare against our own baselines before anyone else's. <a href="docs/architecture/NUL_RESILIENCE_POWER.html">Full specification</a>.</p></div></section>'''
write("resilience", shell("Resilience and power: NUL", "resilience", res))

sil = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:14ch">Silicon results</h1><p class="lede">Every design goes through the same open flow: simulate, synthesize, place and route, check, and produce a GDSII layout file. Each layout that closes timing is published as a release so any version can be restored.</p></div></div>
<section><div class="wrap"><h2>Flow</h2>
<div class="tw"><table><thead><tr><th>Stage</th><th>Tools</th></tr></thead><tbody>
<tr><td>Simulate the design</td><td>Icarus Verilog, Verilator, QEMU, Python reference models</td></tr>
<tr><td>Synthesize to gates</td><td>Yosys, with formal equivalence check</td></tr>
<tr><td>Place and route</td><td>OpenLane and OpenROAD</td></tr>
<tr><td>Process kit</td><td>SKY130 (130 nm, open)</td></tr>
<tr><td>Physical checks</td><td>Magic, KLayout, Netgen: design rules and layout versus schematic</td></tr>
<tr><td>Output</td><td>GDSII, published as a GitHub release with checksums</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Latest results</h2>
<div class="tw"><table><thead><tr><th>Design</th><th>Clock</th><th class="num">Setup slack, slow corner</th><th>Design rules / layout vs schematic</th><th>Notes</th></tr></thead><tbody>
<tr><td>NXD-0 chip, 8-bit</td><td>10 ns (100 MHz)</td><td class="num">+1.92 ns</td><td>0 / 0</td><td>About 3,300 µm² of cells, 0.69 mW estimated</td></tr>
<tr><td>NXD-0 chip, 8-bit on GF180MCU (180 nm)</td><td>25 ns (40 MHz)</td><td class="num">+10.7 ns</td><td>0 / 0</td><td>Same RTL on a second open process; about 9,700 µm² of cells; 3.8 mW estimated at 5 V. Closes far faster than 25 ns, with shorter periods queued</td></tr>
<tr><td>NUL-mini core, 8-bit</td><td>20 ns</td><td class="num">+4.60 ns</td><td>0 / 0</td><td>Published release</td></tr>
<tr><td>NUL-P1, 32-bit v2</td><td>10 ns</td><td class="num">−0.94 ns</td><td>0 / 0</td><td>Closes at about 11 ns (90 MHz)</td></tr>
<tr><td>NUL-P1, 32-bit v3</td><td>10 ns</td><td class="num">−1.72 ns</td><td>0 / 0</td><td>Worse than v2; fewer cycles per instruction, slower clock</td></tr></tbody></table></div>
<div class="callout">These numbers come from tools with an assumed clock constraint and estimated switching activity. They are not measurements. Nothing here has been fabricated.</div>
<p>GDS releases: <code>gds-chip-10ns-a8f23fd</code> and <code>gds-core-20ns-a8f23fd</code> on the <a href="{REPO}/releases">repository releases page</a>. The <a href="docs/GDS_LEDGER.html">GDS ledger</a> records each improvement and how to roll back.</p></div></section>
<section><div class="wrap"><h2>Process kits</h2>
<div class="tw"><table><thead><tr><th>Kit</th><th>Size</th><th>Status</th></tr></thead><tbody>
<tr><td>SKY130</td><td>130 nm</td><td>In use; open and manufacturable through shuttle programs</td></tr>
<tr><td>IHP SG13G2</td><td>130 nm</td><td>Open; not set up</td></tr><tr><td>GF180MCU</td><td>180 nm</td><td>Open; not set up</td></tr>
<tr><td>ASAP7</td><td>7 nm</td><td>Predictive model for scaling studies only; cannot be manufactured; not set up</td></tr></tbody></table></div>
<p>No open kit exists below 130 nm that can be manufactured, and a custom kit cannot be written without a foundry's process data. Smaller nodes would be explored with ASAP7 as a modeled estimate, labelled as such.</p>
<figure><img src="assets/img/floorplan_xlen8.png" alt="Floorplan of the 8-bit NXD-0 layout"><figcaption>Floorplan of the 8-bit design.</figcaption></figure></div></section>'''
write("silicon", shell("Silicon results: NUL", "silicon", sil))

ver = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:16ch">Verification and evidence</h1><p class="lede">Each claim on this site carries one of these labels. Nothing is labelled fabricated or measured because nothing has been.</p></div></div>
<section><div class="wrap">
<div class="tw"><table><thead><tr><th>Label</th><th>Meaning</th></tr></thead><tbody>
<tr><td>{tag("P")}</td><td>Written down as a design, nothing built</td></tr><tr><td>{tag("M")}</td><td>Estimated from a model</td></tr>
<tr><td>{tag("I")}</td><td>Code exists and runs in simulation</td></tr><tr><td>{tag("V")}</td><td>Checked against an independent reference</td></tr>
<tr><td>{tag("S")}</td><td>Run through synthesis and layout tools</td></tr></tbody></table></div>
<h2 style="margin-top:48px">What has been checked</h2>
<div class="tw"><table><thead><tr><th>Item</th><th>Check</th><th>Result</th></tr></thead><tbody>
<tr><td>NUL-mini RTL</td><td>Random and directed programs against a Python model, 8 and 32 bit, with deliberately broken variants</td><td>0 mismatches; broken variants caught</td></tr>
<tr><td>NUL-mini gates</td><td>Gate-level simulation and formal equivalence</td><td>Pass</td></tr>
<tr><td>NUL-mini on QEMU</td><td>Seven kernels compared on memory, registers and instruction count</td><td>Match</td></tr>
<tr><td>NUL-P1</td><td>Every committed instruction and store compared to the model; hazard and predictor mutants</td><td>0 mismatches; mutants caught after we added a directed predictor test</td></tr>
<tr><td>NUL-ISA</td><td>Simulator against oracle against QEMU on six programs</td><td>Match</td></tr>
<tr><td>NUL-PHM and cluster</td><td>Scenario testbenches with invariants and injected bugs</td><td>Pass</td></tr>
<tr><td>Layout</td><td>Design rules, layout versus schematic, antenna, multi-corner timing in CI</td><td>Rules and LVS 0 errors on published layouts</td></tr></tbody></table></div>
<div class="callout"><b>A correction we made.</b> An earlier note said all predictor test mutants were caught. Two were not. We added a directed test and re-ran; now all three are caught. The correction is in the update log.</div>
<p><a href="docs/VERIFICATION.html">Full ledger</a> and <a href="docs/UPDATES.html">update log</a>.</p></div></section>'''
write("verification", shell("Verification: NUL", "verification", ver))

road = f'''
<div class="hero"><div class="wrap"><h1 style="max-width:14ch">Roadmap</h1><p class="lede">Next work, in the order it unblocks other work.</p></div></div>
<section><div class="wrap">
<div class="tw"><table><thead><tr><th>Step</th><th>Why</th></tr></thead><tbody>
<tr><td>Split NUL-P1 execute into two stages</td><td>The slow path runs from forwarding through the ALU to the branch redirect. Splitting it is the next clock-speed step</td></tr>
<tr><td>Cluster of real NUL-P1 cores with NUL-PHM</td><td>Today's cluster uses the simple core and a modeled heartbeat</td></tr>
<tr><td>Checkpointing, parity and ECC</td><td>So a failure does not lose the job</td></tr>
<tr><td>NUL-ISA core in Verilog</td><td>Moves the chip to NUL's own instruction set</td></tr>
<tr><td>Compiler back end</td><td>Needed for fair performance numbers</td></tr>
<tr><td>Memory macro and a structured floorplan</td><td>Regular, readable layouts with real memory arrays</td></tr>
<tr><td>Regulator design and SPICE checks</td><td>Turns the voltage fixer from a spec into a design</td></tr>
<tr><td>7 nm scaling study (ASAP7)</td><td>A modeled estimate of what a smaller process could do</td></tr></tbody></table></div>
<h2 style="margin-top:48px">Gigahertz clocks</h2>
<p>A 130 nm standard-cell flow will not reach 1 GHz. We expect low hundreds of megahertz from a deeper pipeline here, and gigahertz-class speed only on advanced processes, which will stay a modeled estimate until a real kit is available.</p>
<h2 style="margin-top:48px">Industry-level tools</h2>
<p>Commercial flows from Synopsys, Cadence and Siemens, and process kits under foundry agreements, cannot be rebuilt. Our open flow covers the same steps at small scale. The gaps are timing-driven placement quality, signoff accuracy across process variation, test-scan insertion, power-grid analysis and large-scale verification. We add discipline where we can: regression in CI, reference models, mutation testing, multi-corner timing and equivalence checks. <a href="docs/INDUSTRY_GAP.html">Details</a>.</p>
<p><a href="docs/architecture/GHZ_ROADMAP.html">GHz roadmap</a></p></div></section>'''
write("roadmap", shell("Roadmap: NUL", "roadmap", road))


how = f"""
<div class="hero"><div class="wrap"><h1 style="max-width:20ch">How NUL works differently</h1>
<p class="lede">Mainstream processors are built around one fast core that keeps everything powered and guesses ahead to stay busy. NUL is built around work done per joule, work spread over many cores, and keeping going after damage.</p></div></div>

<section><div class="wrap"><h2>The cluster at a glance</h2>
<svg class="dg" viewBox="0 0 920 470" role="img" aria-label="Block diagram of a NUL cluster: supply, regulator, power manager, four cores with private memory, hardware work queue and shared memory controller">
<rect class="bx" x="20" y="14" width="170" height="44"/><text x="34" y="40" class="h">External supply</text><text x="34" y="54" class="s">varies, noisy</text>
<line class="ln" x1="190" y1="36" x2="238" y2="36"/><rect class="bx" x="238" y="14" width="230" height="44"/><text x="252" y="34" class="h">Voltage regulator per domain</text><text x="252" y="50" class="s">specified, not designed</text>
<rect class="on" x="520" y="14" width="380" height="96"/><text x="536" y="38" class="h">NUL-PHM: power and health manager</text><text x="536" y="58" class="s">demand count in, power / clock / isolation out</text><text x="536" y="76" class="s">heartbeats in, failed cores out</text><text x="536" y="94" class="s">leader: medium, then high, then low</text>
<line class="ln" x1="468" y1="36" x2="520" y2="36"/>
<g><rect class="on" x="20" y="170" width="200" height="104"/><text x="34" y="194" class="h">Core A, high</text><text x="34" y="214" class="s">heavy jobs first</text><text x="34" y="232" class="s">running</text><rect class="bx" x="20" y="286" width="200" height="30"/><text x="34" y="306" class="s">private scratchpad</text></g>
<g><rect class="on" x="250" y="170" width="200" height="104" style="stroke-width:3.5"/><text x="264" y="194" class="h">Core B, medium</text><rect class="ld" x="264" y="244" width="58" height="20"/><text x="272" y="259" class="ldt" style="font-size:12px">leader</text><text x="264" y="214" class="s">coordinates and schedules</text><text x="264" y="232" class="s">running</text><rect class="bx" x="250" y="286" width="200" height="30"/><text x="264" y="306" class="s">private scratchpad</text></g>
<g><rect class="sl" x="480" y="170" width="200" height="104"/><text x="494" y="194" class="h">Core C, medium</text><text x="494" y="214" class="s">asleep, no power</text><text x="494" y="232" class="s">wakes on demand</text><rect class="sl" x="480" y="286" width="200" height="30"/><text x="494" y="306" class="s">private scratchpad</text></g>
<g><rect class="bd" x="710" y="170" width="190" height="104"/><text x="724" y="194" class="h">Core D, low</text><text x="724" y="214" class="s">failed: isolated,</text><text x="724" y="232" class="s">unclocked, unpowered</text><rect class="bd" x="710" y="286" width="190" height="30"/><text x="724" y="306" class="s">private scratchpad</text></g>
<path class="bl" d="M120 170 V130 H850 V110"/><path class="bl" d="M350 170 V130"/><path class="rd" d="M805 170 V130"/>
<text x="372" y="123" class="s">heartbeat and fault flags up, power and clock down</text>
<rect class="bx" x="20" y="360" width="430" height="50"/><text x="34" y="382" class="h">Hardware work queue</text><text x="34" y="400" class="s">any idle core takes the next job; a failed core's job goes back</text>
<rect class="bx" x="480" y="360" width="420" height="50"/><text x="494" y="382" class="h">Interconnect and memory controller</text><text x="494" y="400" class="s">shared; a single point of failure today</text>
<line class="ln" x1="120" y1="316" x2="120" y2="360"/><line class="ln" x1="350" y1="316" x2="350" y2="360"/><line class="ln" x1="580" y1="316" x2="580" y2="360"/><line class="ln" x1="450" y1="385" x2="480" y2="385"/>
<text x="20" y="440" class="s">Solid blue: powered and in use. Dashed grey: asleep. Dashed red: failed. Today this exists as simulation only.</text></svg>
<p>The power manager and a four-core cluster are simulated in Verilog. The regulator, shared-resource redundancy and the private scratchpads are specified but not built.</p></div></section>

<section><div class="wrap"><h2>Execution: do less work per task</h2>
<p>Energy is spent fetching, decoding, moving data and guessing. Each NUL choice removes some of that, and each has a price.</p>
<div class="tw"><table><thead><tr><th>Choice</th><th>What it saves</th><th>What it costs</th><th>Status</th></tr></thead><tbody>
<tr><td>Fixed 32-bit instructions</td><td>Simple, cheap decode; no length-finding logic</td><td>Somewhat larger programs</td><td>{tag("P")}{tag("I")}</td></tr>
<tr><td>In-order pipeline with a simple predictor</td><td>No energy spent on deep speculation and flushes; no speculation side channels</td><td>Lower peak speed on one thread</td><td>{tag("V")}</td></tr>
<tr><td>Richer single instructions: shifted operands, indexed and post-increment access, conditional select, multiply-add, four-way byte dot product</td><td>Fewer fetches, decodes and register reads per task; <code>sdot4</code> took a dot product to 190 instructions against 735 from a compiler (hand-written, so indicative only)</td><td>More work per instruction in the execute stage</td><td>{tag("I")}</td></tr>
<tr><td>Private scratchpad per core and explicit messages instead of shared coherent caches</td><td>No snooping traffic, which is a large power and wire cost as cores multiply</td><td>Software or the scheduler must place data</td><td>{tag("P")}</td></tr>
<tr><td>Hardware work queue</td><td>Removes the case where one core is overloaded while another waits</td><td>Jobs must be small enough to move</td><td>{tag("I")}</td></tr></tbody></table></div></div></section>

<section><div class="wrap"><h2>Power: nothing runs without a reason</h2>
<svg class="dg" viewBox="0 0 920 150" role="img" aria-label="Core power states: off, wake, on, drain, and a failed branch">
<rect class="sl" x="20" y="40" width="150" height="60"/><text x="40" y="66" class="h">Off</text><text x="40" y="86" class="s">no power</text>
<rect class="bx" x="240" y="40" width="170" height="60" style="stroke-dasharray:5 4;stroke:var(--blue)"/><text x="258" y="66" class="h">Wake</text><text x="258" y="86" class="s">powered, clamped, waiting</text>
<rect class="on" x="480" y="40" width="150" height="60"/><text x="500" y="66" class="h">On</text><text x="500" y="86" class="s">clocked, working</text>
<rect class="bx" x="700" y="40" width="200" height="60"/><text x="718" y="66" class="h">Drain</text><text x="718" y="86" class="s">stop clock, clamp, cut power</text>
<line class="bl" x1="170" y1="70" x2="240" y2="70"/><line class="bl" x1="410" y1="70" x2="480" y2="70"/><line class="bl" x1="630" y1="70" x2="700" y2="70"/>
<text x="176" y="62" class="s">demand</text><text x="418" y="62" class="s">3 cycles</text><text x="636" y="62" class="s">no work</text>
<path class="ln" d="M800 100 V130 H95 V100"/><text x="300" y="124" class="s">back to off</text>
<path class="rd" d="M555 40 V16 H95 V40"/><text x="240" y="12" class="s">heartbeat lost or fault flag: failed for good</text></svg>
<div class="two"><div><h3>Demand sets the number of awake cores</h3><p>The scheduler reports how many jobs are unfinished. The manager keeps that many cores on, the leader always, and any core that is running a job. Heavy jobs go to high cores first.</p></div>
<div><h3>Wake cost is real</h3><p>Waking a core costs time and energy, so very short bursts can lose to leaving a core on. The manager now has a hold time: a core stays on for a set number of cycles after it stops being wanted. In a simulation where demand dips briefly, the second core powered up 4 times without the hold and once with it, at a cost of a few extra powered cycles.</p></div></div></div></section>

<section><div class="wrap"><h2>Heat: less power, spread out</h2>
<p>Heat is power turned into warmth, so the first lever is the power above: idle cores draw close to nothing, and there is no deep speculation burning energy on work that is thrown away. The second lever is where the work runs. The manager now has a temperature input. A core flagged hot gets no new jobs, any job it is running may finish, and it sleeps when idle. This works in simulation, with a test where a hot core gets no work and every job still completes (114 cycles against 91 with all cores cool). No temperature sensor exists yet, since the open SKY130 library has none, and no temperature has been measured.</p></div></section>

<section><div class="wrap"><h2>Performance: from many cores and better instructions</h2>
<div class="callout"><b>An honest limit.</b> Simple in-order cores will not match the single-thread peak of large speculative cores. NUL aims to win on throughput per watt: many small jobs spread over a mix of cores, fewer instructions per task, and no stalls from overloaded cores. We have not yet shown it, and will say so if it does not hold.</div>
<p>Less core struggling comes from three things: the work queue keeps every awake core busy, private scratchpads stop cores fighting over a shared cache, and the leader is always a core that is not busy with heavy work.</p></div></section>

<section><div class="wrap"><h2>Goals, mechanisms and how we will measure them</h2>
<div class="tw"><table><thead><tr><th>Goal</th><th>Mechanism</th><th>Measure</th><th>Today</th></tr></thead><tbody>
<tr><td>Very low power</td><td>Demand-driven power domains; simple decode; no deep speculation</td><td>Energy per instruction and per job, at equal work</td><td>Estimate of about 7 pJ per instruction for the 8-bit chip (modeled, vectorless); cluster used 328 powered core-cycles against 364 always-on in the normal run (10 percent less)</td></tr>
<tr><td>Very low heat</td><td>Same as above, plus temperature-aware placement</td><td>Peak and average die temperature</td><td>Not measured</td></tr>
<tr><td>More performance</td><td>Parallel cores, fused instructions, <code>sdot4</code></td><td>Jobs per second per watt on a fixed job set</td><td>Instruction counts only; no speed comparison</td></tr>
<tr><td>Less core struggling</td><td>Hardware work queue, private scratchpads, leader on a medium core</td><td>Idle time of awake cores; queue wait</td><td>Queue simulated; scratchpads specified</td></tr>
<tr><td>Survives damage</td><td>Heartbeats, isolation, leader election, job re-run</td><td>Jobs completed after k cores are lost</td><td>3 of 4 cores lost: all jobs completed (simulation)</td></tr>
<tr><td>Steady under bad power</td><td>On-die regulator and droop detector</td><td>Core voltage across supply range in SPICE</td><td>Specification only</td></tr></tbody></table></div></div></section>

<section><div class="wrap"><h2>How the styles differ</h2>
<p>A comparison of design styles, not of any product. Real products mix and match these, so treat the middle columns as typical tendencies.</p>
<div class="tw"><table><thead><tr><th>Question</th><th>Classic complex-instruction style</th><th>Classic load-store style</th><th>NUL</th></tr></thead><tbody>
<tr><td>Instruction length</td><td>Variable</td><td>Mostly fixed</td><td>Fixed 32 bits</td></tr>
<tr><td>Where speed comes from</td><td>Deep speculation on large cores</td><td>Wide cores plus efficiency cores</td><td>Many simple cores plus fused instructions</td></tr>
<tr><td>Idle cores</td><td>Sleep states, controlled by the operating system</td><td>Same, often finer-grained</td><td>Hardware manager decides from a job count</td></tr>
<tr><td>Core failure</td><td>Usually fatal to the system, except in special high-reliability products</td><td>Same</td><td>Designed to continue; not yet proven</td></tr>
<tr><td>Shared memory</td><td>Coherent shared caches</td><td>Coherent shared caches</td><td>Private scratchpads and messages (planned)</td></tr></tbody></table></div></div></section>
"""
write("how-it-works", shell("How it works: NUL", "how-it-works", how))


mat = f"""
<div class="hero"><div class="wrap"><h1 style="max-width:20ch">Affordable materials, no lock-in</h1>
<p class="lede">NUL is designed so it can be built on simple, mature manufacturing processes from more than one fab, and so a chip with a failed core is still a sellable chip.</p></div></div>
<section><div class="wrap grid"><div class="c5"><h2>What an architecture can and cannot decide</h2></div>
<div class="c7"><p>The materials in a chip are set by the manufacturing process and its equipment, not by the instruction set. NUL cannot make a chip rare-earth-free on its own. It can be designed so that it works well on processes that are old, cheap and widely available, and so that it does not depend on one foundry.</p>
<div class="callout"><b>We have not verified a materials list for any specific foundry.</b> Before any real chip is made, the foundry has to give a materials declaration. Until then, treat every statement here as a design rule, not a guarantee.</div></div></div></section>
<section><div class="wrap"><h2>Where rare earths show up</h2>
<div class="tw"><table><thead><tr><th>Place</th><th>Materials reported in public sources</th></tr></thead><tbody>
<tr><td>Logic on a mature-node chip</td><td>Mostly silicon, silicon dioxide, polysilicon and metal wiring such as aluminium, copper and tungsten</td></tr>
<tr><td>Transistor tuning on advanced nodes</td><td>Hafnium-based gate stacks; some recipes use lanthanum or other rare-earth layers</td></tr>
<tr><td>Manufacturing equipment</td><td>Neodymium, praseodymium, dysprosium, terbium and samarium magnets; yttrium oxide chamber coatings; lanthanum optics; doped lasers; cerium oxide polishing slurry. <a href="https://rareearthexchanges.com/semiconductor-manufacturing-equipment/">Source</a></td></tr>
<tr><td>Board, power supply, cooling, displays</td><td>Outside the architecture</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Design rules that follow</h2>
<div class="tw"><table><thead><tr><th>Rule</th><th>Why it helps</th><th>Status</th></tr></thead><tbody>
<tr><td>Target mature planar processes first and get performance from the architecture</td><td>Many fabs, low mask cost, plain materials</td><td>{tag("P")} SKY130 in use</td></tr>
<tr><td>Keep the design free of foundry-specific cells so it moves between processes</td><td>No single supplier</td><td>{tag("S")} Same chip RTL hardened on SKY130 and on GF180MCU, design rules and layout checks clean on both</td></tr>
<tr><td>Use less silicon per job: small cores, fused instructions, no deep speculation</td><td>More chips per wafer, lower cost</td><td>{tag("S")} Area only; NUL-P1 32-bit is 36,693 µm² synthesized</td></tr>
<tr><td>Spend less power and make less heat</td><td>Cheaper power delivery, cooling and packaging</td><td>{tag("M")}</td></tr>
<tr><td>Let a die with a dead core still work</td><td>Fewer scrapped chips, lower cost per good chip</td><td>{tag("I")} Simulation; needs a boot-time core-disable path</td></tr>
<tr><td>Open interfaces and a vendor-neutral instruction set</td><td>No license fee</td><td>{tag("P")}</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Outperforming other designs</h2>
<p>We will not claim it without data. The test we will run is jobs per second, joules per job and silicon area, on the same open process, against baselines anyone can rebuild, for example our own RISC-V cores. We publish the result either way. An old process will not match the raw single-thread speed of large cores on a new one; the case for NUL is throughput per watt and per dollar, plus surviving faults.</p>
<p><a href="docs/MATERIALS_AND_AFFORDABILITY.html">Full document, including research directions and open questions</a></p></div></section>
"""
write("materials", shell("Materials and cost: NUL", "materials", mat))


res_pg = f"""
<div class="hero"><div class="wrap"><h1 style="max-width:20ch">Research</h1>
<p class="lede">NUL runs a materials track and an architecture track side by side. We are researching carbon and silicon in different combinations, ratios and structures as a route away from rare-earth-dependent materials, using public sources only.</p></div></div>
<section><div class="wrap"><h2>Carbon and silicon, in different combinations</h2>
<p>Changing the ratio and structure of carbon and silicon changes how a material conducts, how much heat it tolerates and how long it lasts. We are working through the candidates one at a time, and for each we ask the same three questions: can it make logic, can it be made with ordinary equipment, and what does it replace.</p>
<div class="tw"><table><thead><tr><th>Candidate</th><th>What public sources say</th><th>Our next step</th></tr></thead><tbody>
<tr><td>Silicon carbide (silicon and carbon, 1 to 1)</td><td>Logic ran near 500 °C for thousands of hours at NASA Glenn; circuits so far are gates, flip-flops, memory and small ring oscillators, not processors at silicon density. Interface defects and p-type contacts remain hard (<a href="https://arxiv.org/pdf/2404.03510">review</a>)</td><td>Model a minimal cell set and NUL-mini on it</td></tr>
<tr><td>Carbon nanotube transistors</td><td>A 16-bit RISC-V processor was demonstrated at MIT in 2019, and nanotube transistors were later made on 200 mm wafers at a commercial foundry. Alignment at wafer scale is unsolved (<a href="https://hst.mit.edu/news-events/carbon-nanotube-transistors-make-leap-lab-factory-floor">MIT</a>)</td><td>Find a public compact model and characterize cells</td></tr>
<tr><td>Silicon-germanium with a little carbon</td><td>Ratios tune strain and bandgap; controlling the carbon content is hard</td><td>Literature search for process data</td></tr>
<tr><td>Diamond and graphene</td><td>Diamond transistors worked at 450 °C; graphene has no bandgap, so it suits wires and heat spreading better than switches</td><td>Heat-spreading study</td></tr>
<tr><td>Silicon-based polishing abrasives and ceramic parts</td><td>Silica slurries already polish many steps; ceria is preferred for shallow-trench isolation because it stops sharply on silicon nitride, and no direct substitute was named</td><td>List each rare-earth use with a candidate substitute</td></tr></tbody></table></div>
<div class="callout">Carbon and silicon materials can help with the transistor and with some equipment parts. They cannot replace magnets, and no device modeling has been done yet. Every row above is a literature finding, not our result.</div>
<p><a href="docs/research/CARBON_SILICON_MATERIALS.html">Full literature review with sources</a></p></div></section>
<section><div class="wrap"><h2>How we will test it without a factory</h2>
<div class="tw"><table><thead><tr><th>Step</th><th>Output</th><th>Status</th></tr></thead><tbody>
<tr><td>Collect public device models and their licences</td><td>A short list of usable models</td><td>Not started</td></tr>
<tr><td>Simulate inverter, NAND, NOR and flip-flop for each material</td><td>Delay and energy across voltage and temperature</td><td>Not started</td></tr>
<tr><td>Build timing libraries and run NUL-mini through synthesis and timing</td><td>Modeled clock speed and energy per instruction against the SKY130 result</td><td>Not started</td></tr>
<tr><td>Compare operating temperature and its effect on cooling and packaging</td><td>A durability table</td><td>Not started</td></tr>
<tr><td>One page per rare-earth use with substitute, evidence and who could test it</td><td>Substitution list</td><td>Started in the review</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Architecture track</h2>
<p>Power, heat, fault tolerance and scheduling work is in the <a href="deep-dives.html">deep dives</a>. Latest entries: thermal avoidance and a sleep hold time in the power manager, a GF180 run of the chip, and the pipelined core regression in clock speed.</p>
<h2 style="margin-top:40px">Help the research</h2>
<p>Papers, datasets, device models and lab contacts are the most useful thing you can send. <a href="contribute.html">See how to contribute</a>.</p></div></section>"""
write("research", shell("Research: NUL", "research", res_pg))

dd = f"""
<div class="hero"><div class="wrap"><h1 style="max-width:20ch">Deep dives</h1><p class="lede">The detailed pages: how each part works, what it costs, how it was tested and what is missing.</p></div></div>
<section><div class="wrap"><div class="tw"><table><thead><tr><th>Page</th><th>What it covers</th><th>Evidence</th></tr></thead><tbody>
<tr><td><a href="docs/architecture/deep/PIPELINE_DEEP_DIVE.html">NUL-P1 pipeline</a></td><td>Stages, hazards, forwarding, branch predictor, timing history from −2.87 to −0.94 to −1.72 ns, area split, next step</td><td>{tag("V")}{tag("S")}</td></tr>
<tr><td><a href="docs/architecture/deep/POWER_MANAGER_DEEP_DIVE.html">Power manager (NUL-PHM)</a></td><td>Ports, per-core state machine, who gets power, sleep hold time, hot cores, mutants caught</td><td>{tag("I")}</td></tr>
<tr><td><a href="docs/architecture/deep/FAULT_MODEL.html">Fault model</a></td><td>Twelve kinds of fault, how each is detected and handled, and which are not covered</td><td>{tag("I")}{tag("P")}</td></tr>
<tr><td><a href="docs/architecture/deep/SCHEDULING_AND_CONTENTION.html">Scheduling and contention</a></td><td>Work queue, job re-run, private scratchpads, how to measure core struggling</td><td>{tag("I")}{tag("P")}</td></tr>
<tr><td><a href="assembler.html">The NUL assembler</a></td><td>Macros, shortcuts, hardware loops, optimizer and energy report</td><td>{tag("I")}
<tr><td><a href="docs/architecture/deep/INSTRUCTION_REFERENCE.html">Instruction reference</a></td><td>Every NUL-ISA v0.1 instruction by group</td><td>{tag("P")}{tag("I")}</td></tr>
<tr><td><a href="docs/research/CARBON_SILICON_MATERIALS.html">Carbon and silicon materials</a></td><td>Literature review with sources, candidates and a modeling plan</td><td>Sourced</td></tr>
<tr><td><a href="docs/MATERIALS_AND_AFFORDABILITY.html">Materials and affordability</a></td><td>What decides a chip's materials and the design rules that follow</td><td>{tag("P")}</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Numbers from the latest simulations</h2>
<div class="tw"><table><thead><tr><th>Test</th><th>Result</th></tr></thead><tbody>
<tr><td>All cores healthy</td><td>6 of 6 jobs correct in 91 cycles</td></tr>
<tr><td>A hot core is flagged</td><td>It gets no job; 6 of 6 correct in 114 cycles</td></tr>
<tr><td>Leader flagged hot</td><td>It stays on but gets no job; 6 of 6 correct in 114 cycles</td></tr>
<tr><td>Brief demand dips, no hold time</td><td>Second core powers up 4 times</td></tr>
<tr><td>Brief demand dips, 8 cycle hold time</td><td>Second core powers up once</td></tr></tbody></table></div>
<p style="font-size:15px;color:var(--mut)">Simulation only. The hold time costs a few extra powered cycles (328 to 336 core-cycles in the normal cluster run).</p></div></section>"""
write("deep-dives", shell("Deep dives: NUL", "deep-dives", dd))

ISS="https://github.com/DoguparthiAakash/Nul_Arch/issues/new?template="
con = f"""
<div class="hero"><div class="wrap"><h1 style="max-width:20ch">Contribute</h1><p class="lede">NUL is open and the research needs more people than one. Pick the kind of help you can give.</p></div></div>
<section><div class="wrap"><h2>Choose how to help</h2>
<div class="tw"><table><thead><tr><th>You have</th><th>What to do</th></tr></thead><tbody>
<tr><td>A paper, dataset, device model or lab contact</td><td><a class="btn" href="{ISS}research.yml">Share research</a></td></tr>
<tr><td>An idea for the architecture or instruction set</td><td><a class="btn" href="{ISS}proposal.yml">Propose a change</a></td></tr>
<tr><td>A wrong claim, broken test or error on this site</td><td><a class="btn alt" href="{ISS}bug.yml">Report it</a></td></tr>
<tr><td>Time, skills, equipment or contacts</td><td><a class="btn alt" href="{ISS}help.yml">Offer help</a></td></tr></tbody></table></div>
<p>These open on GitHub. You need a free GitHub account.</p></div></section>
<section><div class="wrap"><h2>Where help is needed most</h2>
<div class="tw"><table><thead><tr><th>Area</th><th>Task</th><th>Skills</th></tr></thead><tbody>
<tr><td>Materials</td><td>Find public compact models for silicon carbide and carbon nanotube transistors; check their licences</td><td>Literature search, device physics</td></tr>
<tr><td>Materials</td><td>List each rare-earth use in chip making with a candidate substitute and evidence</td><td>Materials science</td></tr>
<tr><td>Analog</td><td>Design and simulate the on-die voltage regulator and droop detector</td><td>Analog circuits, SPICE</td></tr>
<tr><td>Pipeline</td><td>Split the execute stage of NUL-P1 and recover clock speed</td><td>Verilog, timing</td></tr>
<tr><td>Verification</td><td>Gate-level and formal checks for NUL-P1; hang and corruption tests for the cluster</td><td>Verification</td></tr>
<tr><td>Fault tolerance</td><td>Parity or ECC for the scratchpad; duplicate power manager</td><td>Digital design</td></tr>
<tr><td>Tools</td><td>A NUL-ISA assembler binary format and a compiler back end</td><td>Compilers</td></tr>
<tr><td>Docs and site</td><td>Improve pages, add diagrams, translate</td><td>Writing, design</td></tr></tbody></table></div></div></section>
<section><div class="wrap"><h2>Ground rules</h2>
<p>Every claim carries an evidence label. We compare only against our own baselines or open designs anyone can rebuild, not against named products. Add a test that fails when your change is broken. Use public sources and open tools only; do not send confidential or leaked material. If an earlier statement was wrong, fix it and record the correction.</p>
<p><a href="docs/CONTRIBUTING.html">Full contributing guide</a> and <a href="docs/GETTING_STARTED.html">getting started</a>.</p></div></section>"""
write("contribute", shell("Contribute: NUL", "contribute", con))

# ---------------------------------------------------------------- docs (rendered markdown)
srcs = sorted(x for x in (repo/"docs").rglob("*.md") if x.relative_to(repo/"docs").parts[0] != "reference")   # the reference manual is built by refbuild.py
def title_of(txt, fallback):
    m = re.search(r"^#\s+(.+)$", txt, re.M); return m.group(1).strip() if m else fallback
def fix_links(html, rel):
    def sub(m):
        h = m.group(1)
        if re.match(r"(https?:|mailto:|#|/)", h): return m.group(0)
        path, _, frag = h.partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname("docs/"+rel), path))
        if target.startswith(".."): return m.group(0)
        if target.startswith("docs/") and path.endswith(".md"):
            return f'href="{pre_of(rel)}{target}"'.replace(".md", ".html") + ("" if not frag else "")
        if target.startswith("docs/") and re.search(r"\.(png|jpg|svg)$", path):
            return f'href="{REPO}/blob/main/{target}"'
        return f'href="{REPO}/blob/main/{target}"'
    return re.sub(r'href="([^"]+)"', sub, html)
def pre_of(rel): return "../"*(rel.count("/")+1)
index_items = []
for s in srcs:
    rel = str(s.relative_to(repo/"docs")); txt = s.read_text(encoding="utf-8", errors="replace")
    t = title_of(txt, rel); html = markdown.markdown(txt, extensions=["tables","fenced_code","toc"])
    html = html.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    html = re.sub(r'src="(?:\.\./)*images/([^"]+)"', lambda m: 'src="'+pre_of(rel)+'assets/img/'+m.group(1)+'"', html)
    html = fix_links(html, rel)
    body = f'<section><div class="wrap" style="max-width:860px"><p style="font-size:14px"><a href="{pre_of(rel)}docs/index.html">All documents</a></p>{html}</div></section>'
    write("docs/"+rel[:-3], shell(t+": NUL docs", "docs/"+rel[:-3], body)); index_items.append((rel, t))
SECTIONS = [
 ("Start here", [("GETTING_STARTED.md","Run the checks, write a program, get the layout"),("FAQ.md","Short answers to common questions"),("GLOSSARY.md","Terms used across the documents"),("VERIFICATION.md","What has been checked, with evidence labels")]),
 ("Deep dives", [("architecture/deep/PIPELINE_DEEP_DIVE.md","Pipeline: stages, hazards, timing"),("architecture/deep/POWER_MANAGER_DEEP_DIVE.md","Power manager ports, states and policy"),("architecture/deep/FAULT_MODEL.md","What can fail and what NUL does"),("architecture/deep/SCHEDULING_AND_CONTENTION.md","Work queue, scratchpads, measurements"),("architecture/deep/INSTRUCTION_REFERENCE.md","Every instruction")]),
 ("Research", [("research/README.md","Research programme and log"),("research/CARBON_SILICON_MATERIALS.md","Carbon and silicon literature review")]),
 ("Architecture", [("architecture/NUL_HOW_IT_WORKS.md","Power, execution, heat and performance in one place"),("architecture/NUL_RESILIENCE_POWER.md","Power manager, leader election, fault handling, regulator"),("architecture/POWER_ARCHITECTURE.md","Energy architecture (NUL-EPM)"),("architecture/NUL_SOC.md","NXS-1 full system-on-chip plan"),("architecture/NUL_ISA.md","NUL-ISA v0.1 reference"),("architecture/NUL_ASSEMBLER.md","NULASM assembler reference"),("architecture/NUL_Q.md","NUL-Q: classical support for quantum computing"),("architecture/NUL_QEMU.md","Running NUL images: emu, nul-qemu, a QEMU target"),("architecture/NUL_HM.md","NUL-HM: the hybrid machine (every instruction style on one machine)"),("architecture/NUL_ZMM.md","Zmm: multi-register load and store (first CISC-style extension)"),("architecture/NUL_ZP.md","Zp: packed 8-bit lanes (SIMD-style extension)"),("architecture/NUL_NXS2.md","NXS-2: reference floorplan and matrix-engine interface"),("architecture/NUL_COHERENCE.md","Cluster coherence: MESI model for four NUL-P1 cores"),("architecture/NUL_ZA.md","Za: atomic compare-and-swap, add and swap"),("architecture/NUL_OBJECT.md","Object files and the linker (nuld)"),("architecture/NUL_NXS3.md","NXS-3: unified-memory multi-die family (M-series-inspired)"),("architecture/NUL_OBJECTIVES.md","NUL-N1 objectives"),
    ("architecture/NUL_SCORECARD.md","NUL-N1 scorecard"),
    ("architecture/NUL_ASIC.md","Task-specific engines"),
    ("architecture/NUL_UNIX_OS.md","NUL-Linux and NUL-BSD kernels"),
    ("architecture/NUL_NXD1.md","NXD-1 full chip"),
    ("architecture/NUL_ROADMAP_M5.md","Roadmap toward high-end CPU and GPU class"),
    ("architecture/NUL_ABI.md","NUL ABI v0.1: types, registers, calls, frames"),("architecture/NUL_PACKAGING.md","Packaging plan: from nupkg to a distribution package manager"),("architecture/NUL_PRIV.md","NUL-PRIV: modes, traps and a timer"),("architecture/NUL_LINUX_PORT.md","Plan: Linux on NUL-ISA"),("architecture/NUL_HYBRID_PLAN.md","NUL as a hybrid: what each ancestor contributes"),("architecture/ARCH_SURVEY.md","What NUL takes from other architectures"),("architecture/ABI_AND_MEMORY_MAP.md","Registers, calling convention, memory map"),("architecture/CHIP_MAP.md","How to read the layout"),("architecture/NXD0_PROTOTYPE.md","The NXD-0 prototype chip"),("NUL_X_SPEC.md","NUL-X family specification")]),
 ("Specifications", [("specifications/ISA_SPEC.md","Instruction set"),("specifications/MEMORY_SPEC.md","Memory"),("specifications/POWER_SPEC.md","Power"),("specifications/INTERFACE_SPEC.md","Interfaces"),("specifications/VERIFICATION_REQUIREMENTS.md","Verification requirements"),("specifications/NUL_XE_SPEC.md","NUL-XE class extension")]),
 ("Programming", [("PROGRAMMERS_GUIDE.md","Registers, syntax, running code"),("NUL_ISA_V0.md","Earlier NUL ISA, version 0"),("NUL_ISA_V1.md","Earlier NUL ISA, version 1"),("QEMU_NUL_BRINGUP.md","Plan for a QEMU target")]),
 ("Hardware flow and results", [("FLOW.md","Simulate, synthesize, place and route, check, GDSII"),("GDS_LEDGER.md","Published layouts and rollback"),("PHYSICAL_DESIGN.md","Physical design notes"),("architecture/GHZ_ROADMAP.md","Path to higher clocks"),("INDUSTRY_GAP.md","Open tools against commercial flows")]),
 ("Project", [("MATERIALS_AND_AFFORDABILITY.md","Materials, cost and fab independence"),("ROADMAP.md","Roadmap"),("DECISIONS.md","Decisions made"),("UPDATES.md","Dated update log"),("CONTRIBUTING.md","How to contribute"),("REFERENCES_AND_TRADEMARKS.md","Naming and comparison policy"),("STATUS.md","Older status page (outdated)"),("TODO.md","Open items")]),
]
d = dict(index_items); used = {"index.md"}
secs = ""
for name, items in SECTIONS:
    rows = ""
    for f, desc in items:
        if f in d: rows += f'<li><a href="/docs/{f[:-3]}.html">{d[f]}</a><br><span style="color:var(--mut);font-size:15px">{desc}</span></li>'; used.add(f)
    secs += f'<section><div class="wrap"><h2>{name}</h2><ul class="pagelist">{rows}</ul></div></section>'
rest = "".join(f'<li><a href="/docs/{r[:-3]}.html">{t}</a></li>' for r,t in index_items if r not in used)
docs_index = f'<div class="hero"><div class="wrap"><h1>Documentation</h1><p class="lede">The full specification set, written as the project goes. Every page carries evidence labels where a claim is made.</p><p style="margin-top:16px"><a class="btn" href="/reference.html">Open the reference manual (HTML and PDF)</a></p></div></div>{secs}<section><div class="wrap"><h2>Reports, layer views and other pages</h2><ul class="pagelist">{rest}</ul></div></section>'
write("docs/index", shell("Documentation: NUL", "docs/index", docs_index))
print("built", len(index_items), "doc pages + 7 site pages ->", pub)

# ---------------------------------------------------------------- reference manual (web + PDF)
import sys as _sys
_sys.path.insert(0, str(here))
import refbuild
_n = refbuild.build(shell, write, pub, repo, REPO, make_pdf="--no-pdf" not in _sys.argv)
print("reference documents:", _n)
