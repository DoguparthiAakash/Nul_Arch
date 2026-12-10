# L3: RTL structure

```mermaid
flowchart TB
  subgraph nxd0_top
    rom["rom[0:63]  (initial $readmemh)"]
    ram["ram[0:63]  (sync write, async read)"]
    subgraph nulmini["nulmini #(XLEN)"]
      dec["decode: is_op is_imm is_br is_lw is_sw is_lui is_jal"]
      immg["imm_i imm_s imm_b imm_u imm_j"]
      rf["rf[0:7]  (entry 0 never written)"]
      alu["s1 s0 select, sub, sum, y"]
      wbm["wb mux  (lw / lui / jal / alu)"]
      pcn["pc_next  (taken / jal / pc+4)"]
    end
  end
  rom -->|inst| dec
  dec --> immg
  dec --> rf
  rf --> alu
  alu --> wbm
  wbm --> rf
  dec --> pcn
  immg --> pcn
  nulmini -->|dmem_*| ram
```

Module list: `nxd0_top` (ROM, RAM, wiring) and `nulmini` (all logic).
`XLEN` is a parameter; 8 and 32 are verified.

Verification at this layer: `prototype/rtl_check.py` compares registers, PC
and final data memory with a Python reference (`XLEN=8|32`, random programs,
directed carry test, mutation-checked). Source: `rtl/`.
Diagram: [L3_rtl.svg](../diagrams/L3_rtl.svg)
