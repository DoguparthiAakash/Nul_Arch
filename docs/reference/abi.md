# ABI and Memory Map

The rules that let separately written pieces of software work together: which registers a function may change, where the stack is, and where things sit in memory.

**Status:** Ratified, version 0.1 for the calling convention and the simulator memory map. NXD-0 map: see its [platform specification](NUL-Platform-NXD-0.html).

## Register roles

| Register | Alias | Role | Saved by |
|---|---|---|---|
| r0 | zero | Reads zero | n/a |
| r1 to r4 | a0 to a3 | Arguments and return values | Caller |
| r5 to r15 | t0 to t10 | Temporaries | Caller |
| r16 to r23 | s0 to s7 | Saved registers | Callee |
| r24 to r28 | | Reserved for tools (the QEMU translator uses them) | Do not use in portable programs |
| r29 | s8 | Saved register | Callee |
| r30 | lr | Return address, written by `bl` and `blr` | Callee if it calls |
| r31 | sp | Stack pointer, grows down, 8-byte aligned | Callee |

**ABI-01.** Arguments beyond four go on the stack. The first return value is in r1, the second in r2.
**ABI-02.** A function leaves callee-saved registers as it found them.
**ABI-03.** A function using hardware loops must not call from inside a loop body (Zlp rule Z-05). Calls before or after the loop are fine.

## Memory map in the simulators

| Address | Use |
|---|---|
| 0x8000_0000 | Program (reset address) |
| 0x8001_0000 | Data section start (`DATA_BASE`) |
| 0x8003_0000 | Initial stack top (`STACK_TOP`); the stack grows down |
| 0x8004_0000 | End of the 256 KiB simulated RAM |

## Data layout

Little-endian. Words are 4-byte aligned. Arrays of words are indexed with `lwx rd, [base, index, lsl 2]`.

## Cluster job memory (simulation only)

Each core has an 8-word RAM: word 0 is the job input, word 1 the result, word 2 the done flag. The scheduler writes word 0, resets the core and reads word 1 when word 2 is 1.

## Not defined

Position-independent code, shared libraries, thread-local storage, exception unwinding, system-call numbers.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | Convention recorded as ratified. |
