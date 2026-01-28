// Multiplexers for Glacier/Nul CPU
// muxes.v
// Large multiplexers built from smaller ones

`ifndef MUXES_V
`define MUXES_V


// 32-to-1 Multiplexer (1-bit width)
// Selects one bit from 32 inputs based on 5-bit selector
module mux_32to1 (
    input [31:0] in,
    input [4:0] sel,
    output out
);
    // Decoding method:
    // This is structurally cleaner than a huge tree of mux2to1 for FPGA synthesis tools,
    // though a mux tree is also valid. Here we use an AND-OR plane approach or simple behavioral
    // for the leaf nodes if we want pure gate level.
    // For pure gate level from MUX2:
    
    // Level 1: 16 MUXs (select bit 0)
    wire [15:0] level1;
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : m1
            mux2_gate m (level1[i], in[2*i], in[2*i+1], sel[0]);
        end
    endgenerate
    
    // Level 2: 8 MUXs (select bit 1)
    wire [7:0] level2;
    generate
        for (i = 0; i < 8; i = i + 1) begin : m2
            mux2_gate m (level2[i], level1[2*i], level1[2*i+1], sel[1]);
        end
    endgenerate
    
    // Level 3: 4 MUXs (select bit 2)
    wire [3:0] level3;
    generate
        for (i = 0; i < 4; i = i + 1) begin : m3
            mux2_gate m (level3[i], level2[2*i], level2[2*i+1], sel[2]);
        end
    endgenerate
    
    // Level 4: 2 MUXs (select bit 3)
    wire [1:0] level4;
    generate
        for (i = 0; i < 2; i = i + 1) begin : m4
            mux2_gate m (level4[i], level3[2*i], level3[2*i+1], sel[3]);
        end
    endgenerate
    
    // Level 5: 1 MUX (select bit 4)
    mux2_gate m5 (out, level4[0], level4[1], sel[4]);
    
endmodule

// 32-to-1 Multiplexer (32-bit width)
// Selects one 32-bit word from 32 inputs
// Used for Reading Registers (Rs1, Rs2)
module mux_32to1_32bit (
    input [31:0] in0,  in1,  in2,  in3,  in4,  in5,  in6,  in7,
    input [31:0] in8,  in9,  in10, in11, in12, in13, in14, in15,
    input [31:0] in16, in17, in18, in19, in20, in21, in22, in23,
    input [31:0] in24, in25, in26, in27, in28, in29, in30, in31,
    input [4:0] sel,
    output [31:0] out
);
    // We need 32 instances of the 1-bit 32-to-1 mux
    // Ideally we pack inputs into an array for easier indexing, 
    // but Verilog port arrays are strictly supported only in SystemVerilog.
    // We'll map manually or use a genvar loop if we flatten the input.
    
    // Flatten inputs for easier handling
    wire [1023:0] flat_in;
    assign flat_in = {in31, in30, in29, in28, in27, in26, in25, in24,
                      in23, in22, in21, in20, in19, in18, in17, in16,
                      in15, in14, in13, in12, in11, in10, in9,  in8,
                      in7,  in6,  in5,  in4,  in3,  in2,  in1,  in0};
                      
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : bit_muxes
            // For each bit 'i' of the output, we need to select from the i-th bit of all 32 registers
            wire [31:0] bit_slice;
            
            // Collect the i-th bit from each of the 32 input words
            assign bit_slice[0] = in0[i];
            assign bit_slice[1] = in1[i];
            assign bit_slice[2] = in2[i];
            assign bit_slice[3] = in3[i];
            assign bit_slice[4] = in4[i];
            assign bit_slice[5] = in5[i];
            assign bit_slice[6] = in6[i];
            assign bit_slice[7] = in7[i];
            assign bit_slice[8] = in8[i];
            assign bit_slice[9] = in9[i];
            assign bit_slice[10] = in10[i];
            assign bit_slice[11] = in11[i];
            assign bit_slice[12] = in12[i];
            assign bit_slice[13] = in13[i];
            assign bit_slice[14] = in14[i];
            assign bit_slice[15] = in15[i];
            assign bit_slice[16] = in16[i];
            assign bit_slice[17] = in17[i];
            assign bit_slice[18] = in18[i];
            assign bit_slice[19] = in19[i];
            assign bit_slice[20] = in20[i];
            assign bit_slice[21] = in21[i];
            assign bit_slice[22] = in22[i];
            assign bit_slice[23] = in23[i];
            assign bit_slice[24] = in24[i];
            assign bit_slice[25] = in25[i];
            assign bit_slice[26] = in26[i];
            assign bit_slice[27] = in27[i];
            assign bit_slice[28] = in28[i];
            assign bit_slice[29] = in29[i];
            assign bit_slice[30] = in30[i];
            assign bit_slice[31] = in31[i];
            
            mux_32to1 m (
                .in(bit_slice),
                .sel(sel),
                .out(out[i])
            );
        end
    endgenerate

endmodule

// 32-to-1 Multiplexer (64-bit width)
// Selects one 64-bit word from 32 inputs
// Used for Reading 64-bit Registers (Nul-64)
module mux_32to1_64bit (
    input [63:0] in0,  in1,  in2,  in3,  in4,  in5,  in6,  in7,
    input [63:0] in8,  in9,  in10, in11, in12, in13, in14, in15,
    input [63:0] in16, in17, in18, in19, in20, in21, in22, in23,
    input [63:0] in24, in25, in26, in27, in28, in29, in30, in31,
    input [4:0] sel,
    output [63:0] out
);
    // Instantiate two 32-bit muxes for lower and upper halves
    
    // Lower 32 bits
    mux_32to1_32bit mux_low (
        .in0(in0[31:0]),   .in1(in1[31:0]),   .in2(in2[31:0]),   .in3(in3[31:0]),
        .in4(in4[31:0]),   .in5(in5[31:0]),   .in6(in6[31:0]),   .in7(in7[31:0]),
        .in8(in8[31:0]),   .in9(in9[31:0]),   .in10(in10[31:0]), .in11(in11[31:0]),
        .in12(in12[31:0]), .in13(in13[31:0]), .in14(in14[31:0]), .in15(in15[31:0]),
        .in16(in16[31:0]), .in17(in17[31:0]), .in18(in18[31:0]), .in19(in19[31:0]),
        .in20(in20[31:0]), .in21(in21[31:0]), .in22(in22[31:0]), .in23(in23[31:0]),
        .in24(in24[31:0]), .in25(in25[31:0]), .in26(in26[31:0]), .in27(in27[31:0]),
        .in28(in28[31:0]), .in29(in29[31:0]), .in30(in30[31:0]), .in31(in31[31:0]),
        .sel(sel),
        .out(out[31:0])
    );
    
    // Upper 32 bits
    mux_32to1_32bit mux_high (
        .in0(in0[63:32]),   .in1(in1[63:32]),   .in2(in2[63:32]),   .in3(in3[63:32]),
        .in4(in4[63:32]),   .in5(in5[63:32]),   .in6(in6[63:32]),   .in7(in7[63:32]),
        .in8(in8[63:32]),   .in9(in9[63:32]),   .in10(in10[63:32]), .in11(in11[63:32]),
        .in12(in12[63:32]), .in13(in13[63:32]), .in14(in14[63:32]), .in15(in15[63:32]),
        .in16(in16[63:32]), .in17(in17[63:32]), .in18(in18[63:32]), .in19(in19[63:32]),
        .in20(in20[63:32]), .in21(in21[63:32]), .in22(in22[63:32]), .in23(in23[63:32]),
        .in24(in24[63:32]), .in25(in25[63:32]), .in26(in26[63:32]), .in27(in27[63:32]),
        .in28(in28[63:32]), .in29(in29[63:32]), .in30(in30[63:32]), .in31(in31[63:32]),
        .sel(sel),
        .out(out[63:32])
    );
    
endmodule

// Helper: Simple MUX2 for gates_simple usage compatibility
module mux2_gate (
    output out,
    input in0,
    input in1,
    input sel
);
    // (in0 & ~sel) | (in1 & sel)
    wire n_sel, a0, a1;
    not_gate n (n_sel, sel);
    and_gate aa (a0, in0, n_sel);
    and_gate ab (a1, in1, sel);
    or_gate o (out, a0, a1);
endmodule

`endif // MUXES_V
