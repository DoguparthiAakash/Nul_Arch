# NUL Hybrid V1

NUL Hybrid V1 is the first prototype of the architecture direction discussed
for NUL: keep a compact, predictable fast path for ordinary instructions, add
CISC-style operations that do more work per fetch, and make instruction size
deterministic through a fixed hardware map instead of a byte-by-byte prefix
search.

V1 is not ARM-compatible and does not reuse ARM or RISC-V encodings. It is an
extension of the independent NUL CISC V0 architecture. Every V0 instruction
keeps its encoding and behaviour, so existing NUL V0 programs run unchanged.

The implementation is `Nul_Cpu/rtl/nul_core_v1.v` plus
`Nul_Cpu/rtl/nul_decode_map.v`, wrapped by `Nul_Cpu/tb/nul_soc_v1.v`.

## 1. Why a hybrid size model?

The design uses one instruction stream with two sizes in V1.0:

- **One-word (32-bit) fast forms** hold the common ALU, load/store, stack, and
  control operations, plus new fused and indexed operations.
- **Two-word (64-bit) extended forms** hold instructions that need a full
  32-bit payload, currently `LDIL` and the far fused branch `CMPBRL`.

This is deliberately not "fixed-width mode for small processes and
variable-width mode for large processes". A mode switch adds state, ABI
fragmentation, and decode exceptions. Instead, every instruction in every
process gets its size from the same fixed 256-entry map. The common case stays
one word; the map says immediately when a payload follows.

The map outputs:

| Field | Meaning |
| --- | --- |
| `len_words` | 1, 2, 3, or 4 32-bit words (V1.0 emits 1 or 2) |
| `unit_class` | ALU, LSU, RMW, control, stack, system, or invalid |
| `is_control` | Stop fetching younger instructions until this one resolves |
| `is_legal` | Encoding is defined |

Because the map is consulted as soon as the first word returns, the front end
does not scan for a length prefix. It fetches exactly the words that belong to
the instruction and writes only those words into the instruction queue.

## 2. Front end and power behaviour

V1 replaces the V0 fetch/execute alternation with a two-entry instruction
queue:

1. Fetch the first word at the next PC.
2. Read the fixed map for that word's opcode.
3. If the map says one word, enqueue the instruction immediately.
4. If the map says two words, fetch only the payload word and enqueue both.
5. Execute instructions from the queue while the front end fetches ahead.

The queue is two entries deep. A stream of one-word register ALU operations
can retire one instruction per cycle in simulation instead of the V0
fetch-then-execute cadence. Multi-word instructions pay only for the words the
map declares.

Power/activity rules in the prototype:

- No fetch request is issued when the queue is full, when the core is halted,
  or when fetch is stopped at a control instruction.
- Fetch stops after a control instruction is enqueued and resumes only when
  that instruction redirects the PC. The front end therefore does not fetch a
  speculative path after an unresolved branch.
- Only mapped payload words are written into the queue. There is no fixed
  four-word fetch slot whose unused lanes toggle.
- ALU operands are forced to zero outside the relevant execution phase.
- Memory address adders and the compare-and-branch ALU are qualified by the
  decoded class/operation.
- The execute stage remains in-order and non-speculative. There is no branch
  predictor, cache, or reorder buffer in V1.

These are activity-reduction mechanisms. They are not a measured power or
thermal result; see section 9.

## 3. Programmer-visible state

V1 retains the V0 state:

- Eight 32-bit general registers, `R0` through `R7`. `R0` is writable.
- `R7` is the stack pointer by convention.
- A 32-bit byte-addressed PC.
- Flags `{V, C, N, Z}`.
- Little-endian, byte-addressed memory.

## 4. V0 compatibility

The following V0 encodings and semantics are unchanged:

`NOP`, `HALT`, `LDI`, `LDIL`, `MOV`, `ADD`, `SUB`, `AND`, `OR`, `XOR`, `CMP`,
`SHL`, `SHR`, `SAR`, `LDB`, `LDH`, `LDW`, `LDBU`, `LDHU`, `STB`, `STH`, `STW`,
`ADDM`, `JMP`, `JCC`, `CALL`, `RET`, `PUSH`, `POP`.

See [NUL_ISA_V0.md](NUL_ISA_V0.md) for the shared formats, flags, and stack
contract. V0 programs pass unchanged on the V1 RTL and ISS.

## 5. V1 instruction encodings

Every new instruction is one 32-bit word unless noted. Bits not described as
operands are reserved and must be zero for now.

### 5.1 Fused compare and branch, short: `CMPBR`

```
31        24 23   21 20   18 17      14 13                  0
+------------+-------+-------+----------+---------------------+
|   0x50     |  Rd   |  Rs   |   cond   | signed word disp14 |
+------------+-------+-------+----------+---------------------+
```

Semantics:

```
flags = flags_of(Rd - Rs)
if condition(cond):
    PC = PC + (sign_extend(disp14) << 2)
else:
    PC = PC + 4
```

`CMPBR` does not write a register. It replaces a `CMP` followed by a `JCC` when
the branch is within ±8192 words, saving one fetch, one decode, and one retire
slot. Conditions use the V0 condition codes 0-7.

### 5.2 Fused compare and branch, far: `CMPBRL`

First word:

```
31        24 23   21 20   18 17      14 13                  0
+------------+-------+-------+----------+---------------------+
|   0x51     |  Rd   |  Rs   |   cond   |  reserved (0)      |
+------------+-------+-------+----------+---------------------+
```

Second word: signed 32-bit displacement in 32-bit words, relative to the first
word's address.

Semantics:

```
flags = flags_of(Rd - Rs)
if condition(cond):
    PC = PC + (sign_extend(payload32) << 2)
else:
    PC = PC + 8
```

This is the extended form that uses the map's two-word path. It gives a much
larger branch range than the one-word form.

### 5.3 Indexed word load: `LDWX`

```
31        24 23   21 20   18 17   15 14 13 12                  0
+------------+-------+-------+-------+-----+---------------------+
|   0x52     |  Rd   | base  | index |scale| signed disp13       |
+------------+-------+-------+-------+-----+---------------------+
```

```
address = R[base] + (R[index] << scale) + sign_extend(disp13)
R[d] = memory32[address]
```

`scale` is 0-3, giving byte, halfword, word, and doubleword-scaled indexing.
The address must be four-byte aligned. Flags are unchanged.

### 5.4 Indexed word store: `STWX`

Same layout as `LDWX`, except bits 23:21 name the source register:

```
address = R[base] + (R[index] << scale) + sign_extend(disp13)
memory32[address] = R[source]
```

The address must be four-byte aligned. Flags are unchanged.

### 5.5 General memory read-modify-write: `RMEM`

| Bits | Field |
| --- | --- |
| 31:24 | Opcode `0x54` |
| 23:20 | ALU selector |
| 19:17 | Base register |
| 16:14 | Source register |
| 13 | Reserved (0) |
| 12:0 | Signed displacement |

`ALU` selector:

| Value | Operation |
| --- | --- |
| 0 | ADD |
| 1 | SUB |
| 2 | AND |
| 3 | OR |
| 4 | XOR |
| 5 | SHL |
| 6 | SHR |
| 7 | SAR |

Semantics:

```
address = R[base] + sign_extend(disp13)
memory32[address] = alu(memory32[address], R[src])
flags = flags_of(that operation)
```

The memory word is the left operand, so `RMEM SUB, [R5], R1` computes
`memory - R1`, and the shift forms shift the memory word by `R1[4:0]`. The
address must be four-byte aligned. `ADDM` remains the V0 one-operation subset.
This is a classic CISC read-modify-write form: one instruction performs a
read, ALU operation, flag update, and write.

### 5.6 Load effective address: `LEA`

```
31        24 23   21 20   18 17 13 12                  0
+------------+-------+-------+------+---------------------+
|   0x55     |  Rd   | base  | rsvd | signed disp13       |
+------------+-------+-------+------+---------------------+
```

```
R[d] = R[base] + sign_extend(disp13)
```

No memory access occurs. Flags are unchanged. `LEA` is useful for compact
address construction without a temporary register and without a load.

### 5.7 Conditional move: `CMOV`

```
31        24 23   21 20   18 17      14 13 12                  0
+------------+-------+-------+----------+--+---------------------+
|   0x56     |  Rd   |  Rs   |   cond   |M |  immediate/rsvd     |
+------------+-------+-------+----------+--+---------------------+
```

- `M=0`: source is `R[s]` in bits 20:18; bits 12:0 are reserved.
- `M=1`: source is `sign_extend(imm13)` in bits 12:0; bits 20:18 are reserved.

Semantics:

```
if condition(cond):
    R[d] = source
# otherwise R[d] is unchanged
```

Flags are unchanged. `CMOV` gives branchless select without a control-flow
redirect, which is useful for short unpredictable conditions.

## 6. Fixed map summary

The authoritative implementation is `Nul_Cpu/rtl/nul_decode_map.v`.

| Opcode(s) | Length | Class | Fetch barrier |
| --- | --- | --- | --- |
| `0x00` NOP | 1 | system | no |
| `0x01` HALT | 1 | system | yes |
| `0x10` LDI, `0x12` MOV, `0x20`-`0x28` ALU, `0x55` LEA, `0x56` CMOV | 1 | ALU | no |
| `0x11` LDIL | 2 | ALU | no |
| `0x30`-`0x34`, `0x38`-`0x3a`, `0x52`-`0x53` | 1 | LSU | no |
| `0x3b` ADDM, `0x54` RMEM | 1 | RMW | no |
| `0x40` JMP, `0x41` JCC, `0x48` CALL, `0x49` RET, `0x50` CMPBR, `0x51` CMPBRL | 1 or 2 | control | yes |
| `0x4a` PUSH, `0x4b` POP | 1 | stack | no |
| `0x57`-`0x6f` | reserved | invalid | yes |
| `0x70`-`0x7f` | NUL custom extension space | invalid | yes |

Unknown opcodes are one word long and stop fetch. The execute stage reports
`illegal_instr` and halts before any register or memory side effect.

The map can express 3- and 4-word lengths for future macro operations, but
V1.0 does not define any; the front end and queue currently store the one- and
two-word forms implemented here.

## 7. Instruction-length and PC rules

- Instructions start on 32-bit boundaries and are a whole number of 32-bit
  words.
- `JMP`, `JCC`, and `CALL` displacements remain word-scaled relative to the
  instruction address, as in V0.
- `CMPBR` uses a 14-bit signed word displacement. `CMPBRL` uses a 32-bit
  signed word displacement in its payload.
- `LDIL` and `CMPBRL` are the two-word instructions in V1.0; the PC advances by
  eight bytes after them.
- A misaligned memory access, an illegal encoding, or `POP R7` halts the
  baseline and sets `illegal_instr`. V1 has no recoverable trap model yet.

## 8. Microarchitecture map

| File | Role |
| --- | --- |
| `Nul_Cpu/rtl/nul_decode_map.v` | Fixed 256-entry opcode-to-length/class map |
| `Nul_Cpu/rtl/nul_core_v1.v` | Fetch engine, two-entry queue, execute, LSU, flags, stack |
| `Nul_Cpu/tb/nul_soc_v1.v` | Same flat-RAM test SoC contract as V0 |
| `Nul_Cpu/tb/nul_asm.py` | Assembler for V0 and V1 mnemonics |
| `Nul_Cpu/tb/nul_iss.py` | Reference interpreter and trace comparator |
| `Nul_Cpu/tb/programs/smoke_v1.nul` | Directed V1 integration test |
| `Nul_Cpu/tb/programs/bench_alu.nul` | Straight-line V0-compatible ALU benchmark |
| `Nul_Cpu/tb/compare_cycles.py` | V0/V1 simulation-cycle comparison |
| [NUL_V1_ARCHITECTURE.html](NUL_V1_ARCHITECTURE.html) | Visual RTL block diagram and physical-design status |

## 9. Verification and evidence limits

The V1 directed test covers every new instruction, V0 arithmetic/load/store
paths, flags, stack, calls, and the V0 program regression. `make test-v1`
compares 83 RTL commits instruction-by-instruction with the Python ISS, then
runs the unchanged V0 smoke program (105 matching commits) and the
illegal-instruction test on V1.

`make compare` runs the same V0-compatible images on both RTL models:

| Image | V0 cycles | V1 cycles | Reduction |
| --- | ---: | ---: | ---: |
| `smoke.hex` (control- and memory-heavy) | 243 | 220 | 23 (9.5%) |
| `bench_alu.hex` (69 mostly straight-line instructions) | 139 | 93 | 46 (33.1%) |

The ALU image uses only V0 instructions, so the difference isolates the
fetch/execute overlap and front-end cadence rather than the new CISC forms.
The mixed smoke image shows the smaller gain expected when control barriers
and memory operations limit overlap. These are functional-simulation cycle
counts from the flat-memory testbench. They are not synthesis timing, IPC on a
real pipeline, energy per instruction, or thermal measurements. No claim of
ARM-level performance or efficiency is implied.

V1 has no instruction/data cache, branch predictor, speculative execution,
virtual memory, privilege levels, interrupts, atomics, or multiply/divide.
QEMU currently models the V0 instruction set; the V1 opcodes still need a QEMU
translation update. Toolchain support is still the V0 assembler/ISS flow.

## 10. Next steps

1. Add 3- and 4-word macro forms only after a real workload demonstrates a
   fetch/energy benefit that justifies the extra queue storage.
2. Add multi-register push/pop and a block copy/fill form to exercise variable
   work per instruction, with interruptible state before any privileged model.
3. Add a QEMU V1 decoder and randomized RTL/ISS equivalence tests.
4. Measure synthesis area, critical path, switching activity, and energy per
   instruction against V0 and an ARM baseline under matched conditions.
5. Revisit branch prediction and a small instruction cache only after measured
   power/performance data shows where the next gain is.
