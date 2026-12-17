    .option norvc
    .section .text
    .globl _start
_start:
    addi zero, zero, 1
    lui zero, 0x12345
    addi t0, zero, 42

    li t1, 0x400
    li t2, -1
    sw t2, 0(t1)
    lw zero, 0(t1)
    addi t3, zero, 42
    bne t0, t3, fail
    bne zero, zero, fail
    beq zero, zero, 1f
    j fail
1:
    jal zero, 2f
    j fail
2:
    la t0, jalr_target
    jalr zero, 0(t0)
    j fail
jalr_target:
    addi t3, zero, 0
    bne t3, zero, fail

    li t1, 0x100
    li t2, 0x55
    sw t2, 0(t1)
    ebreak

fail:
    li t1, 0x100
    li t2, 0x66
    sw t2, 0(t1)
    ebreak
