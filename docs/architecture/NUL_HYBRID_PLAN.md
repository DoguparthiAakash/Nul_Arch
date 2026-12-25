# NUL as a hybrid: what each ancestor contributes, and where it lands

Status: **Specified** (plan). It extends `ARCH_SURVEY.md`, which lists the ideas; this page says where each idea goes in NUL, how far along it is, and what the next step is.

## What "hybrid" means here

Some Linux distributions mix parts of Linux and BSD. NUL does the same at the design level: it takes ideas from many architectures and rebuilds them as NUL's own parts. It does **not** mean running their software. A NUL core does not execute x86, ARM or RISC-V code, and a GPU or quantum program does not run on it. The instruction set stays NUL-ISA, RISC style, with its own encoding (`DECISIONS.md`, 2026-12-25).

Rule from the survey: an idea becomes an instruction or block only with measured evidence (instruction mining, simulator, RTL, co-simulation). Until then it stays in this table.

Status labels: **Implemented** (in simulators and RTL, tested), **Specified** (written, not built), **Planned**, **Not adopted**.

## Map

| Ancestor | What NUL takes | NUL part | Status | Next step |
|---|---|---|---|---|
| ARM (AArch64) | Fixed width, load-store, conditional select, post-increment, load/store pairs | NUL-ISA core set, `csel`, indexed addressing | Implemented (core set); pairs Planned | Mine load/store-pair frequency in compiled code |
| RISC (MIPS, SPARC lessons) | Simple pipeline, no delay slots, no register windows | NUL-N1 single-cycle, NUL-P1 5-stage | Implemented | Pipelined NUL-N1 |
| RISC-V | Small base plus optional extensions | NUL's extension scheme (Zlp, Zdiv, Zbi, Zpriv) | Implemented (scheme only; not its encoding) | Keep extension numbering stable in the ABI |
| x86 | Rich addressing cuts instruction count | Indexed addressing | Implemented | None |
| DSP | Zero-overhead loops, saturating arithmetic, dot products | Zlp hardware loops, `sdot4` | Implemented; saturating ops Planned | Mine saturating patterns |
| 6502, AVR, small MCUs | Few gates, memory-mapped I/O, deterministic timing | NUL-mini, NXD-0, memory-mapped console | Implemented | None (NUL-mini frozen) |
| ARC, Xtensa | Configurable instruction set per product | Extensions chosen per chip; mined pairs | Specified | Extension profile table in the ABI |
| Privileged architectures (ARM, RISC-V, x86) | Modes, traps, timer, system call, paging | NUL-PRIV | Level 1 Implemented; level 2 paging in simulators only | Paging RTL and TLB |
| GPU | Many small cores fed from a work queue | NUL-CLUSTER | Specified, simulated | Multicore NUL-N1 cluster model |
| AI accelerators | Reuse each operand; low-precision integer math | `sdot4`, planned matrix tile | `sdot4` Implemented; tile Planned | Prove an instruction-count benefit on a small network first |
| Dataflow, spatial chips | Remove caches, move data in tiles | Dataflow notes | Specified | None until a memory system exists |
| DPU, SmartNIC | Small cores near the data | NXS-1 SoC plan | Specified | Not started |
| FPGA | Prototype cores before silicon | NUL-N1 on an FPGA board | Planned | Pick a board, synthesize NUL-N1 |
| Neuromorphic | Event-driven, sparse work saves energy | Not part of NUL-ISA | Not adopted | Revisit with a measured sparse workload |
| Quantum processors | Different physics | NUL-Q (classical support), NUL-IM (annealing-style engine) | Specified; simulator built; NUL-IM not started | NUL-IM bit-exact model and test |

## Order of work

1. **Software ecosystem** (the user's priority): ELF, linker, LLVM back end, musl, kernel port. Without it nothing above is usable.
2. **Hardware of the core**: pipelined NUL-N1, paging RTL, atomics (compare-and-swap), synthesis, FPGA.
3. **Accelerators**, one at a time, each with the measurement that justifies it.

## Correction to an older document

`HYBRID_ISA.md` (2026-12-02) describes NUL-X as a ratified RISC-V RV64 environment plus a descriptor interface for engines. That was written before the decision that NUL keeps its own ISA. Its second half (the descriptor and queue interface for heterogeneous engines, NUL-XE) still applies as an idea; its RISC-V control-environment half is **superseded** by NUL-ISA.
