# NUL RV32I baseline TODO

## P1 — ISA behavior and architectural limits

- Decide the v0 execution environment's misaligned load/store behavior. Either add byte-split accesses with directed cross-word regressions or define precise misalignment exceptions; `rv32ui-ma_data` currently fails its first misaligned `LH` check.
- Add an architectural trap path for `ECALL` and other synchronous exceptions. `ECALL` is currently illegal and `EBREAK` is a simulation stop, not a privilege trap.
- Keep `FENCE.I` unsupported unless Zifencei is added to the contract. If added, implement its fetch/data synchronization behavior and require `rv32ui-fence_i` to pass without an illegal indication.
- Add Zicsr only with explicit CSR state, reset rules, privilege behavior, and trap tests; it remains deferred in v0.

## P2 — Verification depth

- Add self-checking per-module benches for ALU, register file, decoder, and LSU. The current committed tests are whole-core programs.
- Add randomized RV32I instruction streams and opcode/hazard coverage counters, preserving seed and failing seed on error.
- Extend whole-core tests with function-call/return sequences and longer loops, and compare every retirement against the ISS.
- Make the ISS reject malformed encodings explicitly and model architectural traps once those features exist. Current compare mode targets the supported RV32I baseline and test-only `tohost` completion.
- Add a reproducible `rv32ui` runner target or script that locates the upstream source checkout and recreates the test-only environment adapter; the detailed run report is committed, while the fetched upstream tree and adapter run artifacts currently live under ignored `build/`.

## P3 — Power and physical implementation

- Measure switching activity on representative programs before changing RTL for power. Then isolate idle ALU operands and add safe enables for idle pipeline/auxiliary state where they preserve handshakes and retirement behavior.
- Do not gate clocks with combinational `clk & enable`; if clock gating is later needed, use a synthesis-supported integrated clock-gating cell and verify its enable timing.
- Add a documented synthesis/area/power flow when a target library and clock constraints are selected. No power or thermal result is currently measured for this baseline.
