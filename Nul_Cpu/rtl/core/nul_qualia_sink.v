/*
 * Module: nul_qualia_sink
 * Description: Qualia-Aware Processing Unit.
 *              Ingests and processes non-quantifiable subjective data
 *              (Qualia). Uses bio-coherent field sensors to translate
 *              "meaning" into informational vectors.
 */
module nul_qualia_sink (
    input  wire         clk,
    input  wire         rst_n,
    
    // Bio-field Input (Subjective spectrum)
    input  wire [511:0] raw_qualia_field_i,
    
    // Abstract Meaning Output
    output reg  [255:0] meaning_vector_o,
    output reg          intent_locked_o
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            meaning_vector_o <= 256'h0;
            intent_locked_o  <= 1'b0;
        end else begin
            // Compress subjective field into a hardware-digestible meaning vector
            meaning_vector_o <= raw_qualia_field_i[511:256] ^ raw_qualia_field_i[255:0];
            intent_locked_o  <= 1'b1;
        end
    end

endmodule
