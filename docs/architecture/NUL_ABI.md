# NUL ABI v0.1 (draft)

Status: **Specified**, written from what NULCC does today (`site/public/assets/nulcc.js`) plus the proposal in `ABI_AND_MEMORY_MAP.md`. It is the first step of the toolchain plan in `NUL_PACKAGING.md`. Nothing here is a stable interface yet; the items marked *open* must be decided before an LLVM or GCC back end is written.

## Data types (32-bit, little-endian, ILP32)

| C type | Size and alignment | Notes |
|---|---|---|
| char, short, int, long, pointer | 1, 2, 4, 4, 4 bytes, naturally aligned | `char` signed by default (*open*) |
| long long | 8 bytes, 4-byte aligned | **not supported by NULCC yet**; a back end would lower it to pairs |
| float, double | 4, 8 bytes | **no floating point in NUL-ISA yet**; soft-float library first |
| struct, union | alignment of the largest member | **not supported by NULCC yet** |

Misaligned loads and stores are a simulator error today (*open*: trap, or support in hardware).

## Registers

| Register | Role | Preserved across calls |
|---|---|---|
| r0 | constant zero | n/a |
| r1 to r4 | arguments, return value (r1; r2 for a second word) | no |
| r5 to r15 | temporaries | no |
| r16 to r23 | saved registers | **yes** (callee) |
| r24 to r28 | reserved: assembler/compiler scratch (r24 to r26 spill sources, r27 spill destination, r28 console pointer in the bring-up runtime) | no |
| r29 | saved register | yes |
| r30 (lr) | return address | callee saves it if it calls |
| r31 (sp) | stack pointer, grows down, 8-byte aligned at calls | yes |

Open: the proposal in `ABI_AND_MEMORY_MAP.md` lists r16 to r29 as saved; NULCC uses r24 to r28 as scratch, so a real ABI should either move the scratch registers out of the assembler's reach or shrink the saved set. A back end needs one answer.

## Calls

- Up to 4 integer arguments in r1 to r4, in order. NULCC rejects more than four; the proposal puts the rest on the stack.
- Direct call: `bl label` (return address in lr). Indirect call: `blr rs`. Return: `ret`.
- Result in r1. A caller assumes r1 to r15 are destroyed by any call.

## Stack frame (as NULCC emits it)

```
higher addresses
  caller's frame
  --------------------  <- sp on entry
  saved lr (only if the function calls)
  saved registers (r16..r29 actually used)
  spill slots (4 bytes each)
  local arrays and address-taken locals
  --------------------  <- sp after the prologue, 8-byte aligned
lower addresses
```

The prologue is `addi sp, sp, -N` then the stores; the epilogue reverses it. Leaf functions with nothing to save have no frame.

## Program image and memory

- Programs link at 0x80000000, data at 0x80010000, stack top 0x80030000 (bring-up map; see `ABI_AND_MEMORY_MAP.md`).
- Entry `_start` sets sp and calls `main`; in package mode it is a stub that returns to the caller (NUL-OS).
- System calls (NUL-PRIV): `syscall` with the number in r1 and one argument in r2, result in r1 (`NUL_PRIV.md`). Linux would need a larger convention (6 arguments, errno); *open*.

## Object files and linking (not defined yet)

There is no object format: the assembler writes a flat image. A real toolchain needs:

1. ELF32, little-endian, machine number to be assigned (a private value until then).
2. Relocation types, minimum set: 32-bit absolute, `movhi`/`ori` pair high and low halves (the `la`/`lal` pseudo-instructions), PC-relative branch (`b`, `bl`, conditional), `Zbi` compare-branch immediates.
3. Sections `.text .rodata .data .bss`, symbol table, and a linker script for the bring-up map.
4. Thread-local storage, dynamic linking, PIC: **not defined**; no-MMU Linux needs FDPIC or fixed addresses first.

## Evidence

| Claim | Label |
|---|---|
| Register use, calls and frame layout above match NULCC output | Implemented, tested by `tools/test_nulcc.py` against gcc and the RTL |
| Everything under "Object files and linking" | Specified, not built |
| Any back end for LLVM or GCC | not started |
