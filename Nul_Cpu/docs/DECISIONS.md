# NUL CPU Decisions

## 2026-09-30 — RV32I baseline and test interface

- The supported architectural contract is fixed-width, little-endian RV32I. Zicsr is deferred to a later phase. Custom NUL instructions will use the RISC-V `custom-0` (`0x0b`) and `custom-1` (`0x2b`) major opcodes when introduced.
- The pipeline baseline is `rtl/core/glacier_xt_core.v`, wrapped by `rtl/nul_core_top.v`. The broad OoO, superscalar, GPU, TPU, and Fusion blocks are outside this baseline.
- The CPU memory ports use byte addresses and ready/valid transfer semantics. A transfer occurs only on a rising edge with valid and ready both asserted. Request address, write data, write enable, and byte enables must remain stable while valid is asserted and ready is low.
- To keep this in-order pipeline simple, either an unaccepted fetch or an unaccepted data request freezes all pipeline stages. If a data request completes while fetch is still waiting, the MEM stage records that completion and withdraws valid until the held instruction advances; it must not replay the side effect.
- A load immediately followed by an instruction that consumes its destination inserts one ID/EX bubble. The dependent instruction then uses the normal MEM/WB forwarding path; source-use metadata prevents false stalls on immediate fields.
- The simulation wrapper uses one flat, byte-addressed, little-endian RAM for instruction and data accesses. Reset PC is zero. The test-only `tohost` word is at `0x00000100`; writing the expected value terminates a test successfully.
- `EBREAK` stops the simulation after older pipeline memory operations have drained, rather than implementing a privileged trap. `ECALL` remains unimplemented until trap/exception support exists. On this single-master, in-order flat-memory model, `FENCE` is treated as a no-op because memory transactions are already observed in program order. `FENCE.I` belongs to Zifencei and is not part of this RV32I baseline.
- The baseline decoder implements all RV32I arithmetic, control-flow, upper-immediate, load/store, FENCE, and EBREAK operations; ECALL and malformed/unsupported encodings assert `illegal_instr` and suppress writes. Directed tests check all implemented groups.
- This core has no privilege modes, virtual memory, caches, or exception return path in v0. Misaligned halfword/word data accesses and instruction-address alignment exceptions are not implemented; directed v0 memory tests use naturally aligned halfword/word accesses and arbitrary byte accesses.
