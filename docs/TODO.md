# Prioritized TODO

Completed: clean `-Wall` lint baseline, traced Verilator build, directed backpressure smoke, unknown-opcode test, and 105-commit Python ISS comparison.

## Open TODOs

1. Add per-module self-checking tests for ALU, register state, decoder/illegal encodings, and LSU byte lanes.
2. Add more wait-state patterns plus assertions that every ready/valid request remains stable and every store/RMW has exactly one side effect.
3. Expand stack-boundary, negative displacement, and misalignment tests; add loop-oriented software tests.
4. Add seeded random instruction generation and opcode/branch/memory coverage counters.
5. Define recoverable trap, interrupt, CSR, and privilege behavior before growing the ISA.
6. Measure synthesis area, critical path, switching activity, benchmark throughput, energy per instruction, and thermal behavior against an ARM baseline under matched conditions.
7. Evaluate a throughput pipeline only after measured power/performance tradeoffs are available.
