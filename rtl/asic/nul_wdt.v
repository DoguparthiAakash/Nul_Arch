// NUL-WDT: task-specific engine, one job: watchdog (fault tolerance). If software stops kicking it, it requests a reset. Specified, simulated.
// Register bus: 0x0 CTRL (bit0 enable), 0x4 LOAD (timeout in cycles), 0x8 KICK (write any value: reload), 0xC STATUS (read: bit0 expired, bit1 enabled; write bit0: clear).
module nul_wdt (
    input clk, input rst, input sel, input we, input [3:0] addr, input [31:0] wdata, output reg [31:0] rdata, output reset_req
);
    reg en, expired; reg [23:0] load, cnt;
    assign reset_req = expired & en;
    always @(posedge clk) begin
        if (rst) begin en <= 0; expired <= 0; load <= 24'hFFFFFF; cnt <= 24'hFFFFFF; end
        else begin
            if (en && !expired) begin if (cnt == 0) expired <= 1; else cnt <= cnt - 1; end
            if (sel && we) case (addr)
                4'h0: begin en <= wdata[0]; cnt <= load; end
                4'h4: begin load <= wdata[23:0]; cnt <= wdata[23:0]; end
                4'h8: if (!expired) cnt <= load;
                4'hC: if (wdata[0]) begin expired <= 0; cnt <= load; end
                default: ;
            endcase
        end
    end
    always @* rdata = (addr == 4'hC) ? {30'b0, en, expired} : (addr == 4'h4) ? {8'b0, load} : 32'b0;
endmodule
