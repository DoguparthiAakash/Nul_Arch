# Reliability, Availability and Serviceability (RAS)

**Status:** Unratified, draft 0.0.1. The core-failure path is Verified in simulation. Everything else is specified.

## Scope

Detect errors, contain them, report them, recover or degrade, and let software and service tools see what happened.

## Error classes

| Class | Examples | Handling |
|---|---|---|
| Corrected | Single-bit ECC error | Fix, count, report. Raise a warning if the rate rises. |
| Uncorrected, contained | Double-bit error in a job's data | Fail the job, re-run it on another unit |
| Unit failure | Core or tile stops | Heartbeat or fault line; remove the unit ([Power and Health Management](NUL-Power-and-Health-Management.html)) |
| System failure | Power manager or fabric | Safe state, report externally |

## Requirements

**RAS-01.** Every error is logged with unit, class and time in a record that firmware can read (`fault` register in [Volume 2](NUL-ISA-Privileged-Architecture.html)).
**RAS-02.** Error counters saturate and are clearable only by firmware.
**RAS-03.** A unit that exceeds an error-rate threshold is retired even if it still produces correct results.
**RAS-04.** Boot-time self-test builds a fault map. Units that fail are fused or masked off and the die operates as a smaller part.
**RAS-05.** The fault map and error log survive a reset.

## Service view

Error log, fault map and counters are readable through the debug port without disturbing running software.

## Not built

Self-test logic, fuses, ECC logic, scrubbers, the error log registers, and every sensor. See the [resilience document](NUL-Resilience-and-Fault-Model.html).

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
