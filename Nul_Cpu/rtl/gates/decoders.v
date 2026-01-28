// Decoders for Glacier/Nul CPU
// decoders.v
// Basic binary to one-hot decoders built from gates

`ifndef DECODERS_V
`define DECODERS_V


// 2-to-4 Decoder
// Inputs: in[1:0], enable
// Outputs: out[3:0] (one-hot)
module decoder_2to4 (
    input [1:0] in,
    input enable,
    output [3:0] out
);
    wire not_in0, not_in1;
    not_gate n0 (not_in0, in[0]);
    not_gate n1 (not_in1, in[1]);
    
    // out[0] = enable & ~in1 & ~in0
    and3_gate a0 (enable, not_in1, not_in0, out[0]);
    
    // out[1] = enable & ~in1 & in0
    and3_gate a1 (enable, not_in1, in[0], out[1]);
    
    // out[2] = enable & in1 & ~in0
    and3_gate a2 (enable, in[1], not_in0, out[2]);
    
    // out[3] = enable & in1 & in0
    and3_gate a3 (enable, in[1], in[0], out[3]);
    
endmodule

// 3-to-8 Decoder
// Inputs: in[2:0], enable
// Outputs: out[7:0]
module decoder_3to8 (
    input [2:0] in,
    input enable,
    output [7:0] out
);
    wire not_in2;
    not_gate n2 (not_in2, in[2]);
    
    // Lower 4 bits enabled when in[2] is 0
    wire en_lower;
    and_gate a_low (en_lower, enable, not_in2);
    decoder_2to4 d_low (
        .in(in[1:0]),
        .enable(en_lower),
        .out(out[3:0])
    );
    
    // Upper 4 bits enabled when in[2] is 1
    wire en_upper;
    and_gate a_high (en_upper, enable, in[2]);
    decoder_2to4 d_high (
        .in(in[1:0]),
        .enable(en_upper),
        .out(out[7:4])
    );
    
endmodule

// 5-to-32 Decoder (For Register File)
// Inputs: in[4:0], enable
// Outputs: out[31:0]
module decoder_5to32 (
    input [4:0] in,
    input enable,
    output [31:0] out
);
    // Use 2-to-4 decoder for top 2 bits (bits 4,3) to select one of four 3-to-8 decoders
    wire [3:0] block_en;
    decoder_2to4 block_sel (
        .in(in[4:3]),
        .enable(enable),
        .out(block_en)
    );
    
    // Four 3-to-8 decoders for the lower 3 bits (bits 2,1,0)
    decoder_3to8 d0 (
        .in(in[2:0]),
        .enable(block_en[0]),
        .out(out[7:0])
    );
    
    decoder_3to8 d1 (
        .in(in[2:0]),
        .enable(block_en[1]),
        .out(out[15:8])
    );
    
    decoder_3to8 d2 (
        .in(in[2:0]),
        .enable(block_en[2]),
        .out(out[23:16])
    );
    
    decoder_3to8 d3 (
        .in(in[2:0]),
        .enable(block_en[3]),
        .out(out[31:24])
    );
    
endmodule

`endif // DECODERS_V
