# Glacier CPU Simulation & Testing Guide
## Comparing AstroSam's Approach vs Our Verilog Approach

---

## 🎮 What AstroSam Used (Astro8 CPU)

### Custom Emulator Approach
AstroSam built a **custom software emulator** in a high-level language (likely C++ or C#) that:

1. **Simulates the CPU architecture** at the instruction level
2. **Executes programs** written in his custom assembly language
3. **Provides visual feedback** (video output, register states)
4. **Allows rapid iteration** without hardware implementation

**Advantages:**
- ✅ Fast development cycle
- ✅ Easy debugging with high-level language tools
- ✅ Can add custom visualizations (video circuitry, Pong game)
- ✅ No need for hardware description language knowledge

**Disadvantages:**
- ❌ Not synthesizable to actual hardware
- ❌ Doesn't verify gate-level timing
- ❌ Can't catch hardware-specific bugs
- ❌ Emulator behavior ≠ real hardware behavior

---

## ⚡ What We'll Use (Glacier CPU)

### Verilog Simulation Approach
Since you're building from **gate-level Verilog**, we'll use industry-standard tools:

### 1. **Icarus Verilog (iverilog)** - Verilog Compiler & Simulator
- **What it does**: Compiles your `.v` files and simulates digital logic
- **Why we use it**: Free, open-source, industry-standard
- **Already have it**: You've been using it for gate tests!

```bash
# Compile Verilog
iverilog -o simulation.vvp testbench.v design.v

# Run simulation
vvp simulation.vvp
```

### 2. **GTKWave** - Waveform Viewer
- **What it does**: Visualizes signals over time (like an oscilloscope)
- **Why we use it**: See exactly what's happening in your CPU
- **Output**: `.vcd` (Value Change Dump) files

```bash
# View waveforms
gtkwave waveform.vcd
```

### 3. **Verilator** (Optional - Advanced)
- **What it does**: Converts Verilog to C++ for faster simulation
- **Why we'd use it**: 10-100× faster than iverilog for large designs
- **When to use**: Once CPU is complete and you want to run long programs

---

## 🔄 Our Simulation Workflow

### Step 1: Write Verilog Module
```verilog
// glacier_alu.v
module glacier_alu (
    input  [31:0] a, b,
    input  [3:0]  op,
    output [31:0] result,
    output        zero, carry
);
    // ALU implementation using your gates
endmodule
```

### Step 2: Write Testbench
```verilog
// tb_glacier_alu.v
module tb_glacier_alu;
    reg  [31:0] a, b;
    reg  [3:0]  op;
    wire [31:0] result;
    wire        zero, carry;
    
    glacier_alu dut (a, b, op, result, zero, carry);
    
    initial begin
        $dumpfile("alu_waveform.vcd");
        $dumpvars(0, tb_glacier_alu);
        
        // Test ADD
        a = 32'd10; b = 32'd20; op = 4'b0000; #10;
        $display("ADD: %d + %d = %d", a, b, result);
        
        // Test SUB
        op = 4'b0001; #10;
        $display("SUB: %d - %d = %d", a, b, result);
        
        $finish;
    end
endmodule
```

### Step 3: Simulate
```bash
# Compile
iverilog -o alu_sim.vvp tb_glacier_alu.v glacier_alu.v gates/*.v

# Run
vvp alu_sim.vvp

# View waveforms
gtkwave alu_waveform.vcd
```

---

## 📊 Comparison Table

| Feature | AstroSam (Emulator) | Glacier (Verilog Sim) |
|---------|---------------------|----------------------|
| **Language** | C++/C# | Verilog HDL |
| **Simulation Speed** | Very Fast | Fast (slower for large designs) |
| **Hardware Accurate** | ❌ No | ✅ Yes (gate-level) |
| **Synthesizable** | ❌ No | ✅ Yes (to FPGA/ASIC) |
| **Debugging** | High-level debugger | Waveform viewer |
| **Visualization** | Custom (easy) | GTKWave (standard) |
| **Learning Curve** | Low | Medium |
| **Industry Standard** | ❌ No | ✅ Yes |

---

## 🎯 Our Simulation Strategy

### Phase 1: Gate-Level Testing (Current)
```bash
cd /home/aakash/Downloads/Nul\ Cpu/rtl/gates
iverilog -o test.vvp basic_gates.v
vvp test.vvp
```
✅ You've already done this!

### Phase 2: Component Testing (Next)
Test each CPU block individually:
- ALU testbench
- Register file testbench
- Control unit testbench
- Memory testbench

### Phase 3: Integration Testing
Test complete CPU with simple programs:
```verilog
// Load program into instruction memory
initial begin
    imem[0] = 32'h00000000;  // NOP
    imem[1] = 32'h00221820;  // ADD r3, r1, r2
    imem[2] = 32'h00432022;  // SUB r4, r2, r3
    // ... more instructions
end
```

### Phase 4: Full System Simulation
Run actual programs and verify:
- Fibonacci sequence
- Factorial calculation
- Sorting algorithms
- Eventually: Graphics output (like AstroSam's Pong!)

---

## 🛠️ Tools Installation

You likely already have these, but here's how to install:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install iverilog gtkwave

# Verify installation
iverilog -v
gtkwave --version
```

For **Verilator** (optional, for speed):
```bash
sudo apt install verilator
```

---

## 🎨 Visualization Options

### Option 1: GTKWave (Standard)
- View all signals as waveforms
- Zoom in/out on time
- Measure timing
- Export screenshots

### Option 2: Custom Python Visualizer
We can create a Python script that:
- Reads VCD files
- Generates custom visualizations
- Shows register contents
- Displays memory state
- Renders video output (like AstroSam)

### Option 3: Web-Based Viewer
Build an HTML/JavaScript viewer:
- Parse VCD in browser
- Interactive waveforms
- CPU state visualization
- Similar to your existing `gate_viewer.html`

---

## 🚀 Next Steps

1. **Verify tools are installed**
   ```bash
   which iverilog gtkwave
   ```

2. **Run existing gate tests with waveforms**
   - Modify testbenches to output `.vcd` files
   - View in GTKWave

3. **Create ALU testbench**
   - Test all operations
   - Verify timing
   - Check for glitches

4. **Build up to full CPU**
   - One component at a time
   - Integration testing
   - Full program execution

---

## 📚 Learning Resources

- **Icarus Verilog**: http://iverilog.icarus.com/
- **GTKWave Manual**: http://gtkwave.sourceforge.net/
- **Verilog Testbench Tutorial**: https://www.asic-world.com/verilog/veritut.html

---

## 💡 Key Difference

**AstroSam's Approach**: Build emulator → Test logic → (Maybe) implement in hardware later

**Our Approach**: Build hardware (Verilog) → Simulate → Synthesize to FPGA/ASIC

**Our advantage**: When simulation works, we can **actually build the CPU in silicon** (or FPGA)! 🎉

---

**Bottom Line**: We use **Icarus Verilog + GTKWave** instead of a custom emulator because we're building **real, synthesizable hardware** from the ground up!
