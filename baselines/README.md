# baselines/

Work imported from side branches when the repo was consolidated onto `main`.

- `rv32i_codex/` - every file that the former `codex/rv32i-baseline` branch added or changed relative to the old main (vendored OpenROAD physical_design test files excluded; unchanged files are in `Nul_Cpu/` etc.) (Codex,
  RV32I baseline core, ISS trace comparison, RV32UI results). It overlaps and
  differs from `Nul_Cpu/` at the repo root (same module names, different
  implementation), so it is kept intact rather than merged file by file.
  Reconciling the two cores is an open decision for the owner. Its own history
  is preserved in git (merge commit).

**Decision (2026-12-17, owner):** `Nul_Cpu/` is the canonical core. `rv32i_codex/` is a reference archive only; nothing in it is built or tested from `main`. Port individual pieces (for example its ISS commit-trace comparison or x0 regression) only on request.
