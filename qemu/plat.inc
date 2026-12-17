# Platform glue shared by all kernels. Kernels use ONLY the NUL-mini subset
# (add sub and or xor addi andi ori xori beq bne blt bge bltu bgeu lw sw lui jal jalr)
# and registers x1..x6; x7 is the data base pointer (word RAM at x7+0 .. x7+0x7C).
.macro INIT
#ifdef QEMU
    lui  x7, 0x80010          # RAM base used on the QEMU virt machine
#else
    addi x7, x0, 0            # NUL data RAM is at address 0
#endif
.endm
