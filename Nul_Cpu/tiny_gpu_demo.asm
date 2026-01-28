; Tiny-GPU Matrix Addition Demo
; Demonstrates instructions form the tiny-gpu ISA
; Supported: LDR, STR, ADD, SUB, MUL, CONST, BRnzp

.data 10 20 30 40
.data 1 2 3 4

CONST R0, #0        ; Base Address A
CONST R1, #4        ; Base Address B
CONST R2, #8        ; Base Address C (Output)
CONST R3, #0        ; Loop Index

LOOP:
    ; Load A[i]
    ADD R4, R0, R3
    LDR R4, R4
    
    ; Load B[i]
    ADD R5, R1, R3
    LDR R5, R5
    
    ; Add C[i] = A[i] + B[i]
    ADD R6, R4, R5
    
    ; Store C[i]
    ADD R7, R2, R3
    STR R7, R6
    
    ; Increment Loop
    CONST R8, #1
    ADD R3, R3, R8
    
    ; Compare Loop Limit (4)
    CONST R9, #4
    CMP R3, R9
    BRn LOOP

RET
