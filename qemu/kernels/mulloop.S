#include "../plat.inc"
.macro MUL a, b
    addi x1, x0, \a
    addi x2, x0, \b
    addi x3, x0, 0
1:  beq  x2, x0, 2f
    add  x3, x3, x1
    addi x2, x2, -1
    jal  x0, 1b
2:  add  x5, x7, x6
    sw   x3, 0(x5)
    addi x6, x6, 4
.endm
    .text
    .globl _start
_start:
    INIT
    addi x6, x0, 0
    MUL 3, 4
    MUL 12, 13
    MUL 25, 9
    MUL 100, 7
    MUL 0, 5
    MUL 31, 31
    MUL 64, 2
    MUL 255, 3
    addi x5, x0, 0            # drop pointer temp (differs by platform base)
    jal  x0, kernel_done
