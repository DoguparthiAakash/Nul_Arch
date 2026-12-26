# NUL-P1 cluster coherence (MESI model)

Status: **Modeled** (`tools/nulcoh.py`). No RTL, no timing, no area or power numbers.

The NXS-2 floorplan ([NUL_NXS2.md](NUL_NXS2.md)) has four NUL-P1 cores, each with a private cache. Cores must see one consistent memory, so the first protocol is the classic one: MESI (Modified, Exclusive, Shared, Invalid) over an atomic snooping bus. Chosen because it is simple to check completely; directory-based or MOESI schemes come only if the model shows a need.

Rules in the model: a read miss snoops the other caches (a Modified owner supplies the data and updates memory; copies become Shared, or Exclusive if no one else has the line); a write miss takes ownership and invalidates the others; a write to a Shared line upgrades by invalidating the sharers; evicting a Modified line writes it back. Caches are deliberately tiny (4 sets x 2 ways of 16-byte lines) so evictions and conflicts happen constantly.

Checks, after every one of 240,000 random operations (60 runs x 4,000, 4 cores, mixed loads and stores to a small shared region):
1. each load returns the last value stored to that word (matches a golden memory);
2. at most one Modified/Exclusive copy, and never alongside another copy; Shared copies hold identical data.

Fault injection: removing the invalidate on writes, or leaving a Modified line Modified after another core reads it, is caught in 10 of 10 runs each, so the checker can fail.

Limits: the bus is atomic (real fabrics split transactions, which adds transient states and is where most coherence bugs live); no memory-ordering model beyond sequential consistency yet; no atomics (compare-and-swap is still to be added to the ISA, and Linux needs it); no accelerator coherence (engines are non-coherent and use descriptors, see NXS-2).

Next: split-transaction version with transient states, then an RTL cache for the NUL-N1 pipeline.
