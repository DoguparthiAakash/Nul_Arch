# NUL ISA v0 — RV32I implementation checklist

NUL ISA v0 adopts the 32-bit base integer RISC-V ISA. Zicsr is deferred. The table records the `glacier_xt_core` implementation at the beginning of Phase 2; items requested for the RV32I completion pass will be updated as they become functional and regression-tested.

| Group | Instruction | Encoding form | Initial status |
|---|---|---|---|
| Integer register-register | ADD | R | Implemented |
| Integer register-register | SUB | R | Implemented |
| Integer register-register | SLL | R | Unimplemented |
| Integer register-register | SLT | R | Unimplemented |
| Integer register-register | SLTU | R | Unimplemented |
| Integer register-register | XOR | R | Unimplemented |
| Integer register-register | SRL | R | Unimplemented |
| Integer register-register | SRA | R | Unimplemented |
| Integer register-register | OR | R | Implemented |
| Integer register-register | AND | R | Implemented |
| Integer immediate | ADDI | I | Implemented |
| Integer immediate | SLTI | I | Unimplemented |
| Integer immediate | SLTIU | I | Unimplemented |
| Integer immediate | XORI | I | Unimplemented |
| Integer immediate | ORI | I | Implemented |
| Integer immediate | ANDI | I | Implemented |
| Integer immediate | SLLI | I | Unimplemented |
| Integer immediate | SRLI | I | Unimplemented |
| Integer immediate | SRAI | I | Unimplemented |
| Load | LB | I | Unimplemented |
| Load | LH | I | Unimplemented |
| Load | LW | I | Implemented |
| Load | LBU | I | Unimplemented |
| Load | LHU | I | Unimplemented |
| Store | SB | S | Unimplemented |
| Store | SH | S | Unimplemented |
| Store | SW | S | Implemented |
| Branch | BEQ | B | Implemented |
| Branch | BNE | B | Implemented |
| Branch | BLT | B | Unimplemented |
| Branch | BGE | B | Unimplemented |
| Branch | BLTU | B | Unimplemented |
| Branch | BGEU | B | Unimplemented |
| Jump | JAL | J | Unimplemented |
| Jump | JALR | I | Unimplemented |
| Upper immediate | LUI | U | Unimplemented |
| Upper immediate | AUIPC | U | Unimplemented |
| Memory ordering | FENCE | I | Unimplemented in decoder; v0 single-master execution makes it an architectural no-op (see `DECISIONS.md`) |
| Environment | ECALL | SYSTEM | Unimplemented; trap path is deferred |
| Environment | EBREAK | SYSTEM | Unimplemented at scan start; reserved as the testbench stop instruction |

The instructions above enumerate the 40 base RV32I instruction names. `FENCE.I` is part of the separate Zifencei extension and is not included. `Zicsr` instructions and custom NUL operations are not in this table's RV32I set.

## Encoding and implementation rules

- Register `x0` reads as zero and discards writes.
- Arithmetic wraps modulo 2^32. Signed comparisons use two's-complement interpretation; unsigned comparisons treat operands as `uint32_t`.
- Loads sign-extend LB/LH and zero-extend LBU/LHU. Stores and loads use byte enables on the flat test memory interface.
- An unsupported or malformed encoding raises `illegal_instr`; it must not write a register or memory.
- Custom operations will occupy only `custom-0` and `custom-1` major opcode values; no custom encoding is assigned in v0.
