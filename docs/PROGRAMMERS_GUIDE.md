# NUL programmer's guide (v0.1, draft)

Covers NUL-ISA v0.1 (`docs/architecture/NUL_ISA.md`). Other ISAs in this repo: the legacy independent NUL CISC V0/V1
(`docs/NUL_ISA_V0.md`, `docs/NUL_ISA_V1.md`, core in `Nul_Cpu/`) and the RISC-V subset NUL-mini used for early silicon
experiments. Which one is the long-term mainline is an owner decision (see `docs/index.md`).

## Registers and conventions (proposal)
| Reg | Role | Saved by |
|---|---|---|
| r0 | zero | - |
| r1..r4 | arguments and return values | caller |
| r5..r15 | temporaries | caller |
| r16..r29 | saved registers | callee |
| r30 (lr) | return address (`bl` writes it) | callee saves if it calls |
| r31 (sp) | stack pointer, grows down, 8-byte aligned | callee |

## Assembly syntax
```
loop:   lwp   r4, [r1], 4            ; load word, then r1 += 4
        add   r3, r3, r4, lsl 2      ; shifted second operand
        sdot4 r7, r8, r9, r7         ; r7 += 4 x int8 products
        csel  r5, r1, r2, r6         ; r5 = r6 != 0 ? r1 : r2
        cbnz  r4, loop
        ret
```
Pseudo-ops: `nop`, `mov rd, rs`, `li rd, imm32`, `ret`. Comments start with `;` or `//`.

## Running code today
- Reference simulator: `python3 -c "import isa.nulisa as n; ..."` or see `isa/cosim.py` for a complete example.
- Check against QEMU: `python3 isa/cosim.py` (needs qemu-system-riscv32, clang, ld.lld).
- Memory model in the simulator: flat RAM at `0x80000000` (code at the start, data window at `0x80010000`).

## Not yet available
Compiler, assembler binary format (ELF), debugger, interrupts/traps, system registers, floating point. These are on the roadmap
(`docs/ROADMAP.md`); until then programs are hand-written assembly.
