; Glacier Architecture Benchmark Suite
; Mixed Workload: Integer, Floating Point, Memory Access

.section .text
global _start

_start:
    ; Initialize Registers
    MOV R1, 1000        ; Loop counter
    MOV R2, 0           ; Accumulator
    MOV R3, 0x1000      ; Base Address A
    MOV R4, 0x2000      ; Base Address B

loop_start:
    ; 1. Memory Intensive Ops (Test Cache Hierarchy)
    LOAD R5, [R3]       ; Load from Memory A
    LOAD R6, [R4]       ; Load from Memory B
    ADD R5, R6          ; Simple ALU Op

    ; 2. Compute Intensive Ops (Test P-Mode/ALU)
    FMUL F1, F2, F3     ; Float Multiply (Expensive)
    FADD F4, F1, F5     ; Float Add
    AESENC R7, R8       ; Crypto Op (Specialized Unit)

    ; 3. Store Result
    STORE [R3], R5      ; Write back
    
    ; 4. Vector Op (Test AVX-512-XL)
    VADDPS ZMM1, ZMM2, ZMM3 ; 512-bit Vector Add
    
    ; 5. Loop Overhead
    ADD R3, 64          ; Increment Pointer A (Stride)
    ADD R4, 64          ; Increment Pointer B (Stride)
    SUB R1, 1           ; Decrement Loop Counter
    JNZ loop_start      ; Branch if not zero

    ; 6. AI Workload Simulation (Test AMX Unit)
    AMX_DP INT8, TILE1, TILE2 ; Matrix Dot Product

    HALT
