# NUL object files and the linker

Status: **Implemented** (`isa/nulasm.py` object mode, `tools/nuld.py`, tested by `tools/test_nuld.py`). Machine number `0x4E55` is private until one is assigned. This is the base the LLVM/GNU back ends will target: they emit the same ELF relocatable objects.

## Workflow

```
python3 tools/nuld.py -c main.nul -o main.o          assemble to a relocatable object
python3 tools/nuld.py -c lib.nul  -o lib.o
python3 tools/nuld.py main.o lib.o -o prog.elf --map   link; run with: python3 tools/nulelf.py --run prog.elf
```

Source directives: `.global name` exports a symbol, `.extern name` imports one. Code is laid out from `0x80000000` and data from `0x80010000`, object after object, data aligned to 4 bytes. The entry symbol is `main` (option `-e`).

## What may refer to another object

| Form | Relocation |
|---|---|
| `li/la/lal rd, sym` or `sym+const` (label or extern, always two words in object mode) | `HI16` on the `movhi`, `LO16` on the `ori` |
| `bl sym` / `b sym` / `call sym` to an extern | `CALL26` |
| `.word sym` or `sym+const` in `.data` | `ABS32` |

Everything else must be a constant expression. Conditional branches cannot target an extern (their range is 16 bits or less); branches to labels in the same file are resolved when assembling, since text is concatenated without reordering. The optimizer is off in object mode so relocation positions stay valid.

| Type | Value | Patched | Formula (S symbol, A addend, P patched address) |
|---|---|---|---|
| ABS32 | 1 | data word | S + A |
| HI16 | 2 | low 16 bits of the word | (S + A) >> 16 |
| LO16 | 3 | low 16 bits of the word | (S + A) & 0xFFFF |
| CALL26 | 4 | low 26 bits | (S + A - P) / 4, signed, range checked |

## Object layout

ELF32, `ET_REL`, sections `.text`, `.data`, `.symtab` (locals first), `.strtab`, `.shstrtab`, `.rel.text`, `.rel.data`. Relocations use `SHT_REL`: the addend is stored in the place being patched (data word, or the 16-bit field of the `ori`; a HI16 reads the addend from the LO16 word that follows it). `readelf -h -r -s` reads the objects.

## Linker errors

Reported with a message, never silently resolved: undefined symbol, duplicate global definition, missing entry symbol, call out of range.

## C programs in several files

```
python3 tools/nucc.py main.c util.c -o prog.elf       NULCC -> objects -> link with lib/crt0.nul and lib/libnul.c
python3 tools/nucc.py -c util.c -o util.o              one object (NULCC `--obj`)
python3 tools/nulelf.py --run prog.elf
```

In object mode NULCC emits no start-up code and writes `.global` for every non-`static` function and variable and `.extern` for prototypes and `extern` variables. `lib/crt0.nul` supplies `_start` (stack, console pointer, `bl main`, `hlt`). `lib/libnul.c` is a small library (strlen, strcmp, strncmp, strcpy, memcpy, memset, memcmp, abs, atoi) written for the integer subset NULCC supports; it is not a libc. Library calls need prototypes in the caller, as in C. `tools/test_nucc.py` builds a two-file program plus the library at three optimization settings and compares its output with the same files built by the host gcc: identical.

## Not done

Archives (`.a`), sections other than text and data (`.rodata`, `.bss`, `.init_array`), shared objects and PIC, linker scripts, garbage collection of unused sections, debug info, relocations for 16-bit branch targets across objects, PC-relative `la`, and `.rodata`/`.bss` for compiler output (zero-filled arrays currently occupy file space). Structs, floating point and more than four arguments are still outside NULCC.

Why this order: the linker is what lets musl, a kernel and applications be built separately. The back end that produces these objects is the next step.
