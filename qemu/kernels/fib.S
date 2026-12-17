#include "../plat.inc"
    .text
    .globl _start
_start:
    INIT
    addi x1, x0, 0
    addi x2, x0, 1
    addi x3, x0, 0
    addi x4, x0, 80
1:  add  x5, x7, x3
    sw   x1, 0(x5)
    add  x6, x1, x2
    addi x1, x2, 0
    addi x2, x6, 0
    addi x3, x3, 4
    bne  x3, x4, 1b
    addi x5, x0, 0            # drop pointer temp (differs by platform base)
    jal  x0, kernel_done
