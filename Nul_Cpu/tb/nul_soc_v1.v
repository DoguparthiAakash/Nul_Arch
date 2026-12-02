// Flat-memory simulation wrapper for the NUL Hybrid V1 core.
//
// This wrapper intentionally uses the same top-level module name as the V0
// wrapper so the existing harness can target either build directory.
/* verilator lint_off DECLFILENAME */
module nul_soc (
    input  wire        clk,
    input  wire        rst_n,
    output wire        halted,
    output wire        illegal_instr,
    output reg  [31:0] tohost,
    output wire        retire_valid,
    output wire [31:0] retire_pc,
    output wire [31:0] retire_instr,
    output wire        retire_rd_we,
    output wire [2:0]  retire_rd,
    output wire [31:0] retire_rd_val,
    output wire        retire_mem_valid,
    output wire        retire_mem_write,
    output wire [31:0] retire_mem_addr,
    output wire [31:0] retire_mem_data,
    output wire [3:0]  retire_mem_mask
);

    localparam integer RAM_WORDS = 4096;
    reg [31:0] instr_mem [0:RAM_WORDS-1];
    reg [31:0] data_mem  [0:RAM_WORDS-1];
    reg [1023:0] program_path;
    integer init_i;
    integer write_i;

    reg [2:0] cycle_count;
    wire imem_ready;
    wire dmem_ready;
    wire imem_valid;
    wire [31:0] imem_addr;
    wire dmem_valid;
    wire dmem_write;
    wire [31:0] dmem_addr;
    wire [31:0] dmem_wdata;
    wire [3:0] dmem_byte_en;
    wire [31:0] dmem_rdata;

    assign dmem_rdata = (dmem_addr[31:14] == 18'b0) ? data_mem[dmem_addr[13:2]] : 32'b0;
    assign imem_ready = (cycle_count[1:0] != 2'b01);
    assign dmem_ready = (cycle_count != 3'b010);

    initial begin
        program_path = 0;
        for (init_i = 0; init_i < RAM_WORDS; init_i = init_i + 1) begin
            instr_mem[init_i] = 32'h0000_0000;
            data_mem[init_i] = 32'b0;
        end
        if ($value$plusargs("program=%s", program_path))
            $readmemh(program_path, instr_mem);
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cycle_count <= 3'b0;
            tohost <= 32'b0;
        end else begin
            cycle_count <= cycle_count + 3'd1;
            if (dmem_valid && dmem_ready && dmem_write) begin
                if (dmem_addr[31:14] == 18'b0) begin
                    for (write_i = 0; write_i < 4; write_i = write_i + 1) begin
                        if (dmem_byte_en[write_i])
                            data_mem[dmem_addr[13:2]][(write_i*8) +: 8] <= dmem_wdata[(write_i*8) +: 8];
                    end
                end
                if (dmem_addr == 32'h0000_0100) begin
                    for (write_i = 0; write_i < 4; write_i = write_i + 1) begin
                        if (dmem_byte_en[write_i])
                            tohost[(write_i*8) +: 8] <= dmem_wdata[(write_i*8) +: 8];
                    end
                end
            end
        end
    end

    nul_core_v1 core (
        .clk(clk),
        .rst_n(rst_n),
        .imem_valid_o(imem_valid),
        .imem_addr_o(imem_addr),
        .imem_ready_i(imem_ready),
        .imem_rdata_i((imem_valid && (imem_addr[31:14] == 18'b0) && (imem_addr[1:0] == 2'b00)) ?
                      instr_mem[imem_addr[13:2]] : 32'h0000_0001),
        .dmem_valid_o(dmem_valid),
        .dmem_write_o(dmem_write),
        .dmem_addr_o(dmem_addr),
        .dmem_wdata_o(dmem_wdata),
        .dmem_byte_en_o(dmem_byte_en),
        .dmem_ready_i(dmem_ready),
        .dmem_rdata_i(dmem_rdata),
        .halted_o(halted),
        .illegal_instr_o(illegal_instr),
        .retire_valid_o(retire_valid),
        .retire_pc_o(retire_pc),
        .retire_instr_o(retire_instr),
        .retire_rd_we_o(retire_rd_we),
        .retire_rd_o(retire_rd),
        .retire_rd_val_o(retire_rd_val),
        .retire_mem_valid_o(retire_mem_valid),
        .retire_mem_write_o(retire_mem_write),
        .retire_mem_addr_o(retire_mem_addr),
        .retire_mem_data_o(retire_mem_data),
        .retire_mem_mask_o(retire_mem_mask)
    );

endmodule

/* verilator lint_on DECLFILENAME */
