/*
 * Module: nul_ucie_interconnect
 * Description: Universal Chiplet Interconnect Express (UCIe) Fabric.
 *              - Modern hyper-scaler architectures group functions into modular "Chiplets" 
 *                (e.g., Compute Tile, TSMC IO Tile, GPU Tile) rather than a monolithic die.
 *              - This module is the physical and logical networking layer linking the 
 *                Compute Core cluster to the High-Speed IO/Memory chiplets.
 *              - Multiplexes and packetizes massive 1024-bit Nexus transactions 
 *                into serial Flits across the ultra-short-range silicon traces.
 *
 * Engineer : Glacier/Nul CPU Team
 * Updated  : 2026-03-06 (Phase 9 - Elite Enterprise Concepts)
 */
module nul_ucie_interconnect #(
    parameter INTERNAL_BUS_W = 1024,
    parameter FLIT_WIDTH     = 256,
    parameter TILE_ID        = 4'h1
)(
    input  wire                      clk,
    input  wire                      rst_n,

    // ------------------------------------------------------------------
    // Internal SoC Domain (Nexus Fabric / Compute Cores)
    // ------------------------------------------------------------------
    input  wire                      internal_tx_valid_i,
    input  wire [INTERNAL_BUS_W-1:0] internal_tx_data_i,
    input  wire [15:0]               internal_tx_dest_i, // Target Tile ID
    output reg                       internal_tx_ready_o,

    output reg                       internal_rx_valid_o,
    output reg  [INTERNAL_BUS_W-1:0] internal_rx_data_o,

    // ------------------------------------------------------------------
    // Physical Die-to-Die (D2D) Link (External Traces)
    // ------------------------------------------------------------------
    output reg                       ucie_tx_valid_o,
    output reg  [FLIT_WIDTH-1:0]     ucie_tx_flit_o,
    input  wire                      ucie_tx_ready_i,

    input  wire                      ucie_rx_valid_i,
    input  wire [FLIT_WIDTH-1:0]     ucie_rx_flit_i
);

    // =========================================================================
    // TX Serialization: 1024-bit Bus -> 4 x 256-bit Flits
    // =========================================================================
    reg [2:0] tx_flit_cnt;
    reg [INTERNAL_BUS_W-1:0] tx_buffer;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            internal_tx_ready_o <= 1'b1;
            ucie_tx_valid_o     <= 1'b0;
            ucie_tx_flit_o      <= {(FLIT_WIDTH){1'b0}};
            tx_flit_cnt         <= 3'd0;
            tx_buffer           <= {(INTERNAL_BUS_W){1'b0}};
        end else begin
            if (tx_flit_cnt == 0) begin
                if (internal_tx_valid_i && internal_tx_ready_o) begin
                    // Gobble 1024 bits and begin serialization
                    tx_buffer           <= internal_tx_data_i;
                    internal_tx_ready_o <= 1'b0;
                    tx_flit_cnt         <= 3'd4; // 4 flits to send (1024 / 256)
                    
                    ucie_tx_valid_o     <= 1'b1;
                    // First flit (header + chunk 0)
                    ucie_tx_flit_o      <= {internal_tx_dest_i, TILE_ID, internal_tx_data_i[FLIT_WIDTH-21:0]};
                end else begin
                    ucie_tx_valid_o     <= 1'b0;
                    internal_tx_ready_o <= 1'b1;
                end
            end else if (ucie_tx_ready_i) begin
                // Shift out the next flit
                tx_buffer <= tx_buffer >> FLIT_WIDTH;
                ucie_tx_valid_o <= 1'b1;
                ucie_tx_flit_o  <= tx_buffer[FLIT_WIDTH-1:0];
                
                tx_flit_cnt <= tx_flit_cnt - 1'b1;
                if (tx_flit_cnt == 1) begin
                    internal_tx_ready_o <= 1'b1; // Ready for next huge payload
                end
            end
        end
    end

    // =========================================================================
    // RX De-serialization: 4 x 256-bit Flits -> 1024-bit Bus
    // =========================================================================
    // (A simplified stub showing packet reassembly from the IO chiplet)
    reg [2:0] rx_flit_cnt;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rx_flit_cnt         <= 3'd0;
            internal_rx_valid_o <= 1'b0;
            internal_rx_data_o  <= {(INTERNAL_BUS_W){1'b0}};
        end else begin
            internal_rx_valid_o <= 1'b0; // Default clear
            
            if (ucie_rx_valid_i) begin
                // Shift in incoming flit
                internal_rx_data_o <= {ucie_rx_flit_i, internal_rx_data_o[INTERNAL_BUS_W-1 : FLIT_WIDTH]};
                rx_flit_cnt <= rx_flit_cnt + 1'b1;
                
                if (rx_flit_cnt == 3) begin
                    // Packet fully assembled, fire it into internal SoC
                    internal_rx_valid_o <= 1'b1;
                    rx_flit_cnt <= 3'd0;
                end
            end
        end
    end

endmodule
