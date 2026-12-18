# GDSII ledger and rollback

Every push to `main` that touches RTL or the flow re-runs OpenLane in CI. The configurations that close timing
(`core` at 20 ns, `chip` at 10 ns) publish a **GitHub Release** named `gds-<design>-<period>ns-<commit>` containing the
GDS, `metrics.json`, the full `final/` archive and `SHA256SUMS`. The release tag points at the commit whose RTL
produced the GDS.

Rollback: `git checkout <tag>` restores the exact sources; download the release assets for the layout.
To go back on `main`: `git revert` the bad commits (history is kept) or branch from the tag.

Rules: a new entry is added below whenever a change improves a recorded metric (timing slack, area, power) with
DRC/LVS/antenna still 0. Numbers are tool-reported with an assumed SDC; GDS is not mask data until a foundry precheck.

| Date | Release tag | Design | What improved | Setup ws | DRC/LVS/antenna |
|---|---|---|---|---|---|
| 2026-12-18 | `gds-chip-10ns-a8f23fd` | nxd0_chip rev 3, XLEN=8 | baseline for the ledger | see release notes | 0 / 0 / 0 |
| 2026-12-18 | `gds-core-20ns-a8f23fd` | nulmini rev 3, XLEN=8 | baseline | see release notes | 0 / 0 / 0 |
