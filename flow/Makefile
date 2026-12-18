# Convenience targets for the staged flow in docs/FLOW.md. LIB = SKY130 HD tt liberty file.
LIB ?= $(error set LIB=<path to sky130_fd_sc_hd__tt_025C_1v80.lib>)
sim:      ; ./flow/stage1_sim.sh && python3 qemu/cosim.py && python3 isa/cosim.py
synth:    ; ./prototype/synth_sky130.sh nulmini 32 $(LIB)
formal:   ; sh prototype/equiv.sh $(LIB) 32
pnr:      ; gh workflow run openlane.yml --repo DoguparthiAakash/nul_arch --ref main   # stages 4-6 run in CI
all:      sim synth formal
.PHONY: sim synth formal pnr all
