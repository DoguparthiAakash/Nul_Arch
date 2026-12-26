# NUL-HM: the hybrid machine

Status: **Modeled** (a reference model in `tools/nulhm.py`; nothing here is in RTL yet). The real core is still NUL-N1; NUL-HM is where we try each instruction style on one machine and keep only what pays.

## The idea

Most processors pick one instruction style. NUL-HM lets one instruction stream mix styles. Every 32-bit word carries a 3-bit tag (bits 31:29) that says how the rest of the word is read:

| Tag | Style | What a word is |
|---|---|---|
| 0 | RISC | register-register and load-store operations (the NUL-ISA idea) |
| 1 | STACK | operate on an operand stack; no register fields |
| 2 | ACC | operate on one accumulator |
| 3 | OISC | one instruction, `subleq` (subtract and branch if not above zero) |
| 4 | VLIW | two small operations in one word |
| 5 | SIMD | four 8-bit lanes inside a register, including a dot product |
| 6 | TTA | one data move; arithmetic happens by moving data into a unit's port |
| 7 | ENGINE | start a systolic matrix unit (4x4 modeled) |

All styles share one register file, one memory and one program counter, so a program can set up in RISC, compute a dot product in SIMD, scale on the stack and store in RISC, in the same stream (the `HYBRID` row below does exactly that).

NUL-ISA (the 75-instruction set that NUL-N1 runs) is separate and unchanged. The tag encoding above is a model: joining it to NUL-N1 would use an escape opcode, and CISC-style instructions (Zmm) live inside NUL-ISA rather than behind a tag.

## All the styles you listed, and where each one lands

| Style | In NUL | Status |
|---|---|---|
| RISC | NUL-ISA base; tag 0 | Implemented (NUL-N1) |
| CISC | NUL-ISA extensions: Zmm `ldm`/`stm` now, more from `NUL_HYBRID_PLAN.md` | Implemented (Zmm) |
| VLIW | tag 4; a real version needs a bundle prefix because 32 bits hold only small slots | Modeled |
| EPIC | predication exists as `csel`; explicit-parallelism bundles are the VLIW work | Partly implemented |
| MISC | covered by the STACK tag (few instructions, no register fields) | Modeled |
| OISC | tag 3 | Modeled; not for speed |
| ZISC | trained pattern-matching units with no instruction stream; would be a separate engine like ENGINE | Not started |
| NISC | datapath generated from the program; belongs with FPGA and CGRA flows | Not started |
| EDGE | blocks of instructions that pass results to each other directly; related to dataflow | Not started |
| TTA | tag 6 | Modeled |
| Stack-based | tag 1 | Modeled |
| Accumulator-based | tag 2 | Modeled |
| Dataflow | an engine whose operations fire when their inputs arrive | Not started |
| SIMD / vector | tag 5; NUL-ISA already has `sdot4` | Modeled; `sdot4` Implemented |
| SIMT | GPU-style many threads on one instruction stream; NUL-CLUSTER direction | Not started |
| CGRA | grid of simple units wired per task, with FPGA | Not started |
| Systolic array | tag 7; matrix unit | Modeled |

"Not started" means no model yet. Each gets built only when a workload shows what it would save.

## Results of the model

`python3 tools/nulhm.py` runs one task (dot product of two 8-element vectors, result checked against Python) in each style, then a 4x4 matrix multiply:

| Style | Code words | Words run | Cycles | Note |
|---|---|---|---|---|
| RISC loop | 15 | 71 | 71 | the baseline, not unrolled |
| STACK, unrolled | 52 | 52 | 52 | no register fields, but every value moves through the stack |
| ACC + RISC loop | 17 | 87 | 87 | an accumulator did not help here |
| VLIW 2-slot + RISC | 16 | 43 | 43 | unrolled by two, so not a like-for-like loop comparison |
| SIMD 4x int8 + RISC | 12 | 12 | 12 | uses packed bytes, a different data layout from the rows above |
| TTA moves + RISC | 76 | 76 | 76 | many moves per operation |
| OISC (9 - 5 only) | 6 | 6 | 6 | a multiply would need a loop of subtractions |
| HYBRID (4 tags in one program) | 19 | 19 | 19 | SIMD + STACK + ACC + RISC words, result checked |
| scalar 4x4 matmul (RISC loops) | 36 | 1266 | 1266 | |
| systolic engine word | 5 | 5 | 14 | latency 3n-2 for n = 4, modeled |

What to take from it, and what not:

- **Modeled, not measured.** One word is one cycle, memory is free, and the systolic latency is a formula. There is no area, clock or power in these numbers.
- **The rows are not equal tests.** The loops differ in unrolling and data layout; the notes say where. They show what each style is good at, not a ranking.
- **SIMD and the engine win on their kind of work** (small integers in bulk, matrices). STACK, ACC, TTA and OISC do not win on speed here; their value is code without register fields, simpler hardware or an easy compiler target, which this model does not measure.

## What this means for real hardware

Every tag needs its own decoder, its own verification and compiler support. A chip that decodes all eight would be bigger and slower to design than one that picks. So NUL-HM is used as a menu, with **profiles**:

- **Core profile** (NUL-N1 today): RISC base, CISC-style extensions (Zmm), `sdot4`.
- **Compute profile** (candidate): the core profile plus a packed-SIMD set and the systolic engine, for AI and matrix work.
- **Research profile**: the other tags, for simulation and teaching, not for silicon, until a measurement says otherwise.

## Next steps

1. Turn `sdot4` into a small packed-SIMD extension in NUL-ISA, measured on a tiny neural-network layer.
2. Specify the engine interface (descriptor in memory, start word, done flag) and model a 4x4 and 8x8 array.
3. Pick one of VLIW-bundle, dataflow or SIMT to model next, from the `NUL_HYBRID_PLAN.md` queue.
