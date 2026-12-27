# NXS-3: a unified-memory, multi-die family (inspired by Apple's M-series ideas)

Status: **Specified** (architecture) and **Modeled** (`tools/nulnxs3.py`). No RTL for any block except the NUL-N1 core's instruction set; nothing synthesized; no speed, power or area figure is claimed. Clock rates and array sizes below are **assumed inputs**, not results.

## What this borrows, and what it does not

Apple's M-series designs are proprietary. This page uses only what Apple has said publicly, and takes ideas, not implementations. Public facts used (from Apple's announcements for the [M5 Pro and M5 Max](https://www.apple.com/newsroom/2026/03/apple-debuts-m5-pro-and-m5-max-to-supercharge-the-most-demanding-pro-workflows/) and the [M5 Ultra](https://www.macrumors.com/2026/08/25/apple-debuts-m5-ultra/)): two CPU core classes in one chip (6 "super" plus 12 performance cores), a GPU with a neural accelerator in every GPU core, a 16-core Neural Engine, one pool of unified memory shared by everything (up to 307 GB/s and 614 GB/s on the Pro and Max, up to 1.2 TB/s and 512 GB on the Ultra), media engines, and two or four dies joined by a die-to-die interconnect so that they act as one processor.

| Idea (public) | NXS-3 version | Why it is worth having |
|---|---|---|
| Unified memory, no copies between CPU, GPU, neural engine | One physical address space and one coherent fabric (NUL-XB) for every agent; accelerators use the descriptor interface from [NXS-2](NUL_NXS2.md) on shared virtual addresses | No staging copies; large models fit in the same memory the CPU uses |
| Two CPU classes | NUL-S1 (super: wide, for single-thread speed, planned), NUL-P1 (performance), NUL-E1 (efficiency, from the NUL-mini lineage) sharing an L2 per class | Background work stays on the small cores; heat and battery follow |
| Matrix hardware inside each GPU core | NUL-G core = vector lanes + a matrix tile (the same engine interface and int8 `matmul` as NUL-T) | One programming model for graphics and AI work |
| Separate neural engine | NUL-U neural cores (systolic MAC arrays + local SRAM) | Lowest energy per operation for fixed-pattern AI |
| Fused dies | NUL-FUSE: a coherent die-to-die link; two dies (NXS-3D) or four (NXS-3Q) with one memory map | Scale from one die without a new design |
| Per-port I/O controllers, secure enclave, media engines | Same split: one controller per port, NUL-SE enclave, video blocks per die | Isolation and predictable throughput |

Not borrowed: any Apple instruction set, microarchitecture, circuit, layout or name. NUL-ISA is its own RISC-style ISA with hybrid extensions, and the cores here are NUL cores.

## The die and the family

One die: 2 NUL-S1, 4 NUL-P1, 4 NUL-E1; 10 NUL-G cores; 8 NUL-U cores; 16 LPDDR5X channels of 16 bits (256-bit); 16 MiB of system level cache; media engine; secure enclave; display and I/O controllers. These counts are design targets chosen for the model, not benchmarks of anything.

![NXS-3D: two fused dies](images/nxs3_fused.svg)

| Tier | Dies | S/P/E cores | GPU cores | Neural cores | Memory bus | Peak memory bandwidth* | SLC |
|---|---|---|---|---|---|---|---|
| NXS-3 | 1 | 2/4/4 | 10 | 8 | 256-bit | 273 GB/s | 16 MiB |
| NXS-3D | 2 | 4/8/8 | 20 | 16 | 512-bit | 546 GB/s | 32 MiB |
| NXS-3Q | 4 | 8/16/16 | 40 | 32 | 1024-bit | 1,092 GB/s | 64 MiB |

\* bus width / 8 x transfer rate, assuming LPDDR5X-8533 (8,533 MT/s). Apple's published bandwidths (307, 614 and about 1,200 GB/s) work out to the same bus widths at 9,600 MT/s, which shows the arithmetic; whether NUL ever reaches those rates depends on memory parts and PHY IP we do not have.

## Memory interleave (checked)

Memory traffic is spread over every channel of every die in 64-byte lines, so no single channel or die becomes the limit. The mapping is a pure function of the address (all dies agree without talking): the line number is split into `log2(channels)`-bit fields and XORed together; the result picks die and channel. `tools/nulnxs3.py` checks balance on sequential, random and power-of-two-stride streams (128 bytes up to 1 MiB) on all three tiers, and also runs a plain-modulo control, which is **15x off** for a 1 KiB stride, so the test can fail. A first version of the hash (XOR of shifted copies) failed this check at strides of 128, 256 and 4096 bytes and was replaced; that is the reason the check exists.

With uniform interleave across D dies, a fraction (D-1)/D of a die's accesses go to another die. At full memory load the link must carry, per direction per die, 137 GB/s (two dies) and 205 GB/s (four dies); the target is 1.5x that. Apple states an inter-die bandwidth above 4.4 TB/s for its four-die part; the NUL numbers are a modeled requirement, and delivering them needs advanced packaging that is not part of this project yet.

## Roofline note (assumed inputs)

With assumed 16x16 int8 arrays at 1 GHz, one die's neural cores peak at about 4.1 TOPS and have 273 GB/s of memory behind them: about 0.07 bytes per operation. A matrix multiply must reuse each byte about 15 times to be compute-bound; that is the argument for the local SRAM and the SLC. These are formulas, not measurements.

## Coherence and ordering

The cluster protocol is MESI ([coherence model](NUL_COHERENCE.md)). Across dies a directory in the SLC slices tracks sharers (modeled size: one bit per CPU cluster plus state, about 14 bits per 64-byte line on four dies). The split-transaction states, the memory-ordering rules (needed before multi-core Linux; `cas`/`amo` exist already, see [Za](NUL_ZA.md)) and accelerator coherence are **not done**.

## Order of work

1. Split-transaction coherence model with a directory and two dies.
2. NUL-E1: a small core derived from the frozen NUL-mini RTL, in the NUL-ISA subset (the only part of this family that could be synthesized soon).
3. NUL-S1 / NUL-P1 microarchitecture study (decode width, out-of-order window) with the cycle model in the simulator.
4. NUL-G and NUL-U engines in RTL behind the existing descriptor interface.
5. FPGA prototype of one NUL-E1 + memory controller; only then any speed or power statement.
