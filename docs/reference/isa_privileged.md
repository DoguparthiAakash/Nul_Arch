# NUL-ISA Volume 2: Privileged Architecture

**Status:** Unratified draft 0.0.1. Nothing in this volume is implemented in a simulator or in hardware. Encodings marked *proposed* are not assigned yet and the assembler does not accept them.

This volume will define everything needed to run an operating system or firmware: privilege levels, control registers, traps and interrupts, memory protection and the hooks to the power manager. It follows the usual layering of the major architectures: an unprivileged part that applications use, and a privileged part that the system uses.

## 1. Privilege levels

| Level | Name | Purpose |
|---|---|---|
| 1 | Machine (M) | Firmware, power and fault handling. Always present. |
| 0 | User (U) | Applications. |

**P-01.** Reset enters Machine level. An implementation may add a Supervisor level in a later version; code written for M and U only must keep working.

## 2. Control and status registers (proposed)

| Name | Purpose |
|---|---|
| `status` | Interrupt enable, previous level, previous interrupt enable. |
| `tvec` | Trap vector base address and mode (single entry or vectored). |
| `epc` | Address of the instruction that trapped or was interrupted. |
| `cause` | Why: interrupt bit and a code. |
| `tval` | Faulting address or instruction word. |
| `scratch` | One free register for trap handlers. |
| `ie`, `ip` | Interrupt enable and pending bits. |
| `cycle`, `instret` | Counters of cycles and retired instructions. |
| `coreid`, `class` | Which core this is and its class (low, medium, high), as the power manager sees it. |
| `pwrreq` | Request to the power manager: demand and hold hints (see [Power and Health Management](NUL-Power-and-Health-Management.html)). |
| `fault` | Read-only record of the last fault-bus event for this core. |

## 3. Proposed instructions

| Instruction | Meaning | Proposed opcode |
|---|---|---|
| `csrr rd, csr` | rd = csr | 0x3C |
| `csrw csr, rs` | csr = rs | 0x3D |
| `ecall` | Request a service from the next level | 0x3E, function 0 |
| `eret` | Return from a trap | 0x3E, function 1 |
| `wfi` | Sleep until an interrupt | 0x3E, function 2 |
| `fence.i` | Make stores visible to instruction fetch | 0x3E, function 3 |

`hlt` becomes a simulation-only instruction.

## 4. Traps

**P-02.** A trap saves the address of the trapping instruction in `epc`, the reason in `cause`, sets the previous level and interrupt enable, enters Machine level and jumps to `tvec`.

**P-03.** Synchronous trap causes: illegal instruction, misaligned fetch, misaligned load, misaligned store, access fault (protection or unmapped), environment call.

**P-04.** Asynchronous causes: timer, external interrupt, software interrupt, and **fault notification** from the power and fault bus (a neighboring core failed, a thermal warning, a memory error that was corrected or not).

**P-05.** A trap inside a hardware loop (Zlp) saves the loop slots as part of the state returned by `eret`; they are restored on return.

## 5. Interrupts

A vectored controller with a fixed number of priority levels, maskable per source. Latency on the control cores (NUL-mini) is bounded and documented in the platform specification. Details are not defined yet.

## 6. Memory protection

Eight protection regions per core, each with a base, a size (power of two) and read, write and execute permissions for each level. A request outside any region from User level is an access fault. Regions are set in Machine level only. A later Supervisor level may add paged virtual memory; nothing is defined yet.

## 7. Power and fault hooks

- Reading `coreid` and `class` lets firmware tell which core it runs on.
- Writing `pwrreq` states how many cores the workload wants; the power manager decides.
- A fault notification interrupt gives firmware the chance to re-run work from a failed core ([Resilience](NUL-Resilience-and-Fault-Model.html)).

## 8. Open questions

1. Is Supervisor level needed on the control cluster?
2. Atomic operations (load-reserved and store-conditional or fetch-and-add) and the multi-core memory model.
3. Virtual memory: page-table format and translation buffer design.
4. How trap entry interacts with a core that is being drained by the power manager.

## 9. Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First outline. |
