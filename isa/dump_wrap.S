# Appended to translated programs: save x1..x31 after RAM window, then dump 96 words on the UART and power off.
    .text
    .globl nul_dump
nul_dump:
    lui  x28, 0x80010
    sw x1,  0x104(x28)
    sw x2,  0x108(x28)
    sw x3,  0x10c(x28)
    sw x4,  0x110(x28)
    sw x5,  0x114(x28)
    sw x6,  0x118(x28)
    sw x7,  0x11c(x28)
    sw x8,  0x120(x28)
    sw x9,  0x124(x28)
    sw x10, 0x128(x28)
    sw x11, 0x12c(x28)
    sw x12, 0x130(x28)
    sw x13, 0x134(x28)
    sw x14, 0x138(x28)
    sw x15, 0x13c(x28)
    sw x16, 0x140(x28)
    sw x17, 0x144(x28)
    sw x18, 0x148(x28)
    sw x19, 0x14c(x28)
    sw x20, 0x150(x28)
    sw x21, 0x154(x28)
    sw x22, 0x158(x28)
    sw x23, 0x15c(x28)
    sw x29, 0x174(x28)
    sw x30, 0x178(x28)
    sw x31, 0x17c(x28)
    lui  t0, 0x10000
    addi t1, x28, 0
    addi t2, x28, 384          # 96 words
1:  lw   a0, 0(t1)
    addi a1, x0, 28
2:  srl  a2, a0, a1
    andi a2, a2, 15
    addi a3, x0, 10
    blt  a2, a3, 3f
    addi a2, a2, 87
    j    4f
3:  addi a2, a2, 48
4:  sb   a2, 0(t0)
    addi a1, a1, -4
    bge  a1, x0, 2b
    addi a2, x0, 10
    sb   a2, 0(t0)
    addi t1, t1, 4
    bne  t1, t2, 1b
    lui  t0, 0x100
    lui  t1, 5
    addi t1, t1, 0x555
    sw   t1, 0(t0)
5:  j    5b
