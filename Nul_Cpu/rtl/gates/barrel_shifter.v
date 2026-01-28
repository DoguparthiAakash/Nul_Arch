// Barrel Shifter - 32-bit shift operations
// Implements SLL (shift left logical), SRL (shift right logical), SRA (shift right arithmetic)
// Uses 5-stage barrel shifter architecture for efficient shifting


module barrel_shifter_32bit (
    input [31:0] data_in,
    input [4:0] shift_amount,   // 0-31 positions
    input [1:0] shift_type,     // 00=SLL, 01=SRL, 10=SRA
    output [31:0] data_out
);
    // 5-stage barrel shifter
    // Each stage can shift by 2^n positions (1, 2, 4, 8, 16)
    wire [31:0] stage0, stage1, stage2, stage3, stage4;
    
    // Stage 0: shift by 1 if shift_amount[0] = 1
    barrel_shift_stage #(.SHIFT_AMOUNT(1)) s0 (
        .data_in(data_in),
        .enable(shift_amount[0]),
        .shift_type(shift_type),
        .data_out(stage0)
    );
    
    // Stage 1: shift by 2
    barrel_shift_stage #(.SHIFT_AMOUNT(2)) s1 (
        .data_in(stage0),
        .enable(shift_amount[1]),
        .shift_type(shift_type),
        .data_out(stage1)
    );
    
    // Stage 2: shift by 4
    barrel_shift_stage #(.SHIFT_AMOUNT(4)) s2 (
        .data_in(stage1),
        .enable(shift_amount[2]),
        .shift_type(shift_type),
        .data_out(stage2)
    );
    
    // Stage 3: shift by 8
    barrel_shift_stage #(.SHIFT_AMOUNT(8)) s3 (
        .data_in(stage2),
        .enable(shift_amount[3]),
        .shift_type(shift_type),
        .data_out(stage3)
    );
    
    // Stage 4: shift by 16
    barrel_shift_stage #(.SHIFT_AMOUNT(16)) s4 (
        .data_in(stage3),
        .enable(shift_amount[4]),
        .shift_type(shift_type),
        .data_out(stage4)
    );
    
    assign data_out = stage4;
    
endmodule

// Single stage of barrel shifter
module barrel_shift_stage #(
    parameter SHIFT_AMOUNT = 1
) (
    input [31:0] data_in,
    input enable,               // 1 = shift, 0 = pass through
    input [1:0] shift_type,     // 00=SLL, 01=SRL, 10=SRA
    output [31:0] data_out
);
    wire [31:0] shifted;
    wire sign_bit;
    
    assign sign_bit = data_in[31];  // For arithmetic right shift
    
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : shift_logic
            wire sll_bit, srl_bit, sra_bit, selected;
            
            // Shift left logical: fill with 0
            if (i < SHIFT_AMOUNT) begin
                assign sll_bit = 1'b0;
            end else begin
                assign sll_bit = data_in[i - SHIFT_AMOUNT];
            end
            
            // Shift right logical: fill with 0
            if (i + SHIFT_AMOUNT >= 32) begin
                assign srl_bit = 1'b0;
            end else begin
                assign srl_bit = data_in[i + SHIFT_AMOUNT];
            end
            
            // Shift right arithmetic: fill with sign bit
            if (i + SHIFT_AMOUNT >= 32) begin
                assign sra_bit = sign_bit;
            end else begin
                assign sra_bit = data_in[i + SHIFT_AMOUNT];
            end
            
            // Select shift type
            // SLL (01): [1]=0, [0]=1 -> Direction Left
            // SRL (10): [1]=1, [0]=0 -> Direction Right, Logical
            // SRA (11): [1]=1, [0]=1 -> Direction Right, Arithmetic
            
            wire right_bit;
            
            // 1. Select between SRL (0) and SRA (1) using shift_type[0]
            mux2to1 type_sel_right (right_bit, srl_bit, sra_bit, shift_type[0]);
            
            // 2. Select between SLL (0) and RightShift (1) using shift_type[1]
            mux2to1 type_sel_dir (selected, sll_bit, right_bit, shift_type[1]);
            
            // Enable/disable shift
            mux2to1 enable_mux (data_out[i], data_in[i], selected, enable);
        end
    endgenerate
    
endmodule
