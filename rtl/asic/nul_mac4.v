// NUL-MAC4: task-specific engine, one job: multiply two 4x4 int8 matrices into a 4x4 int32 matrix (the inner step of AI and graphics work).
//   A: 4 words in memory, word i = row i (bytes = A[i][0..3], byte 0 in bits 7:0)
//   B: 4 words, word j = COLUMN j of B (B stored transposed, so each output is one 4-lane dot product of two words)
//   C: 16 words, C[i][j] at C + 4*(4i+j), signed 32-bit
// Four int8 multipliers work in parallel; each output takes 3 cycles (read A row, read B column and multiply, write), 48 cycles per tile.
// Register bus (same as the other engines): 0x0 A address, 0x4 B address, 0x8 C address, 0xC CTRL/STATUS (write bit0 = start; read bit0 busy, bit1 done).
// Memory master: m_req/m_addr/m_we/m_wdata/m_rdata like nul_dma, but it only moves when m_gnt is high (the SoC grants it when the DMA is idle).
module nul_mac4 (
    input clk, input rst,
    input sel, input we, input [3:0] addr, input [31:0] wdata, output reg [31:0] rdata,
    output m_req, output [31:0] m_addr, output m_we, output [31:0] m_wdata, input [31:0] m_rdata, input m_gnt,
    output irq
);
    reg [31:0] ra, rb, rc; reg busy, done; reg [1:0] i, j; reg [1:0] ph; reg [31:0] arow;
    always @* case (addr[3:2]) 2'd0: rdata = ra; 2'd1: rdata = rb; 2'd2: rdata = rc; default: rdata = {30'b0, done, busy}; endcase
    wire signed [7:0] a0 = arow[7:0], a1 = arow[15:8], a2 = arow[23:16], a3 = arow[31:24];
    wire signed [7:0] b0 = m_rdata[7:0], b1 = m_rdata[15:8], b2 = m_rdata[23:16], b3 = m_rdata[31:24];
    wire signed [31:0] dot = a0 * b0 + a1 * b1 + a2 * b2 + a3 * b3;
    reg [31:0] res;
    assign m_req   = busy;
    assign m_we    = busy && ph == 2'd2;
    assign m_addr  = (ph == 2'd0) ? ra + {28'b0, i, 2'b00} : (ph == 2'd1) ? rb + {28'b0, j, 2'b00} : rc + {26'b0, i, j, 2'b00};
    assign m_wdata = res;
    assign irq = done;
    always @(posedge clk) begin
        if (rst) begin busy <= 0; done <= 0; ph <= 0; i <= 0; j <= 0; ra <= 0; rb <= 0; rc <= 0; arow <= 0; res <= 0; end
        else begin
            if (sel && we) begin
                case (addr[3:2])
                    2'd0: ra <= wdata; 2'd1: rb <= wdata; 2'd2: rc <= wdata;
                    default: if (wdata[0] && !busy) begin busy <= 1; done <= 0; ph <= 0; i <= 0; j <= 0; end
                endcase
            end
            if (busy && m_gnt) begin
                case (ph)
                    2'd0: begin arow <= m_rdata; ph <= 2'd1; end
                    2'd1: begin res <= dot; ph <= 2'd2; end
                    default: begin
                        ph <= 0;
                        if (j == 2'd3) begin j <= 0; if (i == 2'd3) begin busy <= 0; done <= 1; end else i <= i + 1; end else j <= j + 1;
                    end
                endcase
            end
        end
    end
endmodule
