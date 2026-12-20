# Debug and Trace

**Status:** Unratified, draft 0.0.1. Only a minimal debug read-out exists today, on NXD-0.

## What exists today

NXD-0 has a debug register select input and a debug register value output, so any core register can be read through pins without stopping the core.

## Requirements for later platforms

**D-01.** Run control: halt, resume, single step, set a breakpoint at an address, through a standard access port.
**D-02.** Read and write registers and memory while halted.
**D-03.** Debug access follows lifecycle state: open in development, locked or password-gated in production ([Security](NUL-Security-Architecture.html), rule S-06).
**D-04.** Halting a core in a hardware loop saves and restores the loop slots ([Zlp](NUL-Extension-Zlp-Hardware-Loops.html)).
**D-05.** The power manager is never stopped by a debugger. Debug may request that a core stay powered (`keep`).

## Trace

- Instruction trace: compressed record of branches and loop-backs, enough to reconstruct execution.
- Event trace: power state changes, fault events and job dispatch, from the manager.
- Timestamp from one chip-wide counter.
- Trace is stored on chip in a small buffer and streamed off when an output exists.

## Performance counters

Per core: cycles, retired instructions, taken branches, loop-backs, memory accesses, stall cycles. Per domain: time on, wake events, energy proxy. The same interface in every block, so measured values can replace the assumed weights used by the assembler's energy report.

## Simulator equivalents

The [browser simulator](/simulator.html) and the assembler's `--run` mode already provide step, back-step, trace table, memory view and counters for NUL-ISA programs. Hardware debug will be defined to give the same view.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
