# Layout previews: how far the physical design has come

**Not for manufacturing.** These are pictures of the OpenLane (SKY130A) results for the two smallest designs, rendered with KLayout from the published GDS files. They show what exists; they are not tape-out data. Nothing is fabricated or measured.

| | NXD-0 chip (`gds-chip-10ns-3d97c37`) | NUL-mini core (`gds-core-20ns-e81cc8c`) |
|---|---|---|
| Picture | `images/nxd0_chip_layout.png` | `images/nulmini_layout.png` |
| Die (from the GDS) | 92.8 x 103.5 um | 141.2 x 151.9 um |
| Standard cells | 386 (47 flip-flops) | 1004 (63 flip-flops) |
| Cell area (tool-reported) | 3264 um2 | see `metrics.json` in the release |
| Clock period run | 10 ns, setup slack +1.87 ns (nominal, not sign-off) | 20 ns |
| Tool-reported DRC, LVS, antenna | 0, 0, 0 | see release |

What is **not** here: NUL-N1 (its first back-end runs are in progress; the first attempt failed in the flow and is being diagnosed), NUL-P1 at tight clocks (the 3 ns and 5 ns runs fail timing), the cluster and the NXS SoCs. See `NXD0_PROTOTYPE.md` for numbers and caveats, and the "GDS for manufacturing?" limits: no pad ring, no shuttle package, no human inspection of the layout, generic I/O constraints.
