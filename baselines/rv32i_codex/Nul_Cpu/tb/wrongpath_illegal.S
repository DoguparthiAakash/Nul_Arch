# Verify an invalid instruction fetched behind a mispredicted branch is
# squashed without leaking an illegal-instruction indication.
.section .text
.globl _start
_start:
    beq  x0, x0, correct_path
    .word 0xffffffff
    .word 0xffffffff
correct_path:
    addi x1, x0, 85
    sw   x1, 256(x0)
1:  j    1b
