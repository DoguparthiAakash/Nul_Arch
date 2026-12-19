# NUL architecture

NUL is an open, clean-sheet processor architecture project: low power, fault tolerance, and honest, reproducible claims.
This site is built from the repository (`docs/`); numbers come from the evidence ledger, not from marketing.

## Status at a glance
| Area | State | Label |
|---|---|---|
| Single-cycle RV-lite core NUL-mini rev 3 | RTL, synthesized, hardened in OpenLane (SKY130), DRC/LVS clean | Verified, Synthesized |
| 5-stage pipelined core NUL-P1 | RTL, verified vs reference; about 90 MHz at slow corner, not closing higher | Verified, Synthesized |
| NUL-ISA v0.1 (own ISA) | spec, assembler, simulator, QEMU cross-check | Specified, Implemented |
| NUL-PHM power and health manager | RTL + testbench | Implemented (simulation only) |
| Voltage regulation, GPU/TPU/NPU, compiler, OS | planned | Specified at most |
| Silicon | none | - |

## Which ISA is which
| Name | What it is | Where |
|---|---|---|
| NUL CISC V0/V1 | earlier independent NUL ISA and its core | `docs/NUL_ISA_V0.md`, `docs/NUL_ISA_V1.md`, `Nul_Cpu/` |
| NUL-ISA v0.1 | new RISC-style ISA with shifted operands, indexed/post-increment addressing, `csel`, `madd`, `sdot4` | `docs/architecture/NUL_ISA.md`, `isa/` |
| NUL-mini / NUL-P1 | RISC-V RV32I subset cores used to learn the full RTL-to-GDS flow | `rtl/` |
Which one becomes the mainline is open; the owner has called `Nul_Cpu/` the canonical core and also asked for an own ISA.
Reconciling these is the next architecture decision.

## Read next
- [Programmer's guide](PROGRAMMERS_GUIDE.md), [ISA reference](architecture/NUL_ISA.md)
- [Resilience and power (NUL-PHM)](architecture/NUL_RESILIENCE_POWER.md), [power architecture](architecture/POWER_ARCHITECTURE.md)
- [Chip map and layout guide](architecture/CHIP_MAP.md), [design flow](FLOW.md), [GDS ledger](GDS_LEDGER.md)
- [Verification and evidence](VERIFICATION.md), [industry gap](INDUSTRY_GAP.md), [GHz roadmap](architecture/GHZ_ROADMAP.md)
- [Updates log](UPDATES.md), [references and trademark policy](REFERENCES_AND_TRADEMARKS.md)

## Contributing
One repository, one branch (`main`), every change logged in `UPDATES.md` with an evidence label. Compare only against our own
baselines or open, reproducible designs; no unmeasured claims against named products.
