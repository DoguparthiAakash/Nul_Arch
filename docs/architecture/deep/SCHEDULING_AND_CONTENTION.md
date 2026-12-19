# Scheduling and core contention

Goal: no awake core waits while another is overloaded, and no cores fight over shared resources. Source: `rtl/nul_cluster.v` (behavioral, simulation only).

## Job model in the simulation
A job is a small, independent unit: private input word, private result word, done flag. The scheduler holds a job table (pending, running, done) and a per-core record of which job it runs.
1. **Demand**: unfinished jobs (capped at the core count) go to the power manager.
2. **Dispatch**: any core that is fully on, healthy, idle and not hot takes the lowest-numbered pending job. The core's private RAM is loaded and the core is reset.
3. **Completion**: when the done flag reads 1, the result is stored and the job marked done.
4. **Failure**: if the manager marks a running core failed, its job returns to pending and another core takes it.
5. **Protection**: a core running a job is kept powered and is never drained.

## What reduces struggling
| Source of struggling | NUL measure | Status |
|---|---|---|
| One core overloaded while others wait | Shared queue; first idle core takes the next job | Implemented (simulation) |
| Heavy work on a weak core | Plan: classify jobs and hand heavy ones to high cores first. Today dispatch order is by core index, not class | Not built |
| Coordination work competes with real work | The leader is a medium core. The scheduler currently gives the leader jobs like any other core; reserving it for coordination is a policy still to decide | Not built |
| Cores fight over a shared cache and memory | Private scratchpad per core, explicit messages instead of coherent shared caches | Specified |
| Hot core slows down | Hot cores receive no new jobs | Implemented (simulation) |
| Waking and sleeping too often | `SLEEP_HOLD` hysteresis | Implemented (simulation) |

## Private scratchpad and messages (specified)
- Each core owns a small RAM. Data a job needs is copied in by a DMA-like engine or sent as a message before the job starts; results are copied out when it ends.
- No snooping: no core ever looks into another core's scratchpad, so adding cores does not add coherence traffic.
- Costs: software or the scheduler must place data; copying takes time; large shared data sets need a shared-memory path with its own arbitration. Not designed yet.

## Measurements to make
| Metric | How |
|---|---|
| Awake-core idle time | Count cycles where a core is on and has no job while jobs are pending (should be 0) |
| Queue wait | Cycles from job ready to dispatch |
| Throughput per watt | Jobs completed per powered core-cycle |
| Loss after k failures | Extra cycles and jobs completed |

## Limits
Jobs are tiny and identical in the simulation. Real workloads have dependencies, shared data and unequal sizes. Dispatch is first-come; priority, job classes and work stealing are not built.
