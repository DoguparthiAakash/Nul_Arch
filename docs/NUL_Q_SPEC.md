# NUL-Q: quantum coprocessor extension (Phase 0 specification + reference simulator)

Status: **specification v0.1 + JavaScript reference implementation**
(`js/nulcpu.js`, opcode `0x3E`). There is no RTL, no RTL simulation, no synthesis
and no silicon for NUL-Q. Per the repository evidence rules, nothing in this
document is a claim about physical hardware.

## 1. Motivation

NUL-X targets a clean-sheet architecture with room for domain extensions. NUL-Q
adds a small quantum-logical execution unit to the ISA so that quantum circuits
can be expressed, scheduled and co-simulated in the same instruction stream as
classical NUL code - the same way a classical CPU drives a quantum processing
unit (QPU) in real quantum systems (control processor + QPU). This is the
software-architecture layer of that split.

## 2. Programming model

- NUL-Q state: a pure statevector of `n` qubits, `1 <= n <= 16`
  (2^16 amplitudes; each amplitude is one complex number).
- The classical GPR file is untouched by gates; only `qmeas` / `qprob`
  write to GPRs.
- `qinit n` re-initializes the state to |0...0> (the qubit count is an
  immediate operand, not a register, in v0.1).
- Measurement is destructive and collapses the state (Born rule).

## 3. Instruction encoding (Q format)

All NUL-Q instructions use opcode `0x3E`:

```
31        26 25      21 20      16 15        3 2      0
+----------+----------+----------+------------+--------+
|  0x3E    | qa       | qb       | theta16    |   fn   |
+----------+----------+----------+------------+--------+
```

- `qa` [25:21]: qubit A - or the destination GPR for `qmeas`/`qprob`
- `qb` [20:16]: qubit B - or the measured qubit for `qmeas`/`qprob`
- `theta16` [15:0]: 16-bit unsigned fixed-point angle,
  theta = theta16 / 65536 * 2*pi (used by `qrx`, `qrz`)
- `fn` [3:0]: function code

| fn | mnemonic | operands | semantics |
|----|----------|----------|-----------|
| 0  | `qinit`  | n        | reset state to \|0..0\> with n qubits |
| 1  | `qx`     | a        | Pauli-X on qubit a |
| 2  | `qz`     | a        | Pauli-Z on qubit a |
| 3  | `qh`     | a        | Hadamard on qubit a |
| 4  | `qt`     | a        | T (pi/8) gate on qubit a |
| 5  | `qrx`    | a, theta | Rx(theta) on qubit a |
| 6  | `qrz`    | a, theta | Rz(theta) on qubit a |
| 7  | `qcx`    | a, b     | CNOT, control a, target b |
| 8  | `qswap`  | a, b     | SWAP a and b |
| 9  | `qmeas`  | rd, a    | measure qubit a destructively; 0/1 into GPR rd |
| 10 | `qprob`  | rd, a    | P(a=1) scaled by 65536 into GPR rd (non-destructive) |

Assembler syntax: gate operands are raw qubit indices
(`qh 0`, `qcx 0, 1`, `qrx 0, 32768`); `qmeas r1, 0` writes to GPR r1.

## 4. Reference implementation

`js/nulcpu.js` implements NUL-Q as a dense statevector simulator
(`QuantumUnit`): single-qubit gates are applied as 2x2 complex matrix-vector
products over the amplitude pairs of qubit a; `qcx` swaps amplitude pairs;
`qmeas` samples the Born rule and renormalizes. Cost per gate is O(2^n) -
identical asymptotics to qsim/Qiskit Aer's `statevector` method.

Verified properties (see `test_nulcpu_js.js`):

- Bell state: P(q0=1) = 32768/65536 and full q0/q1 correlation after collapse
- X gate: deterministic flip, P(1) = 1
- Z on |+>: no probability change (phase is unobservable in P)
- Rx(pi): P(1) = 1
- 8-qubit register: untouched qubit stays at P(1) = 0
- GHZ construction via H + CX chain: only |000> and |111> populated
- Measurement collapse preserves normalization

## 5. What NUL-Q is not (evidence rules)

- NUL-Q is **not** a claim of quantum speedup. The JS reference executes
  quantum circuits *by classical simulation*, which is exponentially more
  expensive than a physical QPU would be for wide circuits.
- No power, heat or performance comparison with ARM CPUs or TPU accelerators
  is claimed or implied. No NUL silicon exists; such numbers cannot exist
  before fabrication and measurement (see README evidence rules and
  docs/COMMERCIAL_SOC_SCOPING.md).
- Noise, decoherence and error correction are out of scope for v0.1. The
  simulator is ideal (noiseless), like textbook statevector simulators.

## 6. Roadmap

- v0.2: multi-qubit measurement (`qmeas` on registers), arbitrary Rz-angle
  from GPR, `qcphase` (controlled-phase).
- v0.3: bit-packed stabilizer simulator for Clifford circuits (O(n) memory),
  selected automatically by the core when a circuit stays in the Clifford
  group.
- RTL: none until the NUL-X RV-lite core itself has RTL; NUL-Q RTL would
  target a memory-backed coprocessor tile, not a fused pipeline.
