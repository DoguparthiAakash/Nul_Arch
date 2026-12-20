# Extension NUL-V: Vector Operations

**Status:** Unratified, concept 0.0.1. No instruction is assigned, no simulator exists.

## Purpose

Run the same program on a narrow, low-power vector unit and on a wide one, and gate off lanes that have nothing to do.

## Design direction

- **Vector-length agnostic.** Code asks the hardware how many elements it will process this pass, then loops. A binary does not change when the hardware width does. This is a lesson from the extension-heavy open instruction sets, where fixed-width vectors forced a rewrite for each width.
- **Vector registers** of an implementation-defined width, with element sizes 8, 16 and 32 bits.
- **Masks** for conditional work, so divergent code does not need branches.
- **Lane gating.** Lanes beyond the active length are clock-gated by the power manager's unit-level rules.
- **Reductions and dot products** reuse the `sdot4` datapath.

## Open questions

1. Register count and whether vector registers are shared with the tensor tiles.
2. Fault handling when a lane fails (remove the lane, or the whole unit).
3. How NUL-V interacts with Zlp loops (a vector loop that needs no scalar loop control).

## Revision history

| Version | Date | Change |
|---|---|---|
| 0.0.1 | 2026-12-20 | Concept recorded. |
