# NUL-P1 pipeline deep dive

Source: `rtl/nulp1.v`, `rtl/nulp1_x8.v`, `rtl/nulp1_x32.v`. Checker: `prototype/pipe_check.py`. Labels: Verified (against a reference model),
Synthesized (SKY130 in CI). Not gate-simulated or formally checked yet.

## Modules
| Module | Contents | Share of 32-bit area (hierarchical synthesis, 37,358 µm²) |
|---|---|---|
| `nulp1_rf` | 8 registers by XLEN flops, two raw read ports, one debug port | 35 percent |
| `nulp1_exu` | decode, ALU, compare, branch and target arithmetic | 20 percent |
| `nulp1` (top) | control, hazards, pipeline registers, forwarding selects | 44 percent |

## Stages
| Stage | Work |
|---|---|
| Fetch (IF) | Present the program counter to the ROM. Take the redirect target when a branch or jump resolves |
| Decode (ID) | Decode, read registers, bypass write-back data, resolve `jal`, apply the static predictor, precompute forwarding selects |
| Execute (EX) | ALU, compare, branch condition, branch and jump-register targets |
| Memory (MEM) | Data load and store |
| Write-back (WB) | Write the register file |

## Hazards and how each is handled
| Hazard | Mechanism | Cost |
|---|---|---|
| Result needed by the next instruction | Forward from MEM or WB to EX; selects are computed in ID so the mux is cheap | 0 cycles |
| Load followed by a use | One-cycle stall (load-use) | 1 cycle |
| `jal` | Resolved in ID | 1 bubble |
| Conditional branch | Static predictor: backward taken, forward not taken, decided in ID | 0 if right, 2 if wrong |
| `jalr` | Resolved in EX | 2 bubbles |
| Wrong-path instructions | Valid bits cleared; the wide data registers update only on load-use stalls, not on redirects (keeps the slow path short) | |
Cycles per instruction (reference programs): directed branch program 1.96 (was 2.86 before the predictor), directed predictor program 1.42, random programs 1.26 to 1.64.

## Timing (SKY130, tool-reported with an assumed clock constraint)
| Version | Change | 32-bit, 10 ns, slow-corner setup slack |
|---|---|---|
| v1 | first pass | −2.87 ns |
| v2 | precomputed forwarding selects, redirect removed from wide data registers | −0.94 ns |
| v3 | `jal` in ID, static predictor | −1.72 ns |
v3 reduced cycles per instruction but lengthened the clock. The critical path runs from the MEM load register through the forwarding compare to the ALU,
the branch comparison, the redirect and the select of the next program counter.
**Next step:** pre-decode the branch condition in ID and split EX into two stages. Expected result is a shorter clock at the cost of one more cycle on mispredicts. Not done.

## Verification
Every committed instruction and every store is compared with the Python reference model over random programs (seeds 0 to 5) and two directed programs (branches, predictor),
at 8 and 32 bits. Eight deliberately broken variants were caught: no memory forwarding, no write-back forwarding, no load-use stall, single-stage flush, no write-back bypass,
ignored prediction, wrong recovery target, wrong-path word kept. One variant (predict forward instead of backward) correctly still passes because it is only a performance change.

## Limits
Eight registers (RISC-V subset), no interrupts, no cache, ROM and RAM are idealised single-cycle memories. Antenna violations (2 to 4 nets) appear at 32 bits and have not been fixed.
