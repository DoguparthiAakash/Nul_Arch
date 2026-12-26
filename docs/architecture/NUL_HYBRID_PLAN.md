# NUL as a hybrid: what each ancestor contributes, and where it lands

Status: **Specified** (plan). It extends `ARCH_SURVEY.md`, which lists the ideas; this page says where each idea goes in NUL, how far along it is, and what the next step is.

## What "hybrid" means here

Some Linux distributions mix parts of Linux and BSD. NUL does the same at the design level: it takes ideas from many architectures and rebuilds them as NUL's own parts. It does **not** mean running their software. A NUL core does not execute x86, ARM or RISC-V code, and a GPU or quantum program does not run on it. The instruction set stays NUL-ISA, RISC style, with its own encoding (`DECISIONS.md`, 2026-12-25).

Rule from the survey: an idea becomes an instruction or block only with measured evidence (instruction mining, simulator, RTL, co-simulation). Until then it stays in this table.

Status labels: **Implemented** (in simulators and RTL, tested), **Specified** (written, not built), **Planned**, **Not adopted**.

NUL-HM (`NUL_HM.md`) is the model that puts every instruction style you listed (RISC, CISC, VLIW, EPIC, MISC, OISC, ZISC, NISC, EDGE, TTA, stack, accumulator, dataflow, SIMD, SIMT, CGRA, systolic) on one machine and says which are modeled, implemented or not started.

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

## RISC with CISC-style instructions (decided 2026-12-25)

The project owner wants NUL to mix methods: a RISC core plus CISC-style complex instructions, and ideas from other families. This has precedent: x86 chips run simple internal operations behind complex instructions, and ARM added multi-register load and store and compressed code to a RISC base.

How NUL does it: the base stays RISC (fixed 32-bit, load-store, simple decode). Complex operations are added as **extensions**, each one a single instruction that the hardware runs as several steps (micro-operations or a small sequencer). Each needs measured evidence first, like every other instruction.

| Candidate (CISC style) | Replaces | Evidence so far | Status |
|---|---|---|---|
| `stm` / `ldm` / `pushm` / `popm` (save and restore several registers) | 30 stores or loads per context switch and in function prologues | The kernel spent about 110 instructions per task switch, about 60% of all instructions at a 150-instruction slice | **Implemented** (`NUL_ZMM.md`): kernel -31% instructions, -23% code, -7% cycles (modeled) |
| Memory-operand ALU (`add rd, [rs+off]`) | load then add | Not measured | Planned: mine pairs with `tools/mine_pairs.js` |
| Block copy and fill (`memcpy`/`memset` style, repeat) | loops over `lw`/`sw` | Not measured | Planned |
| Call and return that use the stack (`call`, `ret` with push of the return address) | `bl` plus manual saves | Not measured | Planned |
| String compare and search | byte loops | Not measured | Planned |
| Variable-length compressed encoding (16-bit forms) | code size | Not measured; breaks the fixed-width decode | Not adopted for now |

Costs to watch, from the architectures that went this way: multi-step instructions complicate interrupts (a trap must be able to stop in the middle and restart), they make the pipeline harder, and each one adds work to the compiler and the ABI. Interrupt restart rules go in `NUL_PRIV.md` before the first one is built.

## Candidate queue, ranked by what the measurements say

`node tools/mine_pairs.js` counts which instruction follows which in compiled programs. Top pairs at the full optimization level: `sw -> sw` and `lw -> lw` (7.3% each; register saves, now Zmm), `mov -> bl` (argument setup), `addi -> mov`, `bl -> addi`, `lw -> addi` and `addi -> sw` (stack adjust beside saves; Zmm's `!` form covers some), `li -> bge` (Zbi covers it when enabled). Next candidates to build, each only after its own measurement: a call that sets up argument registers (`mov -> bl`), memory-operand ALU, block copy and fill, saturating arithmetic (DSP), atomic compare-and-swap (ARM, x86; needed for Linux), checked arithmetic that traps on overflow (MIPS, Lisp machines). Ideas from architectures that never reached wide use (tagged memory, capability pointers, register windows, belt-style operand queues) stay in `ARCH_SURVEY.md` until a workload shows a gain.

## Order of work

1. **Software ecosystem** (the user's priority): ELF, linker, LLVM back end, musl, kernel port. Without it nothing above is usable.
2. **Hardware of the core**: pipelined NUL-N1, paging RTL, atomics (compare-and-swap), synthesis, FPGA.
3. **Accelerators**, one at a time, each with the measurement that justifies it.

## Correction to an older document

`HYBRID_ISA.md` (2026-12-02) describes NUL-X as a ratified RISC-V RV64 environment plus a descriptor interface for engines. That was written before the decision that NUL keeps its own ISA. Its second half (the descriptor and queue interface for heterogeneous engines, NUL-XE) still applies as an idea; its RISC-V control-environment half is **superseded** by NUL-ISA.
