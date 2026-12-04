# NUL-R control architecture

Revision 1.0, 2026-12-02.

NUL-R is the RISC-V-compatible control and general-purpose execution
environment of NUL-X. This document selects the profile, privilege model,
interrupt and debug architecture, memory model, ABI, and implementation
strategy. It does not describe NUL-E or NUL-P, which are separate CPU classes.

## 1. Profile identity

**Profile:** `NUL-R64GC-1.0`

Normative references:

- RISC-V Unprivileged ISA Manual, version 20260120.
- RISC-V Privileged Architecture, Machine and Supervisor chapters, version
  1.13.
- RISC-V RVWMO memory consistency model, version 2.0.
- RISC-V Debug Specification, version 1.0.
- RISC-V PLIC Specification, version 1.0.0.
- RISC-V ELF psABI for RV64, LP64D.

The profile is a fixed contract. A future extension is a new profile revision,
not an unannounced change to this one.

## 2. ISA extensions

### 2.1 Required

| Extension | Version | Notes |
| --- | --- | --- |
| RV64I | 2.1 | 64-bit base integer |
| M | 2.0 | Multiply and divide |
| A | 2.1 | LR/SC and atomic memory operations |
| F | 2.2 | Single-precision floating point |
| D | 2.2 | Double-precision floating point |
| C | 2.0 | Compressed instructions |
| Zicsr | 2.0 | CSR instructions |
| Zifencei | 2.0 | Instruction-fetch fence |
| Zicntr | 2.0 | Base counters |
| Zihpm | 2.0 | Hardware performance counters |
| Sv39 | Privileged 1.13 | 39-bit virtual addressing |
| PMP | Privileged 1.13 | 16 entries, 4 KiB granularity |

`G` is used in the profile name as the standard shorthand for
`IMAFD_Zicsr_Zifencei`. The profile adds `C`, `Zicntr`, and `Zihpm`.

### 2.2 Optional, not in v1.0

- `Zicbom` and `Zicboz` cache-block management.
- `Sstc` supervisor timer compare.
- RISC-V AIA (APLIC and IMSIC).
- `Sv48`, `Sv57`.
- Hypervisor `H`.
- Vector `V`.
- Bit-manipulation `B`.
- `Ztso`.

An implementation may include an optional extension only if it reports it
correctly and the platform contract documents it. Software must not assume an
optional extension is present.

### 2.3 Forbidden changes

NUL-R must not alter ratified instruction encodings, CSR numbers, trap
semantics, or page-table formats. NUL-specific operations belong in NUL-XE or
in a documented custom extension space; they do not replace standard
instructions.

## 3. Privilege and translation

NUL-R implements M, S, and U modes.

| Mode | Use |
| --- | --- |
| M | Boot ROM, firmware, SBI, secure monitor, platform control |
| S | Operating-system kernel |
| U | Applications |

- `misa` reports RV64 with I, M, A, F, D, C set.
- `mstatus.MPP` and `sstatus.SPP` implement the standard previous-privilege
  fields.
- `medeleg` and `mideleg` allow M-mode firmware to delegate selected traps.
- Sv39 is required. `satp.MODE` supports Bare and Sv39. Sv48 is not in v1.0.
- The product physical address width is 48 bits. NXD-1 uses 32-bit physical
  addresses and must reject or ignore upper address bits according to the
  platform contract.
- Instruction and data addresses are checked by PMP when no translation is
  active, and by page permissions plus PMP after translation.
- `SUM` and `MXR` behave as defined by the privileged specification.
- Execute-only mappings are not required; `R=0, W=0, X=1` may be implemented as
  readable. Software must not depend on execute-only confidentiality.

## 4. PMP and memory protection

- 16 PMP entries.
- Minimum granularity: 4 KiB.
- `pmpcfg` and `pmpaddr` follow the standard locked-entry rules.
- M-mode firmware must lock the boot ROM and firmware region before entering
  S-mode.
- The NUL-XE register block, DMA registers, and EPM registers must be
  M-mode-only or S-mode-protected by PMP.
- A PMP violation raises an access fault with the faulting address in `mtval`
  or `stval`.

NXD-1 uses PMP as the only physical-memory isolation mechanism for NUL-R.
Product NUL-X adds the RISC-V IOMMU for accelerator and DMA traffic.

## 5. CSRs

### 5.1 Required machine CSRs

`mstatus`, `misa`, `medeleg`, `mideleg`, `mie`, `mip`, `mtvec`, `mepc`,
`mcause`, `mtval`, `mscratch`, `mhartid`, `mvendorid`, `marchid`, `mimpid`,
`mconfigptr`, `mcounteren`, `menvcfg`, `mcycle`, `minstret`, `mcycleh`,
`minstreth`, `mhpmcounter3-31`, `mhpmevent3-31`, `mcountinhibit`.

`Zihpm` requires the counter CSRs to exist, but an implementation may report
fewer programmable counters; unimplemented counters read as zero and their
event selectors are read-only zero. The implemented count is recorded in the
platform capability data. `mseccfg`/Smepmp is optional and is not in v1.0.

### 5.2 Required supervisor CSRs

`sstatus`, `sie`, `sip`, `stvec`, `sepc`, `scause`, `stval`, `sscratch`,
`satp`, `scounteren`, `senvcfg`.

### 5.3 Floating-point CSRs

`fflags`, `frm`, `fcsr`. The initial floating-point state is Off
(`mstatus.FS=0`); firmware enables it before use.

### 5.4 PMP CSRs

`pmpcfg0-3`, `pmpaddr0-15`.

### 5.5 Debug CSRs

`dcsr`, `dpc`, `dscratch0`, `dscratch1`, and the trigger CSRs required by the
implemented trigger set.

### 5.6 CSR rules

- Unimplemented CSR accesses raise illegal-instruction exceptions.
- Read-only CSRs ignore writes or raise illegal-instruction as specified.
- `misa` is read-only in NUL-R v1.0.
- `mhartid` is 0 for NUL-R and 1 for NUL-E0 in NXD-1.
- `mvendorid`, `marchid`, and `mimpid` carry NUL-specific identification. The
  exact values are assigned before the first RTL release.
- `mconfigptr` points to a device-tree or configuration blob if the platform
  provides one; otherwise it is zero.

## 6. Exceptions and interrupts

### 6.1 Exceptions

NUL-R implements the standard exception causes for:

- instruction address misaligned,
- instruction access fault,
- illegal instruction,
- breakpoint,
- load address misaligned,
- load access fault,
- store/AMO address misaligned,
- store/AMO access fault,
- environment call from U/S/M,
- instruction page fault,
- load page fault,
- store/AMO page fault.

`mtval`/`stval` carry the faulting address or instruction bits as required by
the privileged specification. A trap is precise: all instructions before the
trap have completed, and no instruction after it has modified architectural
state.

### 6.2 Interrupts

NXD-1 interrupt controllers:

- CLINT for machine software (`MSIP`) and machine timer (`MTIP`),
- PLIC 1.0.0 for external interrupts,
- 32 PLIC sources,
- M-mode and S-mode contexts for NUL-R.

The PLIC source assignment is platform-defined and recorded in
[`INTERFACE_SPEC.md`](../specifications/INTERFACE_SPEC.md). Interrupts are
level-sensitive. Software must claim and complete a PLIC interrupt; completing
a still-asserted source re-pends it.

Delegation of supervisor external, timer, and software interrupts is controlled
by `mideleg` and `mie`. NUL-R firmware may delegate the supervisor timer to
S-mode using the standard SBI timer interface. `Sstc` is not required in v1.0.

### 6.3 Timers

- `mtime` is a 64-bit CLINT counter.
- `mtimecmp` is a 64-bit compare register per hart.
- The CLINT timer frequency is a platform constant recorded in the device tree
  or boot information. NXD-1 targets a 1 MHz or divided reference; the exact
  value is a board constant, not an architectural guarantee.
- `time` and `timeh` CSRs are not required; software reads the CLINT MMIO
  counter or uses SBI.

### 6.4 Interrupt priorities

PLIC priorities are 0-7 in NXD-1. Priority 0 means never interrupt. The PLIC
implements per-context enable bits and a claim/complete handshake. NUL-R
firmware assigns priorities; the OS may change them only for sources delegated
to S-mode.

## 7. Atomics and memory ordering

- A 2.1 is required. `lr.w`, `sc.w`, `lr.d`, `sc.d`, `amo*.w`, and `amo*.d`
  are supported.
- LR/SC reservations are per-hart and may be lost on a context switch, trap, or
  cache eviction. Software must use the standard retry loop.
- NUL-R follows RVWMO 2.0.
- `fence` orders memory operations as specified. `fence.i` orders instruction
  fetch after code modification.
- I/O ordering uses `fence` plus device-specific completion rules. MMIO
  accesses are strongly ordered with respect to other MMIO accesses to the same
  device unless the device says otherwise.
- NUL-XE doorbell writes require a release fence before the write and an
  acquire fence after observing completion.
- NXD-1 shared SRAM is non-cacheable; this removes CPU-accelerator coherence
  requirements but does not remove the need for fences and ownership rules.

## 8. Caches

NUL-R has separate L1 instruction and data caches.

NXD-1 baseline:

| Parameter | Value |
| --- | --- |
| L1 I-cache | 16 KiB |
| L1 D-cache | 16 KiB |
| Line size | 64 bytes |
| Associativity | Implementation-defined; documented at integration |
| Write policy | Implementation-defined; must be documented |
| L2 | None in NXD-1 |
| Coherence | None in NXD-1 (single NUL-R core) |

The product NUL-E/NUL-P cluster adds private L1, cluster L2, and hardware
coherence. The coherence protocol is not selected in Phase 1; it is a Phase 2
decision. NXD-1 avoids the problem by mapping all shared SRAM as non-cacheable.

## 9. Boot and reset

- Reset vector: `0x0000_0000`.
- Reset privilege: M-mode.
- `mstatus.MIE=0`, `satp.MODE=Bare`, PMP disabled except for the boot ROM.
- `mhartid=0`.
- The boot ROM is immutable and mapped read-only/executable.
- M-mode firmware initializes PMP, CLINT, PLIC, UART, EPM, and NUL-XE.
- Firmware may enter S-mode with a standard `mret` sequence.
- NUL-E0 is released by a platform reset-control register after its boot
  address and PMP/window configuration are set.

The boot ROM image format and the firmware handoff are defined in
[`NXD1_SPEC.md`](NXD1_SPEC.md).

## 10. Debug and trace

- External debug: RISC-V Debug 1.0, JTAG DTM, one debug module.
- Debug triggers: at least two instruction breakpoints and one load/store
  trigger for NXD-1; the exact count is reported in `tinfo`.
- Debug authentication: NXD-1 uses a debug-lock strap sampled at reset. When
  locked, debug access is denied until a power-on reset with the unlock strap.
  Product NUL-X uses a challenge-response authenticated debug policy.
- Trace: if the selected NUL-R implementation provides a trace interface,
  NXD-1 exposes it as an instruction trace port or an on-chip trace buffer with
  a documented format. Otherwise trace is simulation-only. Trace is not a
  security boundary and must be disabled in secure contexts.
- Debug memory accesses are subject to PMP and the debug authentication state.
- Debug must not bypass NUL-XE context isolation.

CVA6's current debug implementation may not fully comply with Debug 1.0. The
integration must audit and, if necessary, upgrade or document the gap before
NXD-1 verification claims debug compliance.

## 11. ABI and calling convention

- LP64D: 64-bit pointers, `long`, and `double` in floating-point registers.
- Standard RISC-V ELF psABI register roles and stack alignment (16 bytes).
- `gp` and `tp` are reserved for the standard ABI; firmware initializes them.
- The stack grows downward.
- Variadic arguments follow the standard RISC-V ABI.
- The platform ABI adds no NUL-specific argument registers. NUL-XE commands are
  passed through memory descriptors, not custom calling-convention registers.
- The SBI used by the OS is the standard RISC-V SBI for timer, IPI, console,
  and system reset. NUL-specific SBI extensions are versioned and optional.

## 12. Implementation strategy

**Decision:** reuse a pinned CVA6 release for NUL-R in NXD-1 and the first FPGA
prototype. Do not develop a new RV64 application core in Phase 1-3.

CVA6 is a 6-stage, single-issue, in-order RV64GC core with M/S/U, Sv39, PMP,
branch prediction, and optional caches. It is capable of booting Linux. It is a
pragmatic control-core choice: it is not the NUL-X differentiator, and a
from-scratch application core would consume the program's limited verification
budget.

Integration requirements:

- pin a reviewed CVA6 release tag; do not track `main`,
- use a NUL-owned wrapper for reset, clock, PMP, interrupt, and fabric
  adaptation,
- configure 16 KiB I/D caches for NXD-1,
- disable optional features that are not in the NUL-R profile,
- audit the debug implementation against Debug 1.0,
- audit the license files and record distribution obligations,
- run the CVA6 regression plus NUL system tests,
- keep the wrapper and configuration in the NUL repository so the build is
  reproducible.

Alternatives considered:

| Alternative | Assessment |
| --- | --- |
| CVA6 | Selected: RV64GC, M/S/U, Sv39, SystemVerilog, Linux-capable, active verification |
| Rocket Chip | Viable; Chisel flow and integration cost; retain as fallback |
| BOOM | Too large and too performance-oriented for a management core |
| Independent NUL RV64 core | High schedule and verification risk; not justified for NXD-1 |
| Commercial core | Possible product path; blocked by licensing and access |

An independent NUL-R core remains a future option only if CVA6 fails a
documented requirement (area, security, debug, or licensing). That decision
would require a new record.

## 13. Verification requirements

NUL-R integration must pass:

- CVA6 upstream regression for the pinned configuration,
- RISC-V architectural tests for RV64GC,
- PMP and Sv39 permission tests,
- trap and interrupt tests, including delegation and nesting,
- CLINT and PLIC tests,
- atomics and RVWMO litmus tests,
- boot and S-mode handoff tests,
- debug authentication and trigger tests,
- NUL-XE doorbell ordering tests,
- randomized instruction tests against a reference model.

The full verification matrix is in
[`VERIFICATION_REQUIREMENTS.md`](../specifications/VERIFICATION_REQUIREMENTS.md).

## 14. Open issues

- CVA6 debug compliance with RISC-V Debug 1.0 must be audited.
- CVA6 license obligations must be reviewed before distribution.
- The product coherence protocol is not selected.
- The exact CVA6 release tag and configuration are selected at integration.
- `Zicbom`/`Zicboz` are not in v1.0; product cache maintenance may require a
  profile revision.
- The 48-bit product physical address width is a target, not a CVA6 guarantee.
