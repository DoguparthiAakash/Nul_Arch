# Zp: packed 8-bit integer lanes (SIMD-style extension)

Status: Unratified. Evidence: Implemented (Python and JavaScript simulators, assembler, NUL-N1 RTL), checked by co-simulation. Not synthesized; no speed, power or area numbers.

One 32-bit register holds four signed 8-bit lanes (lane 0 = bits 7:0). Opcode `0x1C`; one cycle each in the single-cycle core.

| Instruction | Format | fn | Effect per lane |
|---|---|---|---|
| `padd8 rd, rs1, rs2` | R | 0 | add, wraps |
| `psub8 rd, rs1, rs2` | R | 1 | subtract, wraps |
| `paddsat8 rd, rs1, rs2` | R | 2 | add, clamp to -128..127 |
| `pmax8 rd, rs1, rs2` | R | 3 | signed maximum |
| `phsum8 rd, rs1` | U | 8 | rd = sum of the four lanes, sign extended |

Other fn values are illegal. No carry crosses a lane. This is the small, always-useful part of SIMD (image, audio and int8 neural-network inner loops); wider vectors, multiply and dot-product lanes are in the NUL-HM model (`NUL_HM.md`) and the engine interface is still to be specified.

Checks: `tools/test_zp.py` (2352 cases against lane values computed independently from this table), JS vs Python (`site/test_nulcore.py`), RTL co-simulation including random programs and two fault-injection mutants (saturation limit, lane sign extension), both caught.

## C intrinsics
NULCC: `__padd8(a,b)`, `__psub8(a,b)`, `__paddsat8(a,b)`, `__pmax8(a,b)`, `__phsum8(a)` compile to the instructions of the same name. Test: `tools/test_intrinsics.py`.
