# NUL-Q: classical support for quantum computing

Status: **Specified**. Nothing in this document is built, synthesized or measured. The statevector simulator on the site (`/quantum`) is ordinary JavaScript and is **Verified** against known results (`site/test_qsim.js`).

## What this can and cannot claim

A quantum computer gets its power from physical qubits whose combined state is described by 2^n amplitudes. A classical chip must store and update all 2^n amplitudes explicitly. Memory and work double with every qubit, so no classical design, NUL or otherwise, can follow a general circuit past roughly fifty qubits. NUL-Q therefore does **not** compute anything a quantum computer cannot, and it makes no claim to do what any other chip cannot. Its aim is to make three classical jobs cheaper and more predictable in energy:

| Job | Why it needs a classical chip | Where NUL helps |
|---|---|---|
| Circuit simulation | Test algorithms and hardware before they run on a QPU; small circuits are exact | Complex multiply-add throughput, memory streaming |
| Error-correction decoding | Syndromes arrive every microsecond or so and must be decoded in real time | Bit manipulation, small lookup tables, fixed latency |
| Control and readout | Pulse sequences, timing, and classifying readout signals | Deterministic timing, fast loops, fixed-point DSP |

## Simulation: where the time goes

For a single-qubit gate on n qubits the state vector is walked in pairs. Each of the 2^(n-1) pairs needs four complex multiplications and two complex additions, so 2^(n+1) complex multiplications per gate, as counted by the site simulator. Controlled gates and swaps move data and need no multiplication. The loop is regular and streams through memory in strides of 2^q, so the cost is dominated by multiplier throughput for small n and by memory bandwidth for large n.

## Proposed extension Zcx (Unratified, Specified only)

Complex values are packed as two 16-bit signed fixed-point halves in one 32-bit register (real in the low half, imaginary in the high half). Single precision floating point is a later extension.

| Instruction | Meaning |
|---|---|
| `cmul rd, rs1, rs2` | rd = rs1 times rs2, complex, rounded |
| `cmac rd, rs1, rs2` | rd = rd + rs1 times rs2, complex |
| `cbfly rd, rs1, rs2` (pair of registers) | one 2-point butterfly: (a, b) becomes (a + w b, a - w b) |
| `cconj rd, rs1` | complex conjugate |

Fixed-point 16-bit amplitudes limit accuracy to about 4 decimal digits. That is enough for small demonstration circuits and for QFT-style transforms, and not enough for deep circuits. This is a stated limit, not an unknown.

## Decoding

Error-correcting codes such as the surface code produce a syndrome each round. Decoders (minimum-weight matching, union-find) are graph algorithms with irregular memory access. NUL's existing pieces apply: `popcnt`, `clz`, `ctz`, bit-field instructions, hardware loops, and a fixed one-instruction-per-cycle core with no cache, so the latency of a decode step is known in advance. No decoder has been written for NUL yet.

## Control and readout

Qubit control needs timed pulses; readout needs classification of sampled signals. The `sdot4` instruction and a future fixed-point multiply-accumulate suit matched filtering. Real systems place such logic next to the cryogenic hardware, with their own temperature and interface constraints that NUL does not address.

## Plan, in order

1. Done: browser statevector simulator, with operation counts and the memory wall.
2. Next: write a C program (NULCC) that simulates a few qubits using integer fixed-point, count the instructions, and use the pair-mining tool to see whether `cmac` is justified.
3. Then: add Zcx to the simulators and NUL-N1 RTL, co-simulate, and report instruction counts. Only after that make any statement about speed-up, and then only against our own baseline.

## Evidence

| Claim | Label |
|---|---|
| Statevector simulator is correct on Bell, GHZ, Grover, QFT, rotations | Verified, `site/test_qsim.js` |
| Zcx instruction behavior | Specified (this document) |
| Any speed or energy figure for NUL-Q | none yet |
