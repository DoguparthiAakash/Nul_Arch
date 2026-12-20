# NUL-ISA v0.1 instruction reference

32-bit fixed-width instructions. 32 registers: r0 reads zero, r30 = lr, r31 = sp. Assembler language, shortcuts and tools: `docs/architecture/NUL_ASSEMBLER.md`. Source of truth: `isa/nulisa.py` (assembler,
encoder, simulator). Operand notation: `rd` destination, `rs1`, `rs2` sources, `rc` condition or accumulator register.

## Arithmetic and logic (register form, second operand can be shifted)
| Mnemonic | Meaning |
|---|---|
| `add sub and or xor` | rd = rs1 op (rs2 shifted by lsl, lsr, asr or ror and an amount) |
| `andn orn` | and / or with the second operand inverted |
| `slt sltu` | rd = 1 if rs1 < second operand (signed / unsigned), else 0 |
| `mul` | low 32 bits of the product |
| `lslv lsrv asrv rorv` | shift or rotate rs1 by the low 5 bits of rs2 |
| `csel rd, a, b, rc` | rd = a if rc is not zero, else b |
| `madd rd, a, b, rc` | rd = rc + a times b |
| `sdot4 rd, a, b, rc` | rd = rc + sum of four signed 8-bit products of the bytes of a and b |
| `clz ctz popcnt` | count leading zeros, trailing zeros, ones |
| `bswap sextb sexth` | byte swap; sign-extend byte or halfword |
| `ubfx sbfx` | extract an unsigned or signed bit field |
## Immediates
| Mnemonic | Meaning |
|---|---|
| `addi slti sltiu` | add or compare with a signed immediate |
| `andi ori xori` | logic with an immediate |
| `movhi rd, imm` | rd = imm shifted left 16 (pair with `ori` to build a 32-bit constant) |
| `li rd, imm32` | pseudo-op expanding to `movhi` and `ori` as needed |
## Memory
| Mnemonic | Meaning |
|---|---|
| `lw lh lhu lb lbu` | load word, halfword, byte (signed or unsigned) from rs1 plus offset |
| `sw sh sb` | store word, halfword, byte |
| `lwx rd, [rs1, rs2, sh]` | load word from rs1 plus (rs2 shifted left by sh): array index in one instruction |
| `swx` | store form of `lwx` |
| `lwp rd, [rs1], imm` | load word, then rs1 = rs1 + imm |
| `swp` | store form of `lwp` |
Misaligned or out-of-range accesses are reserved in v0.1 (the simulator raises an error).
## Control flow
| Mnemonic | Meaning |
|---|---|
| `beq bne blt bge bltu bgeu rs1, rs2, label` | compare and branch |
| `cbz cbnz rs, label` | branch if zero or not zero |
| `b label` / `bl label` | jump / jump and set lr |
| `jr rs` / `blr rs` | jump to register / jump to register and set lr |
| `ret` | pseudo-op for `jr lr` |
| `loop0 rs, end` / `loop1 rs, end` | zero-overhead hardware loop: run the code up to `end` rs times (loop1 is the inner loop); see `NUL_ASSEMBLER.md` |
| `hlt` | stop the simulator |
| `nop mov` | pseudo-ops |
## Not in v0.1
Floating point, atomics, interrupts and traps, system registers, privilege levels, vector instructions. See `docs/architecture/ABI_AND_MEMORY_MAP.md`.
