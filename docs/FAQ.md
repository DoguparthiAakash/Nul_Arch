# Frequently asked questions

**Does a NUL chip exist?** No. There are designs, simulations and layouts made with open tools. Nothing has been manufactured.

**Is NUL faster than other processors?** Not shown. NUL aims at work per watt and survival of faults. Simple in-order cores do not
match the single-thread peak of large speculative cores.

**Does it need rare earth minerals?** The architecture does not decide that; the manufacturing process does. See `docs/MATERIALS_AND_AFFORDABILITY.md`.

**Which instruction set is the future?** Two older and one newer exist in the repository (NUL CISC V0/V1, RISC-V subset cores, NUL-ISA v0.1).
Choosing the mainline is an open owner decision.

**What happens when a core fails?** In simulation the power manager marks it failed, isolates and powers it off, elects a new leader if
needed, and the work queue re-runs its job on another core. Work in progress is lost and shared parts are not yet redundant.

**Why do the layouts look random?** Open tools place small gates automatically. See `docs/architecture/CHIP_MAP.md`.

**Can it reach gigahertz?** Not on a 130 nm open process. See `docs/architecture/GHZ_ROADMAP.md`.

**Where is the proof?** `docs/VERIFICATION.md` and the CI runs.
