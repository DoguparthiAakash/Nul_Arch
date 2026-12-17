#include "../plat.inc"
    .text
    .globl _start
_start:
    INIT
    addi x1, x0, 3
    addi x3, x0, 0
    addi x4, x0, 64
1:  add  x5, x7, x3
    sw   x1, 0(x5)
    addi x1, x1, 7
    addi x3, x3, 4
    bne  x3, x4, 1b
    addi x3, x0, 0
    addi x2, x0, 0
    addi x6, x0, 0
2:  add  x5, x7, x3
    lw   x1, 0(x5)
    xor  x2, x2, x1
    add  x6, x6, x1
    addi x3, x3, 4
    bne  x3, x4, 2b
    sw   x2, 64(x7)
    sw   x6, 68(x7)
    addi x5, x0, 0            # drop pointer temp (differs by platform base)
    jal  x0, kernel_done
