// Immediate Generator
// Extracts and Sign-Extends immediates from 32-bit Instructions
// Supports I, S, B, U, J types

`ifndef IMMEDIATE_GENERATOR_V
`define IMMEDIATE_GENERATOR_V

module immediate_generator (
    input [31:0] instruction,
    output reg [63:0] imm
);
    // Opcode allows us to distinguish types, but often we just extract all potential formats
    // and let the control unit (muxes) decide, or decode effectively here.
    // Ideally, the Control Unit tells the ImmGen WHAT type of immediate to extract.
    // Or, we implicitly detect based on opcode. 
    // For "Explicit Datapath", let's be implicit here (combinational decode) or take a mode input.
    // Let's assume purely combinational extraction based on standard RISC-V patterns.
    
    wire [6:0] opcode = instruction[6:0];
    
    // RISC-V / Nul-64 Opcode Groups
    // I-Type: Load (0000011), ImmArith (0010011), Jalr (1100111)
    // S-Type: Store (0100011)
    // B-Type: Branch (1100011)
    // U-Type: Lui (0110111), Auipc (0010111)
    // J-Type: Jal (1101111)

    always @(*) begin
        case (opcode)
            // I-Type (Load, ArithImm, JALR, System)
            7'b0000011, 7'b0010011, 7'b0011011, 7'b1100111, 7'b1110011: 
                imm = {{52{instruction[31]}}, instruction[31:20]};
                
            // S-Type (Store)
            7'b0100011:
                imm = {{52{instruction[31]}}, instruction[31:25], instruction[11:7]};
                
            // B-Type (Branch) - Bit 11 is bit 0 of imm in encoded? No, B-type is scrambled.
            // imm[12|10:5|4:1|11]
            7'b1100011:
                imm = {{51{instruction[31]}}, instruction[31], instruction[7], instruction[30:25], instruction[11:8], 1'b0};
                
            // U-Type (LUI, AUIPC) - Upper 20 bits
            7'b0110111, 7'b0010111:
                imm = {{32{instruction[31]}}, instruction[31:12], 12'b0}; // Sign extended 32-bit results usually
                
            // J-Type (JAL)
            // imm[20|10:1|11|19:12]
            7'b1101111:
                imm = {{43{instruction[31]}}, instruction[31], instruction[19:12], instruction[20], instruction[30:21], 1'b0};
                
            default: imm = 64'b0; // Default or R-Type
        endcase
    end

endmodule

`endif // IMMEDIATE_GENERATOR_V
