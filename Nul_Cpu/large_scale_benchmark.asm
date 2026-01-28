; ==========================================
; GLACIER XT CPU - COMPREHENSIVE BENCHMARK
; Large-Scale Operations Test Suite
; ==========================================

; --- TEST 1: MATRIX MULTIPLICATION (4x4) ---
; Multiply two 4x4 matrices
; Matrix A: [1,2,3,4, 5,6,7,8, 9,10,11,12, 13,14,15,16]
; Matrix B: [2,0,0,0, 0,2,0,0, 0,0,2,0, 0,0,0,2]
; Result C: A * B (each element doubled)

MATRIX_MUL:
    ; Initialize base addresses
    MOV R10, #0x1000    ; Matrix A base
    MOV R11, #0x1100    ; Matrix B base
    MOV R12, #0x1200    ; Result C base
    
    ; Outer loop: rows of A (i = 0 to 3)
    MOV R1, #0          ; i counter
    
ROW_LOOP:
    ; Middle loop: columns of B (j = 0 to 3)
    MOV R2, #0          ; j counter
    
COL_LOOP:
    ; Inner loop: dot product (k = 0 to 3)
    MOV R3, #0          ; k counter
    MOV R4, #0          ; accumulator for C[i][j]
    
DOT_LOOP:
    ; Calculate A[i][k] address: base + (i*4 + k)*4
    MOV R5, R1
    MUL R5, R5, #4
    ADD R5, R5, R3
    MUL R5, R5, #4
    ADD R5, R10, R5
    LDR R6, R5          ; R6 = A[i][k]
    
    ; Calculate B[k][j] address: base + (k*4 + j)*4
    MOV R7, R3
    MUL R7, R7, #4
    ADD R7, R7, R2
    MUL R7, R7, #4
    ADD R7, R11, R7
    LDR R8, R7          ; R8 = B[k][j]
    
    ; Multiply and accumulate
    MUL R9, R6, R8
    ADD R4, R4, R9
    
    ; k++
    ADD R3, R3, #1
    CMP R3, #4
    ; Loop if k < 4 (manual unroll for now)
    
    ; Store result C[i][j]
    MOV R5, R1
    MUL R5, R5, #4
    ADD R5, R5, R2
    MUL R5, R5, #4
    ADD R5, R12, R5
    STR R5, R4
    
    ; j++
    ADD R2, R2, #1
    CMP R2, #4
    
    ; i++
    ADD R1, R1, #1
    CMP R1, #4

; --- TEST 2: FIBONACCI SEQUENCE (First 20 numbers) ---
FIBONACCI:
    MOV R1, #0          ; F(0) = 0
    MOV R2, #1          ; F(1) = 1
    MOV R3, #20         ; Counter
    MOV R10, #0x2000    ; Storage base
    
    ; Store F(0) and F(1)
    STR R10, R1
    ADD R10, R10, #4
    STR R10, R2
    ADD R10, R10, #4
    
FIB_LOOP:
    ADD R4, R1, R2      ; F(n) = F(n-1) + F(n-2)
    STR R10, R4         ; Store F(n)
    ADD R10, R10, #4
    
    MOV R1, R2          ; Shift: F(n-2) = F(n-1)
    MOV R2, R4          ; Shift: F(n-1) = F(n)
    
    SUB R3, R3, #1
    CMP R3, #0
    ; Loop 20 times

; --- TEST 3: BUBBLE SORT (10 elements) ---
BUBBLE_SORT:
    MOV R10, #0x3000    ; Array base
    MOV R1, #10         ; Array size
    
    ; Outer loop
OUTER_LOOP:
    MOV R2, #0          ; Inner loop counter
    MOV R3, #0          ; Swap flag
    
INNER_LOOP:
    ; Load arr[j]
    MOV R4, R2
    MUL R4, R4, #4
    ADD R4, R10, R4
    LDR R5, R4
    
    ; Load arr[j+1]
    ADD R4, R4, #4
    LDR R6, R4
    
    ; Compare
    CMP R5, R6
    ; If arr[j] > arr[j+1], swap
    
    ; Swap logic (simplified)
    MOV R7, R5
    MOV R5, R6
    MOV R6, R7
    
    ; Store back
    SUB R4, R4, #4
    STR R4, R5
    ADD R4, R4, #4
    STR R4, R6
    
    MOV R3, #1          ; Set swap flag
    
    ADD R2, R2, #1
    SUB R7, R1, #1
    CMP R2, R7
    
    ; Check if any swaps
    CMP R3, #0
    
    SUB R1, R1, #1
    CMP R1, #1

; --- TEST 4: PRIME NUMBER SIEVE (Find primes up to 100) ---
PRIME_SIEVE:
    MOV R10, #0x4000    ; Sieve array base
    MOV R1, #100        ; Upper limit
    
    ; Initialize all to 1 (prime)
INIT_SIEVE:
    MOV R2, #0
INIT_LOOP:
    MOV R3, R2
    MUL R3, R3, #4
    ADD R3, R10, R3
    MOV R4, #1
    STR R3, R4
    
    ADD R2, R2, #1
    CMP R2, R1
    
    ; Sieve algorithm
    MOV R2, #2          ; Start from 2
SIEVE_LOOP:
    ; Check if R2 is prime
    MOV R3, R2
    MUL R3, R3, #4
    ADD R3, R10, R3
    LDR R4, R3
    
    CMP R4, #0
    ; If not prime, skip
    
    ; Mark multiples as composite
    MOV R5, R2
    ADD R5, R5, R2      ; Start from 2*R2
    
MARK_LOOP:
    CMP R5, R1
    ; If >= limit, done
    
    MOV R6, R5
    MUL R6, R6, #4
    ADD R6, R10, R6
    MOV R7, #0
    STR R6, R7          ; Mark as composite
    
    ADD R5, R5, R2      ; Next multiple
    
    ADD R2, R2, #1
    MUL R3, R2, R2
    CMP R3, R1

; --- TEST 5: MEMORY STRESS TEST ---
MEMORY_STRESS:
    MOV R1, #0x5000     ; Base address
    MOV R2, #1000       ; Number of operations
    MOV R3, #0          ; Counter
    
MEM_LOOP:
    ; Write pattern
    MOV R4, R3
    MUL R5, R3, #4
    ADD R5, R1, R5
    STR R5, R4
    
    ; Read back
    LDR R6, R5
    
    ; Verify
    CMP R4, R6
    
    ; Complex address pattern
    MUL R7, R3, #7
    ADD R7, R7, #13
    MUL R7, R7, #4
    ADD R7, R1, R7
    STR R7, R3
    
    ADD R3, R3, #1
    CMP R3, R2

; --- TEST 6: FLOATING POINT SIMULATION (Fixed-point) ---
; Simulate FP by using scaled integers
FIXED_POINT:
    MOV R1, #31415      ; Pi * 10000
    MOV R2, #27182      ; e * 10000
    
    ; Multiply (result will be scaled by 10000^2)
    MUL R3, R1, R2
    
    ; Divide to get back to 10000 scale
    MOV R4, #10000
    DIV R3, R3, R4
    
    ; Add
    ADD R5, R1, R2
    
    ; Subtract
    SUB R6, R1, R2

; --- FINAL: COMPREHENSIVE COMPUTATION ---
FINAL_TEST:
    ; Compute: ((A * B) + C) / D
    MOV R1, #123
    MOV R2, #456
    MOV R3, #789
    MOV R4, #10
    
    MUL R5, R1, R2      ; A * B
    ADD R5, R5, R3      ; + C
    DIV R5, R5, R4      ; / D
    
    ; Store result
    MOV R10, #0x6000
    STR R10, R5

HALT
