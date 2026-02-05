/*
 * Module: ring_bus
 * Description: Unidirectional Ring Interconnect for Glacier Fusion SoC
 */
module ring_bus #(
    parameter ADDR_WIDTH = 32,
    parameter DATA_WIDTH = 32,
    parameter NUM_STOPS  = 4   // 1:CPU, 2:TPU/NPU, 3:Sparse, 4:Memory
)(
    input  wire clk,
    input  wire rst_n,

    // Interface for each Ring Stop (Simplified)
    // In a real ring, each stop has a local master/slave port
    
    // Stop 0: CPU Master
    input  wire [ADDR_WIDTH-1:0] s0_addr_i,
    input  wire [DATA_WIDTH-1:0] s0_wdata_i,
    output wire [DATA_WIDTH-1:0] s0_rdata_o,
    input  wire                  s0_we_i,
    input  wire                  s0_req_i,
    output wire                  s0_ack_o,

    // Stop 1: TPU/NPU Slave
    output wire [ADDR_WIDTH-1:0] s1_addr_o,
    output wire [DATA_WIDTH-1:0] s1_wdata_o,
    input  wire [DATA_WIDTH-1:0] s1_rdata_i,
    output wire                  s1_we_o,
    output wire                  s1_req_o,

    // Stop 2: Sparse Core Slave
    output wire [ADDR_WIDTH-1:0] s2_addr_o,
    output wire [DATA_WIDTH-1:0] s2_wdata_o,
    input  wire [DATA_WIDTH-1:0] s2_rdata_i,
    output wire                  s2_we_o,
    output wire                  s2_req_o,

    // Stop 3: Memory Slave
    output wire [ADDR_WIDTH-1:0] s3_addr_o,
    output wire [DATA_WIDTH-1:0] s3_wdata_o,
    input  wire [DATA_WIDTH-1:0] s3_rdata_i,
    output wire                  s3_we_o,
    output wire                  s3_req_o
);

    // --- Ring Packet Struct ---
    // | Valid (1) | Dest (2) | WE (1) | Addr (32) | Data (32) |
    localparam PKT_WIDTH = 1 + 2 + 1 + ADDR_WIDTH + DATA_WIDTH;
    
    wire [PKT_WIDTH-1:0] ring_data [0:NUM_STOPS-1];
    reg  [PKT_WIDTH-1:0] ring_reg  [0:NUM_STOPS-1];

    // --- Routing Logic ---
    function [1:0] get_dest(input [ADDR_WIDTH-1:0] addr);
        begin
            if (addr[31:28] == 4'h8) get_dest = 2'd1; // TPU/NPU (0x8000_0000)
            else if (addr[31:28] == 4'h9) get_dest = 2'd2; // Sparse (0x9000_0000)
            else get_dest = 2'd3; // Memory (Default)
        end
    endfunction

    // --- Injection Control ---
    reg s0_req_prev;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) s0_req_prev <= 0;
        else s0_req_prev <= s0_req_i;
    end
    wire s0_inject = s0_req_i && !s0_req_prev;

    // Ring Stop 0 (CPU)
    assign ring_data[0] = s0_inject ? {1'b1, get_dest(s0_addr_i), s0_we_i, s0_addr_i, s0_wdata_i} : ring_reg[NUM_STOPS-1];
    assign s0_ack_o     = 1'b1; // Simple ack
    assign s0_rdata_o   = (ring_reg[NUM_STOPS-1][PKT_WIDTH-1] && ring_reg[NUM_STOPS-1][PKT_WIDTH-2:PKT_WIDTH-3] == 2'd0) ? 
                          ring_reg[NUM_STOPS-1][DATA_WIDTH-1:0] : s3_rdata_i; // Simple rdata bypass

    // Ring Stop 1 (TPU/NPU)
    assign s1_req_o   = ring_reg[0][PKT_WIDTH-1] && (ring_reg[0][PKT_WIDTH-2:PKT_WIDTH-3] == 2'd1);
    assign s1_we_o    = ring_reg[0][PKT_WIDTH-4];
    assign s1_addr_o  = ring_reg[0][ADDR_WIDTH+DATA_WIDTH-1:DATA_WIDTH];
    assign s1_wdata_o = ring_reg[0][DATA_WIDTH-1:0];
    assign ring_data[1] = s1_req_o ? {1'b1, 2'd0, 1'b0, 32'b0, s1_rdata_i} : ring_reg[0];

    // Ring Stop 2 (Sparse)
    assign s2_req_o   = ring_reg[1][PKT_WIDTH-1] && (ring_reg[1][PKT_WIDTH-2:PKT_WIDTH-3] == 2'd2);
    assign s2_we_o    = ring_reg[1][PKT_WIDTH-4];
    assign s2_addr_o  = ring_reg[1][ADDR_WIDTH+DATA_WIDTH-1:DATA_WIDTH];
    assign s2_wdata_o = ring_reg[1][DATA_WIDTH-1:0];
    assign ring_data[2] = s2_req_o ? {1'b1, 2'd0, 1'b0, 32'b0, s2_rdata_i} : ring_reg[1];

    // Ring Stop 3 (Memory)
    assign s3_req_o   = ring_reg[2][PKT_WIDTH-1] && (ring_reg[2][PKT_WIDTH-2:PKT_WIDTH-3] == 2'd3);
    assign s3_we_o    = ring_reg[2][PKT_WIDTH-4];
    assign s3_addr_o  = ring_reg[2][ADDR_WIDTH+DATA_WIDTH-1:DATA_WIDTH];
    assign s3_wdata_o = ring_reg[2][DATA_WIDTH-1:0];
    assign ring_data[3] = s3_req_o ? {1'b1, 2'd0, 1'b0, 32'b0, s3_rdata_i} : ring_reg[2];

    // --- Ring Propagation ---
    integer k;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            for (k=0; k<NUM_STOPS; k=k+1) ring_reg[k] <= 0;
        end else begin
            for (k=0; k<NUM_STOPS; k=k+1) ring_reg[k] <= ring_data[k];
        end
    end

endmodule
