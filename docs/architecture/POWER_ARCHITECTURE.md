# NUL-X power and energy architecture

Revision 1.0, 2026-12-02.

This document defines NUL-EPM, the power and energy management architecture.
It covers power domains, operating modes, clock and power gating, DVFS,
retention, thermal protection, and the metrics used to evaluate the design.
The normative register and transition rules are in
[`POWER_SPEC.md`](../specifications/POWER_SPEC.md).

## 1. Principles

1. Energy per useful operation is the primary metric, not clock frequency.
2. Power management is hierarchical: block, subsystem, and chip.
3. Hardware enforces safety limits; software requests policy.
4. A power state change is a protocol with quiesce and acknowledge, not a
   single register write.
5. No power or thermal number is claimed without measurement.

The simplified dynamic-power relationship is:

```
P_dynamic = alpha * C * V^2 * f
```

This is a design guide, not a complete chip power model. Leakage, short-circuit
power, memory power, I/O power, and voltage-regulator efficiency must be
included in any real estimate.

## 2. Power domains

### 2.1 NXD-1

NXD-1 has one core voltage domain and one always-on control domain:

| Domain | Blocks | NXD-1 capability |
| --- | --- | --- |
| `PD_CORE` | NUL-R, NUL-E0, NUL-D, fabric, SRAM | Clock gated |
| `PD_AON` | Reset, EPM, debug wake, RTC | Always on |
| `PD_IO` | UART, JTAG, pads | Always on or clock gated |

NXD-1 does not implement DVFS, power gating, or retention. The EPM register
block and quiesce protocol are present so that software and verification can be
developed before those features exist.

### 2.2 Product

The product target has independently controllable domains:

| Domain | Contents | Capabilities |
| --- | --- | --- |
| `PD_AON` | EPM, reset, RTC, secure monitor | Always on, retention |
| `PD_CPU_E` | NUL-E cluster + L2 | DVFS, clock/power gating, retention |
| `PD_CPU_P` | NUL-P cores + L2 | DVFS, clock/power gating |
| `PD_GPU` | Graphics/media | DVFS, clock/power gating |
| `PD_NPU` | Neural/vector | DVFS, clock/power gating |
| `PD_FABRIC` | NoC | DVFS, clock gating |
| `PD_MEM` | Memory controller/PHY | DVFS, retention |
| `PD_IO` | I/O controllers | Clock gating |

Domain boundaries are chosen so that a domain can be quiesced without stopping
the always-on control path. A domain that contains a master must not be powered
off while it has outstanding transactions.

## 3. Operating modes

| Mode | Intent | NUL-R | NUL-E/P | Accelerators | NXD-1 support |
| --- | --- | --- | --- | --- | --- |
| Deep Idle | Lowest power, long sleep | Off or retention | Off | Off | Clock gating only |
| Standby | Fast wake, background | WFI/retention | Off | Off | Clock gating |
| Efficiency | Battery/latency balanced | Active | NUL-E only, low DVFS | Off or low | Clock enables |
| Balanced | General use | Active | NUL-E + limited NUL-P | On demand | Clock enables |
| Performance | Maximum sustained | Active | All | All | Clock enables |
| Thermal Protection | Prevent overheating | Throttled | Throttled | Throttled | Not implemented |

Mode transitions are requests. The EPM may reject a transition if:

- a domain is not quiescent,
- a voltage/frequency pair is not legal,
- a thermal limit would be exceeded,
- a secure monitor denies it,
- a safety interlock is active.

## 4. Clock gating

Clock gating is the first-line energy mechanism.

- Fine-grained gating: idle execution units, unused SRAM banks, unused fabric
  ports.
- Coarse-grained gating: a whole block when idle and quiescent.
- A gated block must not lose architectural state unless it is also power
  gated.
- A clock gate must be glitch-free and tested.
- Wake latency is documented per block.

NXD-1 gates NUL-E0, NUL-D, DMA, UART, and unused fabric ports. NUL-R's clock is
gated only when the core is in WFI and the debug module does not need it.

## 5. Power gating and retention

Product only.

- Power gating requires isolation cells and a retention strategy.
- A domain is quiesced before isolation: stop new requests, drain outstanding
  transactions, save state, assert isolation, remove clock, remove power.
- Restore is the reverse: apply power, release isolation, restore clocks,
  restore state, reset non-retained state, acknowledge.
- Retention flops/SRAMs are used only where the wake-latency and area cost are
  justified.
- A power-gated domain must not be visible to a master that can still issue
  transactions to it.

NXD-1 does not power gate. It must still implement the quiesce handshake so that
the software model is portable.

## 6. DVFS

Product only.

- Voltage/frequency pairs are platform-defined and validated by silicon
  characterization.
- Frequency changes require the PLL to lock and the clock to switch cleanly.
- Voltage changes must respect the safe operating order: raise voltage before
  raising frequency; lower frequency before lowering voltage.
- The EPM sequences changes and waits for regulator acknowledgment.
- A domain that cannot tolerate a frequency change is quiesced or excluded.
- Memory and fabric frequencies may be coupled to CPU frequency or run
  independently; the policy is platform-specific.
- No DVFS transition is allowed during a secure boot or a critical thermal
  event unless the safety policy permits it.

NXD-1 has no DVFS. It may divide `clk_sys` for UART but does not change the core
voltage or frequency at runtime.

## 7. Thermal management

Product:

- on-die thermal sensors at CPU, GPU/NPU, fabric, and memory locations,
- a thermal controller with programmable warning, throttle, and shutdown
  thresholds,
- hardware throttling independent of the OS,
- thermal interrupts to NUL-R,
- thermal-aware task placement,
- temperature logging and hysteresis.

Safety behavior:

1. Warning: notify software, begin DVFS reduction.
2. Throttle: hardware reduces frequency/voltage or gates accelerators.
3. Critical: hardware throttles further, may park cores.
4. Shutdown: assert reset or power down, latched until a safe temperature.

The OS may request a lower power mode but cannot override a hardware thermal
limit. A thermal sensor failure must be detectable; the controller must fail
safe (throttle or shut down) rather than assume a safe temperature.

NXD-1 has no on-die thermal sensor. If a board-level sensor is fitted, it is
outside the NXD-1 RTL contract. Thermal protection is a product feature and
must not be claimed for NXD-1.

## 8. Workload migration and accelerator shutdown

Product:

- the OS/runtime may migrate threads between NUL-E and NUL-P,
- migration preserves architectural state and cache/TLB consistency,
- an accelerator is activated only when work is queued,
- an idle accelerator is clock-gated first, then power-gated,
- a powered-off accelerator is not visible to NUL-XE; descriptors targeting it
  return `NO_RESOURCE` or are queued until it is available, according to
  policy,
- memory traffic is throttled before a domain is powered down.

NXD-1:

- NUL-E0 can be held in reset when unused,
- NUL-D can be clock-gated between graphs,
- no migration or power gating.

## 9. Energy accounting

The EPM provides:

- per-domain clock enable and power state,
- per-domain energy counters where a sensor is available,
- per-block activity counters,
- thermal status,
- transition counts and latencies,
- error and throttling events.

Counters are saturating or 64-bit and must not overflow silently. Estimated
energy is labeled as estimated; measured energy is labeled as measured. The two
must not be mixed in a results table.

## 10. Metrics

Required metrics for any power claim:

- energy per operation,
- energy per task,
- average power,
- peak power,
- idle power,
- sustained throughput,
- temperature,
- thermal stability,
- memory traffic,
- transition latency,
- workload and input size,
- process, voltage, frequency, and toolchain,
- measurement boundary and cooling conditions.

A claim must state whether it is simulated, estimated, FPGA-measured, or
silicon-measured. A simulation-cycle count is not a power measurement.

## 11. Safety mechanisms

- Independent thermal trip path that does not depend on the OS.
- Watchdog reset for a hung controller.
- Voltage/frequency sequencing enforced by hardware.
- Power-domain isolation before power removal.
- Quiesce acknowledgment before clock/power removal.
- Error containment: a fault in one domain must not corrupt another.
- Secure monitor can veto a power transition that would violate a security
  policy.
- All safety registers are lockable until reset.

## 12. NXD-1 implementation subset

| Feature | NXD-1 |
| --- | --- |
| Clock gating | Yes, per block |
| DVFS | No |
| Power gating | No |
| Retention | No |
| Thermal sensor | No (board sensor optional, outside RTL) |
| Energy counters | Activity counters, no calibrated energy |
| Modes | Clock-enable profiles only |
| Safety | Watchdog, quiesce protocol, reset |

NXD-1 must not be described as a low-power or thermally managed chip. It is a
functional demonstrator with clock gating.

## 13. Verification requirements

- Clock-gate enable/disable and glitch tests.
- Quiesce/acknowledge protocol tests with outstanding transactions.
- Mode transition legal/illegal tests.
- DVFS sequencing tests (product model).
- Thermal trip and hysteresis tests (product model).
- Retention save/restore tests (product).
- Counter overflow and clear tests.
- Power-domain isolation tests.
- Formal properties: no clock/power removal before quiesce, no mode change
  that violates a safety interlock.

## 14. Open issues

- Product domain partition and DVFS pairs are not selected.
- Thermal sensor placement and thresholds require a package/thermal model.
- NXD-1 has no calibrated energy measurement.
- The EPM register interface is specified in POWER_SPEC but not implemented.
- The cost of power gating and retention is unknown until synthesis.
