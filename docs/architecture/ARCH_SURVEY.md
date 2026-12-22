# What NUL takes from other architectures

Status: **Specified** (design notes). This is a study aid written from general public knowledge of each family, not a benchmark. No comparison here claims NUL is better than anything. Where a detail matters it should be checked against the vendor's manual before it drives a decision.

## Instruction sets, general purpose

| Family | Idea worth taking | Idea to avoid | In NUL |
|---|---|---|---|
| x86, x86-64 | Rich addressing modes cut instruction count; decades of compiler knowledge | Variable length 1 to 15 bytes makes wide decode costly; legacy modes | Indexed load and store (`lwx`, `swx`); fixed 32-bit width |
| ARM, ARMv7, AArch64 | Fixed width, load-pair and store-pair, conditional select, post-increment addressing, shifted operands | Conditional execution on every instruction (ARMv7) complicates pipelines | `ldp`, `stp`, `csel`, post-increment, shifter field in the R format |
| RISC-V | Small base plus optional extensions, open and clean encoding | Compare-and-branch only against registers; no indexed addressing in the base | Extension model (Zlp, Zdiv, Zbi); immediate branches Zbi |
| Power, z/Architecture | Strong atomics and decimal arithmetic for transaction workloads | Large legacy state | Out of scope for now; atomic `swp` exists |
| SPARC | Register windows save call cost | Windows complicate context switches and interrupts | Not adopted |
| MIPS, Alpha, PA-RISC, 88000 | Clean fixed-width RISC; delay slots show what to avoid | Delay slots expose pipeline details | No delay slots |
| Itanium | Compiler-visible parallelism, predication | Hardware depended on compiler schedules that did not materialise | Not adopted |
| LoongArch, Elbrus | Own ISA with its own tool chain is feasible | Software ecosystem cost is the real price | Own compiler (NULCC) from the start |

## Embedded and small cores

| Family | Idea worth taking | In NUL |
|---|---|---|
| AVR, PIC, 8051, MSP430, 6502, Z80 | Tiny cores with few gates; memory-mapped I/O; deterministic timing | NUL-mini; memory-mapped console |
| ARC, Xtensa | Configurable instruction set per product; user-defined instructions | Extension mechanism; mined instruction pairs |
| TriCore, SuperH, ColdFire, m68k | Bit-field and compact code for control software | Bit-field `bf` instructions |
| VAX, PDP-11, PDP-8 | History of rich orthogonal instructions and why simple ones won | Fixed-width, load-store |

## GPUs

SIMT, warps and wide register files give throughput by hiding memory latency with many threads. Tile-based mobile GPUs save bandwidth. The cost is divergence and heavy memory systems. NUL has no GPU; the idea reused is the work queue with many small cores (NUL-CLUSTER).

## AI accelerators and neuromorphic

Systolic arrays (TPU style) reuse each fetched operand many times. Dataflow and spatial designs (wafer-scale, tile-based) remove the cache. Neural engines on phones favor low-precision integer math. Neuromorphic chips (event-driven, in-memory) save energy for sparse workloads. NUL's use: `sdot4` for int8, the dataflow notes in `DATAFLOW_ARCHITECTURE.md`, and a later matrix tile. No NUL accelerator exists.

## DPUs, FPGAs, DSPs

Network and storage offload cards put small cores near the data. FPGAs offer reconfigurable logic used to prototype cores before silicon. DSPs offer zero-overhead loops and saturating arithmetic. NUL's use: hardware loops (Zlp) follow the DSP idea; an FPGA run is a plausible next hardware step.

## Quantum processors

See `NUL_Q.md`. Superconducting, trapped-ion, neutral-atom and photonic machines are different physics and are not instruction-set targets for NUL. NUL-Q covers the classical side only.

## How decisions are made

Each proposed instruction must come from measured data on compiled programs (`tools/mine_pairs.js`), be put in the simulators and the RTL, and pass co-simulation. Ideas without that evidence stay in this table.
