# NUL CISC V0 ISA

NUL CISC V0 is an independent 32-bit architecture. It is not an ARM-compatible ISA and it does not reuse RISC-V instruction encodings. The V0 implementation is the in-order microsequencer in `Nul_Cpu/rtl/nul_core_top.v`.

## Programmer-visible state

- Eight general registers, `R0` through `R7`, each 32 bits wide. `R0` is writable; it is not a zero register.
- `R7` is the stack pointer by convention. `PUSH`, `POP`, `CALL`, and `RET` update it.
- A 32-bit byte-addressed program counter, reset to zero. Instructions and extended-instruction payloads are 32-bit aligned.
- Four condition flags, `V`, `C`, `N`, and `Z`, updated by arithmetic, logical, shift, and compare instructions. Branch condition codes are defined below.
- Little-endian, byte-addressed memory.

## Instruction formats

Every instruction begins with a 32-bit word. `LDIL` is an 8-byte instruction: its first word is followed by a 32-bit literal word.

### Two-address ALU format

| Bits | Meaning |
| --- | --- |
| 31:24 | Opcode |
| 23:21 | Destination and first source (`Rd`) |
| 20:18 | Memory base (`Ra`) when mode is memory |
| 17:15 | Register source (`Rb`) when mode is register |
| 14:13 | Address/source mode |
| 12:0 | Signed immediate or memory displacement |

Mode `00` selects `Rb`; mode `01` selects the sign-extended 13-bit immediate; mode `10` reads a 32-bit memory operand at `R[Ra] + sign_extend(imm13)`. Mode `11` is illegal. The ALU result is written back to `Rd`, so an operation such as `ADD R3,R5` means `R3 = R3 + R5`. `CMP` only updates flags.

### Load/store format

Bits 31:24 select the operation, bits 23:21 name the load destination or store source, bits 20:18 name the base register, and bits 12:0 contain a signed byte displacement. Bits 17:13 are reserved. The effective address is `R[base] + sign_extend(displacement)`.

### Control formats

- `JMP` and `CALL`: bits 23:0 are a signed displacement in 32-bit words, relative to the address of the instruction.
- `JCC`: bits 23:20 are the condition code and bits 19:0 are a signed displacement in words, relative to the instruction address.
- `PUSH` and `POP`: bits 23:21 name the register. `RET` has no operands.

## Defined instruction set

| Mnemonic | Encoding | V0 implementation | Semantics |
| --- | --- | --- | --- |
| `NOP` | `00` | Implemented | Retire without changing architectural state. |
| `HALT` | `01` | Implemented | Retire and stop the core. |
| `LDI Rd,imm21` | `10` | Implemented | Sign-extend a 21-bit immediate into `Rd`. |
| `LDIL Rd,imm32` | `11` | Implemented | Load the following 32-bit literal into `Rd`; 8-byte instruction. |
| `MOV Rd,Ra` | `12` | Implemented | Copy `Ra` to `Rd`; flags unchanged. |
| `ADD Rd,src` | `20` | Implemented | Two-address add; register, immediate, or memory source. |
| `SUB Rd,src` | `21` | Implemented | Two-address subtract; register, immediate, or memory source. |
| `AND Rd,src` | `22` | Implemented | Two-address AND; register, immediate, or memory source. |
| `OR Rd,src` | `23` | Implemented | Two-address OR; register, immediate, or memory source. |
| `XOR Rd,src` | `24` | Implemented | Two-address XOR; register, immediate, or memory source. |
| `CMP Rd,src` | `25` | Implemented | Set flags from `Rd - src`; do not write a register. |
| `SHL Rd,count` | `26` | Implemented | Shift `Rd` left by low five bits of source. |
| `SHR Rd,count` | `27` | Implemented | Logical right shift. |
| `SAR Rd,count` | `28` | Implemented | Arithmetic right shift. |
| `LDB Rd,[Ra+disp]` | `30` | Implemented | Load and sign-extend one byte. |
| `LDH Rd,[Ra+disp]` | `31` | Implemented | Load and sign-extend one halfword. |
| `LDW Rd,[Ra+disp]` | `32` | Implemented | Load one word. |
| `LDBU Rd,[Ra+disp]` | `33` | Implemented | Load and zero-extend one byte. |
| `LDHU Rd,[Ra+disp]` | `34` | Implemented | Load and zero-extend one halfword. |
| `STB Rs,[Ra+disp]` | `38` | Implemented | Store one byte using a byte lane enable. |
| `STH Rs,[Ra+disp]` | `39` | Implemented | Store one halfword using byte lane enables. |
| `STW Rs,[Ra+disp]` | `3A` | Implemented | Store one word. |
| `ADDM [Ra+disp],Rs` | `3B` | Implemented | Read, add `Rs`, and write back one aligned memory word. |
| `JMP target` | `40` | Implemented | Unconditional PC-relative jump. |
| `JCC condition,target` | `41` | Implemented | Conditional PC-relative branch; condition codes below. |
| `CALL target` | `48` | Implemented | Push the sequential PC to `[R7-4]`, then branch. |
| `RET` | `49` | Implemented | Load PC from `[R7]`, then increment `R7` by four. |
| `PUSH Rs` | `4A` | Implemented | Store `Rs` at `[R7-4]` and decrement `R7`. |
| `POP Rd` | `4B` | Implemented | Load from `[R7]` and increment `R7`; `Rd=R7` is illegal. |

All other opcodes are unimplemented and cause `illegal_instr` to assert and the baseline core to halt without a register or memory write. The custom extension space is reserved at opcodes `70` through `7F`; no custom operations are implemented in V0.

## Conditions and flags

Conditions are `EQ` (Z), `NE` (!Z), `LT` (N xor V), `GE` (!(N xor V)), `LTU` (!C), `GEU` (C), `GT` (!Z and !(N xor V)), and `LE` (Z or (N xor V)). Addition sets C to carry out and V to signed overflow. Subtraction and comparison set C when no borrow occurred and V to signed overflow. Logical and shift operations clear C and V. `MOV` and memory operations leave flags unchanged, except `ADDM`, which updates them as an addition.

## Memory and baseline exception behavior

Instruction and data requests use same-cycle ready/valid transfers: a transfer occurs when `valid && ready`; address, write direction, data, and byte enables remain stable while waiting. Read data is returned on the same handshake. The SoC's flat RAM is zero-wait-state; external systems may deassert ready to add wait states.

Halfword accesses must be two-byte aligned and word accesses must be four-byte aligned. A misaligned access, an illegal encoding, or `POP R7` halts the baseline and sets `illegal_instr`. V0 has no architected exception vector or recovery path yet. This is a development contract, not a complete privileged architecture.

The `make test` directed suite exercises every defined opcode at least once, verifies byte and halfword lanes, and runs under periodic request backpressure. Its Python ISS compares each retired PC, encoding, register result, and memory effect. A separate bad-opcode program verifies that an unsupported opcode halts without retiring that opcode.

## Explicitly unimplemented

Multiply/divide, atomics, interrupts, privilege levels, CSRs, virtual memory, caches, SIMD/vector operations, and custom extension opcodes are not implemented. There is no binary compatibility or compiler/toolchain compatibility with ARM.
