# L0: Program context (where NXD-0 sits)

Layer purpose: show how the prototype relates to the NUL-X family. Everything
outside the green box is specified or planned, **not built**.

```mermaid
flowchart TB
  subgraph NULX["NUL-X family (specified in docs/architecture, mostly not built)"]
    direction TB
    R["NUL-R  RV64GC application core"]
    E["NUL-E  efficiency core"]
    P["NUL-P  out-of-order performance core"]
    XE["NUL-XE  accelerator command front end"]
    D["NUL-D  dataflow engine"]
    F["NUL-Fabric / NUL-EPM"]
    R --- F
    E --- F
    P --- F
    XE --- F
    D --- F
  end
  NXD0["NXD-0 prototype slice\nNUL-mini RV-lite core + ROM + RAM + debug port\n(RTL, synthesized, simulated)"]
  NXD1["NXD-1 SoC demonstrator\n(planned)"]
  NXD0 -. "toolchain and verification method proven first" .-> NXD1
  NXD1 -. "implements a subset of" .-> NULX
  style NXD0 fill:#cfe8cf,stroke:#2b7a2b
  style NULX fill:#f2f2f2,stroke:#999
```

Evidence: NUL-X blocks are *Specified* (docs/architecture). NXD-0 is *Verified
in simulation* and *Synthesized pre-layout*; see [L1](L1_chip.md).
Diagram: [L0_context.svg](../diagrams/L0_context.svg)
