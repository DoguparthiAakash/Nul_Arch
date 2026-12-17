#include "../plat.inc"
.macro GCD a, b
    addi x1, x0, \a
    addi x2, x0, \b
1:  beq  x1, x2, 3f
    blt  x1, x2, 2f
    sub  x1, x1, x2
    jal  x0, 1b
2:  sub  x2, x2, x1
    jal  x0, 1b
3:  add  x5, x7, x6
    sw   x1, 0(x5)
    addi x6, x6, 4
.endm
    .text
    .globl _start
_start:
    INIT
    addi x6, x0, 0
    GCD 48, 18
    GCD 17, 5
    GCD 100, 75
    GCD 81, 27
    GCD 7, 7
    GCD 1000, 462
    addi x5, x0, 0            # drop pointer temp (differs by platform base)
    jal  x0, kernel_done
