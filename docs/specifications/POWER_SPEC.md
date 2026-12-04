# NUL-X power specification

Revision 1.0, 2026-12-02.

This document is normative for the NUL-EPM register interface, operating
modes, transition protocol, safety interlocks, and counters. The architectural
rationale is in
[`POWER_ARCHITECTURE.md`](../architecture/POWER_ARCHITECTURE.md).

## 1. EPM register block

Base address: `0x1005_0000` (NXD-1). Registers are 32-bit, little-endian,
word-aligned.

| Offset | Name | Access | Description |
| ---: | --- | --- | --- |
| `0x000` | `VERSION` | RO | EPM ABI version |
| `0x004` | `CAPABILITIES` | RO | Supported features |
| `0x008` | `CONTROL` | RW | Global enables |
| `0x00C` | `STATUS` | RO | Current state |
| `0x010` | `MODE_REQUEST` | RW | Requested operating mode |
| `0x014` | `MODE_STATUS` | RO | Current/last mode and transition |
| `0x018` | `CLOCK_ENABLE0` | RW | Per-block clock enables |
| `0x01C` | `CLOCK_STATUS0` | RO | Per-block clock status |
| `0x020` | `POWER_REQUEST0` | RW | Per-domain power requests |
| `0x024` | `POWER_STATUS0` | RO | Per-domain power status |
| `0x028` | `RESET_CONTROL` | RW | Block reset control |
| `0x02C` | `THERMAL_STATUS` | RO | Temperature and thermal flags |
| `0x030` | `THERMAL_LIMIT` | RW | Warning/throttle/critical thresholds |
| `0x034` | `THERMAL_HYSTERESIS` | RW | Hysteresis and filter |
| `0x038` | `ENERGY_CTRL` | RW | Counter enable/clear |
| `0x040` | `ENERGY0` | RO | Domain 0 energy/activity counter |
| `0x044` | `ENERGY0_HI` | RO | Domain 0 counter high word |
| `0x048` | `ENERGY1` | RO | Domain 1 |
| `0x04C` | `ENERGY1_HI` | RO | Domain 1 high |
| `0x050` | `ENERGY2` | RO | Domain 2 |
| `0x054` | `ENERGY2_HI` | RO | Domain 2 high |
| `0x058` | `ENERGY3` | RO | Domain 3 |
| `0x05C` | `ENERGY3_HI` | RO | Domain 3 high |
| `0x080` | `FAULT_STATUS` | RW1C | Power/thermal fault flags |
| `0x084` | `FAULT_INFO` | RO | Fault detail |
| `0x088` | `WATCHDOG` | RW | Watchdog timeout in ms |
| `0x08C` | `WATCHDOG_STATUS` | RW1C | Watchdog state |
| `0x090` | `QUERY` | RW | Indirect query command/value |
| `0x094` | `LOCK` | WO | Lock safety registers |

## 2. Register fields

### 2.1 `CAPABILITIES`

| Bit | Meaning |
| ---: | --- |
| 0 | Clock gating |
| 1 | Power gating |
| 2 | Retention |
| 3 | DVFS |
| 4 | Thermal sensor |
| 5 | Calibrated energy counter |
| 6 | Per-domain reset |
| 7 | Watchdog |
| 8-31 | Reserved |

NXD-1 reports clock gating, per-domain reset, and watchdog only.

### 2.2 `CONTROL`

| Bit | Meaning |
| ---: | --- |
| 0 | EPM enable |
| 1 | Clock gating enable |
| 2 | Power gating enable |
| 3 | DVFS enable |
| 4 | Thermal protection enable |
| 5 | Safety lock |
| 6-31 | Reserved |

A write that sets an unsupported capability bit is ignored and sets
`FAULT_STATUS.UNSUPPORTED`.

### 2.3 `STATUS`

| Bit | Meaning |
| ---: | --- |
| 0 | Ready |
| 1 | Busy |
| 2 | Fault |
| 3 | Thermal trip |
| 4 | DVFS active |
| 5 | Power gating active |
| 6 | Retention active |
| 7 | Watchdog expired |
| 8-15 | State (0=reset, 1=idle, 2=transition, 3=throttle, 4=fault) |
| 16-31 | Reserved |

### 2.4 `MODE_REQUEST` / `MODE_STATUS`

Modes:

| Value | Mode |
| ---: | --- |
| 0 | Deep Idle |
| 1 | Standby |
| 2 | Efficiency |
| 3 | Balanced |
| 4 | Performance |
| 5 | Thermal Protection |

`MODE_REQUEST` bits 2:0 are the requested mode; bits 31:3 are reserved.
`MODE_STATUS` bits 2:0 are the current mode; bits 6:4 are the last mode; bits
9:7 are the transition status (0=idle, 1=pending, 2=done, 3=rejected,
4=aborted); bits 15:10 are the reject reason; bits 31:16 are reserved.

Reject reasons:

| Value | Reason |
| ---: | --- |
| 1 | Domain not quiescent |
| 2 | Illegal voltage/frequency |
| 3 | Thermal limit |
| 4 | Security policy |
| 5 | Unsupported mode |
| 6 | Safety interlock |
| 7 | Busy |

### 2.5 `CLOCK_ENABLE0`

| Bit | Block |
| ---: | --- |
| 0 | NUL-R |
| 1 | NUL-E0 |
| 2 | NUL-D |
| 3 | DMA |
| 4 | UART |
| 5 | Debug |
| 6 | Fabric |
| 7 | SRAM |
| 8-31 | Reserved |

A clock enable for an unsupported block is ignored and sets
`FAULT_STATUS.UNSUPPORTED`. Disabling a block with outstanding transactions is
rejected and sets `FAULT_STATUS.NOT_QUIESCENT`.

### 2.6 `POWER_REQUEST0`

| Bit | Domain |
| ---: | --- |
| 0 | CPU efficiency domain |
| 1 | CPU performance domain |
| 2 | Accelerator domain |
| 3 | Fabric domain |
| 4 | Memory domain |
| 5 | I/O domain |
| 6-31 | Reserved |

1 = request on, 0 = request off. A power-off request is accepted only after
`POWER_STATUS0` reports the domain quiescent and isolated. NXD-1 reports all
domains always on; writes have no effect and set `FAULT_STATUS.UNSUPPORTED` for
off requests.

### 2.7 `RESET_CONTROL`

| Bit | Block | Behavior |
| ---: | --- | --- |
| 0 | NUL-E0 | 1 = assert reset, 0 = release |
| 1 | NUL-D | 1 = assert reset, 0 = release |
| 2 | DMA | 1 = assert reset, 0 = release |
| 3 | NUL-XE | 1 = assert reset, 0 = release |
| 4 | Fabric | 1 = assert reset, 0 = release |
| 5-31 | Reserved | — |

Software must quiesce a block before asserting reset. A reset while a block is
busy sets `FAULT_STATUS.RESET_BUSY`.

### 2.8 `THERMAL_STATUS`

- Bits 15:0: signed temperature in degrees Celsius, valid only if bit 16 is set.
- Bit 16: sensor valid.
- Bit 17: warning.
- Bit 18: throttle.
- Bit 19: critical.
- Bit 20: sensor fault.
- Bits 31:21: reserved.

NXD-1 reports sensor valid = 0.

### 2.9 `THERMAL_LIMIT`

- Bits 7:0: warning threshold (°C, signed).
- Bits 15:8: throttle threshold.
- Bits 23:16: critical threshold.
- Bits 31:24: shutdown threshold.

Thresholds must be monotonic: warning < throttle < critical < shutdown. An
invalid write is ignored and sets `FAULT_STATUS.BAD_THRESHOLD`.

### 2.10 `ENERGY_CTRL`

| Bit | Meaning |
| ---: | --- |
| 0 | Enable counters |
| 1 | Clear counters |
| 2 | Freeze on watchdog |
| 3-31 | Reserved |

Clearing counters is self-clearing. NXD-1 counters count active cycles, not
calibrated energy.

### 2.11 `FAULT_STATUS`

Write-one-to-clear bits:

| Bit | Meaning |
| ---: | --- |
| 0 | Unsupported feature |
| 1 | Not quiescent |
| 2 | Reset while busy |
| 3 | Bad threshold |
| 4 | Thermal trip |
| 5 | Sensor fault |
| 6 | Watchdog |
| 7 | Power transition failure |
| 8 | Clock transition failure |
| 9 | Security violation |
| 10-31 | Reserved |

### 2.12 `WATCHDOG`

- Bits 15:0: timeout in milliseconds; 0 disables.
- Bits 31:16: reserved.
- `WATCHDOG_STATUS` bit 0 = running, bit 1 = expired, bit 2 = bite (reset
  asserted), bits 31:3 reserved.
- Writing 1 to bit 1 clears the expired flag; writing 1 to bit 2 clears the
  bite flag after reset.

### 2.13 `LOCK`

Write `0x5A5A_5A5A` to lock `CONTROL`, `MODE_REQUEST`, `CLOCK_ENABLE0`,
`POWER_REQUEST0`, `THERMAL_LIMIT`, and `WATCHDOG` until the next reset. A
second write has no effect. This protects safety configuration from a
compromised OS.

## 3. Mode transition protocol

1. Software writes `MODE_REQUEST`.
2. EPM sets `MODE_STATUS.transition=pending` and `STATUS.busy=1`.
3. EPM validates the request against capabilities, quiesce state, thermal
   state, and security policy.
4. EPM quiesces domains that will change.
5. EPM sequences clock, voltage, power, and retention changes.
6. EPM waits for acknowledgements.
7. EPM updates `MODE_STATUS.current`, sets `transition=done`, clears `busy`.
8. On failure, EPM restores the previous state, sets `transition=rejected` and
   the reason, and raises a fault if safety is affected.

A new request while `busy=1` is rejected with reason `BUSY`.

## 4. Quiesce protocol

A block is quiescent when:

- it has no outstanding requests or responses,
- its internal pipelines are empty,
- its clock enable is safe to remove,
- its power domain is isolated if power is removed.

The EPM asserts `quiesce_req`; the block asserts `quiesce_ack` when safe. The
EPM must not remove clock or power before `quiesce_ack`. A timeout sets
`FAULT_STATUS.NOT_QUIESCENT` and aborts the transition.

## 5. Safety interlocks

- Thermal trip has priority over every software request.
- A thermal trip forces throttle or shutdown regardless of `MODE_REQUEST`.
- A watchdog bite resets the system; it cannot be masked by software after
  lock.
- A power-off request for a domain with outstanding transactions is rejected.
- A voltage/frequency change that violates the platform table is rejected.
- A secure monitor can veto a transition.
- Safety registers are locked by `LOCK` until reset.

## 6. NXD-1 subset

NXD-1 implements:

- `VERSION`, `CAPABILITIES`, `CONTROL`, `STATUS`,
- `MODE_REQUEST`/`MODE_STATUS` mapped to clock-enable profiles,
- `CLOCK_ENABLE0`/`CLOCK_STATUS0`,
- `RESET_CONTROL`,
- `ENERGY_CTRL` and activity counters,
- `WATCHDOG`,
- `FAULT_STATUS`, `LOCK`.

NXD-1 returns zero for unsupported thermal/power/DVFS fields and ignores
unsupported writes with `FAULT_STATUS.UNSUPPORTED`. It has no calibrated energy
counter and no thermal sensor.

## 7. Verification requirements

- Register reset values and access permissions.
- Unsupported-feature write behavior.
- Mode transition success and every reject reason.
- Quiesce with outstanding traffic and timeout.
- Clock-gate removal only after acknowledge.
- Reset-while-busy rejection.
- Thermal threshold monotonicity and trip priority (model).
- Watchdog expiry and clear.
- Lock behavior until reset.
- Counter clear and overflow.

## 8. Open issues

- Product domain mapping and voltage/frequency tables are not defined.
- Thermal thresholds require a package/thermal model.
- NXD-1 activity counters are not calibrated energy.
- Retention and power-gating sequences are not implemented.
