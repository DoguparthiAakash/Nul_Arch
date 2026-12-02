# Existing NUL architecture

Updated 2026-12-02.

This document describes the implemented V0 and V1 prototypes. It does not
describe NUL-X, which is specified separately in
[NUL_X_SPEC.md](NUL_X_SPEC.md).

## 1. Scope

The active implementation is the independent NUL CISC architecture:

- 32-bit word-granular instructions and data,
- eight 32-bit general registers,
- little-endian byte-addressed memory,
- a 32-bit program counter,
- four condition flags,
- an in-order, single-issue, non-speculative execution model.

It is not ARM-compatible and does not reuse ARM or RISC-V instruction
encodings.

## 2. V0 programmer-visible state

| State | Width | Notes |
| --- | --- | --- |
| `R0`-`R7` | 32 bits each | `R0` is writable; `R7` is the stack pointer by convention |
| PC | 32 bits | Byte-addressed, reset to zero |
| Flags | 4 bits | `{V, C, N, Z}` |
| Memory | 32-bit address space | Little-endian, byte-addressed |

There is no privileged mode, CSR file, trap vector, interrupt controller, or
MMU.

## 3. V0 instruction formats

Every instruction starts with a 32-bit word. `LDIL` is two words.

### Two-address ALU

| Bits | Field |
| --- | --- |
| 31:24 | Opcode |
| 23:21 | Destination and first source `Rd` |
| 20:18 | Memory base `Ra` for memory mode |
| 17:15 | Register source `Rb` for register mode |
| 14:13 | Address/source mode |
| 12:0 | Signed immediate or memory displacement |

Modes:

- `00`: register source `Rb`.
- `01`: sign-extended 13-bit immediate.
- `10`: 32-bit memory operand at `R[Ra] + sign_extend(imm13)`.
- `11`: illegal.

`ADD R3,R5` means `R3 = R3 + R5`. `CMP` updates flags but writes no register.

### Load/store

Bits 31:24 select the opcode, 23:21 name the load destination or store source,
20:18 name the base register, and 12:0 hold a signed byte displacement. Bits
17:13 are reserved.

### Control

- `JMP` and `CALL`: 24-bit signed word displacement relative to the
  instruction address.
- `JCC`: 4-bit condition and 20-bit signed word displacement.
- `PUSH` and `POP`: 3-bit register field.
- `RET`: no operands.

## 4. V0 instruction set

| Mnemonic | Opcode | Semantics |
| --- | --- | --- |
| `NOP` | `00` | Retire without state change |
| `HALT` | `01` | Stop the core |
| `LDI Rd,imm21` | `10` | Sign-extend 21-bit immediate |
| `LDIL Rd,imm32` | `11` | Load following 32-bit literal; two words |
| `MOV Rd,Ra` | `12` | Copy register |
| `ADD` | `20` | Two-address add |
| `SUB` | `21` | Two-address subtract |
| `AND` | `22` | Two-address AND |
| `OR` | `23` | Two-address OR |
| `XOR` | `24` | Two-address XOR |
| `CMP` | `25` | Set flags from subtraction |
| `SHL` | `26` | Shift left |
| `SHR` | `27` | Logical shift right |
| `SAR` | `28` | Arithmetic shift right |
| `LDB` | `30` | Signed byte load |
| `LDH` | `31` | Signed halfword load |
| `LDW` | `32` | Word load |
| `LDBU` | `33` | Unsigned byte load |
| `LDHU` | `34` | Unsigned halfword load |
| `STB` | `38` | Byte store |
| `STH` | `39` | Halfword store |
| `STW` | `3A` | Word store |
| `ADDM` | `3B` | Memory word add and write back |
| `JMP` | `40` | PC-relative jump |
| `JCC` | `41` | Conditional PC-relative branch |
| `CALL` | `48` | Push return PC and branch |
| `RET` | `49` | Pop return PC |
| `PUSH` | `4A` | Push register |
| `POP` | `4B` | Pop register |

All other opcodes are illegal in V0. Opcodes `70`-`7F` are reserved for future
NUL extensions.

## 5. V0 microarchitecture

V0 is a microsequencer, not a pipeline.

```
        +---------+      +---------+
  PC -->| FETCH   |----->| EXEC    |
        +---------+      +----+----+
             ^                |
             |                | multi-cycle memory operation
             |                v
        +----+----+      +---------+      +-----------+
        | HALTED  |<-----| MEM     |----->| RMW_WRITE |
        +---------+      +---------+      +-----------+
                              |
                              | two-word LDIL
                              v
                         +-----------+
                         | EXT_FETCH |
                         +-----------+
```

States:

| State | Behavior |
| --- | --- |
| `ST_FETCH` | Assert instruction request; on `ready`, latch word and advance PC |
| `ST_EXEC` | Decode and execute; simple ALU op retires in this state |
| `ST_EXT_FETCH` | Fetch the `LDIL` payload and write the register |
| `ST_MEM` | Hold a data-memory request until `ready`; perform load/store/RMW read |
| `ST_RMW_WRITE` | Write the RMW result |
| `ST_HALTED` | Latch the halt state |

The instruction and data interfaces use `valid && ready`. Address, write
direction, data, and byte enables remain stable while `ready` is low. The flat
test RAM returns read data in the same cycle.

The core has no instruction cache, data cache, branch predictor, speculation,
or reorder buffer. It does have ALU operand isolation: ALU inputs are forced to
zero outside the execute or memory-ALU phases.

## 6. V1 additions

V1 keeps all V0 state and semantics. It adds:

- a fixed 256-entry opcode map,
- a two-entry instruction queue,
- a fetch engine that stops at control instructions,
- a redirect path from execute to fetch,
- compact CISC instructions.

### 6.1 Fixed map

`nul_decode_map.v` maps the first word's 8-bit opcode to:

| Field | Meaning |
| --- | --- |
| `len_words` | 1, 2, 3, or 4 words (V1 defines only 1 and 2) |
| `unit_class` | ALU, LSU, RMW, control, stack, system, or invalid |
| `is_control` | Stop fetching younger instructions |
| `is_legal` | Encoding is defined |

The map is read-only. Adding an instruction requires a map entry and an
execute case.

### 6.2 Fetch engine

```
  PC --> [ first word ] --> [ fixed map ] --> length / class / barrier
                |                                   |
                |                                   v
                +----------------------------> [ fetch payload ]
                                                    |
                                                    v
                                            [ two-entry queue ]
                                                    |
                                                    v
                                            [ execute stage ]
```

Rules:

- Fetch only starts when the queue has space, the core is not halted, fetch is
  not stopped, and no redirect is pending.
- A one-word instruction is enqueued on the first handshake.
- A two-word instruction fetches exactly one payload word.
- A control instruction sets `fetch_stop`; fetch resumes only on redirect.
- A redirect clears the queue and restarts at the target.
- An unknown opcode is one word, illegal, and stops fetch.

The queue stores two words per entry (`q_w0`, `q_w1`). The map can express 3-
and 4-word lengths, but the queue and fetch payload storage cannot yet hold
them. Do not define a 3- or 4-word instruction until the queue is widened.

### 6.3 Execute stage

V1 uses four execute states:

| State | Behavior |
| --- | --- |
| `ST_RUN` | Execute the queue head |
| `ST_MEM` | Hold a memory request until `ready` |
| `ST_RMW_WRITE` | Write the RMW result |
| `ST_HALTED` | Latch halt |

Simple ALU operations retire in `ST_RUN` and dequeue the same cycle. Memory
operations copy a descriptor into pending registers and enter `ST_MEM`.
Control instructions assert `redirect_valid` and redirect the fetch engine.

There is no forwarding network because there is no pipeline. There is no
out-of-order issue, register renaming, speculation, or branch prediction.

### 6.4 New V1 instructions

| Mnemonic | Words | Purpose |
| --- | ---: | --- |
| `CMPBR` | 1 | Compare and branch, 14-bit word displacement |
| `CMPBRL` | 2 | Compare and branch, 32-bit word displacement |
| `LDWX` | 1 | Indexed word load: base + (index << scale) + disp |
| `STWX` | 1 | Indexed word store |
| `RMEM` | 1 | Memory read-modify-write with ALU selector |
| `LEA` | 1 | Load effective address without memory access |
| `CMOV` | 1 | Conditional move, register or 13-bit immediate |

See [NUL_ISA_V1.md](NUL_ISA_V1.md) for encodings and exact semantics.

## 7. Simulation SoC

Both test SoCs contain:

- a 4096-word instruction memory,
- a 4096-word data memory,
- a `tohost` word at address `0x100`,
- periodic instruction and data backpressure,
- a C++ harness that loads a hex image and checks `tohost`.

The memory arrays are simulation-only. `nul_soc_v1.v` uses `initial`,
`$readmemh`, and a combinational read path. It is not a chip memory subsystem.

## 8. Software and models

| Tool | Status |
| --- | --- |
| `nul_asm.py` | Two-pass assembler for the directed V0/V1 programs |
| `nul_iss.py` | Reference interpreter and trace comparator |
| `compare_cycles.py` | V0/V1 cycle comparison |
| QEMU `nul32` | V0-only TCG system model |
| Compiler/linker | Not implemented |
| Linux port | Not implemented |
| NUL-SIM / NUL-LLVM / NUL-SDK | Not implemented |

## 9. Legacy architecture artifacts

The repository contains a large historical Glacier design space:

- `rtl/core/glacier_*`: OoO, superscalar, cache, branch-predictor, vector, AI,
  crypto, and DVFS experiments.
- `rtl/core/nul_*`: conceptual "quantum", "logos", "entanglement", and
  "omega" modules.
- `rtl/glacier_fusion`, `rtl/glacier_xt`: accelerator and systolic-array
  experiments.
- `rtl/tiny_gpu`, `rtl/simple_tpu`: independent accelerator experiments.
- `rtl/gates`: gate-level building blocks with embedded testbenches.
- `board`, `layouts`, `docs/*.svg`: conceptual board, cell, and die visuals.

None of these are part of the active NUL baseline. They are not verified,
not integrated, and some are not synthesizable. They must not be counted as
NUL-X IP until they pass independent specification, lint, simulation, and
synthesis gates.

## 10. Architectural limits

The active architecture has:

- 8 registers, limiting compiler register allocation,
- no multiply/divide,
- no floating point,
- no atomics or memory ordering model,
- no caches or prefetch,
- no branch prediction or speculation,
- no MMU, privilege levels, traps, or interrupts,
- no multicore or coherence,
- no ECC or RAS,
- no power management beyond clock enable and operand isolation,
- no chip-level memory, clocking, reset, pad, or test architecture.

These limits are why NUL-X is a new program rather than a small extension of
V1.
