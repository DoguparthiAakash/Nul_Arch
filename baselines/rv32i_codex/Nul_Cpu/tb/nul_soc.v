// Flat, little-endian RAM wrapper used by Verilator tests.
module nul_soc #(
    parameter MEM_WORDS = 2048,
    parameter TOHOST_ADDR = 32'h0000_0100
) (
    input  wire        clk,
    input  wire        rst_n,

    input  wire        loader_we_i,
    input  wire [31:0] loader_addr_i,
    input  wire [31:0] loader_data_i,
    input  wire [7:0]  imem_wait_cycles_i,
    input  wire [7:0]  dmem_wait_cycles_i,

    output wire [31:0] tohost_o,
    output wire        halted_o,
    output wire        illegal_instr_o,
    output wire        commit_valid_o,
    output wire [31:0] commit_pc_o,
    output wire [31:0] commit_instr_o,
    output wire        commit_reg_write_o,
    output wire [4:0]  commit_rd_o,
    output wire [31:0] commit_rd_val_o,
    output wire        commit_mem_valid_o,
    output wire        commit_mem_write_o,
    output wire [3:0]  commit_mem_be_o,
    output wire [31:0] commit_mem_addr_o,
    output wire [31:0] commit_mem_data_o,
    output wire [31:0] load_use_stall_count_o
);
    reg [31:0] ram [0:MEM_WORDS-1];
    reg [31:0] tohost;

    wire        imem_valid;
    wire [31:0] imem_addr;
    wire        imem_ready;
    wire [31:0] imem_rdata;
    wire        dmem_valid;
    wire        dmem_we;
    wire [3:0]  dmem_be;
    wire [31:0] dmem_addr;
    wire [31:0] dmem_wdata;
    wire        dmem_ready;
    wire [31:0] dmem_rdata;

    localparam INDEX_BITS = $clog2(MEM_WORDS);
    localparam [31:0] MEM_BYTES = MEM_WORDS * 4;
    wire imem_in_range = (imem_addr < MEM_BYTES) && (imem_addr[1:0] == 2'b00);
    wire dmem_in_range = (dmem_addr < MEM_BYTES);
    wire [INDEX_BITS-1:0] imem_index = imem_addr[INDEX_BITS+1:2];
    wire [INDEX_BITS-1:0] dmem_index = dmem_addr[INDEX_BITS+1:2];

    reg        imem_waiting;
    reg [7:0]  imem_wait_left;
    reg        dmem_waiting;
    reg [7:0]  dmem_wait_left;

    assign imem_ready = imem_wait_cycles_i == 0 ? 1'b1 :
                        imem_waiting && (imem_wait_left == 0);
    assign dmem_ready = dmem_wait_cycles_i == 0 ? 1'b1 :
                        dmem_waiting && (dmem_wait_left == 0);
    assign imem_rdata = imem_in_range ? ram[imem_index] : 32'h0000_0013;
    assign dmem_rdata = dmem_in_range ? ram[dmem_index] : 32'h0000_0000;
    assign tohost_o = tohost;

    nul_core_top core_top (
        .clk          (clk),
        .rst_n        (rst_n),
        .imem_valid_o (imem_valid),
        .imem_addr_o  (imem_addr),
        .imem_ready_i (imem_ready),
        .imem_rdata_i (imem_rdata),
        .dmem_valid_o (dmem_valid),
        .dmem_we_o    (dmem_we),
        .dmem_be_o    (dmem_be),
        .dmem_addr_o  (dmem_addr),
        .dmem_wdata_o (dmem_wdata),
        .dmem_ready_i (dmem_ready),
        .dmem_rdata_i (dmem_rdata),
        .halted_o     (halted_o),
        .illegal_instr_o(illegal_instr_o),
        .commit_valid_o(commit_valid_o),
        .commit_pc_o(commit_pc_o),
        .commit_instr_o(commit_instr_o),
        .commit_reg_write_o(commit_reg_write_o),
        .commit_rd_o(commit_rd_o),
        .commit_rd_val_o(commit_rd_val_o),
        .commit_mem_valid_o(commit_mem_valid_o),
        .commit_mem_write_o(commit_mem_write_o),
        .commit_mem_be_o(commit_mem_be_o),
        .commit_mem_addr_o(commit_mem_addr_o),
        .commit_mem_data_o(commit_mem_data_o),
        .load_use_stall_count_o(load_use_stall_count_o)
    );

    integer word_index;
    always @(posedge clk) begin
        if (loader_we_i && (loader_addr_i < MEM_WORDS))
            ram[loader_addr_i] <= loader_data_i;

        if (dmem_valid && dmem_ready && dmem_we) begin
            if (dmem_addr == TOHOST_ADDR) begin
                for (word_index = 0; word_index < 4; word_index = word_index + 1)
                    if (dmem_be[word_index])
                        tohost[word_index*8 +: 8] <= dmem_wdata[word_index*8 +: 8];
            end else if (dmem_in_range) begin
                for (word_index = 0; word_index < 4; word_index = word_index + 1)
                    if (dmem_be[word_index])
                        ram[dmem_index][word_index*8 +: 8] <= dmem_wdata[word_index*8 +: 8];
            end
        end
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            imem_waiting <= 1'b0;
            imem_wait_left <= 8'b0;
            dmem_waiting <= 1'b0;
            dmem_wait_left <= 8'b0;
        end else begin
            if (!imem_valid || imem_ready) begin
                imem_waiting <= 1'b0;
            end else if (!imem_waiting) begin
                imem_waiting <= 1'b1;
                imem_wait_left <= imem_wait_cycles_i;
            end else if (imem_wait_left != 0) begin
                imem_wait_left <= imem_wait_left - 1'b1;
            end

            if (!dmem_valid || dmem_ready) begin
                dmem_waiting <= 1'b0;
            end else if (!dmem_waiting) begin
                dmem_waiting <= 1'b1;
                dmem_wait_left <= dmem_wait_cycles_i;
            end else if (dmem_wait_left != 0) begin
                dmem_wait_left <= dmem_wait_left - 1'b1;
            end
        end
    end

    integer init_index;
    initial begin
        tohost = 32'b0;
        for (init_index = 0; init_index < MEM_WORDS; init_index = init_index + 1)
            ram[init_index] = 32'h0000_0013;
    end
endmodule
