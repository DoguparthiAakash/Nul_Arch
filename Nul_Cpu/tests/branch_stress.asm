# Glacier Branch Prediction Benchmark
# Goal: Stress the BHT and BTB with loops and branches

start:
    addi x1, x0, 10      # x1 = 10 (loop counter)
    addi x2, x0, 0       # x2 = 0 (accumulator)

loop:
    addi x2, x2, 1       # x2++
    addi x1, x1, -1      # x1--
    bne  x1, x0, loop    # if x1 != 0, branch to loop

    # After loop, x2 should be 10
    addi x3, x0, 10
    beq  x2, x3, pass
    
fail:
    addi x31, x0, 0xDEAD # Failure code
    ebreak

pass:
    addi x31, x0, 0xFACE # Pass code
    ebreak
