// NUL-DMA: task-specific engine, one job: copy words from memory to memory without the CPU (data transfer). Specified, simulated.
// Register bus: 0x0 SRC, 0x4 DST, 0x8 LEN (words), 0xC CTRL/STATUS (write bit0 = start; read: bit0 busy, bit1 done).
// Master port (same style as the core's data port: combinational read, synchronous write): m_addr, m_we, m_wdata, m_rdata; m_req is high while it needs the memory.
// Two cycles per word (read, then write). Bus arbitration with the core is not part of this block yet.
module nul_dma (
    input clk, input rst, input sel, input we, input [3:0] addr, input [31:0] wdata, output reg [31:0] rdata,
    output m_req, output [31:0] m_addr, output m_we, output [31:0] m_wdata, input [31:0] m_rdata, output irq
);
    reg [31:0] src, dst, len, hold; reg busy, done, phase;
    assign m_req = busy;
    assign m_we = busy & phase;
    assign m_addr = phase ? dst : src;
    assign m_wdata = hold;
    assign irq = done;
    always @(posedge clk) begin
        if (rst) begin busy <= 0; done <= 0; phase <= 0; src <= 0; dst <= 0; len <= 0; hold <= 0; end
        else begin
            if (busy) begin
                if (!phase) begin hold <= m_rdata; phase <= 1; end
                else begin
                    phase <= 0; src <= src + 4; dst <= dst + 4; len <= len - 1;
                    if (len == 1) begin busy <= 0; done <= 1; end
                end
            end
            if (sel && we && !busy) case (addr)
                4'h0: src <= wdata;
                4'h4: dst <= wdata;
                4'h8: len <= wdata;
                4'hC: if (wdata[0] && len != 0) begin busy <= 1; done <= 0; phase <= 0; end else if (wdata[1]) done <= 0;
                default: ;
            endcase
        end
    end
    always @* case (addr) 4'h0: rdata = src; 4'h4: rdata = dst; 4'h8: rdata = len; 4'hC: rdata = {30'b0, done, busy}; default: rdata = 0; endcase
endmodule
