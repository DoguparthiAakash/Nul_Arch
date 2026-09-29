#ifndef NUL_RISCV_TEST_ADAPTER_H
#define NUL_RISCV_TEST_ADAPTER_H
#define RVTEST_RV32U
#define RVTEST_RV64U RVTEST_RV32U
#define RVTEST_CODE_BEGIN \
  .section .text.init; .align 2; .globl _start; _start: j test_entry; \
  .section .text; .align 2; test_entry:
#define RVTEST_CODE_END 1: j 1b
#define TESTNUM gp
#define RVTEST_PASS \
  li TESTNUM, 1; la t0, tohost; sw TESTNUM, 0(t0); 2: j 2b
#define RVTEST_FAIL \
  1: beqz TESTNUM, 1b; slli TESTNUM, TESTNUM, 1; ori TESTNUM, TESTNUM, 1; \
  la t0, tohost; sw TESTNUM, 0(t0); 2: j 2b
#define RVTEST_DATA_BEGIN \
  .pushsection .tohost,"aw",@progbits; .align 2; .globl tohost; tohost: .word 0; \
  .globl fromhost; fromhost: .word 0; .popsection; \
  .align 4; .globl begin_signature; begin_signature:
#define RVTEST_DATA_END .align 4; .globl end_signature; end_signature:
#endif
