module mac_unit #(
    parameter DATA_WIDTH = 32
)(
    input  wire                  clk,
    input  wire                  rst_n,
    
    // Inputs flowing from North (B) and West (A)
    input  wire [DATA_WIDTH-1:0] a_in,
    input  wire [DATA_WIDTH-1:0] b_in,
    
    // Outputs flowing to South (B) and East (A)
    output reg  [DATA_WIDTH-1:0] a_out,
    output reg  [DATA_WIDTH-1:0] b_out,
    
    // Result accumulation
    output reg  [DATA_WIDTH-1:0] c_out,
    input  wire                  clear    // Reset accumulation
);

    // Systolic Cell Logic
    // C = C + A * B
    // A and B pass through to neighbors
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            a_out <= 0;
            b_out <= 0;
            c_out <= 0;
        end else begin
            // Pass inputs to neighbors
            a_out <= a_in;
            b_out <= b_in;
            
            // Calculate and Accumulate
            if (clear)
                c_out <= 0;
            else
                c_out <= c_out + (a_in * b_in);
        end
    end

endmodule
