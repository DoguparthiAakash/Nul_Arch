# NUL resilience and demand-driven power (NUL-PHM) v0.1

Status: block **Specified and simulated** (`rtl/nul_phm.v`, `rtl/tb/tb_nul_phm.v`). Not synthesized, not hardened, not
integrated with a core, and the voltage regulator is only a specification. Builds on the energy architecture in
[`POWER_ARCHITECTURE.md`](POWER_ARCHITECTURE.md) (NUL-EPM); this document adds the fault-tolerance and leader logic.

## Design goals (owner direction, 2026-12-19)
1. **Use only what is needed.** Software or the scheduler asks for N active cores; every other core is clock-gated, isolated and
   power-gated (zero dynamic power, minimal leakage). One leader core always stays on while any healthy core exists.
2. **Stable power from varied inputs.** A dedicated on-die voltage regulation block keeps core rails in range when the
   external supply varies (specified below; analog, not yet designed).
3. **Durability over comfort.** Every core reports health. A core that goes silent or reports a fault is removed from
   service, its power is cut, and the rest keep running through the same manager. Work is re-planned over the survivors.
4. **Self-organizing leadership.** If the leader fails, the next best core is elected. Rule used in v0.1: healthy MEDIUM
   class first (a steady, power-efficient coordinator), then HIGH, then LOW, lowest index first. Extra capacity is filled with
   HIGH cores first, then MEDIUM, then LOW, so heavy tasks land on the strongest survivors.

## NUL-PHM block (implemented in RTL)
Inputs per core: class (low/medium/high/absent, from fuses or config), `hb` heartbeat pulse, `fault_in` (monitors).
Input: `demand` (0..N). Outputs per core: `pwr_en`, `iso`, `clk_en`; plus `healthy`, `on_mask`, `failed`, `leader`.
- Health: a core is declared failed (sticky) on a fault flag or after `HB_TIMEOUT` cycles without a heartbeat while ON.
- Power sequencing per core: OFF -> WAKE (power on, clamp held, wait `WAKE_CYCLES`) -> ON (release clamp, enable clock) -> DRAIN
  (stop clock, clamp, then cut power). A failed core skips straight to clamped and unpowered.
- Verified in simulation (`tb_nul_phm`, Icarus Verilog): demand scaling, silent core removal, leader fault with re-election,
  last-core-standing, all-cores-failed; invariants checked every scenario (ON means powered, clamped off, clocked; OFF means
  unclocked and clamped). Three of four injected bugs are caught; the fourth is a redundant path.

## What is NOT covered yet (be honest about limits)
- **State loss on failure.** A core that dies loses its registers and in-flight work. Surviving work needs checkpointing,
  re-execution or lockstep pairs; v0.1 only removes the core and keeps the cluster running. A software or hardware
  recovery protocol is still to be specified.
- **Shared resources are single points of failure** (interconnect, memory controller, the manager itself, clock/reset, the
  regulator). Real fault tolerance needs redundancy there (duplicated manager, voted outputs, ECC, spare links). Not done.
- **Detecting "half the chip cut".** A physical break is detected only through missing heartbeats or monitor flags.
  Silent wrong results (not stopped, just incorrect) need parity/ECC/lockstep/signature checks. Not done.
- **Power gating needs foundry support.** SKY130 HD has no header-switch cells in the standard library, so `pwr_en` is a
  modeled signal today; real power domains need switch cells, retention rules and a UPF-style flow.
- **Wake latency and energy** are costs; the demand policy must avoid thrashing. A hysteresis policy is a TODO.

## Voltage regulation block (specification only)
Purpose: tolerate a varying external supply so that core voltage stays inside the safe window.
- Form: on-die low-dropout regulator (LDO) per power domain, or a switched-capacitor/digital LDO, plus a voltage-droop detector
  that can ask the manager to throttle or gate.
- Hard limits: an LDO can only regulate **down** and needs headroom (input at least output plus dropout). It cannot fix a
  brownout below that, a supply above the process maximum, or fast loadstep noise bigger than its bandwidth; board
  decoupling still matters. A buck/boost converter is a separate off-chip or inductor-based design.
- Open tools: OpenFASOC can generate LDO and sensor macros for SKY130 (analog flow with ngspice/Magic); results need SPICE
  verification across PVT, which this repo does not have yet.
- Interface to NUL-PHM: `vdd_ok[i]` per domain (input, treated like a fault after a debounce), `throttle` output.

## Claims policy
Industry already uses power gating, DVFS, core disable/binning and, in high-reliability systems, redundancy and graceful
degradation. NUL's intent is to make these a base architecture feature. We make **no claim** of beating any other
architecture "in every aspect". Targets are measured against our own baselines first (energy per instruction, wake time,
survivable-fault count), then published.

## Next steps
1. Integrate NUL-PHM with a 2-core NUL-P1 cluster in simulation; kill a core mid-program and show the survivor continues.
2. Specify checkpoint/recovery and shared-resource redundancy; add parity/ECC and a lockstep option.
3. Synthesize NUL-PHM, estimate area and power; later add a measured regulator model (SPICE).

## Cluster demo (rtl/nul_cluster.v, simulation only)
Four cores (high, medium, medium, low) + NUL-PHM + a job scheduler. Results in `rtl/tb/tb_nul_cluster.v`:
| Scenario | Cycles | Correct results | Failed cores |
|---|---|---|---|
| normal | 91 | 6 of 6 | 0 |
| core 0 killed mid-job | 134 | 6 of 6 | 1 |
| leader (medium) killed mid-job, new leader elected | 111 | 6 of 6 | 1 |
| 3 of 4 cores killed | 203 | 6 of 6 | 3 |
Killed cores' jobs go back to the pool and are re-run from scratch on survivors. "Dead" is modeled as a stopped clock and no heartbeat.
Running cores are protected from power-down (`keep`). Not covered: silent data corruption, checkpointing, shared-resource failure.
