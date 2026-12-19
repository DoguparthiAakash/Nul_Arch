# Fault model

What can go wrong, how NUL detects it, what it does, and whether that is built. Nothing is proven on silicon.

| Fault | Detection | Response | Status |
|---|---|---|---|
| Core stops (fail-silent) | Missing heartbeat for `HB_TIMEOUT` cycles | Mark failed, isolate, power off, re-elect leader, re-queue its job | Implemented (simulation) |
| Monitor raises a fault (parity, ECC, voltage) | `fault_in` | Same as above, immediately | Implemented (port); monitors do not exist yet |
| Core overheats | `hot` | No new jobs; finish current work; sleep when idle | Implemented (port); no sensor exists yet |
| Core hangs but still sends heartbeats | Progress counter (job completion timeout) | Treat as failed, re-run job | Not built |
| Core computes wrong results silently | Parity or ECC on storage; lockstep pairs; result signatures | Fail the core, re-run the job | Not built |
| Bit flips in memory | ECC on scratchpad and main memory | Correct single flips, flag double flips | Specified only |
| Supply droop or brownout | Droop detector near the regulator | Throttle or gate cores; flag as fault | Specified only |
| Leader fails | Same as core failure | Next healthy core is elected | Implemented (simulation) |
| Power manager fails | Duplicate manager with voting, or watchdog that forces a safe state | Keep cores in a known safe state | Not built; single point of failure |
| Memory controller or interconnect fails | Redundant paths, link-level checks | Reroute | Not built; single point of failure |
| Clock or reset fails | Redundant clock, reset supervisor | Safe state | Not built |
| Manufacturing defect in one core | Boot-time self-test | Fuse the core off and sell the die as a smaller part | Concept; no self-test or fuse path |

## Coverage in the cluster test
Core loss (single, leader, three of four) is covered with correct final results. Silent corruption, hangs and shared-part failure are not covered, so
the design should be called **fail-silent tolerant for cores**, not fault tolerant in general.

## Recovery cost
A failed core's job restarts from scratch. Cycle counts in the simulation: 91 (no failure), 134 (high core lost), 111 (leader lost), 203 (three of four lost).
Checkpointing would cut the restart cost; it is not designed.

## Next
1. Progress counters (hang detection) in the cluster scheduler.
2. Parity or ECC on the per-core scratchpad.
3. Duplicate manager with comparison.
4. Boot-time self-test and fuse path.
