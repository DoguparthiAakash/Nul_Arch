# NULASM: the NUL assembler (v0.1)

Source: `isa/nulasm.py`. Tests: `isa/test_nulasm.py`, `isa/cosim.py`. Labels: Implemented (assembler and simulator), Verified against QEMU (translated).
There is no RTL for NUL-ISA yet, so hardware loops exist in the simulator and the assembler only.

## Why a new front end
The first NUL-ISA tools accepted only plain instructions. NULASM adds what a programmer needs to write real programs quickly and
with few instructions, because every instruction fetched costs energy: constants, macros, data, readable shortcuts, an optimizer that
reports what it did, a disassembler, and a relative-energy report.

## Using it
```
python3 isa/nulasm.py prog.nul --list --run          assemble, show listing, run on the simulator
python3 isa/nulasm.py prog.nul -O --energy           optimize (with a report), run, print relative energy
python3 isa/nulasm.py prog.nul --map --hex out.hex   symbol map, write a hex image (one 32-bit word per line)
python3 isa/nulasm.py --disasm out.bin               disassemble a binary
python3 isa/nulasm.py prog.nul -D FAST --lint --stats  define a symbol; warn about unused labels, writes to r0, unreachable code; instruction mix
```
Errors name the file, line and source text, and suggest a fix where possible, for example `unknown instruction 'addd' (did you mean 'add'?)`.

## Language
| Feature | Syntax |
|---|---|
| Comments | `; text` or `// text` |
| Constants | `.equ NAME, expression` (expressions: `+ - * / << >> & \| ^ ~`, brackets, `hi(x)`, `lo(x)`). Predefined: `DATA_BASE`, `STACK_TOP` |
| Sections | `.text`, `.data` (data starts at 0x80010000) |
| Data | `.word`, `.half`, `.byte` lists, `.space n`, `.align n` (power of two), `.ascii "s"`, `.asciz "s"` |
| Macros | `.macro name a, b` ... `.endm`; use `\a` for an argument and `\@` for a number unique to each use |
| Register names | `r0` to `r31`, `zero`, `lr`, `sp`, `a0`-`a3` (r1-r4), `t0`-`t10` (r5-r15), `s0`-`s7` (r16-r23), `s8` (r29) |
| Immediates | `#5` or just `5`; expressions allowed |
| Include | `.include "file"` (path relative to the including file, nested up to 10 deep) |
| Conditional assembly | `.if expr`, `.ifdef NAME`, `.ifndef NAME`, `.else`, `.endif`; expressions may use `== != < <= > >=`, `&& \|\| !`; symbols come from `.equ` and `-D NAME[=VALUE]` |
| Repeat | `.rept n` ... `.endr` (nesting allowed) |
| Local labels | `1:` defines, `1b` is the nearest one behind, `1f` the nearest one ahead (reusable numbers) |
| More data | `.string "s"` (same as `.asciz`), `.fill count, size, value` |
| Stop the build | `.error "message"` (only when its branch is active) |
Registers r24 to r28 are used as scratch and loop counters by the QEMU cross-check translator; keep them free in programs that are cross-checked.

## Shortcuts (each expands to real instructions)
| Write | Becomes |
|---|---|
| `li rd, value` / `la rd, symbol` | one `addi` if it fits in 16 bits, else `movhi` and `ori` |
| `mov rd, rs`, `clr rd`, `neg rd, rs`, `not rd, rs` | `or`, `add`, `sub`, `orn` with r0 |
| `inc rd [, n]`, `dec rd [, n]` | `addi` |
| `push a, b`, `pop a, b` | one stack adjust plus the stores or loads |
| `call label`, `ret` | `bl`, `jr lr` |
| `beqz`, `bnez` | `cbz`, `cbnz` |
| `bgt`, `ble`, `bgtu`, `bleu` | the opposite compare with operands swapped |
| `lsl/lsr/asr/ror rd, rs, #n` | `add rd, r0, rs, lsl n` (the shifted operand does it in one instruction); a register amount uses `lslv` and the like |
| `add/sub/and/or/xor/slt/sltu rd, rs, #imm` | the immediate form (`sub` becomes `addi` with a negative value) |
| `mul rd, rs, #2^k` | a shift |
| `min rd, a, b`, `max rd, a, b` | `slt` then `csel`, no branch; `rd` must differ from `a` and `b` |
| `ld`, `st` | `lw`, `sw` |
Too-large immediates are an error with a hint; the assembler never silently uses a scratch register.

## Hardware loops (new in NUL-ISA v0.1)
`loop0 rs, end` and `loop1 rs, end` run the instructions between the loop instruction and the label `end` exactly `rs` times, with no
counter update and no branch instruction in the body. `loop1` is the inner loop. The count register is not changed.
- Count 0 skips the body.
- Two loops may share one end label (the inner one finishes first).
- Rules the assembler checks: the end label is after the loop instruction with a non-empty body; nothing else branches to the end label;
  the body has no call, return, halt or branch that leaves it. A branch inside the body to another place inside it is allowed.
- Energy effect: a normal counting loop spends two instructions per pass (a counter update and a branch). A hardware loop spends none after
  the first setup. Fetches and register reads go down; the loop-back is a small compare in the fetch stage.
- Not done yet: RTL for the loop registers, interaction with interrupts (none exist yet), loops deeper than two levels.

## Optimizer (`-O`)
Each change is printed as `opt: line N: ...`.
| Rule | Example |
|---|---|
| Shift and add into one shifted-operand add | `lsl t, x, 2` then `add t, a, t` becomes `add t, a, x, lsl 2` |
| Remove no-ops | `addi r, r, 0`, `mov r, r`, `nop` |
| Load or store followed by pointer add becomes post-increment | `lw rd, [rb, 0]` then `addi rb, rb, 4` becomes `lwp rd, [rb], 4` |
| Counting loop becomes a hardware loop | `L: body; addi rc, rc, -1; cbnz rc, L` |
The loop rule applies only when the body has no control flow other than inner hardware loops, nothing else branches to the loop start, and the
counter register is overwritten (or the program halts) before it is read again. Otherwise it prints why it kept the loop. The counter keeps
its starting value after a hardware loop instead of ending at zero, so converted loops leave a different (dead) value in that register.
All programs give the same memory and live registers with and without `-O`, checked by `isa/test_nulasm.py`.

## Energy report (assumed weights)
`--energy` runs the program on the simulator and adds up a **relative** energy. Per instruction: 1.0 for fetch and decode, plus a class cost
(simple ALU 0.6, shifted ALU 0.8, multiply 2.0, four-way dot product 3.0, load or store 2.0, indexed 2.2, post-increment 2.4, branch 0.5, taken
branch another 0.5, jump 0.8, hardware loop setup 0.6) and 0.05 for each hardware loop-back. **These weights are assumptions, not measurements.**
They are only meant for comparing two versions of the same program. They will be replaced with switching-activity numbers from gate-level
simulation of a NUL-ISA core once one exists.

## Measured by the tools (simulator, so exact for instruction counts; energy uses the assumed weights)
| Program | Instructions | Relative energy | Change |
|---|---|---|---|
| dot product, plain loops | 190 | 470 | |
| dot product, hardware loops (`-O` produces the same) | 128 | 361 | 33 percent fewer instructions, 23 percent less energy |
| matrix multiply 4x4, plain loops | 788 | 1705 | |
| matrix multiply 4x4, hardware loops for j and k | 733 | 1593 | 7 percent fewer, 7 percent less |
| Fibonacci, plain, then with `-O` | 125 then 86 | 243 then 174 | 31 percent fewer, 28 percent less |
| call-heavy program, plain, then with `-O` | 119 then 110 | 265 then 254 | 8 percent fewer, 4 percent less |
Every program above runs identically in the simulator, a Python model and QEMU (see `isa/cosim.py`).

## Verification
- `isa/test_nulasm.py`: optimizer keeps results on every program; macros, data, shortcuts; error messages; loop rules; disassemble then reassemble every
  program; loop corner cases (zero count, shared end).
- `isa/cosim.py`: ten programs, including hardware loops and a data section, against QEMU and an independent model. A loop count off by one and a
  wrong order of the loop-back code were both caught (the second shows as a QEMU hang, which now fails within 30 seconds).

## Limits
No object file format or linker (single flat image); no `.include`; expressions cannot use code labels (use `call` and branches); macros are text substitution;
the energy weights are assumed; the optimizer is peephole only (no instruction scheduling, no register allocation, no compiler).

## Firmware options (v0.2)
- `--crc`: prints the CRC-32 (IEEE) of the code image, little-endian words: the same value the on-chip CRC engine computes, so firmware can check its own ROM.
- `--max-words N`: fails the build if the image is larger than N words (ROM budget).
- `--rom-verilog NAME:DEPTH:FILE`: writes the image as a combinational Verilog ROM module (`nulasm.rom_verilog`); `tools/build_nxd1_rom.py` uses it for the NXD-1 boot ROM.
- Instruction `wfi` (sleep until the timer interrupt; see NUL_PRIV.md).
