// Glacier/Nul CPU - 64-bit Register File
// 32 x 64-bit registers (Nul Architecture)
// x0 hardwired to 0
// Dual read ports, single write port

`ifndef REGISTER_FILE_64_V
`define REGISTER_FILE_64_V

// Include dependencies if compiling standalone
// `include "sequential_logic.v"
// `include "decoders.v"
// `include "muxes.v"

module register_file_32x64 (
    input clk,
    input rst,
    input write_enable,
    input [4:0] read_reg1,  // Select Rs1
    input [4:0] read_reg2,  // Select Rs2
    input [4:0] write_reg,  // Select Rd
    input [63:0] write_data,
    output [63:0] read_data1,
    output [63:0] read_data2
);
    // 1. Write Decoding
    // Convert 5-bit write_reg to 32 one-hot write enable signals
    wire [31:0] decode_out;
    decoder_5to32 write_decoder (
        .in(write_reg),
        .enable(write_enable), // Only enable decoder if global WE is high
        .out(decode_out)
    );
    
    // 2. Register Storage
    wire [63:0] q0; // Always 0
    assign q0 = 64'b0;
    
    wire [63:0] q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, q13, q14, q15;
    wire [63:0] q16, q17, q18, q19, q20, q21, q22, q23, q24, q25, q26, q27, q28, q29, q30, q31;
    
    // x0 is skipped (reads as 0, writes ignored)
    
    // Instantiate 31 64-bit registers
    register_64bit r1  (.d(write_data), .clk(clk), .we(decode_out[1]),  .rst(rst), .q(q1));
    register_64bit r2  (.d(write_data), .clk(clk), .we(decode_out[2]),  .rst(rst), .q(q2));
    register_64bit r3  (.d(write_data), .clk(clk), .we(decode_out[3]),  .rst(rst), .q(q3));
    register_64bit r4  (.d(write_data), .clk(clk), .we(decode_out[4]),  .rst(rst), .q(q4));
    register_64bit r5  (.d(write_data), .clk(clk), .we(decode_out[5]),  .rst(rst), .q(q5));
    register_64bit r6  (.d(write_data), .clk(clk), .we(decode_out[6]),  .rst(rst), .q(q6));
    register_64bit r7  (.d(write_data), .clk(clk), .we(decode_out[7]),  .rst(rst), .q(q7));
    register_64bit r8  (.d(write_data), .clk(clk), .we(decode_out[8]),  .rst(rst), .q(q8));
    register_64bit r9  (.d(write_data), .clk(clk), .we(decode_out[9]),  .rst(rst), .q(q9));
    register_64bit r10 (.d(write_data), .clk(clk), .we(decode_out[10]), .rst(rst), .q(q10));
    register_64bit r11 (.d(write_data), .clk(clk), .we(decode_out[11]), .rst(rst), .q(q11));
    register_64bit r12 (.d(write_data), .clk(clk), .we(decode_out[12]), .rst(rst), .q(q12));
    register_64bit r13 (.d(write_data), .clk(clk), .we(decode_out[13]), .rst(rst), .q(q13));
    register_64bit r14 (.d(write_data), .clk(clk), .we(decode_out[14]), .rst(rst), .q(q14));
    register_64bit r15 (.d(write_data), .clk(clk), .we(decode_out[15]), .rst(rst), .q(q15));
    register_64bit r16 (.d(write_data), .clk(clk), .we(decode_out[16]), .rst(rst), .q(q16));
    register_64bit r17 (.d(write_data), .clk(clk), .we(decode_out[17]), .rst(rst), .q(q17));
    register_64bit r18 (.d(write_data), .clk(clk), .we(decode_out[18]), .rst(rst), .q(q18));
    register_64bit r19 (.d(write_data), .clk(clk), .we(decode_out[19]), .rst(rst), .q(q19));
    register_64bit r20 (.d(write_data), .clk(clk), .we(decode_out[20]), .rst(rst), .q(q20));
    register_64bit r21 (.d(write_data), .clk(clk), .we(decode_out[21]), .rst(rst), .q(q21));
    register_64bit r22 (.d(write_data), .clk(clk), .we(decode_out[22]), .rst(rst), .q(q22));
    register_64bit r23 (.d(write_data), .clk(clk), .we(decode_out[23]), .rst(rst), .q(q23));
    register_64bit r24 (.d(write_data), .clk(clk), .we(decode_out[24]), .rst(rst), .q(q24));
    register_64bit r25 (.d(write_data), .clk(clk), .we(decode_out[25]), .rst(rst), .q(q25));
    register_64bit r26 (.d(write_data), .clk(clk), .we(decode_out[26]), .rst(rst), .q(q26));
    register_64bit r27 (.d(write_data), .clk(clk), .we(decode_out[27]), .rst(rst), .q(q27));
    register_64bit r28 (.d(write_data), .clk(clk), .we(decode_out[28]), .rst(rst), .q(q28));
    register_64bit r29 (.d(write_data), .clk(clk), .we(decode_out[29]), .rst(rst), .q(q29));
    register_64bit r30 (.d(write_data), .clk(clk), .we(decode_out[30]), .rst(rst), .q(q30));
    register_64bit r31 (.d(write_data), .clk(clk), .we(decode_out[31]), .rst(rst), .q(q31));
    
    // 3. Read Selection (64-bit MUX)
    // Port 1
    mux_32to1_64bit mux_read1 (
        .in0(q0),   .in1(q1),   .in2(q2),   .in3(q3),
        .in4(q4),   .in5(q5),   .in6(q6),   .in7(q7),
        .in8(q8),   .in9(q9),   .in10(q10), .in11(q11),
        .in12(q12), .in13(q13), .in14(q14), .in15(q15),
        .in16(q16), .in17(q17), .in18(q18), .in19(q19),
        .in20(q20), .in21(q21), .in22(q22), .in23(q23),
        .in24(q24), .in25(q25), .in26(q26), .in27(q27),
        .in28(q28), .in29(q29), .in30(q30), .in31(q31),
        .sel(read_reg1),
        .out(read_data1)
    );
    
    // Port 2
    mux_32to1_64bit mux_read2 (
        .in0(q0),   .in1(q1),   .in2(q2),   .in3(q3),
        .in4(q4),   .in5(q5),   .in6(q6),   .in7(q7),
        .in8(q8),   .in9(q9),   .in10(q10), .in11(q11),
        .in12(q12), .in13(q13), .in14(q14), .in15(q15),
        .in16(q16), .in17(q17), .in18(q18), .in19(q19),
        .in20(q20), .in21(q21), .in22(q22), .in23(q23),
        .in24(q24), .in25(q25), .in26(q26), .in27(q27),
        .in28(q28), .in29(q29), .in30(q30), .in31(q31),
        .sel(read_reg2),
        .out(read_data2)
    );

endmodule

`endif // REGISTER_FILE_64_V
