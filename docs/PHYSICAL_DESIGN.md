# NUL physical design plan

Updated 2026-12-02.

Related: [Commercial-class NUL SoC scoping study](COMMERCIAL_SOC_SCOPING.md) and
[NUL-X architecture specification](NUL_X_SPEC.md). This document describes the
recommended open-source de-risking path; it is not an advanced-node product
plan.

## Status

NUL V1 is RTL plus software simulation. There is no synthesis report, gate-level
netlist, placed-and-routed database, GDSII, package, or fabricated chip yet.
This document defines the first physical-design milestone and separates it from
an commercial-class product program.

## What a commercial-class SoC actually requires

Commercial vendors ship high-volume SoCs on advanced process nodes with custom CPU/GPU/NPU
blocks, custom standard-cell libraries and SRAMs, high-speed PHYs, advanced
packaging, product validation, operating-system support, and very large
engineering and manufacturing budgets. That is not a realistic next step for a
single small RTL core.

A credible first step is different: build a small, manufacturable NUL test chip
with open-source tools and an open PDK. That proves the flow end to end:

```
RTL → synthesis → floorplan → placement → CTS → routing
    → DRC/LVS → GDSII → shuttle fabrication → package → board bring-up
```

The recommended de-risking target is a test chip, not a phone-class SoC.

## Recommended de-risking target: NUL-mini on SKY130

| Item | Choice |
| --- | --- |
| PDK | SkyWater SKY130, open PDK |
| Standard cells | `sky130_fd_sc_hd`, 1.8 V nominal |
| Process | 130 nm |
| Initial clock | 25 MHz target; 50 MHz only as a stretch goal |
| Core | NUL Hybrid V1 (`nul_core_v1`) |
| On-chip memory | Small SRAM/ROM, roughly 2-8 KiB total |
| External I/O | Clock, reset, UART or 8-bit GPIO, test pins |
| Pad ring | SKY130 I/O cells with ESD and power pads |
| EDA | Yosys, OpenROAD/ORFS, KLayout, Magic, Netgen |
| Signoff | DRC, LVS, antenna, IR-drop, static timing, gate-level simulation |

SKY130 is chosen because it is open, documented, and supported by the
open-source flow. It is not an advanced node and will not produce an
commercial-class frequency, density, or energy result. It is the correct vehicle
for proving that NUL can become a physical chip.

## Deliverables

### P0: Core synthesis baseline

- Add a synthesizable top wrapper for `nul_core_v1`.
- Remove simulation-only constructs from the chip top: no `initial` blocks,
  no `$readmemh`, no testbench memory arrays.
- Add a real clock/reset contract and a memory interface wrapper.
- Synthesize the core with SKY130 and publish:
  - cell area,
  - combinational and sequential cell counts,
  - worst setup/hold slack,
  - estimated clock frequency,
  - estimated leakage and dynamic power,
  - critical-path report.

This is the first honest PPA data point. It is not a fabricated-chip result.

### P1: NUL-mini test SoC RTL

Create `nul_chip_top.v` containing:

- `nul_core_v1`,
- on-chip instruction memory or ROM,
- on-chip data SRAM,
- a synchronous memory wrapper respecting the core's ready/valid contract,
- reset synchronization,
- UART or GPIO for test output and `tohost`,
- pad wrappers and a pinout table.

The 16 KiB flat-RAM simulation model cannot be synthesized as a chip memory.
It would become an excessive flip-flop array. A small SRAM/ROM pair or an
external-memory bridge is required.

### P2: Place and route

- Floorplan the core, memories, and pads.
- Build power distribution and check IR drop.
- Place and optimize; insert clock tree; route.
- Run antenna checks and repair.
- Run DRC and LVS to clean.
- Produce GDSII, DEF, SPEF, SDF, and timing/power reports.
- Run gate-level and post-layout simulation against the NUL ISA tests.

### P3: Fabrication and bring-up

- Select a shuttle or MPW service that accepts SKY130 GDSII.
- Generate the package and evaluation-board design.
- Add a clock source, reset circuit, UART header, power supplies, and test points.
- Bring up the board with a minimal NUL program that writes a known value to
  UART or GPIO.
- Only then run larger software tests on silicon.

## Required RTL changes

The current simulation SoC is intentionally simple and is not chip-ready.

1. **Clock and reset:** use one clock domain and a synchronized external reset.
   Do not rely on simulation-only reset behavior.
2. **Memory:** replace the flat 16 KiB arrays with SRAM/ROM macros or a
   synchronous external-memory bridge. Add wait-state support and verify that
   request fields remain stable while `ready` is low.
3. **Boot image:** provide a ROM initialization path or a UART loader. Do not
   synthesize `$readmemh` from a host file path.
4. **Pads:** add I/O cells, ESD protection, power pads, and a pinout.
5. **DFT:** define a minimal test mode. Full scan insertion is optional for the
   first shuttle but should be planned before volume manufacturing.
6. **Clocking and power:** add clock gating only where it can be verified;
   do not create derived gated clocks in the core RTL.
7. **Electrical checks:** add assertions and post-layout checks for reset,
   memory handshakes, and bus stability.

## Verification gates

A physical layout is not "done" when it produces a GDSII. Each gate must pass:

- RTL lint and functional regression,
- synthesis with no unresolved black boxes,
- static timing at the chosen clock,
- clock-domain and reset-domain checks,
- DRC clean,
- LVS clean,
- antenna clean,
- IR-drop within the pad/power budget,
- gate-level simulation with annotated delays,
- post-layout simulation of the directed NUL tests,
- package and board continuity checks.

## Risks

- **Memory is the main architectural risk.** The current 16 KiB flat memory is
  a simulation convenience. SRAM macros, ROM generation, and wait states need
  real integration work.
- **The core is not yet a chip top.** It needs pads, reset, clocking, memory,
  and a boot path.
- **Open-source PPA is modest.** SKY130 will not demonstrate advanced-node
  competitiveness.
- **Tapeout cost and schedule vary by shuttle.** Fabrication is a separate
  funded milestone, not a local build step.
- **No analog/PHY work exists.** High-speed I/O, PLLs, DDR, and SerDes are not
  in scope for NUL-mini.
- **commercial-class development is a product program.** It requires commercial
  PDKs, EDA licenses, IP agreements, custom libraries, packaging, validation,
  software, and a large team.

## Immediate next actions

1. Install and validate the open-source flow: Yosys, OpenROAD/ORFS, SKY130,
   KLayout, Magic, and Netgen.
2. Synthesize `nul_core_v1` as a core-only block and record area, timing, and
   estimated power.
3. Create `nul_chip_top.v` with a small SRAM/ROM memory subsystem and a UART or
   GPIO test interface.
4. Run a minimal pad-ring and floorplan experiment before committing to a full
   test-chip layout.
5. Revisit a commercial advanced-node path only after the open-source test chip
   has a clean GDSII and measured silicon results.

## Evidence limits

No area, frequency, power, thermal, yield, or reliability claim exists for NUL
until synthesis, place-and-route, signoff, fabrication, and measurement are
complete. Simulation cycle counts from the current RTL testbench are not
physical-design evidence.
