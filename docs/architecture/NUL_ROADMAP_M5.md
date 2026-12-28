# Roadmap: from NXD-1 toward high-end CPU and GPU class, at low power

**Goal set by the project owner:** a chip that performs as powerfully as Apple's newest M-series CPU and an Nvidia-class GPU, with very low heat and power.
**Status: a goal, not a result. Nothing here is a claim that it has been or will be reached.**

## Where NXD-1 stands (Implemented, tool-reported, SKY130 at 40 ns)
One in-order core, one instruction per clock, no pipeline, no caches, about 20-30 MHz, about 0.25 mm² of cells. The GPU side does not exist yet (only the Zp packed int8 instructions).

## Why the gap cannot be closed by RTL work alone
Modern flagship chips combine four things we do not have and cannot get from open tools:
1. **Process:** a leading-edge node (a few nm, billions of transistors, GHz clocks). Our open flow targets SKY130 (130 nm): roughly 100x slower gates and far larger area. Even a perfect design cannot reach GHz there.
2. **Micro-architecture:** deep out-of-order cores with wide issue, large caches, branch prediction, prefetch. We have a single-issue core.
3. **Memory system:** unified high-bandwidth memory, coherent caches, big last-level cache.
4. **Years of silicon tuning:** measured on real chips by large teams. We cannot measure anything without fabricated silicon.

What we **can** do honestly: build the architecture and RTL step by step, measure with open tools on a fixed node, and compare **designs against our own earlier designs**, plus architecture-level ratios (instructions per cycle, energy per instruction at equal node) that do not depend on the process. A claim of "as powerful as M5/Nvidia" stays out of the docs until it is shown by equal-conditions measurement on real hardware; that needs fabrication and a licensed process, which is outside this repository today.

## Stages (each has a metric and evidence label; none is Verified until measured)

| Stage | Build | Metric to report | Today |
|---|---|---|---|
| S1 | Fix NXD-1 timing: pipeline/split the 32x32 multiplier and dot product, antenna repair, RAM macro | slow-corner slack >= 0 at 40 ns, 0 antenna nets | -5.1 ns, 169 nets |
| S2 | 5-stage pipeline with bypass, branch predictor, I/D caches | IPC on the NULCC benchmark set (ISS-independent RTL counters) | 1.0 CPI-bound by design, no caches |
| S3 | Dual-issue (superscalar) in-order, then out-of-order window | IPC, area, energy per instruction vs S2 at the same node | not started |
| S4 | NUL-CLUSTER: big/little cores with the PHM power manager, per-core power gating | perf per watt vs a single core, same workload | PHM + cluster RTL exist, tested at model level |
| S5 | NUL-G: many-lane SIMT/vector engine for graphics and AI (int8/fp16 MACs, tensor tile), shared memory, DMA | MACs per cycle, MACs per joule (tool estimate) | not started (Zp int8 only) |
| S6 | Coherent fabric + memory controller model, unified memory | bandwidth per watt in simulation | not started |
| S7 | Power features: clock gating everywhere, DVFS table, retention gating, thermal sensors in the PHM loop | measured-in-simulation energy at fixed work | clock enable in PHM only |
| S8 | Tape-out path: a real PDK shuttle (e.g. open 130 nm or 180 nm) for a small test chip | silicon measurement | not possible here yet |

## Low power and heat: the levers we will use, in order of payoff
Race-to-idle with power gating; clock gating by default; narrow datapaths for AI (int8/fp16) instead of fp32; fewer data movements (DMA, scratchpad, tensor tiles) because moving data costs more energy than computing it; heterogeneous cores matched to the load; DVFS from the thermal manager. Each lever is reported as an energy-per-task ratio against our own previous stage, not against a competitor.

## What will not be claimed
No statement that NUL equals or beats M-series or Nvidia products; no benchmark scores copied from elsewhere; no power numbers from default-activity estimates presented as measurements. Apple and Nvidia designs are proprietary; only publicly described ideas (big/little clusters, unified memory, SIMT, tensor tiles) inform ours.

Next concrete step: **S1** (the multiplier and dot-product timing path, then antenna repair), because it is measured every push by the OpenLane flow.
