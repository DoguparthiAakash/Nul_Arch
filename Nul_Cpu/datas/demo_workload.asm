; ==========================================
; GLACIER ARCHITECTURE BENCHMARK
; ==========================================

; --- PHASE 1: WARMUP (Integer Ops) ---
; Low power usage, testing P-Mode scaling
ADD R1, R2
ADD R2, R3
ADD R3, R4
ADD R4, R5

; --- PHASE 2: COMPUTE INTENSIVE (FP/MUL) ---
; This should trigger a heat spike and power surge
MUL R1, R1
MUL R2, R2
MUL R3, R3
DIV R4, R2
MUL R5, R5
MUL R6, R6

; --- PHASE 3: GPU OFFLOAD ---
; Activating Aurora VPU for 4K Encode
GPU ENCODE_FRAME_0
GPU APPLY_FILTER_AI
GPU ENCODE_FRAME_1

; --- PHASE 4: COOLDOWN ---
WAIT 100ms
WAIT 100ms
