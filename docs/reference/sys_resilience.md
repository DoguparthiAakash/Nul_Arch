# System Architecture: Resilience and Fault Model

**Status:** Unratified, version 0.1. The core-loss behavior is Verified in simulation; the rest is specified or planned.

## Goal

Keep the system doing useful work when parts fail, and say clearly what is and is not covered.

## Principles

1. **Fail-silent cores.** A core that stops is detected and removed. The design is fail-silent tolerant for cores, not fault tolerant in general.
2. **Re-run, not repair.** A failed core's job returns to a pool and runs again on a healthy core. Jobs must be restartable.
3. **Isolate before removing power.** Clamp the outputs, then stop the clock, then remove power.
4. **Everything has a heartbeat.** A unit that cannot show it is alive is treated as dead.
5. **Single points of failure are listed**, not hidden.

## Fault table

| Fault | Detection | Response | Status |
|---|---|---|---|
| Core stops | Missing heartbeat | Mark failed, isolate, power off, re-elect leader, re-queue job | Verified (simulation) |
| Monitor raises a fault | `fault_in` | Same, immediately | Port exists; monitors do not |
| Core overheats | `hot` | No new jobs; finish current work | Port exists; no sensor |
| Core hangs but sends heartbeats | Job completion timeout | Treat as failed | Not built |
| Silent wrong result | Parity, ECC, lockstep pair, result signature | Fail the core, re-run | Not built |
| Memory bit flip | ECC | Correct single, flag double | Specified |
| Supply droop | Droop detector | Throttle or gate | Specified |
| Power manager fails | Duplicate or watchdog | Safe state | Not built |
| Interconnect or memory controller fails | Redundant paths | Reroute | Not built |

The full table with twelve fault classes is in the [deep dive](/docs/architecture/deep/FAULT_MODEL.html).

## Recovery cost (simulation)

91 cycles with no failure; 134 with the high core lost; 111 with the leader lost; 203 with three of four cores lost. All finished with correct results.

## Requirements for software

**RS-01.** Jobs must be restartable: the same input must give the same result when re-run from the start.
**RS-02.** A job communicates only through its input, its result and its done flag until it finishes.
**RS-03.** Firmware handles fault notifications as defined in [Volume 2](NUL-ISA-Privileged-Architecture.html).

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | First consolidated statement. |
