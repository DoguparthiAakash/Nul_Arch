# NUL-ISA Instruction Reference

Every NUL-ISA v0.1 instruction, one entry each, in the style of an instruction-set reference manual: syntax, encoding, operation, notes and status. This page is generated from the instruction table in `isa/nulisa.py` by `tools/gen_isa_reference.py`; each example line is assembled with the real assembler and the opcode and function fields printed here are read back from the machine word, so the page cannot drift from the code without the generator failing.

Status of every entry is **Ratified** (frozen in version 0.1, covered by the conformance suite) except `loop0` and `loop1`, which are **Unratified** (extension Zlp).

## Conventions

- `rd`, `rs`, `rs1`, `rs2`, `rc` are register numbers 0 to 31. `r0` reads as zero and ignores writes.
- Words are 32 bits, little-endian in memory. Bit 31 is the most significant.
- `signext(x)` sign-extends, `zeroext(x)` zero-extends. Arithmetic wraps at 32 bits.
- Branch offsets count words (4 bytes) from the address of the branch instruction.
- A misaligned or unmapped data address, a store into the program area, and an unknown opcode are **reserved**: the reference simulator stops; hardware behavior is defined by the privileged architecture (Unratified).

## Arithmetic and logic (shifted second operand)

### add

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `0`

```
add rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `add r1, r2, r3, lsl 2` assembles to `0x00221820`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 + X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### sub

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `1`

```
sub rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `sub r1, r2, r3` assembles to `0x00221801`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 - X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### and

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `2`

```
and rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `and r1, r2, r3` assembles to `0x00221802`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 AND X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### or

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `3`

```
or rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `or r1, r2, r3` assembles to `0x00221803`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 OR X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### xor

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `4`

```
xor rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `xor r1, r2, r3` assembles to `0x00221804`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 XOR X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### andn

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `5`

```
andn rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `andn r1, r2, r3` assembles to `0x00221805`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 AND (NOT X)
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### orn

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `6`

```
orn rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `orn r1, r2, r3` assembles to `0x00221806`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = rs1 OR (NOT X)
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### slt

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `7`

```
slt rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `slt r1, r2, r3` assembles to `0x00221807`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = 1 if signed(rs1) < signed(X) else 0
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### sltu

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `8`

```
sltu rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `sltu r1, r2, r3` assembles to `0x00221808`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = 1 if unsigned(rs1) < unsigned(X) else 0
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

### mul

Status: **Ratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `9`

```
mul rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `mul r1, r2, r3` assembles to `0x00221809`.

Operation:

```
X = shift(rs2, type, n)   ; type is lsl, lsr, asr or ror, n is 0 to 31, default no shift
rd = low 32 bits of rs1 * X
```

The second operand is shifted first, so a shift and an add is one instruction. `r0` as the destination discards the result.

## Division (extension Zdiv, Unratified)

### udiv

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `10`

```
udiv rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `udiv r1, r2, r3` assembles to `0x0022180A`.

Operation:

```
X = shift(rs2, type, n)
rd = unsigned(rs1) / unsigned(X)
```

Dividing by zero gives 0. Single-cycle in the NUL-N1 reference RTL; a real divider would take several cycles.

### sdiv

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `11`

```
sdiv rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `sdiv r1, r2, r3` assembles to `0x0022180B`.

Operation:

```
X = shift(rs2, type, n)
rd = signed(rs1) / signed(X), rounded toward zero
```

Dividing by zero gives 0. The most negative number divided by -1 gives the most negative number. Single-cycle in the NUL-N1 reference RTL; a real divider would take several cycles.

### urem

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `12`

```
urem rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `urem r1, r2, r3` assembles to `0x0022180C`.

Operation:

```
X = shift(rs2, type, n)
rd = unsigned(rs1) - (rs1 udiv X) * X
```

Dividing by zero gives rs1, so (a udiv b) * b + (a urem b) = a always holds. Single-cycle in the NUL-N1 reference RTL; a real divider would take several cycles.

### srem

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x00`  ·  Function: `13`

```
srem rd, rs1, rs2 [, shift #n]
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `srem r1, r2, r3` assembles to `0x0022180D`.

Operation:

```
X = shift(rs2, type, n)
rd = signed(rs1) - (rs1 sdiv X) * X
```

The result has the sign of rs1, as in C. Dividing by zero gives rs1. The most negative number remainder -1 gives 0. Single-cycle in the NUL-N1 reference RTL; a real divider would take several cycles.

## Variable shifts

### lslv

Status: **Ratified**  ·  Format: R (variable shift)  ·  Opcode: `0x01`  ·  Function: `0`

```
lslv rd, rs1, rs2
```

Encoding: `op rd rs1 rs2 fn[1:0]`

Example: `lslv r1, r2, r3` assembles to `0x04221800`.

Operation:

```
rd = rs1 << (rs2 AND 31)
```

### lsrv

Status: **Ratified**  ·  Format: R (variable shift)  ·  Opcode: `0x01`  ·  Function: `1`

```
lsrv rd, rs1, rs2
```

Encoding: `op rd rs1 rs2 fn[1:0]`

Example: `lsrv r1, r2, r3` assembles to `0x04221801`.

Operation:

```
rd = rs1 >> (rs2 AND 31)   ; logical
```

### asrv

Status: **Ratified**  ·  Format: R (variable shift)  ·  Opcode: `0x01`  ·  Function: `2`

```
asrv rd, rs1, rs2
```

Encoding: `op rd rs1 rs2 fn[1:0]`

Example: `asrv r1, r2, r3` assembles to `0x04221802`.

Operation:

```
rd = signed(rs1) >> (rs2 AND 31)   ; arithmetic
```

### rorv

Status: **Ratified**  ·  Format: R (variable shift)  ·  Opcode: `0x01`  ·  Function: `3`

```
rorv rd, rs1, rs2
```

Encoding: `op rd rs1 rs2 fn[1:0]`

Example: `rorv r1, r2, r3` assembles to `0x04221803`.

Operation:

```
rd = rotate_right(rs1, rs2 AND 31)
```

## Select and multiply-accumulate

### csel

Status: **Ratified**  ·  Format: R4  ·  Opcode: `0x02`  ·  Function: `0`

```
csel rd, rs1, rs2, rc
```

Encoding: `op rd rs1 rs2 rc[10:6] fn[5:0]`

Example: `csel r1, r2, r3, r4` assembles to `0x08221900`.

Operation:

```
rd = rs1 if rc != 0 else rs2
```

Replaces a short unpredictable branch.

### madd

Status: **Ratified**  ·  Format: R4  ·  Opcode: `0x02`  ·  Function: `1`

```
madd rd, rs1, rs2, rc
```

Encoding: `op rd rs1 rs2 rc[10:6] fn[5:0]`

Example: `madd r1, r2, r3, r4` assembles to `0x08221901`.

Operation:

```
rd = rc + low 32 bits of (rs1 * rs2)
```

### sdot4

Status: **Ratified**  ·  Format: R4  ·  Opcode: `0x02`  ·  Function: `2`

```
sdot4 rd, rs1, rs2, rc
```

Encoding: `op rd rs1 rs2 rc[10:6] fn[5:0]`

Example: `sdot4 r1, r2, r3, r4` assembles to `0x08221902`.

Operation:

```
acc = rc
for i in 0..3: acc = acc + signed8(rs1[8i+7:8i]) * signed8(rs2[8i+7:8i])
rd = acc (low 32 bits)
```

Four 8-bit products summed into a 32-bit accumulator. The single-core form of the NUL-T tensor operation.

## Bit operations

### clz

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `0`

```
clz rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `clz r1, r2` assembles to `0x0C220000`.

Operation:

```
rd = number of leading zero bits in rs1
```

Result is 32 when rs1 is 0.

### ctz

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `1`

```
ctz rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `ctz r1, r2` assembles to `0x0C220001`.

Operation:

```
rd = number of trailing zero bits in rs1
```

Result is 32 when rs1 is 0.

### popcnt

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `2`

```
popcnt rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `popcnt r1, r2` assembles to `0x0C220002`.

Operation:

```
rd = number of bits set in rs1
```

### bswap

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `3`

```
bswap rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `bswap r1, r2` assembles to `0x0C220003`.

Operation:

```
rd = rs1 with its four bytes in reverse order
```

### sextb

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `4`

```
sextb rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `sextb r1, r2` assembles to `0x0C220004`.

Operation:

```
rd = sign extension of rs1[7:0]
```

### sexth

Status: **Ratified**  ·  Format: U  ·  Opcode: `0x03`  ·  Function: `5`

```
sexth rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `sexth r1, r2` assembles to `0x0C220005`.

Operation:

```
rd = sign extension of rs1[15:0]
```

### ubfx

Status: **Ratified**  ·  Format: BF  ·  Opcode: `0x04`

```
ubfx rd, rs1, lsb, width
```

Encoding: `op rd rs1 width-1[9:5] lsb[4:0]`

Example: `ubfx r1, r2, 4, 8` assembles to `0x102200E4`.

Operation:

```
rd = zero-extended rs1[lsb+width-1:lsb]
```

width is 1 to 32 and lsb + width must not exceed 32.

### sbfx

Status: **Ratified**  ·  Format: BF  ·  Opcode: `0x05`

```
sbfx rd, rs1, lsb, width
```

Encoding: `op rd rs1 width-1[9:5] lsb[4:0]`

Example: `sbfx r1, r2, 4, 8` assembles to `0x142200E4`.

Operation:

```
rd = sign-extended rs1[lsb+width-1:lsb]
```

width is 1 to 32 and lsb + width must not exceed 32.

## Immediate

### addi

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x08`

```
addi rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `addi r1, r2, 100` assembles to `0x20220064`.

Operation:

```
rd = rs1 + signext(imm16)
```

imm16 is -32768 to 32767.

### slti

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x09`

```
slti rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `slti r1, r2, 100` assembles to `0x24220064`.

Operation:

```
rd = 1 if signed(rs1) < signext(imm16) else 0
```

imm16 is sign-extended.

### sltiu

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x0A`

```
sltiu rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `sltiu r1, r2, 100` assembles to `0x28220064`.

Operation:

```
rd = 1 if unsigned(rs1) < unsigned(signext(imm16)) else 0
```

imm16 is sign-extended, then compared as unsigned.

### andi

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x0B`

```
andi rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `andi r1, r2, 100` assembles to `0x2C220064`.

Operation:

```
rd = rs1 AND zeroext(imm16)
```

imm16 is 0 to 65535.

### ori

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x0C`

```
ori rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `ori r1, r2, 100` assembles to `0x30220064`.

Operation:

```
rd = rs1 OR zeroext(imm16)
```

imm16 is 0 to 65535.

### xori

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x0D`

```
xori rd, rs1, imm16
```

Encoding: `op rd rs1 imm16[15:0]`

Example: `xori r1, r2, 100` assembles to `0x34220064`.

Operation:

```
rd = rs1 XOR zeroext(imm16)
```

imm16 is 0 to 65535.

### movhi

Status: **Ratified**  ·  Format: I (rs1 unused)  ·  Opcode: `0x0E`

```
movhi rd, imm16
```

Encoding: `op rd imm16[15:0]`

Example: `movhi r1, 4660` assembles to `0x38201234`.

Operation:

```
rd = imm16 << 16
```

With `ori`, builds any 32-bit constant. The assembler's `li` does this for you.

## Memory

### lw

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x10`

```
lw rd, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `lw r1, [r2, 8]` assembles to `0x40220008`.

Operation:

```
addr = rs1 + signext(imm16)
rd = zero-extended memory[addr, 4 bytes]
```

addr must be a multiple of 4. A misaligned or unmapped address is reserved (the simulator stops).

### lh

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x11`

```
lh rd, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `lh r1, [r2, 8]` assembles to `0x44220008`.

Operation:

```
addr = rs1 + signext(imm16)
rd = sign-extended memory[addr, 2 bytes]
```

addr must be a multiple of 2. A misaligned or unmapped address is reserved (the simulator stops).

### lhu

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x12`

```
lhu rd, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `lhu r1, [r2, 8]` assembles to `0x48220008`.

Operation:

```
addr = rs1 + signext(imm16)
rd = zero-extended memory[addr, 2 bytes]
```

addr must be a multiple of 2. A misaligned or unmapped address is reserved (the simulator stops).

### lb

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x13`

```
lb rd, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `lb r1, [r2, 8]` assembles to `0x4C220008`.

Operation:

```
addr = rs1 + signext(imm16)
rd = sign-extended memory[addr, 1 byte]
```

addr must be a multiple of 1. A misaligned or unmapped address is reserved (the simulator stops).

### lbu

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x14`

```
lbu rd, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `lbu r1, [r2, 8]` assembles to `0x50220008`.

Operation:

```
addr = rs1 + signext(imm16)
rd = zero-extended memory[addr, 1 byte]
```

addr must be a multiple of 1. A misaligned or unmapped address is reserved (the simulator stops).

### sw

Status: **Ratified**  ·  Format: I (rd is the source)  ·  Opcode: `0x15`

```
sw rs, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `sw r1, [r2, 8]` assembles to `0x54220008`.

Operation:

```
addr = rs1 + signext(imm16)
memory[addr, 4 bytes] = low 32 bits of rs
```

The register to store is held in the `rd` field. Storing into the program area is reserved (the simulator stops).

### sh

Status: **Ratified**  ·  Format: I (rd is the source)  ·  Opcode: `0x16`

```
sh rs, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `sh r1, [r2, 8]` assembles to `0x58220008`.

Operation:

```
addr = rs1 + signext(imm16)
memory[addr, 2 bytes] = low 16 bits of rs
```

The register to store is held in the `rd` field. Storing into the program area is reserved (the simulator stops).

### sb

Status: **Ratified**  ·  Format: I (rd is the source)  ·  Opcode: `0x17`

```
sb rs, [rs1, imm16]
```

Encoding: `op rd rs1 imm16`

Example: `sb r1, [r2, 8]` assembles to `0x5C220008`.

Operation:

```
addr = rs1 + signext(imm16)
memory[addr, 1 byte] = low 8 bits of rs
```

The register to store is held in the `rd` field. Storing into the program area is reserved (the simulator stops).

### lwx

Status: **Ratified**  ·  Format: X  ·  Opcode: `0x18`

```
lwx rd, [rs1, rs2, lsl n]
```

Encoding: `op rd rs1 rs2 sh[8:4]`

Example: `lwx r1, [r2, r3, lsl 2]` assembles to `0x60221820`.

Operation:

```
addr = rs1 + (rs2 << n)
rd = memory[addr, 4 bytes]
```

Array access in one instruction. n is 0 to 31.

### swx

Status: **Ratified**  ·  Format: X (rd is the source)  ·  Opcode: `0x19`

```
swx rs, [rs1, rs2, lsl n]
```

Encoding: `op rd rs1 rs2 sh[8:4]`

Example: `swx r1, [r2, r3, lsl 2]` assembles to `0x64221820`.

Operation:

```
addr = rs1 + (rs2 << n)
memory[addr, 4 bytes] = rs
```

The register to store is held in the `rd` field.

### lwp

Status: **Ratified**  ·  Format: I  ·  Opcode: `0x1A`

```
lwp rd, [rs1], imm16
```

Encoding: `op rd rs1 imm16`

Example: `lwp r1, [r2], 4` assembles to `0x68220004`.

Operation:

```
rd = memory[rs1, 4 bytes]
rs1 = rs1 + signext(imm16)
```

Post-increment. rd and rs1 must differ (reserved otherwise).

### swp

Status: **Ratified**  ·  Format: I (rd is the source)  ·  Opcode: `0x1B`

```
swp rs, [rs1], imm16
```

Encoding: `op rd rs1 imm16`

Example: `swp r1, [r2], 4` assembles to `0x6C220004`.

Operation:

```
memory[rs1, 4 bytes] = rs
rs1 = rs1 + signext(imm16)
```

Post-increment. rs and rs1 must differ (reserved otherwise).

## Control transfer

### beq

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x20`

```
beq rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `beq r1, r2, lbl` assembles to `0x80220002` (with `lbl` two instructions ahead).

Operation:

```
if (rA == rB) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### bne

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x21`

```
bne rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `bne r1, r2, lbl` assembles to `0x84220002` (with `lbl` two instructions ahead).

Operation:

```
if (rA != rB) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### blt

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x22`

```
blt rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `blt r1, r2, lbl` assembles to `0x88220002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rA) < signed(rB)) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### bge

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x23`

```
bge rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `bge r1, r2, lbl` assembles to `0x8C220002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rA) >= signed(rB)) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### bltu

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x24`

```
bltu rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `bltu r1, r2, lbl` assembles to `0x90220002` (with `lbl` two instructions ahead).

Operation:

```
if (unsigned(rA) < unsigned(rB)) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### bgeu

Status: **Ratified**  ·  Format: B  ·  Opcode: `0x25`

```
bgeu rA, rB, label
```

Encoding: `op rA[25:21] rB[20:16] off16[15:0]`

Example: `bgeu r1, r2, lbl` assembles to `0x94220002` (with `lbl` two instructions ahead).

Operation:

```
if (unsigned(rA) >= unsigned(rB)) pc = pc + 4 * signext(off16)
```

off16 is a word offset from this instruction, range -32768 to 32767 words.

### cbz

Status: **Ratified**  ·  Format: CB  ·  Opcode: `0x26`

```
cbz rs, label
```

Encoding: `op rs[25:21] off16[15:0]`

Example: `cbz r1, lbl` assembles to `0x98200002` (with `lbl` two instructions ahead).

Operation:

```
if (rs == 0) pc = pc + 4 * signext(off16)
```

Compare with zero and branch in one instruction.

### cbnz

Status: **Ratified**  ·  Format: CB  ·  Opcode: `0x27`

```
cbnz rs, label
```

Encoding: `op rs[25:21] off16[15:0]`

Example: `cbnz r1, lbl` assembles to `0x9C200002` (with `lbl` two instructions ahead).

Operation:

```
if (rs != 0) pc = pc + 4 * signext(off16)
```

### b

Status: **Ratified**  ·  Format: J  ·  Opcode: `0x28`

```
b label
```

Encoding: `op off26[25:0]`

Example: `b lbl` assembles to `0xA0000002` (with `lbl` two instructions ahead).

Operation:

```
pc = pc + 4 * signext(off26)
```

off26 is a word offset, range -33554432 to 33554431 words.

### bl

Status: **Ratified**  ·  Format: J  ·  Opcode: `0x29`

```
bl label
```

Encoding: `op off26[25:0]`

Example: `bl lbl` assembles to `0xA4000002` (with `lbl` two instructions ahead).

Operation:

```
lr = pc + 4
pc = pc + 4 * signext(off26)
```

Call. lr is r30.

### jr

Status: **Ratified**  ·  Format: JR  ·  Opcode: `0x2A`

```
jr rs
```

Encoding: `op rs[20:16]`

Example: `jr r30` assembles to `0xA81E0000`.

Operation:

```
pc = rs
```

`ret` is `jr lr`.

### blr

Status: **Ratified**  ·  Format: JR  ·  Opcode: `0x2B`

```
blr rs
```

Encoding: `op rs[20:16]`

Example: `blr r5` assembles to `0xAC050000`.

Operation:

```
t = rs
lr = pc + 4
pc = t
```

Indirect call.

## Compare-immediate branches (extension Zbi, Unratified)

### beqi

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x30`

```
beqi rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `beqi r1, 5, lbl` assembles to `0xC020A002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rs) == imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (-128..127) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way.

### bnei

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x31`

```
bnei rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `bnei r1, 5, lbl` assembles to `0xC420A002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rs) != imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (-128..127) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way.

### blti

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x32`

```
blti rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `blti r1, 5, lbl` assembles to `0xC820A002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rs) < imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (-128..127) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way.

### bgei

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x33`

```
bgei rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `bgei r1, 5, lbl` assembles to `0xCC20A002` (with `lbl` two instructions ahead).

Operation:

```
if (signed(rs) >= imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (-128..127) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way.

### bltui

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x34`

```
bltui rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `bltui r1, 5, lbl` assembles to `0xD020A002` (with `lbl` two instructions ahead).

Operation:

```
if (unsigned(rs) < imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (0..255) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way. The immediate is zero-extended.

### bgeui

Status: **Unratified**  ·  Format: BI  ·  Opcode: `0x35`

```
bgeui rs, #imm, label
```

Encoding: `op rs[25:21] imm8[20:13] off13[12:0]`

Example: `bgeui r1, 5, lbl` assembles to `0xD420A002` (with `lbl` two instructions ahead).

Operation:

```
if (unsigned(rs) >= imm) pc = pc + 4 * signext(off13)
```

Compares with an 8-bit immediate (0..255) and branches, replacing a load-immediate plus a compare-and-branch. Range of the branch is 4096 words each way. The immediate is zero-extended.

## Hardware loops (Unratified extension Zlp)

### loop0

Status: **Unratified**  ·  Format: CB  ·  Opcode: `0x2C`

```
loop0 rs, end_label
```

Encoding: `op rs[25:21] off16[15:0]`

Example: `loop0 r1, lbl` assembles to `0xB0200002` (with `lbl` two instructions ahead).

Operation:

```
see loop semantics below
```

Outer loop slot.

### loop1

Status: **Unratified**  ·  Format: CB  ·  Opcode: `0x2D`

```
loop1 rs, end_label
```

Encoding: `op rs[25:21] off16[15:0]`

Example: `loop1 r1, lbl` assembles to `0xB4200002` (with `lbl` two instructions ahead).

Operation:

```
see loop semantics below
```

Inner loop slot. Checked before slot 0 when both end at the same place.

## Packed int8 (extension Zp, Unratified)

### padd8

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1C`  ·  Function: `0`

```
padd8 rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `padd8 r3, r1, r2` assembles to `0x70611000`.

Operation:

```
add four signed 8-bit lanes, wrapping
```

Each lane adds on its own; no carry crosses a lane. See NUL-ZP.

### psub8

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1C`  ·  Function: `1`

```
psub8 rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `psub8 r3, r1, r2` assembles to `0x70611001`.

Operation:

```
subtract four signed 8-bit lanes, wrapping
```

Per-lane, wrapping.

### paddsat8

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1C`  ·  Function: `2`

```
paddsat8 rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `paddsat8 r3, r1, r2` assembles to `0x70611002`.

Operation:

```
add four signed 8-bit lanes, saturating at -128 and 127
```

Per-lane signed saturation.

### pmax8

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1C`  ·  Function: `3`

```
pmax8 rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `pmax8 r3, r1, r2` assembles to `0x70611003`.

Operation:

```
signed maximum of four 8-bit lanes
```

Per-lane signed compare.

### phsum8

Status: **Unratified**  ·  Format: U  ·  Opcode: `0x1C`  ·  Function: `8`

```
phsum8 rd, rs1
```

Encoding: `op rd rs1 fn[3:0]`

Example: `phsum8 r2, r1` assembles to `0x70410008`.

Operation:

```
sum of the four signed lanes of rs1
```

Result is sign extended to 32 bits.

## Atomics (extension Za, Unratified)

### cas

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1D`  ·  Function: `0`

```
cas rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `cas r3, r20, r2` assembles to `0x74741000`.

Operation:

```
compare and swap: if word [rs1] equals rd, store rs2; rd = old word
```

rd holds the expected value on input and the old word on output. One retirement, no interrupt in between. Address must be word aligned (else reserved). Needs write permission. See NUL-ZA.

### amoadd

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1D`  ·  Function: `1`

```
amoadd rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `amoadd r6, r21, r5` assembles to `0x74D52801`.

Operation:

```
atomic add: rd = old [rs1]; [rs1] = old + rs2
```

One retirement. Word aligned.

### amoswap

Status: **Unratified**  ·  Format: R  ·  Opcode: `0x1D`  ·  Function: `2`

```
amoswap rd, rs1, rs2
```

Encoding: `op[31:26] rd[25:21] rs1[20:16] rs2[15:11] st[10:9] sh[8:4] fn[3:0]`

Example: `amoswap r9, r21, r8` assembles to `0x75354002`.

Operation:

```
atomic swap: rd = old [rs1]; [rs1] = rs2
```

One retirement. Word aligned.

## Multi-register (extension Zmm, Unratified)

### stm

Status: **Unratified**  ·  Format: MM  ·  Opcode: `0x3A`

```
stm rb[!], first, last
```

Encoding: `op first[25:21] rb[20:16] last[15:11] reserved[10:1]=0 wb[0]`

Example: `stm r9, r1, r4` assembles to `0xE8292000`.

Operation:

```
store registers first..last to consecutive words from rb
```

One instruction, one word per cycle. first must not be above last. With ! the base is lowered by 4 x count first (a push) and written back. A base inside the list with ! is reserved. Base must be word aligned. `pushm first, last` is `stm sp!, first, last`. See NUL-ZMM.

### ldm

Status: **Unratified**  ·  Format: MM  ·  Opcode: `0x3B`

```
ldm rb[!], first, last
```

Encoding: `op first[25:21] rb[20:16] last[15:11] reserved[10:1]=0 wb[0]`

Example: `ldm r9!, r10, r13` assembles to `0xED496801`.

Operation:

```
load registers first..last from consecutive words from rb
```

With ! the base is raised by 4 x count after the loads (a pop). A page fault anywhere leaves registers and memory untouched. `popm first, last` is `ldm sp!, first, last`. See NUL-ZMM.

## System

### hlt

Status: **Ratified**  ·  Format: SYS  ·  Opcode: `0x3F`

```
hlt
```

Encoding: `op`

Example: `hlt` assembles to `0xFC000000`.

Operation:

```
stop the simulator
```

Simulation only. The privileged architecture will replace it with a defined halt or wait operation.

## Privileged (extension Zpriv, Unratified)

### csrr

Status: **Unratified**  ·  Format: CSR read  ·  Opcode: `0x36`

```
csrr rd, csr
```

Encoding: `op rd[25:21] csr[15:0]`

Example: `csrr r1, status` assembles to `0xD8200000`.

Operation:

```
rd = control register csr
```

Kernel mode only; in user mode it traps with cause 2. csr is a name or a number 0 to 8. See NUL-PRIV.

### csrw

Status: **Unratified**  ·  Format: CSR write  ·  Opcode: `0x37`

```
csrw csr, rs
```

Encoding: `op rs[20:16] csr[15:0]`

Example: `csrw tvec, r1` assembles to `0xDC010003`.

Operation:

```
control register csr = rs
```

Kernel mode only. Writes to `time` are ignored; `status` keeps only its four low bits.

### syscall

Status: **Unratified**  ·  Format: SYS  ·  Opcode: `0x38`

```
syscall
```

Encoding: `op`

Example: `syscall` assembles to `0xE0000000`.

Operation:

```
epc = pc + 4; cause = 1; enter kernel mode; pc = tvec
```

Enters the trap handler. Reserved inside a hardware loop body.

### eret

Status: **Unratified**  ·  Format: SYS  ·  Opcode: `0x39`

```
eret
```

Encoding: `op`

Example: `eret` assembles to `0xE4000000`.

Operation:

```
pc = epc; IE = PIE; PIE = 1; kernel mode = previous mode
```

Kernel mode only; in user mode it traps with cause 2.

### wfi

Status: **Unratified**  ·  Format: SYS  ·  Opcode: `0x3C`

```
wfi
```

Encoding: `op`

Example: `wfi` assembles to `0xF0000000`.

Operation:

```
if IE and timecmp set and time < timecmp: sleep until time = timecmp, then take the timer interrupt (epc = next instruction)
```

Kernel mode only; no-op if interrupts are off, no timer is set, or inside a hardware loop. The sleep output pin lets the clock be gated.

## Hardware loop semantics (loop0, loop1) — Unratified

`loopN rs, end` runs the code from the next instruction up to, but not including, `end` a number of times given by `rs` at the moment `loopN` executes.

1. The count register is read once and is not changed.
2. A count of 0 skips the body: `pc = end`.
3. `end` must be after the loop instruction and the body must not be empty.
4. The loop is left only by falling through to `end`. No instruction in the body may be a call, return, halt or a branch that leaves the body, and no branch outside the body may target `end` from inside.
5. When both slots end at the same address, slot 1 (inner) completes first, then slot 0.
6. A loop-back costs no instruction fetch.

Reference behavior: `Core.step()` in `isa/nulisa.py`. Independent check: the translator `isa/nul2rv.py` expresses each loop as an explicit counter and branch and the results are compared in QEMU.

## Pseudo-instructions (assembler only)

| Written | Becomes |
|---|---|
| `nop` | `add r0, r0, r0` |
| `mov rd, rs` | `or rd, r0, rs` |
| `ret` | `jr lr` |
| `li rd, value` | `addi` for -32768 to 32767, otherwise `movhi` then `ori` (the `ori` is omitted when the low 16 bits are 0) |
| `inc rd` / `dec rd` | `addi rd, rd, 1` / `addi rd, rd, -1` |
| `beqz rs, label` / `bnez rs, label` | `cbz` / `cbnz` |
| `call label` | `bl label` |

The full list is in the [assembler manual](NUL-Assembler-Manual.html).
