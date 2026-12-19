# ABI and memory map (draft v0.1)

## NXD-0 prototype memory map (data space, byte addresses; the core ignores the low two bits)
| Address | Use |
|---|---|
| 0x00 to 0x7F | 32-word data RAM (at 32-bit width; word count is the same at 8 bits) |
| 0x80 | GPIO output register (store only, 8 bits) |
| 0x84 | Cycle counter (read) |
Program ROM: 64 words of 32 bits, loaded from `prototype/prog.hex`, fetched by program counter.

## NUL-ISA calling convention (proposal)
| Register | Role | Saved by |
|---|---|---|
| r0 | Zero | n/a |
| r1 to r4 | Arguments and return values | caller |
| r5 to r15 | Temporaries | caller |
| r16 to r29 | Saved registers | callee |
| r30 (lr) | Return address | callee if it calls |
| r31 (sp) | Stack pointer, grows down, 8-byte aligned | callee |
Arguments beyond four go on the stack. Return values use r1, with r2 for the second word.

## NUL-CLUSTER job memory (simulation)
Each core has a private 8-word RAM: word 0 job input, word 1 result, word 2 done flag. The scheduler writes word 0, resets the
core, and collects word 1 when word 2 reads 1.

## Not defined yet
Interrupts and traps, privilege levels, virtual memory, atomic operations, cache control, inter-core messages for the scratchpad design.
