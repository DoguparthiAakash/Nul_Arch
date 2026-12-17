#include "../plat.inc"
    .text
    .globl _start
_start:
    INIT
    addi x1, x0, 2
    addi x4, x0, 100
    addi x5, x0, 0
1:  addi x2, x0, 2
2:  beq  x2, x1, 5f
    addi x3, x1, 0
3:  blt  x3, x2, 4f
    sub  x3, x3, x2
    jal  x0, 3b
4:  beq  x3, x0, 6f
    addi x2, x2, 1
    jal  x0, 2b
5:  addi x5, x5, 1
    addi x6, x1, 0
6:  addi x1, x1, 1
    bne  x1, x4, 1b
    sw   x5, 0(x7)
    sw   x6, 4(x7)
    jal  x0, kernel_done
