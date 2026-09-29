    .option norvc
    .section .text
    .globl _start
_start:
    li s11, 1
    # Register-register ALU operations.
    addi t0, zero, 10
    addi t1, zero, 3
    add t2, t0, t1
    addi t3, zero, 13
    bne t2, t3, fail
    sub t2, t0, t1
    addi t3, zero, 7
    bne t2, t3, fail
    sll t2, t0, t1
    addi t3, zero, 80
    bne t2, t3, fail
    slt t2, t1, t0
    addi t3, zero, 1
    bne t2, t3, fail
    sltu t2, t0, t1
    bne t2, zero, fail
    xor t2, t0, t1
    addi t3, zero, 9
    bne t2, t3, fail
    li t4, 0x80000000
    srli t2, t4, 3
    li t3, 0x10000000
    bne t2, t3, fail
    srai t2, t4, 3
    li t3, 0xf0000000
    bne t2, t3, fail
    or t2, t0, t1
    addi t3, zero, 11
    bne t2, t3, fail
    and t2, t0, t1
    addi t3, zero, 2
    bne t2, t3, fail

    # Immediate arithmetic, logic, comparisons, and shifts.
    li s11, 2
    addi t2, t0, -4
    addi t3, zero, 6
    bne t2, t3, fail
    slti t2, t1, 4
    addi t3, zero, 1
    bne t2, t3, fail
    sltiu t2, t1, -1
    addi t3, zero, 1
    bne t2, t3, fail
    xori t2, t0, 3
    addi t3, zero, 9
    bne t2, t3, fail
    ori t2, t0, 5
    addi t3, zero, 15
    bne t2, t3, fail
    andi t2, t0, 6
    addi t3, zero, 2
    bne t2, t3, fail
    slli t2, t1, 4
    addi t3, zero, 48
    bne t2, t3, fail
    srli t2, t2, 2
    addi t3, zero, 12
    bne t2, t3, fail
    li t4, -16
    srai t2, t4, 2
    li t3, -4
    bne t2, t3, fail

    # LUI and AUIPC.
    li s11, 3
    lui t2, 0x12345
    li t3, 0x12345000
    bne t2, t3, fail
    auipc t2, 0
    addi t2, t2, 8
    auipc t3, 0
    bne t2, t3, fail

    # All six branch conditions, both taken and not taken.
    li s11, 4
    beq t0, t0, 1f
    j fail
1:  beq t0, t1, fail
    bne t0, t1, 2f
    j fail
2:  bne t0, t0, fail
    li t4, -1
    blt t4, t1, 3f
    j fail
3:  blt t1, t4, fail
    bge t4, t1, fail
    bge t1, t1, 4f
    j fail
4:  bltu t1, t4, 5f
    j fail
5:  bltu t4, t1, fail
    bgeu t4, t1, 6f
    j fail
6:  bgeu t1, t4, fail

    # JAL link value and redirect.
    li s11, 5
    auipc s0, 0
    addi s0, s0, 8
    jal s1, jal_target
    j fail
jal_target:
    addi s2, s0, 4
    bne s1, s2, fail

    # JALR clears bit zero and writes the following PC to rd.
    li s11, 6
    la s0, jalr_target
jalr_link:
    jalr s1, 1(s0)
jalr_return:
    j fail
jalr_target:
    la s2, jalr_return
    bne s1, s2, fail

    # Byte/halfword/word loads and stores, little-endian.
    li s11, 7
    li s0, 0x400
    li s1, 0x80ff7f01
    sw s1, 0(s0)
    li s11, 8
    lb t2, 0(s0)
    addi t3, zero, 1
    bne t2, t3, fail
    li s11, 9
    lb t2, 1(s0)
    addi s11, t2, 0
    addi t3, zero, 127
    bne t2, t3, fail
    li s11, 10
    lb t2, 2(s0)
    li t3, -1
    bne t2, t3, fail
    li s11, 11
    lb t2, 3(s0)
    li t3, -128
    bne t2, t3, fail
    li s11, 12
    lbu t2, 2(s0)
    addi t3, zero, 255
    bne t2, t3, fail
    li s11, 13
    lh t2, 0(s0)
    li t3, 0x7f01
    bne t2, t3, fail
    li s11, 14
    lh t2, 2(s0)
    li t3, 0xffff80ff
    bne t2, t3, fail
    li s11, 15
    lhu t2, 2(s0)
    li t3, 0x80ff
    bne t2, t3, fail
    li s11, 16
    lw t2, 0(s0)
    bne t2, s1, fail
    li s11, 17
    li s1, 0x11223344
    sw s1, 4(s0)
    li t3, 0xaa
    sb t3, 5(s0)
    li t3, 0xbbcc
    sh t3, 6(s0)
    lw t2, 4(s0)
    li s11, 18
    li t3, 0xbbccaa44
    bne t2, t3, fail

    fence
    li t0, 0x55
    li t1, 0x100
    sw t0, 0(t1)
    ebreak

fail:
    addi t0, s11, 0
    li t1, 0x100
    sw t0, 0(t1)
    ebreak
