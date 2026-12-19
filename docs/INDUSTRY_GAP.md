# Industry-level chip design: what exists, what we use, what is missing

You asked which chip-design system is industry level and whether we can match it. Short, honest answer: the industry flow
is a set of proprietary tools plus foundry-controlled kits; we cannot rebuild those, but we can run a disciplined open flow that
covers the same steps at small scale and say exactly where it falls short.

| Step | Industry tools (commercial) | What we use (open) | Gap |
|---|---|---|---|
| RTL simulation / verification | Synopsys VCS, Cadence Xcelium, UVM, hardware emulators (Palladium, ZeBu) | Icarus, Verilator, Yosys CXXRTL, QEMU, Python reference models | no UVM-scale constrained-random coverage, no emulation |
| Formal | Cadence JasperGold, Synopsys VC Formal, Conformal/Formality | Yosys `equiv`, SymbiYosys available | little property checking so far |
| Synthesis | Synopsys Design Compiler / Fusion Compiler, Cadence Genus | Yosys + ABC | larger area/timing penalty on hard designs |
| Place and route | Cadence Innovus, Synopsys IC Compiler II / Fusion Compiler | OpenROAD (via OpenLane) | weaker timing-driven optimization, CTS and routing at scale |
| Static timing and signoff | Synopsys PrimeTime, Cadence Tempus | OpenSTA (inside OpenROAD) | fewer variation/OCV models, no foundry-certified signoff |
| Physical verification | Siemens Calibre, Synopsys IC Validator | Magic, KLayout, Netgen | decks exist for SKY130/GF180/IHP only; no advanced-node decks |
| Extraction / IR / power | Ansys RedHawk, Cadence Voltus, StarRC | OpenROAD parasitics, PDN analysis (limited) | accuracy and coverage |
| DFT / test | Synopsys DFT Compiler, Tessent | none wired in yet | scan insertion/ATPG missing |
| Analog / mixed signal | Cadence Virtuoso, Spectre | ngspice, Magic, xschem, OpenFASOC | needed for the voltage regulator |
| PDK | foundry NDA kits (TSMC, Samsung, Intel, GF) | SKY130, GF180MCU, IHP SG13G2 (open) | nothing below 130 nm is open and fabricable |

## What "industry level" really needs beyond tools
Teams of hundreds, years of verification, silicon-proven IP (memories, SerDes, PLLs), foundry relationships and tapeout
budgets. A large share of a modern chip's schedule is verification and physical closure, not RTL.

## What we can do to be as disciplined as possible with open tools
1. Regression in CI on every push (done: OpenLane jobs, GDS releases, ledger).
2. Reference-model checking, mutation testing of the testbench (done; found real test holes, which we fixed).
3. Multi-corner STA with a real SDC (done for the chip top); add OCV-style derates and report them.
4. Formal equivalence RTL to netlist (done for NUL-mini; extend to NUL-P1 and NUL-PHM).
5. Add: scan/DFT experiment, activity-based power (from simulation VCD), IR-drop run, SRAM macros, hierarchical floorplan.
6. Add: SPICE-level checks for any analog block, and a foundry-style precheck before any shuttle.

Bottom line: we can reach "disciplined and traceable open-source flow on 130 nm" and keep improving it. We cannot match
the commercial flows' capability on advanced nodes, and we will not claim to.
