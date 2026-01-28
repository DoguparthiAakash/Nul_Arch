// Simplified gate library for ALU compilation
// Behavioral models for synthesis

`ifndef GATES_SIMPLE_V
`define GATES_SIMPLE_V

module and_gate (
    output y,
    input a,
    input b
);
    assign y = a & b;
endmodule

module or_gate (
    output y,
    input a,
    input b
);
    assign y = a | b;
endmodule

module xor_gate (
    output y,
    input a,
    input b
);
    assign y = a ^ b;
endmodule

module xnor_gate (
    output y,
    input a,
    input b
);
    assign y = ~(a ^ b);
endmodule

module not_gate (
    output y,
    input a
);
    assign y = ~a;
endmodule

module nand_gate (
    output y,
    input a,
    input b
);
    assign y = ~(a & b);
endmodule

module nor_gate (
    output y,
    input a,
    input b
);
    assign y = ~(a | b);
endmodule

// Legacy name compatibility
module and2_gate (
    input a,
    input b,
    output y
);
    assign y = a & b;
endmodule

module or2_gate (
    input a,
    input b,
    output y
);
    assign y = a | b;
endmodule

module xor2_gate (
    input a,
    input b,
    output y
);
    assign y = a ^ b;
endmodule

// 3-input gates
module and3_gate (
    input a,
    input b,
    input c,
    output y
);
    assign y = a & b & c;
endmodule

module or3_gate (
    input a,
    input b,
    input c,
    output y
);
    assign y = a | b | c;
endmodule

// 4-input gates
module and4_gate (
    input a,
    input b,
    input c,
    input d,
    output y
);
    assign y = a & b & c & d;
endmodule

module or4_gate (
    input a,
    input b,
    input c,
    input d,
    output y
);
    assign y = a | b | c | d;
endmodule

// CMOS inverter (behavioral)
module inverter_cmos (
    input a,
    output y
);
    assign y = ~a;
endmodule

// Aliases for compatibility with sequential_logic.v
module nand2_cmos (
    input a,
    input b,
    output y
);
    assign y = ~(a & b);
endmodule

module nor2_cmos (
    input a,
    input b,
    output y
);
    assign y = ~(a | b);
endmodule

module and3_cmos (
    input a, b, c,
    output y
);
    assign y = a & b & c;
endmodule

`endif // GATES_SIMPLE_V

