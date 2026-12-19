# Verification and evidence

Every claim carries one label: Specified, Modeled, Implemented, Verified, Synthesized, Fabricated, Measured. Nothing is
Fabricated or Measured. This page lists what has been checked and how.

| Item | Check | Result |
|---|---|---|
| NUL-mini rev 3 RTL | random + directed programs vs Python reference, XLEN 8 and 32; mutation tests | 0 mismatches; mutants caught |
| NUL-mini netlist | gate-level sim, Yosys formal equivalence | pass at XLEN 8 and 32 |
| NUL-mini on QEMU | 7 kernels, RAM/regs/instruction count vs QEMU RISC-V | match |
| NUL-P1 pipeline | every committed instruction and store sequence vs reference; 5 hazard and 3 predictor mutants | 0 mismatches; mutants caught (after adding a directed predictor test) |
| NUL-ISA v0.1 | assembler/ISS vs Python oracle vs QEMU (translated) on 6 programs | match |
| NUL-PHM | 8 scenario testbench with invariants | pass; 3 of 4 mutants caught, 1 redundant |
| Physical (SKY130, OpenLane CI) | DRC, LVS, antenna, multi-corner timing | DRC/LVS 0; timing in `NXD0_PROTOTYPE.md` 6b-6e; NUL-P1 not closing above about 90 MHz at the slow corner |

Known limits: assumed SDC, vectorless power, GDS not opened by the assistant, no silicon, no GPU/TPU/NPU hardware, no compiler.
Run everything: `prototype/build_all.sh <liberty>`, `qemu/cosim.py`, `isa/cosim.py`, `flow/stage1_sim.sh`.
