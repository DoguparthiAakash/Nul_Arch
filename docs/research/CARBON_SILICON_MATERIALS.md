# Carbon and silicon combinations: literature review (v0.1)

Owner direction: research combinations of carbon and silicon, at different ratios and structures, as a way to reduce dependence on
rare-earth materials. This page records what public sources say. We have **not** run any device modeling yet.

## 1. Frame the question correctly
Rare earths appear in different places, and each place needs a different substitute:
| Where | Example uses | Public source |
|---|---|---|
| Equipment magnets | Neodymium, praseodymium, dysprosium, terbium, samarium magnets in wafer stages and robots | [Rare Earth Exchanges](https://rareearthexchanges.com/semiconductor-manufacturing-equipment/) |
| Chamber coatings and optics | Yttria coatings, lanthanum optics, doped YAG lasers | same |
| Polishing | Ceria (cerium oxide) slurry for shallow-trench-isolation oxide | [SemiconductorX](https://semiconductorx.com/semiconductor-cmp-slurries.html) |
| The transistor itself | Mature nodes: mostly silicon, oxide, poly, metals. Advanced nodes: hafnium stacks, some recipes use rare-earth layers | not confirmed for any foundry |
Carbon-silicon materials are a candidate for the **device** row (new channel materials) and a few **equipment** substitutions. They are not a
substitute for magnets.

## 2. What the sources say
**Silicon carbide (SiC) and other wide-bandgap logic.** A review of materials for high-temperature digital electronics
([arXiv 2404.03510](https://arxiv.org/pdf/2404.03510)) reports:
- Silicon has a practical limit near 250 C and an absolute limit near 400 C.
- SiC JFET logic from NASA Glenn is the most mature: stable near 500 C for thousands of hours, and a year-long 500 C run of an upscaled IC.
- SiC MOSFET circuits ran over 100 hours at 470 C. Known problems: interface traps and p-type contacts.
- Circuits demonstrated include gates, flip-flops, ring oscillators and SRAM, not full processors at silicon density.
- Packaging, solders and polymers often set the real temperature limit. Non-volatile memory is the main gap.
Reading for NUL: SiC suits **harsh-environment, high-temperature, durable** parts. This fits the "durability over comfort" goal, but
SiC logic is far less dense and fast than silicon CMOS.

**Carbon nanotube transistors (CNFET).**
- MIT built a 16-bit RISC-V processor from carbon nanotube transistors in 2019 ([IEEE Spectrum](https://spectrum.ieee.org/modern-microprocessor-built-using-carbon-nanotubes),
  [Nature paper](https://fisherp.mit.edu/wp-content/uploads/2020/05/s41586-019-1493-8.pdf)).
- MIT later made CNFETs on 200 mm wafers in commercial facilities (Analog Devices and SkyWater), cutting nanotube deposition from 48 hours to
  150 seconds ([MIT](https://hst.mit.edu/news-events/carbon-nanotube-transistors-make-leap-lab-factory-floor)). Alignment of nanotubes at wafer scale is unsolved,
  and the article gives no yield figure. SkyWater is the foundry behind the SKY130 kit we use, which makes this the most relevant lead.
- A press report describes a Chinese carbon-nanotube gate-all-around transistor claim ([Tom's Hardware](https://www.tomshardware.com/tech-industry/chinese-scientists-claim-carbon-nanotube-transistor-breakthrough-ai-performance-boosts-from-gate-all-around-design));
  we have not read the primary paper.

**Graphene and diamond.** Graphene has no bandgap, so it is poor as a logic switch; it is better as a conductor or heat spreader. Diamond JFETs
reached 450 C with high on/off ratio in the review above; cost and doping remain obstacles. (Sourced from the review; not checked.)

**Substitutes for rare-earth equipment materials (not carbon-silicon).**
- Magnets: hard ferrite is the most mature non-rare-earth magnet but has roughly a tenth of the strength of NdFeB; iron nitride, MnAlGa and
  tetrataenite are earlier-stage; magnet-free induction motors are mature but larger ([Physics World](https://physicsworld.com/a/powering-the-green-economy-the-quest-for-magnets-without-rare-earths/)).
- Polishing: colloidal and fumed **silica** already polish many oxide and metal steps. Ceria is the abrasive of choice for shallow-trench
  isolation because it polishes oxide quickly and stops sharply on silicon nitride; the source names no direct substitute there ([SemiconductorX](https://semiconductorx.com/semiconductor-cmp-slurries.html)).
  Diamond is used to lap SiC wafers.

## 3. Candidate combinations and what to ask of each
| Candidate | Role | Why consider | Main unknown |
|---|---|---|---|
| SiC logic cores | Durable, hot-environment parts | Proven high-temperature operation | Density, speed, p-type devices |
| CNFET logic | Low-power logic | Demonstrated processor; foundry-compatible steps | Alignment, purity, yield |
| Silicon with carbon-containing films (SiC ceramics, coatings, diamond-like carbon) | Equipment parts and heat spreading | Reduce yttria or similar use in chambers | Whether performance matches; we found no source |
| Silica slurry in place of ceria | Polishing | Silicon-based, already common | Shallow-trench-isolation selectivity |
| Ratio tuning (SiGe with small carbon) | Strain and bandgap tuning | Tunable properties | Controlling carbon content and defects |

## 4. Plan (what we can do without a fab)
1. **Collect public compact models** for SiC MOSFET/JFET and CNFET (for example the Stanford virtual-source CNFET model) and record their licences.
2. **Characterise a minimal cell set** (inverter, NAND, NOR, flip-flop) in ngspice for each material, across voltage and temperature.
3. **Turn the results into timing libraries** and push NUL-mini through synthesis and static timing. Output: modeled clock speed and energy per
   instruction for each material against the SKY130 result. Label: Modeled.
4. **Durability study**: compare temperature range and what it does to cooling and packaging cost.
5. **Equipment substitution list**: one page per rare-earth use with the candidate substitute, evidence and who could test it.
None of this is done yet. Step 1 needs public models; contributions are welcome.

## 5. Open questions
- Which foundry material declarations are public for mature nodes?
- Is there a public CNFET standard-cell library?
- What is the cheapest route to a physical test: a shuttle run, a university lab, or a modeled result only?
- Which silica or other abrasive recipes have been reported for shallow-trench isolation?
