#include "../plat.inc"
    .text
    .globl _start
_start:
    INIT
    addi x1, x0, 1
    addi x3, x0, 0
    addi x4, x0, 64
1:  addi x1, x1, 37
    xori x1, x1, 0x55
    andi x1, x1, 0xFF
    add  x5, x7, x3
    sw   x1, 0(x5)
    addi x3, x3, 4
    bne  x3, x4, 1b
    addi x6, x0, 15
2:  addi x3, x0, 0
    addi x4, x0, 60
3:  add  x5, x7, x3
    lw   x1, 0(x5)
    lw   x2, 4(x5)
    bge  x2, x1, 4f
    sw   x2, 0(x5)
    sw   x1, 4(x5)
4:  addi x3, x3, 4
    bne  x3, x4, 3b
    addi x6, x6, -1
    bne  x6, x0, 2b
    addi x5, x0, 0            # drop pointer temp (differs by platform base)
    jal  x0, kernel_done
