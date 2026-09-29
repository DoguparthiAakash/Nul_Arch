# Upstream `riscv-tests` RV32UI results

Run date: 2026-09-30. Upstream source commit: `bcffa2b3188b040c611f90dc0b6e422f54775a09`; `env` submodule: `6de71edb142be36319e380ce782c3d1830c65d68`. Tool versions: Verilator 5.032 and `riscv64-unknown-elf-gcc` 14.2.0.

The 42 tests listed in upstream `isa/rv32ui/Makefrag` were assembled for RV32I and run through the Verilator SoC harness with a 30,000-cycle limit, expected `tohost=1`, and zero committed illegal-instruction indications. Upstream self-checking assembly sources were not modified. A local bare-metal environment adapter replaced only the privileged startup/trap and pass/fail signaling macros: it starts at address zero and reports pass/fail through the SoC's `tohost` word. `fence_i` was assembled with `-march=rv32i_zifencei` only to observe the baseline's handling of that out-of-contract extension.

Result: **40 passed, 2 failed**.

| Test | Result | Notes |
|---|---|---|
| `rv32ui-simple` | PASS | |
| `rv32ui-add` | PASS | |
| `rv32ui-addi` | PASS | |
| `rv32ui-and` | PASS | |
| `rv32ui-andi` | PASS | |
| `rv32ui-auipc` | PASS | |
| `rv32ui-beq` | PASS | |
| `rv32ui-bge` | PASS | |
| `rv32ui-bgeu` | PASS | |
| `rv32ui-blt` | PASS | |
| `rv32ui-bltu` | PASS | |
| `rv32ui-bne` | PASS | |
| `rv32ui-fence_i` | FAIL | Zifencei is outside the RV32I baseline. The program reached `tohost=1`, but the core correctly flagged the unsupported `FENCE.I` encoding. |
| `rv32ui-jal` | PASS | |
| `rv32ui-jalr` | PASS | |
| `rv32ui-lb` | PASS | |
| `rv32ui-lbu` | PASS | |
| `rv32ui-lh` | PASS | |
| `rv32ui-lhu` | PASS | |
| `rv32ui-lw` | PASS | |
| `rv32ui-ld_st` | PASS | Passed after expanding the test RAM to 8 KiB. |
| `rv32ui-lui` | PASS | |
| `rv32ui-ma_data` | FAIL | Requires misaligned halfword/word load and store behavior. The baseline currently requires naturally aligned halfword/word accesses; the first misaligned `LH` check failed. |
| `rv32ui-or` | PASS | |
| `rv32ui-ori` | PASS | |
| `rv32ui-sb` | PASS | |
| `rv32ui-sh` | PASS | |
| `rv32ui-sw` | PASS | |
| `rv32ui-st_ld` | PASS | |
| `rv32ui-sll` | PASS | |
| `rv32ui-slli` | PASS | |
| `rv32ui-slt` | PASS | |
| `rv32ui-slti` | PASS | |
| `rv32ui-sltiu` | PASS | |
| `rv32ui-sltu` | PASS | |
| `rv32ui-sra` | PASS | |
| `rv32ui-srai` | PASS | |
| `rv32ui-srl` | PASS | |
| `rv32ui-srli` | PASS | |
| `rv32ui-sub` | PASS | |
| `rv32ui-xor` | PASS | |
| `rv32ui-xori` | PASS | |

The `ma_data` failure is an explicit v0 limitation documented in `NUL_ISA_V0.md`; misaligned access behavior remains an open item if compatibility with this EEI's unaligned-access convention is desired. `fence_i` tests a separate extension and is not counted as a missing RV32I instruction.
