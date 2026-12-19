# NUL-PHM deep dive

Source: `rtl/nul_phm.v`. Tests: `rtl/tb/tb_nul_phm.v`, `rtl/tb/tb_nul_phm_hyst.v`, and the cluster test. Labels: Implemented (simulation), Synthesizes (generic Yosys, 4 cores: about 737 cells and 80 flops).
Not hardened with the physical flow, and power gating itself is modeled because SKY130 has no power-switch cells.

## Ports
| Port | Direction | Meaning |
|---|---|---|
| `core_class` | in | Two bits per core: 1 low, 2 medium, 3 high, 0 absent (from fuses or configuration) |
| `hb` | in | Heartbeat pulse from each core while alive |
| `fault_in` | in | Immediate fault flag (parity, ECC, voltage) |
| `hot` | in | Over-temperature warning: do not choose this core for new work; a running job may finish |
| `keep` | in | Cores that must stay powered because they run a job |
| `demand` | in | How many cores the workload wants (0 to N) |
| `pwr_en`, `iso`, `clk_en` | out | Power switch, isolation clamp, clock enable per core |
| `healthy`, `on_mask`, `failed` | out | Trusted cores, fully-on cores, sticky failed cores |
| `leader`, `leader_valid` | out | Index of the leader and whether one exists |
Parameters: `N` cores, `HB_TIMEOUT` (cycles of silence before a core is failed), `WAKE_CYCLES` (settling time), `SLEEP_HOLD` (cycles a no-longer-wanted core stays on).

## Per-core state machine
| State | Power | Clamp | Clock | Leaves when |
|---|---|---|---|---|
| OFF | off | on | off | the core is wanted |
| WAKE | on | on | off | `WAKE_CYCLES` passed, or the core is no longer wanted |
| ON | on | off | on | not wanted for `SLEEP_HOLD` cycles, or failed |
| DRAIN | on | on | off | next cycle, then OFF |
A core goes to the failed state, permanently, if `fault_in` is raised or if it is ON and sends no heartbeat for `HB_TIMEOUT` cycles. A failed core is clamped, unclocked and unpowered.
Invariants checked every cycle in simulation: ON means powered, unclamped and clocked; OFF means unclocked and clamped.

## Choosing who is awake
1. Leader: healthy medium core, else healthy high, else healthy low; lowest index wins ties.
2. Always on: the leader and every healthy core in `keep`.
3. Then, while fewer cores are picked than `demand`, add the best remaining healthy core that is not `hot`: high first, then medium, then low.
4. A hot core is never picked for new work. If it is the leader it stays on, and the scheduler is expected to give it no job (the cluster does).

## Hysteresis and thermal behavior (new)
- `SLEEP_HOLD`: with demand dipping for 4 cycles every 12, the second core powered up 4 times with no hold and once with an 8 cycle hold. The price: 8 more powered cycles per dip. In the cluster run, powered core-cycles went from 328 to 336.
- `hot`: in the cluster test, a hot high core received no job and all six jobs still finished correctly (114 cycles against 91 with all cores cool). A hot leader received no job either.
Mutants caught: picking hot cores, removing the hold, dispatching to a hot core.

## Not covered
Real power switches and retention; a temperature sensor (there is none in SKY130 standard cells); voltage droop input; wake-energy accounting; duplication of the manager itself (it is a single point of failure); a software interface to set `demand` and classes.
