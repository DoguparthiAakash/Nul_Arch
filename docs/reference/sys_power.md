# System Architecture: Power and Health Management (NUL-PHM)

**Status:** Ratified, version 0.1 for the PHM interface and per-core state machine. Chip-level and domain-level extensions are Unratified. Evidence: Verified in simulation, synthesizes to 737 generic cells and 80 flip-flops at four cores. Not laid out, not fabricated.

## What it does

The power and health manager decides which cores are powered, which is the leader, and what happens when a core fails or runs hot. It is small, always on and has no software in its decision path.

![Cluster with power manager](diagrams/cluster_phm.svg)

## Parameters

| Parameter | Meaning |
|---|---|
| `N` | Number of cores |
| `HB_TIMEOUT` | Cycles of silence before an ON core is declared failed |
| `WAKE_CYCLES` | Settling time between power on and clock on |
| `SLEEP_HOLD` | Cycles a no-longer-wanted core stays on before it is drained (default 0) |

## Ports

| Port | Direction | Meaning |
|---|---|---|
| `core_class[2N-1:0]` | in | Per core: 1 low, 2 medium, 3 high, 0 absent |
| `hb[N-1:0]` | in | Heartbeat pulse from each live core |
| `fault_in[N-1:0]` | in | Immediate fault from monitors; sticky |
| `hot[N-1:0]` | in | Over-temperature warning: no new work for this core |
| `keep[N-1:0]` | in | Cores that must stay powered (running a job) |
| `demand[3:0]` | in | Number of cores the workload wants |
| `pwr_en`, `iso`, `clk_en` | out | Power switch, isolation clamp, clock enable per core |
| `healthy`, `on_mask`, `failed` | out | Status masks |
| `leader`, `leader_valid` | out | Index of the leader core and whether one exists |

## Per-core state machine

![Per-core power states](diagrams/phm_states.svg)

**PHM-01.** A core goes to FAILED, permanently, if `fault_in` is raised or if it is ON and sends no heartbeat for `HB_TIMEOUT` cycles. A failed core is clamped, unclocked and unpowered.

**PHM-02.** The leader is the healthy core with the best class (medium, then high, then low). If it fails, the next healthy core is elected.

**PHM-03.** The manager chooses cores in the order high, medium, low, up to `demand`, skipping failed and hot cores. Cores in `keep` are never drained while healthy.

**PHM-04.** Isolation is released only after wake completes. A core is clocked only when ON.

**PHM-05.** With `SLEEP_HOLD` greater than 0 a core no longer chosen stays on for that many cycles, so brief dips in demand do not power-cycle it.

## Evidence

| Test | Result |
|---|---|
| All cores healthy, 6 jobs | 6 of 6 correct in 91 cycles |
| One high core killed | Correct, 134 cycles |
| Leader killed at cycle 20 | Correct, 111 cycles |
| Three of four cores killed | Correct, 203 cycles |
| A hot core flagged | No job reaches it; correct in 114 cycles |
| Demand dips, no hold | Second core powers up 4 times |
| Demand dips, 8-cycle hold | Second core powers up once |

Deliberate mistakes caught: failed job not returned to the pool, `keep` ignored, dispatch ignoring `hot`, hot cores picked, hysteresis missing.

## Not defined or not built

Heartbeats from real cores (the cluster uses a model), droop detector, regulator, thermal sensors, duplicate manager. See the [deep dive](/docs/architecture/deep/POWER_MANAGER_DEEP_DIVE.html) and the [resilience document](/docs/architecture/NUL_RESILIENCE_POWER.html).

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | Interface and state machine recorded as ratified. |
