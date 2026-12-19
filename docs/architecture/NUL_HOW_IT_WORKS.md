# How NUL works differently (architecture summary)

Goal: low power, low heat, high throughput per watt, little core contention, and survival of damage. Diagrams and the full
table are on the site page `how-it-works`. This file is the text version. Labels: Specified / Implemented / Verified.

| Mechanism | Effect | Status |
|---|---|---|
| Demand-driven power domains (NUL-PHM): only as many cores on as there are jobs; leader always on | less power and heat | Implemented (simulation) |
| Heartbeats and fault flags, sticky failure, isolation, power cut | survive core loss | Implemented (simulation) |
| Leader rule: medium, then high, then low; heavy jobs to high cores first | stable coordination | Implemented (simulation) |
| Hardware work queue; failed core's job returns to the pool | no core idle while another is overloaded | Implemented (behavioral, simulation) |
| Fixed 32-bit instructions, in-order pipeline, static predictor, no deep speculation | cheap decode, no wasted speculative work | Verified (NUL-P1 vs reference) |
| Fused operations (shifted operand, indexed and post-increment access, csel, madd, sdot4) | fewer fetches and register reads per task | Implemented (ISS, QEMU cross-check) |
| Private scratchpad per core, messages instead of coherent shared caches | no snoop traffic | Specified |
| Temperature input to the manager: move work off hot cores, throttle | spread heat | Specified |
| On-die regulator and droop detector | steady core voltage on a poor supply | Specified |

Limits: simple in-order cores do not match the single-thread peak of large speculative cores; NUL aims at throughput per watt
and has not shown it yet. No temperature, power or speed has been measured on silicon. Wake-up has a cost, so a hysteresis rule is needed.
Measurement plan: energy per job at equal work, jobs per second per watt on a fixed job set, awake-core idle time, jobs completed after
k cores are lost.
