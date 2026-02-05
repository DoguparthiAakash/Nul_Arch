/*
 * Module: glacier_issue_queue
 * Description: 96-Entry Unified Issue Queue (Reservation Stations)
 *              Handles dynamic instruction scheduling for OoO execution
 */
module glacier_issue_queue #(
    parameter IQ_SIZE = 96,
    parameter IQ_ADDR_WIDTH = 7,  // log2(96) ~ 7
    parameter ROB_ADDR_WIDTH = 9
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Dispatch Interface (from Decode/Rename)
    input  wire        dispatch_valid_i,
    input  wire [ROB_ADDR_WIDTH-1:0] dispatch_rob_id_i,
    input  wire [3:0]  dispatch_alu_op_i,
    input  wire [5:0]  dispatch_src1_i,   // Physical register or ROB ID
    input  wire        dispatch_src1_ready_i,
    input  wire [31:0] dispatch_src1_data_i,
    input  wire [5:0]  dispatch_src2_i,
    input  wire        dispatch_src2_ready_i,
    input  wire [31:0] dispatch_src2_data_i,
    output wire        dispatch_ready_o,
    
    // Wakeup Interface (from Execution Units)
    input  wire        wakeup_valid_i,
    input  wire [5:0]  wakeup_tag_i,      // Tag of completed instruction
    input  wire [31:0] wakeup_data_i,
    
    // Issue Interface (to Execution Units)
    output wire        issue_valid_o,
    output wire [ROB_ADDR_WIDTH-1:0] issue_rob_id_o,
    output wire [3:0]  issue_alu_op_o,
    output wire [31:0] issue_src1_data_o,
    output wire [31:0] issue_src2_data_o,
    input  wire        issue_ack_i,       // Execution unit accepted the issue
    
    // Flush Interface
    input  wire        flush_i
);

    // Issue Queue Entry Structure
    reg        iq_valid      [0:IQ_SIZE-1];
    reg [ROB_ADDR_WIDTH-1:0] iq_rob_id [0:IQ_SIZE-1];
    reg [3:0]  iq_alu_op     [0:IQ_SIZE-1];
    reg [5:0]  iq_src1_tag   [0:IQ_SIZE-1];
    reg        iq_src1_ready [0:IQ_SIZE-1];
    reg [31:0] iq_src1_data  [0:IQ_SIZE-1];
    reg [5:0]  iq_src2_tag   [0:IQ_SIZE-1];
    reg        iq_src2_ready [0:IQ_SIZE-1];
    reg [31:0] iq_src2_data  [0:IQ_SIZE-1];
    reg [7:0]  iq_age        [0:IQ_SIZE-1];  // For oldest-first issue
    
    // Count and availability
    reg [IQ_ADDR_WIDTH:0] count;
    assign dispatch_ready_o = (count < IQ_SIZE);
    
    // Find oldest ready instruction
    reg [IQ_ADDR_WIDTH-1:0] issue_idx;
    reg issue_found;
    reg [7:0] oldest_age;
    
    always @(*) begin
        issue_found = 0;
        issue_idx = 0;
        oldest_age = 8'hFF;
        
        for (integer i = 0; i < IQ_SIZE; i = i + 1) begin
            if (iq_valid[i] && iq_src1_ready[i] && iq_src2_ready[i]) begin
                if (!issue_found || iq_age[i] < oldest_age) begin
                    issue_found = 1;
                    issue_idx = i[IQ_ADDR_WIDTH-1:0];
                    oldest_age = iq_age[i];
                end
            end
        end
    end
    
    // Issue outputs
    assign issue_valid_o    = issue_found;
    assign issue_rob_id_o   = iq_rob_id[issue_idx];
    assign issue_alu_op_o   = iq_alu_op[issue_idx];
    assign issue_src1_data_o = iq_src1_data[issue_idx];
    assign issue_src2_data_o = iq_src2_data[issue_idx];
    
    // Age counter for oldest-first scheduling
    reg [7:0] global_age;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n || flush_i) begin
            count <= 0;
            global_age <= 0;
            for (integer i = 0; i < IQ_SIZE; i = i + 1) begin
                iq_valid[i] <= 0;
            end
        end else begin
            // Age increment
            global_age <= global_age + 1;
            
            // Dispatch: Allocate new entry
            if (dispatch_valid_i && dispatch_ready_o) begin : dispatch_block
                reg found_slot;
                found_slot = 0;
                // Find free slot
                for (integer i = 0; i < IQ_SIZE && !found_slot; i = i + 1) begin
                    if (!iq_valid[i]) begin
                        iq_valid[i]      <= 1'b1;
                        iq_rob_id[i]     <= dispatch_rob_id_i;
                        iq_alu_op[i]     <= dispatch_alu_op_i;
                        iq_src1_tag[i]   <= dispatch_src1_i;
                        iq_src1_ready[i] <= dispatch_src1_ready_i;
                        iq_src1_data[i]  <= dispatch_src1_data_i;
                        iq_src2_tag[i]   <= dispatch_src2_i;
                        iq_src2_ready[i] <= dispatch_src2_ready_i;
                        iq_src2_data[i]  <= dispatch_src2_data_i;
                        iq_age[i]        <= global_age;
                        count <= count + 1;
                        found_slot = 1; // Break loop
                    end
                end
            end
            
            // Wakeup: Mark sources as ready
            if (wakeup_valid_i) begin
                for (integer i = 0; i < IQ_SIZE; i = i + 1) begin
                    if (iq_valid[i]) begin
                        if (!iq_src1_ready[i] && iq_src1_tag[i] == wakeup_tag_i) begin
                            iq_src1_ready[i] <= 1'b1;
                            iq_src1_data[i]  <= wakeup_data_i;
                        end
                        if (!iq_src2_ready[i] && iq_src2_tag[i] == wakeup_tag_i) begin
                            iq_src2_ready[i] <= 1'b1;
                            iq_src2_data[i]  <= wakeup_data_i;
                        end
                    end
                end
            end
            
            // Issue: Remove issued instruction
            if (issue_valid_o && issue_ack_i) begin
                iq_valid[issue_idx] <= 1'b0;
                count <= count - 1;
            end
        end
    end
    
    // Debug
    always @(posedge clk) begin
        if (rst_n && dispatch_valid_i && dispatch_ready_o)
            $display("[IQ] Dispatch: ROB[%0d], op=%0d", dispatch_rob_id_i, dispatch_alu_op_i);
        if (rst_n && issue_valid_o && issue_ack_i)
            $display("[IQ] Issue: ROB[%0d], src1=%h, src2=%h", issue_rob_id_o, issue_src1_data_o, issue_src2_data_o);
    end

endmodule
