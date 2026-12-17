    .option norvc
    .section .text
    .globl _start
_start:
    li s0, 3
    li s1, 0x100
branch_pc:
    bne s0, zero, taken_path

    # This path is first fetched on the initial taken misprediction and later
    # after the predictor incorrectly predicts taken for the final iteration.
    bne s0, zero, fail
    li t0, 0x55
    sw t0, 0(s1)
    ebreak

taken_path:
    addi s0, s0, -1
    jal zero, branch_pc

fail:
    li t0, 0x66
    sw t0, 0(s1)
    ebreak
