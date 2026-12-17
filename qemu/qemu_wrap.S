# QEMU virt tail: save x1..x6, dump 38 words (32 RAM + 6 regs) as hex on the UART, power off.
    .text
    .globl kernel_done
kernel_done:
    sw x1, 0x80(x7)
    sw x2, 0x84(x7)
    sw x3, 0x88(x7)
    sw x4, 0x8c(x7)
    sw x5, 0x90(x7)
    sw x6, 0x94(x7)
    lui  t0, 0x10000          # UART (ns16550) at 0x10000000
    addi t1, x7, 0
    addi t2, x7, 152          # 38 words
1:  lw   a0, 0(t1)
    addi a1, x0, 28
2:  srl  a2, a0, a1
    andi a2, a2, 15
    addi a3, x0, 10
    blt  a2, a3, 3f
    addi a2, a2, 87           # 'a'-10
    jal  x0, 4f
3:  addi a2, a2, 48           # '0'
4:  sb   a2, 0(t0)
    addi a1, a1, -4
    bge  a1, x0, 2b
    addi a2, x0, 10
    sb   a2, 0(t0)
    addi t1, t1, 4
    bne  t1, t2, 1b
    lui  t0, 0x100            # sifive_test finisher at 0x100000
    lui  t1, 5
    addi t1, t1, 0x555        # 0x5555 = PASS/poweroff
    sw   t1, 0(t0)
5:  jal  x0, 5b
