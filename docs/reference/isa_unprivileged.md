# NUL-ISA Volume 1: Unprivileged Architecture

This volume defines what a program can see and do in user code: registers, memory access, the instruction formats, the instruction set and the rules every implementation follows. It is the base of the NUL architecture. Privileged features (traps, protection, power control) are in [Volume 2](NUL-ISA-Privileged-Architecture.html). Every instruction has its own entry in the [Instruction Reference](NUL-ISA-Instruction-Reference.html).

**Status:** Ratified, version 0.1, except hardware loops (extension Zlp, Unratified). Ratified here means approved by the NUL project owner with the conformance suite passing; it is not approval by any outside standards body. See [Specification Process](NUL-Specification-Process.html).

## 1. Programmer-visible state

| State | Definition |
|---|---|
| Registers | 32 general registers `r0` to `r31`, each 32 bits. `r0` reads as zero and ignores writes. |
| Program counter | 32 bits, separate from the registers, always a multiple of 4. |
| Memory | Byte-addressed, little-endian, 32-bit address space. |
| Flags | None. Comparisons produce a register value or a branch decision. |
| Hardware loop state | Two slots (extension Zlp only). Each holds a remaining count and an end address. |

Calling-convention names (`lr` = r30, `sp` = r31 and so on) belong to the [ABI](NUL-ABI-and-Memory-Map.html), not to the hardware, except that `bl` and `blr` write `r30`.

## 2. Execution model

**R-U-01.** Instructions appear to execute one at a time in program order. An implementation may overlap, reorder or speculate internally only if no program can observe it.

**R-U-02.** An instruction that faults leaves registers, memory and the program counter as they were before it, except where the entry says otherwise.

**R-U-03.** `r0` always reads as zero. A write to `r0` has no effect and raises no fault.

**R-U-04.** Arithmetic wraps modulo 2^32. There are no overflow flags or traps.

## 3. Formats

All instructions are 32 bits with a 6-bit opcode in bits 31 to 26.

![NUL-ISA instruction formats](diagrams/formats.svg)

| Format | Fields | Used by |
|---|---|---|
| R | op, rd, rs1, rs2, st[10:9], sh[8:4], fn[3:0] | add, sub, and, or, xor, andn, orn, slt, sltu, mul |
| R (variable shift) | op, rd, rs1, rs2, fn[1:0] | lslv, lsrv, asrv, rorv |
| R4 | op, rd, rs1, rs2, rc[10:6], fn[5:0] | csel, madd, sdot4 |
| U | op, rd, rs1, fn[3:0] | clz, ctz, popcnt, bswap, sextb, sexth |
| BF | op, rd, rs1, width-1[9:5], lsb[4:0] | ubfx, sbfx |
| I | op, rd, rs1, imm16 | immediates, loads, stores, post-increment |
| X | op, rd, rs1, rs2, sh[8:4] | lwx, swx |
| B | op, rA[25:21], rB[20:16], off16 | beq, bne, blt, bge, bltu, bgeu |
| CB | op, rs[25:21], off16 | cbz, cbnz, loop0, loop1 |
| J | op, off26 | b, bl |
| JR | op, rs[20:16] | jr, blr |

In stores the `rd` field holds the register to be stored. The `st` field of the R format selects the shift applied to `rs2`: 0 lsl, 1 lsr, 2 asr, 3 ror.

## 4. Opcode map

| Opcode | Instructions |
|---|---|
| 0x00 | add sub and or xor andn orn slt sltu mul (fn 0 to 9) |
| 0x01 | lslv lsrv asrv rorv |
| 0x02 | csel madd sdot4 |
| 0x03 | clz ctz popcnt bswap sextb sexth |
| 0x04, 0x05 | ubfx, sbfx |
| 0x08 to 0x0D | addi slti sltiu andi ori xori |
| 0x0E | movhi |
| 0x10 to 0x14 | lw lh lhu lb lbu |
| 0x15 to 0x17 | sw sh sb |
| 0x18, 0x19 | lwx, swx |
| 0x1A, 0x1B | lwp, swp |
| 0x20 to 0x25 | beq bne blt bge bltu bgeu |
| 0x26, 0x27 | cbz, cbnz |
| 0x28, 0x29 | b, bl |
| 0x2A, 0x2B | jr, blr |
| 0x2C, 0x2D | loop0, loop1 (Unratified, extension Zlp) |
| 0x3F | hlt (simulation stop) |

**R-U-05.** All other opcodes, and unused function values, are reserved. Executing a reserved encoding is an illegal instruction. In the reference simulator it stops the run; what hardware does is defined in Volume 2.

## 5. Memory

**R-U-06.** Accesses are naturally aligned: a word address is a multiple of 4, a halfword address a multiple of 2. A misaligned access is reserved.

**R-U-07.** Instruction fetch addresses are multiples of 4.

**R-U-08.** Code is not self-modifying in version 0.1. A store into the program area is reserved. A later version will define an instruction-fence operation.

**R-U-09.** Memory ordering across more than one core is not defined in version 0.1 (Unratified, see [Memory System](NUL-Memory-System-and-Caches.html)).

## 6. Instruction groups

| Group | Instructions | Why it exists |
|---|---|---|
| Arithmetic with shifted operand | add sub and or xor andn orn slt sltu mul | A shift and an add is one instruction, which removes many two-instruction sequences. |
| Variable shifts and rotates | lslv lsrv asrv rorv | Shift by a register amount. |
| Select and multiply-accumulate | csel madd sdot4 | Removes short unpredictable branches; four 8-bit multiply-adds in one instruction for small neural networks. |
| Bit operations | clz ctz popcnt bswap sextb sexth ubfx sbfx | Bit and field work in one step. |
| Immediate | addi slti sltiu andi ori xori movhi | 16-bit constants; `movhi` and `ori` build 32-bit ones. |
| Memory | lw lh lhu lb lbu sw sh sb lwx swx lwp swp | Scaled-index and post-increment access remove address arithmetic from loops. |
| Control | beq bne blt bge bltu bgeu cbz cbnz b bl jr blr | Compare-and-branch with no flags register. |
| Hardware loops (Zlp) | loop0 loop1 | Repeat a block with no counter or branch instruction. |

## 7. Design rationale

- **Fixed 32-bit width** keeps decode small and fast. Code density is traded for decode energy; a compressed form is deferred until compiler data exists.
- **No flags register** removes a hidden dependency that every compare and branch would otherwise share.
- **Shifted second operand, scaled index and post-increment** are chosen because address and shift arithmetic dominate inner loops.
- **Explicit dot product** gives small neural-network kernels a four-fold reduction in instruction count (measured on the reference simulator, not on hardware).

## 8. Conformance

An implementation conforms to this volume when it produces the same registers, memory and instruction results as the reference simulator `isa/nulisa.py` for every program in the conformance suite, and raises or stops on every reserved case. See [Conformance and Test Suite](NUL-Conformance-and-Test-Suite.html).

## 9. Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-18 | First definition: 57 instructions. |
| 0.1 | 2026-12-20 | Loop instructions added as the Unratified extension Zlp. Base set marked Ratified. |
