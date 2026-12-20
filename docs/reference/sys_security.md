# System Architecture: Security

**Status:** Unratified, draft 0.0.1. Specified only.

## Threats considered

Software bugs that corrupt memory, malicious software on the same chip, a bad DMA master, tampered boot code, and side channels through speculation and shared caches. Physical attacks (probing, glitching) are out of scope for the first version.

## Requirements

**S-01.** Hardware root of trust in the always-on island: immutable boot code and key storage that software cannot read.
**S-02.** Secure boot: each stage is measured and checked before it runs. A failed check leaves the system in a safe state.
**S-03.** Memory protection regions on every core ([Volume 2](NUL-ISA-Privileged-Architecture.html)); an IOMMU on every DMA-capable master.
**S-04.** Speculative state is discarded and does not leave cache state that another protection domain can observe. This is a design requirement for the NUL-P2 core and later, and a test target.
**S-05.** Shared cache ways can be assigned to one domain to prevent cache-based side channels where required.
**S-06.** Debug access is gated by lifecycle state (see [Debug and Trace](NUL-Debug-and-Trace.html)).
**S-07.** The fault bus cannot be used to learn secret data; fault records carry core and cause only.

## Research options (not promised)

Hardware-checked pointers with bounds (capability style) for NUL-V and NUL-P, listed in the research plan.

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | First draft. |
