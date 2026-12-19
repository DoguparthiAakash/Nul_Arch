# Materials, cost and manufacturing independence

Owner direction (2026-12-19): NUL must allow processors that do not need rare earth minerals, can be made from regular, affordable
materials, and should be able to outperform existing architectures. This page says what an architecture can and cannot do about that.

## What decides the materials
The materials of a chip are decided by the **manufacturing process** (the foundry's kit and the equipment used), not by the
architecture. An instruction set or a core design is a description of logic; any process that can build standard logic can build it.
So NUL cannot make a chip rare-earth-free by itself. What NUL can do is design so that it **works well on processes that are simple,
mature and widely available**, and so that it is not locked to one fab.

## Where rare earths actually show up (public sources)
- The silicon chip itself at mature nodes is mostly silicon, silicon dioxide, polysilicon and metal wiring (aluminium or copper,
  with tungsten plugs). Gate dielectrics on very advanced nodes use hafnium-based stacks, and some process recipes use lanthanum
  or other rare-earth layers to tune transistors. We could not confirm the exact list for any particular foundry, so this needs a
  materials declaration from whoever makes the chip. Do not assume; ask.
- The **manufacturing equipment and consumables** use more of them: neodymium, praseodymium, dysprosium, terbium and samarium in
  magnets for wafer stages and robots; yttrium oxide chamber coatings; lanthanum optics and cathodes; doped YAG lasers; cerium
  oxide in polishing slurries; phosphors and scintillators in detectors
  (see [Rare Earth Exchanges on semiconductor equipment](https://rareearthexchanges.com/semiconductor-manufacturing-equipment/)).
- Packaging, boards, displays, motors and power supplies around a chip have their own materials, outside the architecture.

## What NUL does about it (design rules)
| Rule | Effect | Status |
|---|---|---|
| Target **mature planar CMOS** first (130 to 180 nm class). Performance comes from architecture, not from the newest node | no dependence on the most exotic process materials; many fabs, lower mask cost | Rule adopted; SKY130 in use |
| Keep RTL **process-independent**: no hand-instantiated foundry cells in the core, standard-cell flow only | same design runs on more than one fab | SKY130 done; GF180 check added to CI (result pending) |
| **Use less silicon per job**: small simple cores, fused instructions, no deep speculation | fewer transistors, smaller die, lower cost per chip | Measured in area only so far (NUL-P1 32-bit: 36,693 µm² synthesized) |
| **Less power, less heat** | smaller power delivery and cooling, cheaper packages and boards | Modeled |
| **Defect tolerance for yield**: a die with a dead core still works, so it can be sold instead of scrapped | lower cost per good chip, directly from the fault-tolerance design | Cluster simulation only; needs a fuse or boot-time core-disable path |
| **Open, documented interfaces** and a vendor-neutral ISA | no license fee, no single supplier | NUL-ISA v0.1 specified |
| Record a **bill of materials per release** once a real foundry kit is chosen | traceable claims instead of assumptions | To do |

## "Outperform existing architectures"
We cannot promise that, and we will not claim it without data. The honest, testable version is **performance per watt and per
dollar at a mature node**:
1. Pick a fixed job set (kernels already in `qemu/` and `isa/programs/`).
2. Measure jobs per second, joules per job and silicon area on the same open process for NUL and for open baselines we can build
   ourselves (for example our own RISC-V cores).
3. Publish results with the evidence labels. If NUL does not win on a metric, the page says so.
Raw single-thread speed on an old process will not beat large cores on a new process. The case for NUL is throughput per watt and
per dollar, plus survival of faults.

## Research directions (not commitments)
- Other open or low-cost processes: GF180MCU (180 nm) and IHP SG13G2 (130 nm). Portability run: `.github/workflows/openlane_gf180.yml`.
- Thin-film and flexible electronics (metal-oxide or organic transistors) for very low cost, low speed parts. Needs a real process
  kit; none is open.
- Carbon-based or other transistor technologies appear in research papers; they are not manufacturable by us today.
- Memory: avoid special memory materials by using standard SRAM at first.

## Open questions for the owner
1. Which real manufacturing path do we aim at first (open shuttle on SKY130, GF180 or IHP), since that fixes the actual materials?
2. Do we want a "materials declaration" step before any tapeout?

## Carbon and silicon combinations (owner idea, 2026-12-19)
The idea: mix carbon and silicon in different ratios and structures to get different speed, heat tolerance and durability, and so
replace materials that rely on rare earths. Assessment (not a decision):
| Material | What it is | Good for | Limit today |
|---|---|---|---|
| Silicon carbide (SiC) | Fixed compound of silicon and carbon, several crystal forms | Power devices; high temperature and voltage; ceramic parts that survive harsh chambers | Logic chips in SiC exist only in niche research and are far less dense and fast than silicon CMOS |
| Silicon-germanium (with a little carbon in some research) | Alloy; ratio tunes strain and bandgap | RF and speed tuning inside normal silicon processes | Germanium is not a rare earth but is itself a supply-limited element; carbon content is small and hard to control |
| Carbon nanotube transistors | Rolled sheets of carbon used as the channel | Possibly low-power logic. A 16-bit RISC-V processor with more than 14,000 nanotube transistors was demonstrated at MIT in 2019 ([IEEE Spectrum](https://spectrum.ieee.org/modern-microprocessor-built-using-carbon-nanotubes), [Nature paper](https://fisherp.mit.edu/wp-content/uploads/2020/05/s41586-019-1493-8.pdf)) | Not mass-producible: purity of semiconducting tubes, placement and variation between devices |
| Graphene | Single carbon sheet | Conductors, heat spreading | No bandgap, so it is hard to switch fully off in logic |
| Diamond | Carbon crystal | Heat spreading; wide-bandgap research | Cost, size and doping |
Key points:
1. These change the **transistor and the equipment parts**, not the instruction set. Most rare-earth use is in equipment magnets, chamber
   coatings, optics, lasers and polishing slurry, where "carbon plus silicon" helps only in some places (for example silicon carbide
   ceramic parts, or diamond or silica abrasives instead of cerium oxide). Magnets have no carbon-silicon substitute; the route there is
   different actuators or non-rare-earth magnets. Each substitution needs checking against the process it goes into.
2. Ratio and structure control (purity, defects, polytype, tube chirality) is the hard part and needs fab-grade equipment and labs.
3. NUL's job: stay **device-independent** and ready to retarget. A new material needs (a) device models in SPICE, (b) standard-cell
   characterisation into a timing library, (c) the same synthesis and layout flow. Steps (a) to (c) can be done with open tools
   and give **Modeled** estimates of speed and power per material. That is the research track we can run now, with public compact
   models and papers.
Next: collect public device models (SiC MOSFET, carbon-nanotube FET compact models), characterise a minimal cell set, and compare NUL-mini
timing and energy per instruction against the SKY130 result. Contributions of papers, data and lab contacts are welcome.
