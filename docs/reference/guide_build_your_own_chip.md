# Build Your Own Chip with NUL

A complete guide from an empty folder to a laid-out chip design, using the tools and checks in this repository. It tells you what each step produces, how you know it worked, and what you are allowed to claim at each stage. Every command here exists in the repository; the example block was run through simulation, lint and synthesis before it was written down.

**Status:** Informative. Nothing in this guide has produced silicon yet. The repository's own chip (NXD-0) has been through simulation, synthesis, place and route and design-rule checks in the cloud, but has not been fabricated.

## The ladder

![Design flow from RTL to GDSII](diagrams/design_flow.svg)

| Rung | You get | Tools | Cost | Evidence label you may use |
|---|---|---|---|---|
| A. Program it | Programs run on a model of the chip | Python or a web browser | Free | Simulated (instruction level) |
| B. Describe hardware | RTL that passes its own tests | Icarus Verilog, Verilator | Free | Verified (simulation) |
| C. Synthesize | A gate netlist and a cell count | Yosys | Free | Synthesized |
| D. Lay it out | Timing, DRC, LVS and a GDS file | OpenLane 2 in CI | Free | Implemented (layout, tool-reported clean) |
| E. Fabricate | A real chip | A shuttle service | Paid, check current prices | Fabricated, then Measured |

Move up one rung only when the one below passes. Never claim a label you have not earned.

## 1. Set up

```
sudo apt install iverilog verilator          # simulation and lint
pip install yowasp-yosys markdown            # synthesis and the site builder
sudo apt install qemu-system-misc clang lld  # only for the QEMU cross-checks
git clone https://github.com/DoguparthiAakash/Nul_Arch && cd Nul_Arch
```

Check the baseline before changing anything:

```
sh flow/stage1_sim.sh                        # chip test in Icarus and Verilator, plus lint
python3 isa/cosim.py                         # NUL-ISA programs against QEMU
python3 site/test_nulcore.py                 # browser simulator against Python
```

Layout runs need no local install: they run on GitHub's machines (rung D).

## 2. Decide what you are building

| Goal | Start from |
|---|---|
| Learn the ISA and write programs | [Programming Guide](NUL-Programming-Guide.html) and the [browser simulator](/simulator.html) |
| A small control chip | `rtl/nulmini.v` (single cycle) with `rtl/nxd0_soc.v` as the wrapper |
| A faster core | `rtl/nulp1.v` (five-stage pipeline) |
| Several cores with power management | `rtl/nul_phm.v` and `rtl/nul_cluster.v` |
| Your own peripheral or accelerator block | The worked example below |

State plainly which instruction set your core runs. Today's RTL cores (NUL-mini, NUL-P1) run a small RISC-style subset; **NUL-ISA has a simulator but no RTL core yet**. Building that core is the next hardware milestone and a good first contribution.

## 3. Write a block: worked example

The repository includes `examples/my_timer/`: a loadable down-counter with a one-cycle done pulse.

```verilog
module my_timer #(parameter W = 8) (
    input              clk,
    input              rst,
    input              load,        // load `value` and start counting
    input      [W-1:0] value,
    output reg [W-1:0] count,
    output reg         done         // high for one cycle when the count reaches 0
);
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            count <= {W{1'b0}};
        end else if (load) begin
            count <= value;
        end else if (count != {W{1'b0}}) begin
            count <= count - 1'b1;
            if (count == {{(W-1){1'b0}}, 1'b1}) done <= 1'b1;
        end
    end
endmodule
```

House rules used across NUL RTL:

1. One clock, synchronous active-high reset, every register reset or loaded before use. (A past bug: a register never assigned at reset stayed unknown in simulation.)
2. No latches. Every branch of a combinational block assigns every output.
3. Loop bounds in synthesizable code must be constants. (A past bug: a loop bounded by a variable would not synthesize.)
4. Parameters for widths; test two widths.
5. Memories small enough to be flip-flops, or marked clearly as simulation only.

## 4. Test it, with an independent check

The testbench `tb_my_timer.v` computes the expected answer separately from the design, compares every cycle for every start value, and prints `PASS` or `FAIL`:

```
iverilog -g2012 -o /tmp/mt.vvp examples/my_timer/my_timer.v examples/my_timer/tb_my_timer.v && vvp /tmp/mt.vvp
verilator --lint-only -Wall --top-module my_timer examples/my_timer/my_timer.v
```

A test that cannot fail proves nothing. **Break your design on purpose** and confirm the test notices. In the example, changing the "reached one" comparison makes the testbench report 39 errors. Keep a list of the mistakes (mutants) your tests catch; the NUL tests catch, for example, a power manager that ignores the hot flag.

For a core, test against a reference model in software over random programs, the way `prototype/rtl_check.py` does for NUL-mini and `prototype/pipe_check.py` for NUL-P1.

## 5. Synthesize

Generic synthesis with Yosys gives gate counts:

```
yowasp-yosys -p "read_verilog examples/my_timer/my_timer.v; synth -top my_timer -flatten; stat"
```

For a target process, map to its cell library (the liberty file that ships with the PDK, for example SKY130's `sky130_fd_sc_hd__tt_025C_1v80.lib`):

```
prototype/synth_sky130.sh <top module> <XLEN> <liberty file>
```

The result is a netlist and an area figure. It is **Synthesized**, not placed: wiring adds area and delay.

## 6. Prove the netlist matches the design

```
sh prototype/equiv.sh <liberty file> <XLEN>      # formal equivalence, RTL against netlist
python3 prototype/rtl_check.py 0 500 gate <liberty file>   # gate-level simulation
```

## 7. Lay it out (OpenLane 2)

1. Copy `prototype/openlane/chip_config.json` and change `DESIGN_NAME` and `VERILOG_FILES`.
2. Copy `chip.sdc`. Its constraint values are **assumptions** (clock uncertainty, input and output delays, load); replace them with values from your board or pad ring before trusting timing.
3. Add a line for your design to the matrix in `.github/workflows/openlane.yml`: a tag, your config file, and one or more clock periods in nanoseconds. Several periods show where timing breaks.
4. Push to `main`. The workflow runs OpenLane 2, prints the headline metrics in the job log and attaches the results.
5. Read the log: worst setup slack must be zero or positive at the slow corner you care about; design-rule, layout-versus-schematic and antenna checks must report zero errors.
6. A GDS file is produced by each run. A run that meets timing can publish a release named `gds-<design>-<period>ns-<commit>`. Open the GDS in KLayout (`klayout file.gds`).

The same RTL can be tried on a second process kit: `.github/workflows/openlane_gf180.yml` runs the NUL chip on GF180MCU with the same source. This shows portability and how area and speed change.

## 8. Record what you found

Add a dated entry to `docs/UPDATES.md` with the numbers and the evidence label. If a result gets worse (the NUL-P1 version 3 clock regression is recorded this way), record that too.

## 9. Toward real silicon

1. Choose a path: an open shuttle on SKY130, GF180MCU or IHP SG13G2 are the manufacturable open options today. Availability, price and deadlines change; check the provider.
2. Add what the shuttle requires: pad ring, seal ring, density fill and the provider's pre-check.
3. Define the test plan: what you will measure, on which board, with what program.
4. Only after a chip exists and is measured may you use the labels Fabricated and Measured.

## 10. Common problems

| Symptom | Likely cause |
|---|---|
| Signal shows `x` in simulation | A register never reset or assigned; a generate or constant condition missing |
| Synthesis fails on a loop | The loop bound is not a constant |
| Latch warnings | A combinational branch leaves an output unassigned |
| Simulation passes, gate-level fails | Reliance on initial values or on unspecified behavior |
| Timing fails at the shorter clock | Long path; split a stage or simplify the logic, and record the result |
| A test never fails | The test shares code or assumptions with the design; write the reference separately |

## 11. Checklist

- [ ] Tests pass and at least two deliberate bugs are caught.
- [ ] Lint is clean.
- [ ] Synthesis completes; area recorded.
- [ ] Equivalence holds.
- [ ] Layout run: timing, design-rule, layout-versus-schematic and antenna results recorded with the constraint assumptions.
- [ ] Update log entry written with honest labels.
