# L2: Core microarchitecture (NUL-mini rev 2)

Single-cycle, non-pipelined: every instruction fetches, decodes, executes,
accesses memory and writes back in one clock. Simple on purpose; it is the
verification vehicle, not the performance design (that is NUL-P).

```mermaid
flowchart TB
  subgraph FETCH["1 Fetch"]
    PC["PC register"]
    PC4["pc + 4"]
    BRT["pc + offset"]
    NPC{"Next-PC mux"}
    PC --> PC4
    PC --> BRT
    PC4 --> NPC
    BRT --> NPC
    NPC --> PC
  end
  subgraph DECODE["2 Decode and register read"]
    DEC["Decode\nopcode, funct3, rd, rs1, rs2"]
    IMM["Immediate generator\nI, S, B, U, J"]
    RF["Register file\n8 x XLEN, x0 = 0\n2 read ports, 1 write port"]
  end
  subgraph EXEC["3 Execute"]
    OPB{"opb mux"}
    ALU["ALU\nadd sub and or xor"]
    AGU["Address add\nr1 + imm_i or imm_s"]
    CMP["Equality compare\nr1 == r2"]
  end
  subgraph MEM["4 Memory"]
    DM[("Data RAM")]
  end
  subgraph WBK["5 Write-back"]
    WB{"Write-back mux"}
  end
  ROM[("Boot ROM")]
  PC -- pc --> ROM
  ROM -- inst --> DEC
  ROM -- inst --> IMM
  DEC --> RF
  RF -- r1 --> ALU
  RF -- r2 --> OPB
  IMM -- imm_i --> OPB
  OPB --> ALU
  RF --> AGU
  IMM --> AGU
  RF --> CMP
  AGU -- dmem_addr --> DM
  RF -- "r2 = dmem_wdata" --> DM
  DM -- dmem_rdata --> WB
  ALU --> WB
  IMM -- imm_u --> WB
  PC4 -- link --> WB
  WB -- "rd (write)" --> RF
  CMP -- taken --> NPC
  IMM -- "imm_b / imm_j" --> BRT
```

## Instruction set (subset, not full RISC-V)

| Instruction | Encoding class | Writes rd | Write-back source | Memory | Next PC |
|---|---|---|---|---|---|
| add sub and or xor | R (opcode 0110011) | yes | ALU | none | pc+4 |
| addi andi ori xori | I (0010011) | yes | ALU | none | pc+4 |
| lw | I (0000011) | yes | data RAM | read `r1+imm_i` | pc+4 |
| sw | S (0100011) | no | none | write `r2` to `r1+imm_s` | pc+4 |
| lui | U (0110111) | yes | `imm_u` | none | pc+4 |
| jal | J (1101111) | yes | pc+4 (link) | none | pc+imm_j |
| beq | B (1100011) | no | none | none | pc+imm_b if r1==r2 else pc+4 |

Limits: 8 registers (3-bit fields), x0 reads zero, word access only (address
bits 1:0 ignored), no jalr/CSR/traps. Source: `rtl/nulmini.v`.
Diagram: [L2_core.svg](../diagrams/L2_core.svg)
