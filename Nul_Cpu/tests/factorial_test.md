# Glacier/Nul CPU - Sample Test Program
## Factorial Calculation

This test demonstrates a complete program running on the Glacier/Nul CPU.

---

## Program: Calculate Factorial

**Algorithm**: Calculate n! (factorial of n)
```
factorial(5) = 5 × 4 × 3 × 2 × 1 = 120
```

---

## Assembly Code

```asm
# Factorial Calculator
# Input: a0 = n (number to calculate factorial of)
# Output: a0 = n!

.text
.global factorial

factorial:
    # Initialize result to 1
    ADDI a1, zero, 1        # a1 = 1 (result)
    
    # Check if n <= 1
    SLTI t0, a0, 2          # t0 = (a0 < 2) ? 1 : 0
    BNE  t0, zero, done     # if n < 2, return 1
    
    # Initialize counter
    ADDI t1, zero, 1        # t1 = 1 (counter)
    
loop:
    # Check if counter > n
    BLT  a0, t1, done       # if n < counter, exit
    
    # result *= counter
    MUL  a1, a1, t1         # a1 = a1 * t1
    
    # counter++
    ADDI t1, t1, 1          # t1 = t1 + 1
    
    # Continue loop
    JAL  zero, loop         # goto loop
    
done:
    # Return result
    ADD  a0, zero, a1       # a0 = result
    JALR zero, ra, 0        # return

# Main program
.global main
main:
    # Calculate factorial(5)
    ADDI a0, zero, 5        # a0 = 5
    JAL  ra, factorial      # call factorial
    
    # Result is now in a0
    # Store result to memory
    ADDI t0, zero, 0x100    # t0 = 0x100 (address)
    SW   a0, 0(t0)          # MEM[0x100] = a0
    
    HALT                     # Stop execution
```

---

## Machine Code (Hex)

```
Address   Machine Code   Assembly
0x0000    0x04010593     ADDI a1, zero, 1
0x0004    0x08050293     SLTI t0, a0, 2
0x0008    0x84028063     BNE t0, zero, done
0x000C    0x04010313     ADDI t1, zero, 1
0x0010    0x82650463     BLT a0, t1, done
0x0014    0x026585B3     MUL a1, a1, t1
0x0018    0x04130313     ADDI t1, t1, 1
0x001C    0xFF5FF06F     JAL zero, loop
0x0020    0x00B00533     ADD a0, zero, a1
0x0024    0x00008067     JALR zero, ra, 0
0x0028    0x14010513     ADDI a0, zero, 5
0x002C    0xFF5FF0EF     JAL ra, factorial
0x0030    0x40010293     ADDI t0, zero, 0x100
0x0034    0x00A2A023     SW a0, 0(t0)
0x0038    0xFC000000     HALT
```

---

## Expected Results

### Input: n = 5

**Execution Trace:**
```
Step 1: a1 = 1 (initialize result)
Step 2: t1 = 1 (initialize counter)
Step 3: a1 = 1 * 1 = 1
Step 4: t1 = 2
Step 5: a1 = 1 * 2 = 2
Step 6: t1 = 3
Step 7: a1 = 2 * 3 = 6
Step 8: t1 = 4
Step 9: a1 = 6 * 4 = 24
Step 10: t1 = 5
Step 11: a1 = 24 * 5 = 120
Step 12: t1 = 6
Step 13: Exit loop (6 > 5)
Step 14: a0 = 120
Step 15: MEM[0x100] = 120
```

**Final State:**
- `a0` = 120 (0x78)
- `a1` = 120 (0x78)
- `t1` = 6
- `MEM[0x100]` = 120
- Cycles: ~25-30

---

## Test Cases

| Input (n) | Expected Output (n!) | Cycles (approx) |
|-----------|---------------------|-----------------|
| 0 | 1 | ~5 |
| 1 | 1 | ~5 |
| 2 | 2 | ~10 |
| 3 | 6 | ~15 |
| 4 | 24 | ~20 |
| 5 | 120 | ~25 |
| 6 | 720 | ~30 |
| 7 | 5040 | ~35 |
| 10 | 3,628,800 | ~50 |

---

## Running the Test

### In C++ Emulator:
```bash
cd emulator/build
./glacier_emu_factorial
```

### In Verilog Simulation (Future):
```bash
cd rtl
iverilog -o cpu_test.vvp cpu_top.v factorial_test.v
vvp cpu_test.vvp
gtkwave cpu_test.vcd
```

---

## Verification Checklist

- [ ] Correct result (120 for input 5)
- [ ] Proper loop execution
- [ ] Function call/return works
- [ ] Memory store successful
- [ ] Register values correct
- [ ] Cycle count reasonable
- [ ] No infinite loops
- [ ] Halt instruction executed

---

## Performance Analysis

**Cycle Breakdown (for n=5):**
- Initialization: 3 cycles
- Loop iterations: 5 × 4 = 20 cycles
- Return: 2 cycles
- Store: 2 cycles
- **Total: ~27 cycles**

**Comparison:**
- C++ Emulator: <1 microsecond
- Verilog Simulation: ~27 clock cycles
- Real Hardware @ 1GHz: 27 nanoseconds

---

This test validates:
✅ Arithmetic operations (MUL, ADD)
✅ Control flow (loops, branches)
✅ Function calls (JAL, JALR)
✅ Memory operations (SW)
✅ Complete program execution
