# References, trademarks and comparison policy

NUL / NUL-X is an independent, clean-sheet design. It is not affiliated with,
endorsed by, or derived from any other company's CPU, SoC or accelerator.

## Rules for this repository

1. **No comparative performance, price or efficiency claims against named
   products** (for example "N times faster than <vendor chip>"). Nothing here is
   measured silicon, and unmeasured numbers must not be set against another
   company's measured ones. See DR-22 and the evidence labels in `docs/UPDATES.md`.
2. **No copied implementation.** Designs come from public textbooks, papers and
   open standards (RISC-V, TAGE and similar published techniques). We do not
   use proprietary documents, leaked material, or reverse-engineered
   microarchitecture of commercial parts.
3. **Third-party names** (companies, products, tools) appear only where needed,
   for example a tool in `full_cpu_design_tools_list.md` or a licence notice, and
   are the property of their owners. Product names are never used as names for
   NUL blocks.
4. **Open standards are fine to cite**, such as RISC-V, and open PDKs and tools
   (SKY130, OpenLane, Yosys) under their own licences.

## What was changed on 2026-12-17

- Removed "vs Apple / NVIDIA / AMD" comparison sections, ratios ("8x", "30x
  cheaper") and benchmark-score claims from `Nul_Cpu/` docs, simulator output
  and dashboards. The numbers they relied on were simulator targets.
- Renamed `docs/APPLE_CLASS_SCOPING.md` to `COMMERCIAL_SOC_SCOPING.md` and
  replaced "Apple-class" with "commercial-class" across the docs.
- Removed vendor names from RTL comments that implied matching a vendor's
  design (for example "Matches ... class predictors").
- The ARM/x86 columns in `Nul_Cpu/PROJECT_OVERVIEW.md` became generic ISA
  categories.
- The dashboard label "GLACIER M1" was renamed to "GLACIER XT" because "M1" is
  another company's product name.
- The `baselines/` archive was not edited; it is a historical copy.

## Not legal advice

This is a good-faith cleanup, not a legal review. Before any public launch,
product name, or fabrication, have a lawyer check names, licences (including
vendored third-party code under `Nul_Cpu/rtl/physical_design/`) and claims.
