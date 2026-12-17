#include "../plat.inc"
    .text
    .globl _start
_start:
    INIT
    addi x1, x0, 1
    addi x4, x0, 0
    addi x3, x0, 9
1:  jal  x6, sq
    add  x4, x4, x2
    addi x1, x1, 1
    bne  x1, x3, 1b
    sw   x4, 0(x7)
    addi x6, x0, 0            # drop link register (code address differs by platform)
    jal  x0, kernel_done
sq: addi x2, x0, 0
    addi x5, x1, 0
2:  beq  x5, x0, 3f
    add  x2, x2, x1
    addi x5, x5, -1
    jal  x0, 2b
3:  jalr x0, 0(x6)
