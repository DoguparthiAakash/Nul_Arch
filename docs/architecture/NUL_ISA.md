# NUL-ISA v0.1 (draft, Specified + Implemented in simulation)

A clean-sheet 32-bit fixed-width load/store ISA with its own encoding. It is **not** RISC-V and **not**
ARM compatible; it borrows only well-known public ideas (load/store, fixed width, no flags register,
shifted second operand, scaled-index and post-increment addressing, compare-and-branch-on-zero, conditional select,
bit-count ops, 8-bit dot product). Encodings are ours. Owner direction (2026-12-18): own the ISA the way
commercial vendors tailor theirs, instead of using RISC-V as is.

Evidence: assembler, encoder/decoder and reference simulator (`isa/nulisa.py`) run 6 programs whose results
match an independent Python oracle and QEMU (via translation to RV32). No RTL yet. No performance claim.

## State and registers
32 GPRs r0..r31, 32 bits, r0 reads zero (writes ignored). Convention: r30 = lr, r31 = sp. PC separate.
No flags. Little-endian, byte-addressed. Misaligned or unmapped access is reserved (simulator traps).

## Formats (bit 31 .. bit 0)
| Fmt | Layout |
|---|---|
| R  | op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0] |
| R4 | op rd rs1 rs2 rc[10:6] fn[5:0] |
| I  | op rd rs1 imm16[15:0] (stores: rd = source) |
| B  | op rsA[25:21] rsB[20:16] off16 (word offset from the branch) |
| J  | op imm26 (word offset) |
The second operand of R-type ALU ops is `rs2` shifted by `sh` (type st: lsl, lsr, asr, ror), so shift+add is one instruction.

## Instructions (v0.1)
- ALU (op 0x00, shifted rs2): add sub and or xor andn orn slt sltu mul. Variable shifts (0x01): lslv lsrv asrv rorv.
- R4 (0x02): `csel rd,a,b,c` (c!=0 ? a : b), `madd rd,a,b,c` (c + a*b), `sdot4 rd,a,b,c` (c + sum of 4 signed int8 products).
- Unary (0x03): clz ctz popcnt bswap sextb sexth. Bit-field (0x04/05): ubfx sbfx rd,rs,lsb,width.
- Immediate (0x08-0x0E): addi slti sltiu (sign-extended imm16), andi ori xori (zero-extended), movhi (imm16<<16). `li` = addi or movhi+ori.
- Memory: lw lh lhu lb lbu, sw sh sb `[rs1, #imm16]`; `lwx/swx [rs1, rs2, lsl n]`; post-increment `lwp/swp rd,[rs1],#imm` (rd != rs1).
- Control: beq bne blt bge bltu bgeu (16-bit word offset), cbz cbnz, b, bl (lr = pc+4), jr, blr, `ret` = jr lr, hlt (simulation stop).
- Pseudo: nop mov li ret.

## Evidence (`python3 isa/cosim.py`)
All 6 programs (fib, bsort, dot, bits, matmul, calls) pass: ISS == Python oracle == QEMU (rv32 virt + Zbb, translated by
`isa/nul2rv.py`) on RAM and registers r1..r23, r29, r31. A deliberately broken `sdot4` is caught. Not compared: lr/code
addresses and translator scratch r24..r28, because translation changes code addresses.

## Honest instruction-count comparison (`python3 isa/compare_counts.py`)
Hand-written NUL assembly vs clang -O2 (loop unrolling off) RV32IM+Zbb, dynamic instructions, same algorithms:
fib 125 vs 125, bsort 2622 vs 1531, matmul 788 vs 748, **dot 190 vs 735** (sdot4). So v0.1 only wins where a
dedicated op fits (int8 dot product); on scalar integer loops it is not better than RV32IM+Zbb, partly because my
hand-written code is not optimized (bsort always runs csel + two stores, the compiler branches). Instruction count is
not performance: no CPI, frequency or energy is measured.

## Not done / next
1. RTL core for NUL-ISA (decode + datapath), then synthesis and gate/formal checks like NUL-mini.
2. Compiler backend (LLVM) so real code is measured, not hand assembly.
3. Interrupts/traps/CSRs, privilege, MMU, atomics, floating point, vector/tensor ops beyond sdot4.
4. Decide encodings for 16-bit compressed forms (code density) only after compiler data exists.


## Update 2026-12-20: hardware loops and the assembler
Two instructions were added: `loop0` and `loop1` (zero-overhead hardware loops; opcodes 0x2C and 0x2D, branch-style encoding with the end label as the target). The assembler `isa/nulasm.py` adds constants, macros, data sections, shortcuts, an optimizer, a disassembler and a relative-energy report. See `docs/architecture/NUL_ASSEMBLER.md`. Simulator and assembler only; no RTL yet.
