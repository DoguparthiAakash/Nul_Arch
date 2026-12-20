# Platform Specification: NXS-1

**Status:** Unratified draft 0.0.1. A plan, not a design. Nothing here has been built except the power manager and the small cores that already exist.

## Overview

![NXS-1 block diagram](diagrams/nxs1_soc.svg)

NXS-1 is the first full-system design in the NUL-X family: control cores, performance cores with vector, graphics, tensor tiles, caches, memory, security, debug and I/O, around the NUL power and fault architecture. The [SoC plan](/docs/architecture/NUL_SOC.html) gives the reasoning and the lessons drawn from other architecture families.

## Required blocks and profiles

| Block | Profile or spec | Status |
|---|---|---|
| NUL-mini x2 | NUL-C1 | Unratified |
| NUL-P cluster x4 | NUL-A1 | Unratified |
| NUL-V | Extension NUL-V | Unratified |
| NUL-G | Not specified yet | Planned |
| NUL-T tiles | Extension NUL-T | Unratified |
| Shared cache, memory controller, DMA | [Memory System](NUL-Memory-System-and-Caches.html) | Unratified |
| Network on chip | [NoC and Accelerators](NUL-NoC-and-Accelerators.html) | Unratified |
| Always-on island, power manager | [Power and Health Management](NUL-Power-and-Health-Management.html) | PHM interface Ratified |
| Security | [Security Architecture](NUL-Security-Architecture.html) | Unratified |
| Debug and trace | [Debug and Trace](NUL-Debug-and-Trace.html) | Unratified |
| RAS | [RAS](NUL-RAS.html) | Unratified |

## Memory map (proposed)

| Region | Use |
|---|---|
| 0x0000_0000 | Boot ROM and always-on retention RAM |
| 0x1000_0000 | Device registers: power manager, interrupt controller, timers, UART, GPIO |
| 0x2000_0000 | Accelerator scratchpads and descriptors |
| 0x8000_0000 | Main memory. Programs load at 0x8000_0000 and data at 0x8001_0000, as in the simulators |

## Power domains

| Domain | States | Owner |
|---|---|---|
| Always-on island | Always on | Chip |
| NUL-mini pair | on, retention, off | Power manager |
| Each NUL-P core | on, off, failed | Power manager (per-core state machine, already specified) |
| Vector, graphics, each tensor tile | on, off, failed | Power manager |
| Cache ways | on, off | Power manager after write-back |

## Build order

The ordered plan with evidence for each step is in the SoC plan. The smallest useful first chip is real cores, the cluster and one tensor tile.

## Not claimed

No performance, power or area number exists for NXS-1.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
