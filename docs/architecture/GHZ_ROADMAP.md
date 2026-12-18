# Path to GHz-class clocks (plan, nothing here implemented yet)

Today (SKY130 130 nm, single-cycle NUL-mini): 100 MHz closes at the slow corner (chip, XLEN=8). Evidence: `NXD0_PROTOTYPE.md` 6c.

## What sets the clock
f = 1 / (clk-to-Q + logic depth x gate delay + setup + skew). On SKY130 HD a flop costs roughly 0.5 ns and a
gate about 0.1 to 0.2 ns at the slow corner, so 1 GHz needs at most about 3 to 5 gate levels per stage, which a
standard-cell flow does not reach on this node. Expect a deeply pipelined 130 nm core in the low hundreds of MHz.
Treat these as my planning estimates; the pipelined RTL will give the real numbers.

## Steps
1. NUL-P1: 5-stage in-order pipeline (fetch, decode, execute, memory, writeback) with forwarding and branch
   handling, same subset as NUL-mini rev 3; verify against the existing reference and QEMU co-sim.
2. Split the critical stages: 32-bit adder as prefix adder (already in `circuits/`), pipelined multiplier,
   register-file and bypass timing; add a branch predictor and I/D caches only when measured stalls justify them.
3. Re-harden each step in CI; keep the GDS release for each improvement (see `GDS_LEDGER.md`).
4. GHz-level frequency is only plausible on an advanced node. Use ASAP7 (predictive, not fabricable) to Model
   how far the pipelined design scales; real silicon stays on 130 nm until a commercial PDK/NDA exists.

## Data wanted from the owner's research (any public source, with the link)
- Pipeline depth, issue width, frequency and node of reference open and published cores, and their reported CPI/IPC.
- Published critical-path breakdowns (adder, bypass, register file, cache access) in FO4 or ps for a given node.
- Branch-predictor and cache sizes with measured hit rates on stated benchmarks.
- Anything about open standard-cell or custom-cell libraries that beat SKY130 HD on delay or density.
Do not paste proprietary or leaked documents; public papers and datasheets only (see `REFERENCES_AND_TRADEMARKS.md`).
