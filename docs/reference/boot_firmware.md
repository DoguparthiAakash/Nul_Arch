# Boot and Firmware Interface

**Status:** Unratified, draft 0.0.1. NXD-0 boots from a fixed ROM today; everything else here is specified for later platforms.

## What exists today

NXD-0: reset sets the program counter to 0 and the core runs the 64-word ROM. The simulators start at 0x8000_0000 with the program loaded and the stack pointer set by the program (`STACK_TOP` constant).

## Boot flow for NXS-1 (proposed)

1. **Reset.** The always-on island starts; everything else is off.
2. **Self-test.** Built-in tests run on each block. Failures are written to the fault map and those blocks stay off ([RAS](NUL-RAS.html), rule RAS-04).
3. **Root of trust.** Immutable boot code checks the first firmware stage ([Security](NUL-Security-Architecture.html), S-02).
4. **Control firmware** starts on NUL-mini in Machine level and configures the power manager, memory and interrupt controller.
5. **Core bring-up.** Firmware requests cores through `pwrreq`; the power manager wakes them in the order high, medium, low.
6. **Operating system or application** starts in User level on the chosen cores.

## Firmware services

| Service | Provided by | Used for |
|---|---|---|
| Power request | `pwrreq` register | Ask for N cores; the manager decides which |
| Core status | Power manager masks (`healthy`, `on_mask`, `failed`) | Know which cores can take work |
| Fault notification | Interrupt | Re-run work after a core failure |
| Timer | Platform timer | Scheduling |
| Reset | Per-core reset | Re-submit a failed job |

## Image format (proposed)

Header with magic number, version, required profile, load address, length, entry address and a hash; then the flat image. A loader refuses a program whose required profile the core does not claim ([Profiles](NUL-Profiles.html), PR-04). The assembler today produces a flat image and a hex file, with no header.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
