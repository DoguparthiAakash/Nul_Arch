# Za: atomic word operations

Status: Unratified. Evidence: Implemented (Python and JavaScript simulators, assembler, NUL-N1 RTL); checked by simulation and co-simulation. Not synthesized.

Linux, any multi-core kernel and any lock need an indivisible read-modify-write. Za adds three, opcode `0x1D`, format R (`rd, rs1, rs2`), word size, address in `rs1`:

| Instruction | fn | Effect |
|---|---|---|
| `cas rd, rs1, rs2` | 0 | `old = [rs1]`; if `old == rd` then `[rs1] = rs2`; `rd = old` (rd is the expected value on input) |
| `amoadd rd, rs1, rs2` | 1 | `old = [rs1]`; `[rs1] = old + rs2`; `rd = old` |
| `amoswap rd, rs1, rs2` | 2 | `old = [rs1]`; `[rs1] = rs2`; `rd = old` |

Rules: the whole operation is one retirement, so an interrupt cannot fall in the middle; a misaligned address is reserved (rejected); the access needs write permission, so a user page that is read-only faults with a store fault; the core is single-cycle with combinational read, so the old word and the new store happen in the same cycle. Success of `cas` is read by comparing rd with the expected value you loaded. Why compare-and-swap rather than load-reserved/store-conditional: one instruction, no reservation state to carry across traps. LR/SC can be added later if profiling asks for it.

In a multi-core cluster the cache must hold the line in Modified state for the access (the [coherence model](NUL_COHERENCE.md) already does that for stores); that interaction is not yet modeled.

Checks: `tools/test_za.py` (semantics, reserved cases, 100 random two-hart interleavings where a `cas` spin lock keeps a counter exact at 80, while the same code without the lock loses updates in all 100, so the test can fail); JS vs Python; RTL co-simulation on `za_basic` and random programs; two fault-injection RTL mutants (cas writes on mismatch, amoadd stores the old value) both caught.

## C intrinsics
NULCC: `__cas(ptr, expected, new)` returns the old word (equal to `expected` if the swap happened), `__amoadd(ptr, v)` and `__amoswap(ptr, v)` return the old word. Test: `tools/test_intrinsics.py` (single hart; the two-hart interleaving tests are in `tools/test_za.py`).
