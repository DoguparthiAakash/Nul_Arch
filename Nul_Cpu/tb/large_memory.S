# Exercise data memory above the original 4 KiB test RAM boundary.
.section .text
.globl _start
_start:
    lui  x1, 1
    addi x1, x1, 256
    addi x2, x0, 85
    sw   x2, 0(x1)
    lw   x3, 0(x1)
    bne  x3, x2, fail
    sw   x3, 256(x0)
1:  j    1b
fail:
    addi x3, x0, 3
    sw   x3, 256(x0)
2:  j    2b
