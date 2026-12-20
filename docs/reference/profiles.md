# NUL Profiles

A profile names the set of features a core must implement so that software knows what it can rely on. It prevents the fragmentation that comes from many optional extensions: a binary built for a profile runs on every core that claims that profile, or it is rejected cleanly.

**Status:** NUL-B1 Ratified 0.1. All other profiles Unratified.

## Profiles

| Profile | Status | Required | Intended for |
|---|---|---|---|
| NUL-B1 (Base) | Ratified 0.1 | [Volume 1](NUL-ISA-Unprivileged-Manual.html) base instructions (every instruction in the [reference](NUL-ISA-Instruction-Reference.html) except `loop0` and `loop1`), the [ABI](NUL-ABI-and-Memory-Map.html) | Any NUL core. The meeting point for tools and programs |
| NUL-C1 (Control) | Unratified | B1, Volume 2 Machine level, fixed-latency interrupts, tightly coupled memory with ECC, memory protection regions | NUL-mini cores: real-time control, firmware, power management software |
| NUL-A1 (Application) | Unratified | B1, Zlp hardware loops, Volume 2 Machine and User levels, memory protection, atomics (not defined yet) | NUL-P cores running an operating system |
| NUL-V1 | Unratified | A1 plus the NUL-V vector extension | Signal and media work |
| NUL-T1 | Unratified | A1 plus the NUL-T tile interface | Neural-network work |

## Rules

**PR-01.** A core claims a profile only if it implements every required feature and passes that profile's conformance tests.

**PR-02.** A feature outside the claimed profile is either implemented fully or raises an illegal-instruction trap. It is never partly implemented.

**PR-03.** A profile never removes a feature from an earlier profile with the same major number.

**PR-04.** Software states which profile it needs. A loader refuses a program whose profile the core does not claim.

## What exists today

| Core | Runs | Claims |
|---|---|---|
| NUL-mini (RTL) | A small RISC-style subset, not NUL-ISA | No NUL profile yet |
| NUL-P1 (RTL) | The same subset, five-stage pipeline | No NUL profile yet |
| Reference simulators (Python, browser) | NUL-ISA v0.1 including Zlp | B1 plus Zlp, instruction-accurate |

The first hardware core to claim NUL-B1 will be a NUL-ISA core. That is the next hardware milestone.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-20 | First definition. |
