# Getting started

## Look around (no tools)
Read the site overview, then `docs/index.md`. The architecture summary is `docs/architecture/NUL_HOW_IT_WORKS.md`.

## Run the checks on your machine
Needs Python 3, Icarus Verilog, Verilator and Yosys. For the QEMU checks also `qemu-system-riscv32`, `clang` and `ld.lld`.
```
git clone https://github.com/DoguparthiAakash/Nul_Arch && cd Nul_Arch
pip install yowasp-yosys markdown
sh flow/stage1_sim.sh                         # Icarus + Verilator chip test
python3 prototype/rtl_check.py 0 500          # core against reference model (seed, count)
XLEN=32 python3 prototype/pipe_check.py 7 500 # NUL-P1 pipeline against reference
iverilog -g2012 -o /tmp/phm.vvp rtl/nul_phm.v rtl/tb/tb_nul_phm.v && vvp /tmp/phm.vvp
iverilog -g2012 -o /tmp/cl.vvp rtl/nul_phm.v rtl/nulmini.v rtl/nul_cluster.v rtl/tb/tb_nul_cluster.v && vvp /tmp/cl.vvp
python3 isa/cosim.py                          # NUL-ISA against QEMU
```
Everything at once: `prototype/build_all.sh <path to sky130 liberty file>`.

## Write and run a NUL-ISA program
See `docs/PROGRAMMERS_GUIDE.md`; example programs are in `isa/programs/`.

## Get the layout
Each push that closes timing publishes a GitHub release `gds-<design>-<period>ns-<commit>` with the GDS file. Open it in KLayout.

## Rebuild this site
`pip install markdown && python3 site/build.py` then deploy `site/public` (see `site/README.md`).
