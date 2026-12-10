# L1: Chip level (`nxd0_top`)

```mermaid
flowchart LR
  clk([clk]) --> TOP
  rst([rst]) --> TOP
  sel([dbg_sel 3b]) --> TOP
  subgraph TOP["nxd0_top"]
    direction LR
    ROM["Boot ROM\n64 x 32 bit"]
    CORE["NUL-mini core\n(nulmini)"]
    RAM["Data RAM\n64 words"]
    ROM -- "inst[31:0]" --> CORE
    CORE -- "pc" --> ROM
    CORE -- "dmem_addr, wdata, we" --> RAM
    RAM -- "dmem_rdata" --> CORE
  end
  TOP --> pc([pc])
  TOP --> dbg([dbg_reg])
```

| Pin | Dir | Width | Meaning |
|---|---|---:|---|
| clk | in | 1 | clock |
| rst | in | 1 | synchronous reset (PC to 0) |
| dbg_sel | in | 3 | register to observe (0 reads 0) |
| pc | out | XLEN | program counter |
| dbg_reg | out | XLEN | selected register value |

Memories: boot ROM 64 x 32 bit (`prototype/prog.hex`), data RAM 64 words.
Source: `rtl/nxd0_top.v`. Diagram: [L1_chip.svg](../diagrams/L1_chip.svg)
