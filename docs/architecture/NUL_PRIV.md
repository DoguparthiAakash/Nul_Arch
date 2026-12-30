# NUL-PRIV: modes, traps, a timer and paging (extension Zpriv)

Status: **Specified**. Level 1 (modes, traps, timer) is **Implemented** in the Python simulator, the browser simulator and the NUL-N1 RTL, and **Verified** by co-simulation (`tools/cosim_nulcore.py`, programs `priv_timer` and `priv_illegal`). Level 2 (paging, below) is Implemented in the two simulators only and checked by `priv_paging` (both simulators agree); it is **not in the RTL**, which would need a multi-cycle page walker. Unratified.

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
| 7 | `ptbase` | level 2: physical address of the root page table, 4 KiB aligned. 0 means paging is off. |
| 8 | `tval` | level 2: the virtual address that caused a page fault |

## Instructions

| Instruction | Encoding | Action |
|---|---|---|
| `csrr rd, csr` | op 0x36, rd in [25:21], register number in [15:0] | rd = control register |
| `csrw csr, rs` | op 0x37, rs in [20:16], register number in [15:0] | control register = rs |
| `syscall` | op 0x38 | trap with cause 1; `epc` is the next instruction |
| `eret` | op 0x39 | return from trap |
| `wfi` | op 0x3C | sleep until the timer interrupt (kernel only) |

In the assembler, register names (`status`, `cause`, `epc`, `tvec`, `scratch`, `time`, `timecmp`) can be used instead of numbers, and `lal rd, label` loads the address of a code label (two instructions, patched after layout).

## Trap entry

For a system call, an illegal instruction or a timer interrupt: `epc` and `cause` are written, then `PIE = IE`, `IE = 0`, `PK = K`, `K = 1`, and the next instruction is at `tvec`.
- `epc` is the address of the instruction that trapped for an illegal instruction and a timer interrupt (so it runs again after `eret` unless the handler moves `epc`), and the address after the `syscall` for a system call.
- Illegal instruction here means: `csrr`, `csrw` or `eret` in user mode, or a control register number above 8. (Reserved encodings elsewhere still stop the core, as before.)

## Return

`eret` (kernel mode only): next instruction is at `epc`, then `IE = PIE`, `PIE = 1`, `K = PK`, `PK = 0`.

## Timer interrupt

Taken between two instructions when `IE = 1` and `time >= timecmp`. It is level-triggered, so the handler must raise `timecmp` before returning. The interrupted instruction has not executed and the interrupt itself is not counted as a retired instruction.

## Level 2: paging for user mode

Applies when `ptbase` is not 0 and the core is in **user** mode. Kernel mode always uses physical addresses, which keeps the kernel simple and lets it edit page tables directly.

- Virtual address: 10 bits root index, 10 bits second-level index, 12 bits page offset (4 KiB pages).
- Root entry: bit 0 V (valid), bits 31:12 physical address of a second-level table. Second-level entry: bit 0 V, bit 1 R (read), bit 2 W (write), bit 3 X (execute), bits 31:12 physical page.
- A page fault happens if an entry is not valid or the access is not permitted. The fault is **not retired**; `tval` gets the virtual address, `epc` the faulting instruction, and `cause` is 3 (instruction fetch), 4 (load) or 5 (store). After the handler fixes the table and executes `eret`, the instruction runs again. A store-pair that faults on its second store may already have done the first; the repeat writes the same value.
- There is no TLB in the reference simulators, so there is nothing to flush. A hardware TLB will need an invalidate instruction, to be added with the RTL.
- Misaligned addresses are still simulator errors, not faults.

Test `priv_paging`: the kernel maps pages on demand from the fault handler, then refuses a write to a read-only code page, a read of unmapped memory and a jump to unmapped memory. A simulator counts one walk per user-mode access (27 in that test).

## Hardware loops

An interrupt is held off while a hardware loop is active, because the loop registers are not saved by the trap. `syscall` inside a loop body is reserved (the reference simulator rejects it).

## Evidence

| Claim | Evidence |
|---|---|
| Python simulator, browser simulator and RTL agree on the tests | Verified: `site/test_nulcore.py`, `tools/cosim_nulcore.py` (same instruction counts, registers, memory) |
| Wrong RTL is caught | Verified for four deliberate faults in the privileged logic |
| Paging and protection of user mode | Verified in the two simulators (`priv_paging`); not in the RTL |


## Multi-register instructions and traps (Zmm)

`stm` and `ldm` (`NUL_ZMM.md`) are not interrupted: a timer interrupt is taken before they start or after they end. A page fault on any word is taken before any register or memory word changes, with `epc` at the instruction and `tval` at the first faulting address, so the instruction restarts cleanly.

## wfi: sleep for low power
`wfi` (kernel mode only, otherwise illegal-instruction trap) lets the core idle instead of spinning. If interrupts are enabled, `timecmp` is set (not `0xFFFFFFFF`) and `time < timecmp`, the core stops fetching: `time` keeps counting one per idle cycle (the reference simulator jumps it straight to `timecmp`), the RTL output `sleep` is high so the clock can be gated, and when `time` reaches `timecmp` the timer interrupt is taken with **`epc` = the instruction after the `wfi`**, so an idle loop continues after `eret`. In every other case (interrupts off, no timer, inside a hardware loop) `wfi` is a no-op. Only a timer wakes it; there are no other interrupt sources yet. RTL, reference simulator and browser simulator agree on the test `priv_wfi`. Clock gating itself is not implemented in the chip yet: `sleep` is only the pin that enables it.
