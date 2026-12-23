# NUL-PRIV level 1: modes, traps and a timer (extension Zpriv)

Status: **Specified**, **Implemented** in the Python reference simulator, the browser simulator and the NUL-N1 RTL, **Verified** by co-simulation (`tools/cosim_nulcore.py`, programs `priv_timer` and `priv_illegal`). Unratified. No paging yet: user mode is not memory-protected until level 2 (see `NUL_LINUX_PORT.md`).

## Modes

The core is in **kernel** mode or **user** mode. It resets in kernel mode with interrupts off.

## Control registers

| No | Name | Meaning |
|---|---|---|
| 0 | `status` | bit 0 IE interrupts enabled, bit 1 PIE previous IE, bit 2 K now in kernel mode, bit 3 PK previous mode was kernel. Only these four bits are stored. |
| 1 | `cause` | reason for the last trap: 1 system call, 2 illegal instruction, 0x80000001 timer interrupt |
| 2 | `epc` | address to return to |
| 3 | `tvec` | address of the trap handler |
| 4 | `scratch` | free register for the kernel (for example to hold a stack pointer) |
| 5 | `time` | instructions retired, read only (writes are ignored). One per cycle on NUL-N1, so also a cycle count. |
| 6 | `timecmp` | timer fires when `time` is at least this value. Reset value 0xFFFFFFFF (never in practice). |

## Instructions

| Instruction | Encoding | Action |
|---|---|---|
| `csrr rd, csr` | op 0x36, rd in [25:21], register number in [15:0] | rd = control register |
| `csrw csr, rs` | op 0x37, rs in [20:16], register number in [15:0] | control register = rs |
| `syscall` | op 0x38 | trap with cause 1; `epc` is the next instruction |
| `eret` | op 0x39 | return from trap |

In the assembler, register names (`status`, `cause`, `epc`, `tvec`, `scratch`, `time`, `timecmp`) can be used instead of numbers, and `lal rd, label` loads the address of a code label (two instructions, patched after layout).

## Trap entry

For a system call, an illegal instruction or a timer interrupt: `epc` and `cause` are written, then `PIE = IE`, `IE = 0`, `PK = K`, `K = 1`, and the next instruction is at `tvec`.
- `epc` is the address of the instruction that trapped for an illegal instruction and a timer interrupt (so it runs again after `eret` unless the handler moves `epc`), and the address after the `syscall` for a system call.
- Illegal instruction here means: `csrr`, `csrw` or `eret` in user mode, or a control register number above 6. (Reserved encodings elsewhere still stop the core, as before.)

## Return

`eret` (kernel mode only): next instruction is at `epc`, then `IE = PIE`, `PIE = 1`, `K = PK`, `PK = 0`.

## Timer interrupt

Taken between two instructions when `IE = 1` and `time >= timecmp`. It is level-triggered, so the handler must raise `timecmp` before returning. The interrupted instruction has not executed and the interrupt itself is not counted as a retired instruction.

## Hardware loops

An interrupt is held off while a hardware loop is active, because the loop registers are not saved by the trap. `syscall` inside a loop body is reserved (the reference simulator rejects it).

## Evidence

| Claim | Evidence |
|---|---|
| Python simulator, browser simulator and RTL agree on the tests | Verified: `site/test_nulcore.py`, `tools/cosim_nulcore.py` (same instruction counts, registers, memory) |
| Wrong RTL is caught | Verified for four deliberate faults in the privileged logic |
| Memory protection between user and kernel | Not provided yet |
