# NUL ISA v0 — RV32I implementation checklist

NUL ISA v0 adopts the 32-bit base integer RISC-V ISA. Zicsr is deferred. The current in-order `glacier_xt_core` status is listed below; each instruction is either implemented or explicitly unimplemented.

| Group | Instruction | Encoding form | Status |
|---|---|---|---|
| Integer register-register | ADD | R | Implemented |
| Integer register-register | SUB | R | Implemented |
| Integer register-register | SLL | R | Implemented |
| Integer register-register | SLT | R | Implemented |
| Integer register-register | SLTU | R | Implemented |
| Integer register-register | XOR | R | Implemented |
| Integer register-register | SRL | R | Implemented |
| Integer register-register | SRA | R | Implemented |
| Integer register-register | OR | R | Implemented |
| Integer register-register | AND | R | Implemented |
| Integer immediate | ADDI | I | Implemented |
| Integer immediate | SLTI | I | Implemented |
| Integer immediate | SLTIU | I | Implemented |
| Integer immediate | XORI | I | Implemented |
| Integer immediate | ORI | I | Implemented |
| Integer immediate | ANDI | I | Implemented |
| Integer immediate | SLLI | I | Implemented |
| Integer immediate | SRLI | I | Implemented |
| Integer immediate | SRAI | I | Implemented |
| Load | LB | I | Implemented |
| Load | LH | I | Implemented |
| Load | LW | I | Implemented |
| Load | LBU | I | Implemented |
| Load | LHU | I | Implemented |
| Store | SB | S | Implemented |
| Store | SH | S | Implemented |
| Store | SW | S | Implemented |
| Branch | BEQ | B | Implemented |
| Branch | BNE | B | Implemented |
| Branch | BLT | B | Implemented |
| Branch | BGE | B | Implemented |
| Branch | BLTU | B | Implemented |
| Branch | BGEU | B | Implemented |
| Jump | JAL | J | Implemented |
| Jump | JALR | I | Implemented |
| Upper immediate | LUI | U | Implemented |
| Upper immediate | AUIPC | U | Implemented |
| Memory ordering | FENCE | I | Implemented as a no-op in this single-master v0 core |
| Environment | ECALL | SYSTEM | Unimplemented; no trap/exception path |
| Environment | EBREAK | SYSTEM | Implemented as a simulation stop after older memory operations drain |

These are the 40 base RV32I instruction names. `FENCE.I` belongs to the separate Zifencei extension and is not included. Zicsr and custom NUL operations are not part of the RV32I set; future custom operations use only the `custom-0` and `custom-1` major opcode spaces.

## Encoding and implementation rules

- Register `x0` reads as zero and discards writes.
- Arithmetic wraps modulo 2^32. Signed comparisons use two's-complement interpretation; unsigned comparisons treat operands as `uint32_t`.
- Loads sign-extend LB/LH and zero-extend LBU/LHU. Stores and loads use byte enables on the flat test memory interface.
- Unsupported or malformed encodings assert `illegal_instr` while suppressing register and memory writes.
- Halfword and word accesses in v0 must be naturally aligned. Misaligned access exceptions are not implemented.
- The test suite is `make test`; `tb/rv32i_decoder.S` covers all instruction groups with a compiled fixed hex image.
