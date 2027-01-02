# Plan: Linux on NUL-ISA

Status: **Specified** (plan only). Nothing below is built yet except where marked.

## Why this is a chain, not one step

The v86 page runs Linux on an emulated x86 PC. That proves nothing about NUL. For Linux to run on NUL-ISA, four things must exist, in this order.

| # | Need | Today | Work |
|---|---|---|---|
| 1 | Privileged architecture: user and supervisor modes, trap and interrupt entry, control registers, timer, return-from-trap | none (only user-level instructions) | Specify NUL-PRIV, add to the Python and JS simulators and NUL-N1 RTL, co-simulate |
| 2 | Memory management: paged virtual memory (page tables, TLB, page faults), and atomics for locks | atomic `swp` only; no MMU | Specify a 2-level 4 KiB page scheme, implement in simulators, then RTL |
| 3 | Toolchain that Linux can be built with: a GCC or LLVM back end, assembler, linker | NULCC compiles a C subset (structs with copy, typedef, enum, function pointers; no unions); NULASM assembles | Back end for NUL-ISA. Linux needs full C (unions, bit-fields, varargs, 64-bit integer arithmetic) |
| 4 | Kernel port: `arch/nul` (boot, traps, MMU, context switch, syscalls), drivers for console, timer, interrupt controller | none | Write after 1 to 3; boot a minimal kernel first |

Small step before Linux: a tiny kernel of our own, written in C with NULCC, with a timer interrupt, a scheduler and a system call. It exercises items 1 and part of 2 and gives real CPU-usage numbers.

## Milestones

- **M1 (done): NUL-PRIV level 1** (`NUL_PRIV.md`, Implemented and co-simulated). Registers `status, cause, epc, tvec, scratch, time, timecmp`. Instructions `syscall`, `eret`, `csrr`, `csrw`. Timer interrupt. Done when a C program with a timer handler runs identically in both simulators and on the RTL.
- **M2 (done, and extended): tiny kernel.** Two complete Unix-style kernels now exist: see `NUL_UNIX_OS.md`. Original plan:  Two user tasks, round-robin scheduler, system calls for print and yield. Browser page shows per-task CPU share and context-switch counts.
- **M3 (partly done): NUL-PRIV level 2.** Paging is implemented in the simulators (`NUL_PRIV.md`); still missing: RTL walker and TLB, and atomic compare-and-swap. Paging and TLB, page-fault trap, `sfence`-style flush, atomic read-modify-write instructions.
- **M4: toolchain.** Decide between LLVM and GCC. Needs a 64-bit integer lowering, unions, bit-fields, structs by value in calls.
- **M5: Linux.** `nommu` build first (smaller, no paging needed), then with MMU. A browser page boots it on the JS NUL core.

## Honest sizing

M1 and M2 are days of work. M3 is weeks. M4 is the largest item: a production compiler back end is months for a person. M5 follows from M4. No shortcut changes this except translating another ISA's binaries, which is a bring-up aid and not the NUL toolchain; it is not planned unless you ask for it.

## Drivers and the platform (done for our own kernels)
NUL-Linux and NUL-BSD have platform drivers for the NXD-1 peripherals (`os/hal/drv.c`): `/dev/gpio`, `/dev/crc` (CRC-32 engine), `/dev/mac` (4x4 int8 matrix engine), and the DMA engine used to copy pages on `fork`. They run on the reference simulator with a functional device model (`isa/nxd1_dev.py`, kernel-mode-only MMIO at 0xF0000000) and fall back to software when the chip's peripherals are absent; `tools/test_nxd1_drivers.py` checks both cases on both kernels. A real Linux port would reuse the same register maps as `arch/nul` drivers plus a device tree. Not done: interrupt-driven drivers (no interrupt controller; only the timer), UART receive, running the drivers on the RTL (needs paging and 1 MiB RAM in the chip).

## What "Linux runs on NUL" still requires (unchanged, in order)
Compiler back end (M4: unions, bit-fields, 64-bit integers, structs by value, varargs), RTL paging and atomics, then `arch/nul`. Until M4 exists, the honest status is: our own Linux-style kernel runs; the Linux kernel does not.

## Evidence

Plan for the real Linux kernel; no claim of any Linux-kernel run on NUL. Our own NUL-Linux kernel boots and passes tests (NUL_UNIX_OS.md), with NXD-1 drivers as above.
