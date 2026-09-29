.section .text
.globl _start
_start:
  beq x0, x0, target
  .word 0xffffffff
  .word 0xffffffff
target:
  addi x1, x0, 85
  sw x1, 256(x0)
1: j 1b
