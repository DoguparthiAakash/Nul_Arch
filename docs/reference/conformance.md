# Conformance and Test Suite

**Status:** Ratified, version 0.1 for the NUL-ISA base conformance suite as it exists today. Hardware conformance tests are Unratified.

Conformance is how a claim like "this core runs NUL-ISA" is made checkable. The method is the one used across the industry: a reference model, test programs with known answers, and an independent machine that must agree.

## Parts

| Part | What it checks | Command |
|---|---|---|
| Reference simulator | Defines the behavior (`isa/nulisa.py`) | `python3 isa/nulisa.py` |
| Assembler tests | Language features, error messages, optimizer keeps results, disassemble-reassemble round trip, loop corner cases | `python3 isa/test_nulasm.py` |
| QEMU cross-check | Ten programs: simulator, a Python oracle and QEMU (after translation to a RISC-V program) agree on registers and memory | `python3 isa/cosim.py` and `NULASM_O=1 python3 isa/cosim.py` |
| Browser simulator check | An independent JavaScript implementation matches the Python one on every program, including machine words from the assembler | `python3 site/test_nulcore.py` |
| Instruction reference | Every example in the manual assembles to the encoding printed | `python3 tools/gen_isa_reference.py` |

## Programs

`bits`, `bsort`, `bytesum`, `calls`, `dot`, `dot_hw`, `fib`, `loops_nested`, `matmul`, `matmul_hw`, plus eleven examples on the simulator page. Together they use every instruction group.

## Proof that the suite can fail

| Deliberate bug | Caught by |
|---|---|
| Hardware loop count off by one | Assembler tests, QEMU cross-check, browser check |
| Loop-back code in the wrong order in the translator | QEMU cross-check (hang, now fails within 30 seconds) |
| `clz` result off by one | Browser check |

## How a hardware core is tested

1. Run the same programs in the RTL simulation and compare registers and memory at halt with the reference simulator.
2. Run random programs against the reference model (as the existing core tests do for NUL-mini and NUL-P1).
3. Check reserved cases: illegal opcode, misaligned access, store into code.
4. For Zlp: every loop corner case in the assembler tests.
5. Record the result with its evidence label.

## Gaps

No test of reserved-instruction behavior in hardware (nothing to run on yet); no multi-core ordering tests; no random instruction generator for NUL-ISA (the existing random generators target the current RTL subset); the QEMU cross-check covers what RISC-V can express, so Zlp is checked through translation to counters and branches.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | Suite recorded as ratified for the base set. |
