`ifndef BARREL_SHIFTER_64_V
`define BARREL_SHIFTER_64_V


// Helper stage
module barrel_shift_stage_64 (
    input [63:0] data_in,
    input enable,
    input [1:0] shift_type, // 00=SLL, 01=SRL, 10=SRA
    output [63:0] data_out
);
    parameter SHIFT_AMOUNT = 1;
    
    wire [63:0] shifted_left;
    wire [63:0] shifted_right_logical;
    wire [63:0] shifted_right_arith;
    
    // Left Shift: data_in << K
    assign shifted_left = {data_in[63-SHIFT_AMOUNT:0], {SHIFT_AMOUNT{1'b0}}};
    
    // Right Logical: data_in >> K
    assign shifted_right_logical = {{SHIFT_AMOUNT{1'b0}}, data_in[63:SHIFT_AMOUNT]};
    
    // Right Arithmetic: data_in >>> K (sign fill)
    wire sign_bit = data_in[63];
    assign shifted_right_arith = {{SHIFT_AMOUNT{sign_bit}}, data_in[63:SHIFT_AMOUNT]};
    
    // Mux selection
    wire [63:0] shift_res;
    assign shift_res = (shift_type == 2'b00) ? shifted_left :
                       (shift_type == 2'b01) ? shifted_right_logical :
                       shifted_right_arith;
                       
    // Final enabled mux
    // If enable=1, pick shifted result. If enable=0, pass through data_in.
    // Structural mux for gates implementation
    genvar i;
    generate
        for (i = 0; i < 64; i = i + 1) begin : out_mux
            mux2_gate m (data_out[i], data_in[i], shift_res[i], enable);
        end
    endgenerate
    
endmodule

module barrel_shifter_64bit (
    input [63:0] data_in,
    input [5:0] shift_amount,   // 0-63 positions
    input [1:0] shift_type,     // 00=SLL, 01=SRL, 10=SRA
    input is_32bit,             // 1 = 32-bit W-instruction compatibility
    output [63:0] data_out
);
    // Compatibility Input Muxing
    // If 32-bit mode:
    //   SLLW: Input is {32'0, data[31:0]} (zero extend for shift) or just treat as 32-bit
    //   SRLW: Input is {32'0, data[31:0]}
    //   SRAW: Input is {32{data[31]}, data[31:0]} (sign extend input first)
    // Actually, RISC-V convention says inputs are already sign-extended.
    // But the shift amount is masked to 5 bits (0-31).
    // Let's perform full 64-bit shift, but if is_32bit is set, we mask the shift amount.
    
    wire [5:0] effective_amt;
    // If 32-bit, force bit 5 to 0 (max shift 31)
    assign effective_amt = is_32bit ? {1'b0, shift_amount[4:0]} : shift_amount;
    
    // 6-stage barrel shifter (1, 2, 4, 8, 16, 32)
    wire [63:0] s0, s1, s2, s3, s4, s5;
    
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(1)) st0 (
        .data_in(data_in), .enable(effective_amt[0]), .shift_type(shift_type), .data_out(s0));
        
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(2)) st1 (
        .data_in(s0), .enable(effective_amt[1]), .shift_type(shift_type), .data_out(s1));
        
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(4)) st2 (
        .data_in(s1), .enable(effective_amt[2]), .shift_type(shift_type), .data_out(s2));
        
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(8)) st3 (
        .data_in(s2), .enable(effective_amt[3]), .shift_type(shift_type), .data_out(s3));
        
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(16)) st4 (
        .data_in(s3), .enable(effective_amt[4]), .shift_type(shift_type), .data_out(s4));
        
    barrel_shift_stage_64 #(.SHIFT_AMOUNT(32)) st5 (
        .data_in(s4), .enable(effective_amt[5]), .shift_type(shift_type), .data_out(s5));
        
    // Output Post-Processing for 32-bit mode
    // Result must be sign-extended from bit 31 to 63
    wire [63:0] final_32b_compat;
    assign final_32b_compat = {{32{s5[31]}}, s5[31:0]};
    
    assign data_out = is_32bit ? final_32b_compat : s5;
    
endmodule

`endif // BARREL_SHIFTER_64_V
