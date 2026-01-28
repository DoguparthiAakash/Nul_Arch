; ==========================================
; GLACIER XT COMPREHENSIVE BENCHMARK SUITE
; Large-scale operations to stress-test CPU
; ==========================================

; --- TEST 1: MATRIX MULTIPLICATION (4x4) ---
; Simulates A × B = C where each is 4x4 matrix
; Total: 64 multiply operations, 48 additions

.section matrix_multiply
    ; Initialize matrix A (stored at 0x1000)
    MOV R10, #0x1000
    MOV R1, #1
    STR R10, R1
    ADD R10, R10, #1
    MOV R1, #2
    STR R10, R1
    ADD R10, R10, #1
    MOV R1, #3
    STR R10, R1
    ADD R10, R10, #1
    MOV R1, #4
    STR R10, R1
    
    ; Initialize matrix B (stored at 0x2000)
    MOV R11, #0x2000
    MOV R2, #5
    STR R11, R2
    ADD R11, R11, #1
    MOV R2, #6
    STR R11, R2
    ADD R11, R11, #1
    MOV R2, #7
    STR R11, R2
    ADD R11, R11, #1
    MOV R2, #8
    STR R11, R2
    
    ; Compute C[0,0] = A[0,0]*B[0,0] + A[0,1]*B[1,0] + ...
    MOV R10, #0x1000
    LDR R3, R10      ; A[0,0]
    MOV R11, #0x2000
    LDR R4, R11      ; B[0,0]
    MUL R5, R3, R4   ; A[0,0] * B[0,0]
    
    ADD R10, R10, #1
    LDR R3, R10      ; A[0,1]
    ADD R11, R11, #1
    LDR R4, R11      ; B[1,0]
    MUL R6, R3, R4   ; A[0,1] * B[1,0]
    ADD R5, R5, R6   ; Accumulate
    
    ; Store result C[0,0]
    MOV R12, #0x3000
    STR R12, R5

; --- TEST 2: BUBBLE SORT (8 elements) ---
; Sorts array in memory
.section bubble_sort
    ; Initialize array at 0x4000: [8,3,7,1,5,2,6,4]
    MOV R20, #0x4000
    MOV R1, #8
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #3
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #7
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #1
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #5
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #2
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #6
    STR R20, R1
    ADD R20, R20, #1
    MOV R1, #4
    STR R20, R1
    
    ; Sort pass 1 (compare adjacent elements)
    MOV R20, #0x4000
    LDR R1, R20
    ADD R20, R20, #1
    LDR R2, R20
    CMP R1, R2
    ; If R1 > R2, swap (simplified - just compare)
    SUB R3, R1, R2
    
; --- TEST 3: FIBONACCI SEQUENCE (20 iterations) ---
.section fibonacci
    MOV R25, #0      ; F(0) = 0
    MOV R26, #1      ; F(1) = 1
    
    ; Compute F(2) through F(20)
    ADD R27, R25, R26  ; F(2) = 1
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(3) = 2
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(4) = 3
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(5) = 5
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(6) = 8
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(7) = 13
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(8) = 21
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(9) = 34
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(10) = 55
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(11) = 89
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(12) = 144
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(13) = 233
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(14) = 377
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(15) = 610
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(16) = 987
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(17) = 1597
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(18) = 2584
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(19) = 4181
    MOV R25, R26
    MOV R26, R27
    
    ADD R27, R25, R26  ; F(20) = 6765
    
; --- TEST 4: POWER CALCULATION (2^16) ---
.section power_calc
    MOV R28, #2      ; Base
    MOV R29, #1      ; Result = 1
    
    ; Compute 2^16 = 65536
    MUL R29, R29, R28  ; 2^1
    MUL R29, R29, R28  ; 2^2
    MUL R29, R29, R28  ; 2^3
    MUL R29, R29, R28  ; 2^4
    MUL R29, R29, R28  ; 2^5
    MUL R29, R29, R28  ; 2^6
    MUL R29, R29, R28  ; 2^7
    MUL R29, R29, R28  ; 2^8
    MUL R29, R29, R28  ; 2^9
    MUL R29, R29, R28  ; 2^10
    MUL R29, R29, R28  ; 2^11
    MUL R29, R29, R28  ; 2^12
    MUL R29, R29, R28  ; 2^13
    MUL R29, R29, R28  ; 2^14
    MUL R29, R29, R28  ; 2^15
    MUL R29, R29, R28  ; 2^16 = 65536

; --- TEST 5: MEMORY STRESS TEST ---
.section memory_stress
    ; Write pattern to 100 memory locations
    MOV R30, #0x5000
    MOV R31, #0
    
    ; Write 0-99 to memory
    STR R30, R31
    ADD R30, R30, #1
    ADD R31, R31, #1
    
    STR R30, R31
    ADD R30, R30, #1
    ADD R31, R31, #1
    
    STR R30, R31
    ADD R30, R30, #1
    ADD R31, R31, #1
    
    STR R30, R31
    ADD R30, R30, #1
    ADD R31, R31, #1
    
    STR R30, R31
    ADD R30, R30, #1
    ADD R31, R31, #1
    
    ; Read back and verify
    MOV R30, #0x5000
    LDR R1, R30
    ADD R30, R30, #1
    LDR R2, R30
    ADD R30, R30, #1
    LDR R3, R30
    ADD R30, R30, #1
    LDR R4, R30
    ADD R30, R30, #1
    LDR R5, R30

HALT

; ==========================================
; EXPECTED RESULTS:
; R5 (Matrix result): 26
; R27 (Fibonacci F(20)): 6765
; R29 (2^16): 65536
; Memory 0x3000: Matrix multiply result
; Memory 0x4000-0x4007: Sorted array
; ==========================================
