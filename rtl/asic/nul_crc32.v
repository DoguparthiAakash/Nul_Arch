// NUL-CRC: task-specific engine, one job: CRC-32 (IEEE 802.3, reflected, poly 0xEDB88320) for data-transfer integrity. Specified, simulated.
// Register bus: 0x0 CTRL (write bit0 = restart), 0x4 DATA32 (write: 4 bytes, little-endian), 0x8 RESULT (read: final CRC), 0xC DATA8 (write: 1 byte).
// No state besides the 32-bit CRC register; one bus write = one update (the update is a flat XOR network).
module nul_crc32 (
    input clk, input rst, input sel, input we, input [3:0] addr, input [31:0] wdata, output reg [31:0] rdata
);
    reg [31:0] crc;
    function [31:0] step8(input [31:0] c, input [7:0] b);
        integer i; reg [31:0] x;
        begin x = c ^ {24'b0, b}; for (i = 0; i < 8; i = i + 1) x = x[0] ? (x >> 1) ^ 32'hEDB88320 : (x >> 1); step8 = x; end
    endfunction
    always @(posedge clk) begin
        if (rst) crc <= 32'hFFFFFFFF;
        else if (sel && we) case (addr)
            4'h0: if (wdata[0]) crc <= 32'hFFFFFFFF;
            4'h4: crc <= step8(step8(step8(step8(crc, wdata[7:0]), wdata[15:8]), wdata[23:16]), wdata[31:24]);
            4'hC: crc <= step8(crc, wdata[7:0]);
            default: ;
        endcase
    end
    always @* rdata = (addr == 4'h8) ? ~crc : 32'b0;
endmodule
