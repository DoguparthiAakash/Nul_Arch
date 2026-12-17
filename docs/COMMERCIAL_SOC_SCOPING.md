# Commercial-class NUL SoC scoping study

Updated 2026-12-02.

## 1. Purpose

This document scopes what it would take to develop an commercial-class physical chip
program around NUL. It is a requirements and feasibility study, not a claim
that the current repository can produce an advanced-node GDSII.

The NUL-X architecture requirements are in [NUL_X_SPEC.md](NUL_X_SPEC.md). The
phased plan is in [ROADMAP.md](ROADMAP.md).

The short conclusion:

- NUL V1 can become a real manufactured test chip using an open PDK and
  open-source EDA.
- An commercial-class product SoC is a different category of program. It requires
  commercial advanced-node PDK access, a complete EDA and IP stack, a large
  engineering organization, product software, packaging, validation, and
  volume-manufacturing relationships.
- The current environment has none of the commercial advanced-node
  prerequisites. Advanced-node layout work cannot start here.

## 2. What "commercial-class" means

A commercial SoC vendor does not simply place and route a CPU core. A commercial-class product is a
complete system on a leading-edge process, usually including:

- high-performance and high-efficiency CPU cores,
- a GPU and display pipeline,
- a neural engine and media accelerators,
- a memory controller and coherent interconnect,
- storage, USB/Thunderbolt, camera, audio, and other I/O,
- security and secure boot,
- power management, thermal management, and clock/reset infrastructure,
- debug, test, reliability, and failure-analysis infrastructure,
- custom physical libraries, SRAMs, and analog/PHY blocks,
- advanced packaging,
- a compiler, operating system, drivers, frameworks, and developer tools,
- a supply chain, test program, yield ramp, and product validation organization.

The physical layout is only one deliverable in that chain. A commercial vendor's advantage is
the integration of all of these pieces at high volume, not a single routing
step.

## 3. Current NUL baseline

| Area | Current state |
| --- | --- |
| ISA | Independent NUL CISC V0; Hybrid V1 prototype |
| CPU | Single-issue, in-order, non-speculative, 8 registers |
| Pipeline | Fetch, two-entry queue, execute; no cache or branch predictor |
| Memory | Flat 16 KiB simulation RAM; no real SRAM/ROM subsystem |
| Arithmetic | Add/sub/logic/shift/compare; no multiply or divide |
| Privilege | No traps, interrupts, CSRs, MMU, or virtual memory |
| SoC | CPU plus simulation RAM and `tohost` only |
| Software | Assembler, Python ISS, limited V0 QEMU model |
| Verification | Directed smoke tests and RTL/ISS trace comparison |
| Physical | No synthesis, GDSII, pads, package, board, or silicon |
| Team/budget | Small prototype effort; no commercial EDA/PDK/fab agreements |

This is a useful architecture prototype. It is not a product SoC.

## 4. Gap analysis

| Capability | NUL V1 | commercial-class requirement |
| --- | --- | --- |
| Process | None; simulation only | Leading-edge foundry node under NDA |
| PDK | None | Qualified PDK, corners, DRC/LVS decks, EM/IR models |
| CPU microarchitecture | In-order, single issue | Wide, deeply pipelined, out-of-order execution |
| Branch handling | Fetch stops at control | Advanced prediction, speculation, recovery |
| Caches | None | Multi-level instruction/data caches, prefetchers, coherence |
| Memory | Simulation arrays | SRAM compilers, controllers, PHYs, ECC, RAS |
| Floating point | None | FP/SIMD, possibly matrix/tensor support |
| Virtual memory | None | MMU, translation, protection, virtualization |
| Interrupts/traps | Halt-only | Precise exceptions, interrupts, debug, recovery |
| SoC fabric | None | Coherent NoC/interconnect and QoS |
| Accelerators | None | GPU, NPU, ISP, media, display, crypto |
| Security | None | Secure boot, root of trust, isolation, attestation |
| Power | No PMU | DVFS, clock/power domains, thermal control |
| DFT/test | None | Scan, ATPG, BIST, debug access, failure analysis |
| Verification | Directed tests | UVM, formal, emulation, FPGA prototypes, silicon validation |
| Software | Minimal toolchain | Compiler, OS, drivers, SDK, frameworks |
| Packaging | None | Advanced package, SI/PI, thermal, reliability |
| Manufacturing | None | Foundry, masks, OSAT, test, yield ramp |

## 5. Required workstreams

### 5.1 Product and architecture

- Define the product: market, performance target, power envelope, cost, volume,
  software surface, and lifetime.
- Write a product requirements document and a chip architecture specification.
- Build performance and power models before committing RTL.
- Decide which blocks are differentiated and which are licensed IP.

### 5.2 CPU and SoC RTL

- Replace the V1 prototype core with a product-class microarchitecture.
- Add caches, MMU, interrupts, exceptions, debug, and power management.
- Add a coherent fabric and memory subsystem.
- Integrate GPU/NPU/media/security/IP blocks or license them.
- Build a boot ROM, firmware interface, and secure boot chain.

### 5.3 Verification

- Build a constrained-random UVM environment with functional coverage.
- Add formal verification for control, memory ordering, and security properties.
- Use emulation for software bring-up before silicon.
- Build FPGA prototypes for driver and OS development.
- Plan post-silicon validation, ATE test, and failure analysis.

### 5.4 Physical design

- Secure a commercial PDK and standard-cell/SRAM/IO libraries.
- Qualify the synthesis, STA, extraction, power-integrity, DRC, and LVS flows.
- Build floorplans with power delivery, clocking, signal integrity, and thermal
  constraints.
- Run multi-corner timing, EM/IR, aging, ESD, latch-up, and reliability checks.
- Complete DRC/LVS/antenna/DFM signoff and tapeout review.

### 5.5 Packaging and board

- Select package technology and substrate.
- Model SI/PI, thermal, and mechanical stress.
- Design the package ball map, board, power delivery, and test points.
- Build bring-up and compliance test fixtures.

### 5.6 Software and ecosystem

- Build a production compiler and debugger.
- Port an operating system and drivers.
- Provide SDKs, libraries, and developer documentation.
- Maintain ABI and compatibility commitments.

### 5.7 Manufacturing and operations

- Engage a foundry and obtain PDK/IP access.
- Fund mask sets, wafer starts, packaging, and test.
- Build yield ramp, screening, reliability, and supply-chain operations.
- Establish product certification and security-response processes.

## 6. Cost and organization drivers

Exact costs are vendor- and node-dependent. The main drivers are:

- commercial EDA licenses,
- advanced-node PDK access and design-rule support,
- standard-cell, SRAM, IO, PHY, and accelerator IP licenses,
- mask and wafer costs,
- packaging and test development,
- emulation and validation equipment,
- engineering headcount for several years,
- software and product organizations,
- volume manufacturing and yield ramp.

Public estimates for leading-edge mask sets and large SoC programs are in the
tens to hundreds of millions of dollars, with total product programs costing
more. Those figures vary widely and should be replaced by vendor quotes and a
funded business plan. They are not a substitute for a real program budget.

## 7. Staged path

### Stage 0: Product definition

Deliverables: product requirements, target market, performance/power envelope,
software plan, budget, schedule, and go/no-go criteria.

### Stage 1: Architecture and modeling

Deliverables: CPU/SoC architecture specification, performance model, power
model, ISA/ABI plan, IP make/buy plan, and verification plan.

### Stage 2: De-risking prototype

Recommended technical step: build a small test chip on an open PDK, such as
SKY130, with a real SRAM/ROM subsystem, pads, UART/GPIO, and a working board.
This proves RTL-to-GDSII, packaging, and bring-up without advanced-node cost.
See [PHYSICAL_DESIGN.md](PHYSICAL_DESIGN.md).

This is not an commercial-class chip. It is a way to validate the team and flow.

### Stage 3: Commercial-node test chip

After securing commercial PDK/EDA/IP access, build a limited test chip on a
mature commercial node. The purpose is to validate libraries, memories, I/O,
clocking, power, and testability before a product tapeout.

### Stage 4: Advanced-node product SoC

Only after stages 0-3 should the program attempt a leading-edge product SoC.
This requires the full organization, supply chain, and software ecosystem
described above.

### Stage 5: Product ramp

Silicon bring-up, validation, software release, certification, yield ramp, and
volume manufacturing.

## 8. Decision gates

Do not start advanced-node layout until all of these are true:

- [ ] Product requirements and target market are written.
- [ ] A funded business plan and schedule exist.
- [ ] A foundry relationship and PDK access are secured.
- [ ] Commercial EDA licenses are available.
- [ ] Standard-cell, SRAM, IO, PHY, and accelerator IP strategy is approved.
- [ ] Architecture and performance targets are modeled.
- [ ] Verification and DFT plans are approved.
- [ ] Packaging, board, and test plans are funded.
- [ ] Software and ecosystem plan is funded.
- [ ] A staffing plan and experienced physical-design team are in place.
- [ ] A de-risking test chip has passed bring-up.

If any item is missing, an advanced-node GDSII is not a credible deliverable.

## 9. What can be done in this repository now

Without commercial PDK/EDA access, the repository can still make progress on:

1. Product and architecture requirements.
2. ISA, ABI, compiler, and operating-system interface planning.
3. A more advanced CPU microarchitecture and performance model.
4. Verification infrastructure and randomized testing.
5. A small open-source SKY130 test chip to validate the physical flow.
6. FPGA prototyping and software bring-up.
7. A make/buy IP and team plan.

It cannot produce a manufacturable advanced-node layout until the commercial
prerequisites exist.

## 10. Recommended next decision

Choose one of these tracks explicitly:

- **Track A: De-risking test chip.** Build NUL-mini on SKY130 and take it through
  GDSII and board bring-up. This is executable with open tools.
- **Track B: commercial-class program scoping.** Define the product, secure partners
  and funding, and build the organization before any advanced-node layout.
- **Track C: Architecture-first research.** Improve NUL's CPU/SoC architecture
  and software stack while deferring physical design.

The current recommendation is to complete Track B's requirements and funding
case while using Track A as the technical proof point. Track B cannot start
with layout; it starts with product definition and commercial access.

## 11. Evidence limits

This is a planning document. It contains no area, frequency, power, thermal,
yield, cost, schedule, or silicon result for an commercial-class NUL SoC. Any such
claim requires a funded program, qualified PDK, commercial EDA, IP, fabrication,
and measurement.
