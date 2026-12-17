# QEMU co-simulation

`python3 qemu/cosim.py` builds each kernel in `qemu/kernels/` twice (NUL image at 0, QEMU virt image at
0x80000000), runs the RTL (`rtl/nulmini.v`, XLEN=32, Yosys CXXRTL) and `qemu-system-riscv32 -M virt`, and
compares final RAM, registers x1..x6 and an independent Python oracle. It also compares the retired
instruction count (QEMU `-singlestep -d exec` trace) with the RTL cycle count.
`GATE_LIB=<sky130 liberty> python3 qemu/cosim.py` runs the synthesized netlist instead of the RTL.

Setup (Ubuntu): `apt-get install qemu-system-misc clang lld llvm g++` and `pip install yowasp-yosys`.

What it proves: functional agreement with a mature RV32I implementation on 7 programs. What it does not:
QEMU is not cycle-accurate, so it says nothing about CPU speed; wall-clock time in QEMU is host speed.
