; Glacier OS Test Programs
; Collection of test programs for OS simulator

; ============================================================================
; Program 1: Hello World
; ============================================================================
.section .text
.global _start

_start:
    MOV R1, #0x48      ; 'H'
    MOV R2, #0x65      ; 'e'
    MOV R3, #0x6C      ; 'l'
    MOV R4, #0x6C      ; 'l'
    MOV R5, #0x6F      ; 'o'
    MOV R6, #0x20      ; ' '
    MOV R7, #0x4F      ; 'O'
    MOV R8, #0x53      ; 'S'
    SYSCALL #1         ; Print
    HALT

; ============================================================================
; Program 2: Fibonacci Sequence
; ============================================================================
.section .text
.global fibonacci

fibonacci:
    MOV R1, #0         ; fib(0) = 0
    MOV R2, #1         ; fib(1) = 1
    MOV R3, #0         ; counter
    MOV R10, #10       ; calculate fib(10)

fib_loop:
    ADD R4, R1, R2     ; fib(n) = fib(n-1) + fib(n-2)
    MOV R1, R2         ; shift values
    MOV R2, R4
    ADD R3, R3, #1     ; increment counter
    CMP R3, R10
    BLT fib_loop       ; loop if counter < 10
    
    MOV R0, R4         ; result in R0
    HALT

; ============================================================================
; Program 3: Matrix Multiplication (GPU)
; ============================================================================
.section .text
.global matrix_mul

matrix_mul:
    MOV R1, #0x2000    ; Matrix A address
    MOV R2, #0x3000    ; Matrix B address
    MOV R3, #0x4000    ; Result matrix C address
    MOV R4, #16        ; Matrix size (16×16)
    
    SYSCALL #2         ; GPU_MATMUL
    
    ; Wait for GPU completion
    MOV R5, #0
wait_gpu:
    ADD R5, R5, #1
    CMP R5, #1000
    BLT wait_gpu
    
    HALT

; ============================================================================
; Program 4: AI Inference (NPU)
; ============================================================================
.section .text
.global ai_inference

ai_inference:
    MOV R1, #0x5000    ; Model weights address
    MOV R2, #0x6000    ; Input data address
    MOV R3, #0x7000    ; Output buffer address
    MOV R4, #1         ; Batch size
    
    SYSCALL #3         ; NPU_INFER
    
    ; NPU completes in < 1ms
    HALT

; ============================================================================
; Program 5: AI Training (TPU)
; ============================================================================
.section .text
.global ai_training

ai_training:
    MOV R1, #0x8000    ; Training data address
    MOV R2, #0x9000    ; Model weights address
    MOV R3, #10        ; Number of epochs
    MOV R4, #0x01      ; Use TF32 precision
    MOV R5, #0x01      ; Enable 2:4 sparsity
    
    SYSCALL #4         ; TPU_TRAIN
    
    ; Wait for training completion
    MOV R6, #0
wait_tpu:
    ADD R6, R6, #1
    CMP R6, #10000
    BLT wait_tpu
    
    HALT

; ============================================================================
; Program 6: Memory Test
; ============================================================================
.section .text
.global memory_test

memory_test:
    MOV R1, #0x1000    ; Start address
    MOV R2, #0x2000    ; End address
    MOV R3, #0xDEAD    ; Test pattern
    
write_loop:
    STR R1, R3         ; Write pattern
    ADD R1, R1, #4     ; Next word
    CMP R1, R2
    BLT write_loop
    
    ; Verify
    MOV R1, #0x1000    ; Reset to start
verify_loop:
    LDR R4, R1         ; Read back
    CMP R4, R3         ; Compare
    BNE test_fail      ; Jump if mismatch
    ADD R1, R1, #4
    CMP R1, R2
    BLT verify_loop
    
    MOV R0, #1         ; Success
    HALT

test_fail:
    MOV R0, #0         ; Failure
    HALT

; ============================================================================
; Program 7: Multithreading Test
; ============================================================================
.section .text
.global multithread_test

multithread_test:
    ; Create thread 1
    MOV R1, #thread1_func
    SYSCALL #5         ; CREATE_THREAD
    MOV R10, R0        ; Save thread ID
    
    ; Create thread 2
    MOV R1, #thread2_func
    SYSCALL #5         ; CREATE_THREAD
    MOV R11, R0        ; Save thread ID
    
    ; Wait for threads
    MOV R1, R10
    SYSCALL #6         ; JOIN_THREAD
    MOV R1, R11
    SYSCALL #6         ; JOIN_THREAD
    
    HALT

thread1_func:
    MOV R1, #100
    ADD R1, R1, #1
    RET

thread2_func:
    MOV R2, #200
    ADD R2, R2, #2
    RET

; ============================================================================
; Program 8: Benchmark Suite
; ============================================================================
.section .text
.global benchmark

benchmark:
    ; CPU benchmark
    MOV R1, #0
    MOV R2, #1000000
cpu_bench:
    ADD R1, R1, #1
    CMP R1, R2
    BLT cpu_bench
    
    ; GPU benchmark
    MOV R3, #0x2000
    MOV R4, #1000
    SYSCALL #2         ; GPU_MATMUL
    
    ; NPU benchmark
    MOV R5, #0x5000
    MOV R6, #1000
    SYSCALL #3         ; NPU_INFER
    
    HALT
