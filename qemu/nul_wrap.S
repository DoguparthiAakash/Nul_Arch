# NUL image tail: park at kernel_done (the cosim driver stops when pc gets here).
    .text
    .globl kernel_done
kernel_done:
    jal x0, kernel_done
