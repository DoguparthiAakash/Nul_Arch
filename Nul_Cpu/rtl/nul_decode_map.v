// NUL Hybrid V1 fixed fetch/decode map.
//
// The first word of every NUL instruction carries an 8-bit opcode. This is a
// fixed 256-entry map from that opcode to the instruction's fetch length and
// execution class. The front end consults the map as soon as the first word
// returns, so it can fetch exactly the payload words that belong to the
// instruction instead of scanning for a variable-length boundary.
//
// The map is intentionally small and read-only. Adding an instruction means
// adding one entry here and one execution case in nul_core_v1.v.
module nul_decode_map (
    input  wire [7:0] opcode,
    output reg  [1:0] len_words,
    output reg  [2:0] unit_class,
    output reg        is_control,
    output reg        is_legal
);

    localparam [2:0] CL_ALU     = 3'd0;
    localparam [2:0] CL_LSU     = 3'd1;
    localparam [2:0] CL_RMW     = 3'd2;
    localparam [2:0] CL_CONTROL = 3'd3;
    localparam [2:0] CL_STACK   = 3'd4;
    localparam [2:0] CL_SYSTEM  = 3'd5;
    localparam [2:0] CL_INVALID = 3'd6;

    always @* begin
        // Safe default: an unknown opcode is one word long and stops fetch.
        // The execute unit reports it as illegal before any state changes.
        len_words  = 2'd1;
        unit_class = CL_INVALID;
        is_control = 1'b1;
        is_legal   = 1'b0;

        case (opcode)
            // System / no-operand instructions.
            8'h00: begin unit_class = CL_SYSTEM;  is_control = 1'b0; is_legal = 1'b1; end // NOP
            8'h01: begin unit_class = CL_SYSTEM;  is_control = 1'b1; is_legal = 1'b1; end // HALT

            // Immediate / register ALU instructions.
            8'h10: begin unit_class = CL_ALU;     is_control = 1'b0; is_legal = 1'b1; end // LDI
            8'h11: begin len_words = 2'd2; unit_class = CL_ALU; is_control = 1'b0; is_legal = 1'b1; end // LDIL
            8'h12: begin unit_class = CL_ALU;     is_control = 1'b0; is_legal = 1'b1; end // MOV
            8'h20, 8'h21, 8'h22, 8'h23, 8'h24,
            8'h25, 8'h26, 8'h27, 8'h28:
                   begin unit_class = CL_ALU;     is_control = 1'b0; is_legal = 1'b1; end

            // Loads, stores, and memory read-modify-write.
            8'h30, 8'h31, 8'h32, 8'h33, 8'h34,
            8'h38, 8'h39, 8'h3a:
                   begin unit_class = CL_LSU;     is_control = 1'b0; is_legal = 1'b1; end
            8'h3b: begin unit_class = CL_RMW;     is_control = 1'b0; is_legal = 1'b1; end // ADDM

            // Unconditional and conditional control transfers.
            8'h40: begin unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end // JMP
            8'h41: begin unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end // JCC
            8'h48: begin unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end // CALL
            8'h49: begin unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end // RET

            // Stack operations.
            8'h4a: begin unit_class = CL_STACK;   is_control = 1'b0; is_legal = 1'b1; end // PUSH
            8'h4b: begin unit_class = CL_STACK;   is_control = 1'b0; is_legal = 1'b1; end // POP

            // ---- NUL Hybrid V1 compact CISC instructions ----
            // Fused compare + branch, short displacement in instruction words.
            8'h50: begin unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end
            // Fused compare + branch, 32-bit displacement payload in words.
            8'h51: begin len_words = 2'd2; unit_class = CL_CONTROL; is_control = 1'b1; is_legal = 1'b1; end
            // Indexed word load/store: base + (index << scale) + displacement.
            8'h52, 8'h53:
                   begin unit_class = CL_LSU;     is_control = 1'b0; is_legal = 1'b1; end
            // General memory read-modify-write with ALU selector.
            8'h54: begin unit_class = CL_RMW;     is_control = 1'b0; is_legal = 1'b1; end
            // Load effective address.
            8'h55: begin unit_class = CL_ALU;     is_control = 1'b0; is_legal = 1'b1; end
            // Conditional move (register or 13-bit immediate source).
            8'h56: begin unit_class = CL_ALU;     is_control = 1'b0; is_legal = 1'b1; end

            // 0x57-0x6f are reserved for future compact CISC forms and
            // 0x70-0x7f remain the NUL custom extension space. The default
            // invalid entry covers them until an encoding is ratified.
            default: begin
                len_words  = 2'd1;
                unit_class = CL_INVALID;
                is_control = 1'b1;
                is_legal   = 1'b0;
            end
        endcase
    end

endmodule
