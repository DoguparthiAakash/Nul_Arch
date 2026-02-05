/*
 * Module: glacier_string_unit
 * Description: Hardware String/Memory Processing Unit for GISC
 *              Implements STRCMP, STRCPY, STRLEN, MEMCPY, MEMSET, MEMCMP
 */
module glacier_string_unit (
    input  wire        clk,
    input  wire        rst_n,
    
    // Operation Interface
    input  wire        op_valid_i,
    input  wire [7:0]  op_code_i,
    input  wire [31:0] src_addr_i,
    input  wire [31:0] dst_addr_i,
    input  wire [31:0] count_i,
    input  wire [31:0] pattern_i,
    
    // Memory Interface
    output reg  [31:0] mem_addr_o,
    output reg  [31:0] mem_wdata_o,
    input  wire [31:0] mem_rdata_i,
    output reg         mem_we_o,
    output reg         mem_req_o,
    input  wire        mem_ready_i,
    
    // Result
    output reg  [31:0] result_o,
    output reg         done_o,
    output reg         busy_o
);

    // Operation Codes
    localparam OP_STRCMP  = 8'h40;
    localparam OP_STRCPY  = 8'h41;
    localparam OP_STRLEN  = 8'h42;
    localparam OP_STRCAT  = 8'h43;
    localparam OP_MEMCPY  = 8'h46;
    localparam OP_MEMSET  = 8'h47;
    localparam OP_MEMCMP  = 8'h48;
    
    // State Machine
    localparam IDLE = 4'd0, READ_SRC = 4'd1, READ_DST = 4'd2, 
               COMPARE = 4'd3, WRITE = 4'd4, NEXT = 4'd5, DONE = 4'd6;
    reg [3:0] state;
    
    // Working registers
    reg [31:0] src_ptr, dst_ptr;
    reg [31:0] remaining;
    reg [31:0] src_data, dst_data;
    reg [31:0] cmp_result;
    reg [31:0] length;
    reg        null_found;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            done_o <= 0;
            busy_o <= 0;
            mem_req_o <= 0;
            mem_we_o <= 0;
            result_o <= 0;
        end else begin
            done_o <= 0;
            
            case (state)
                IDLE: begin
                    mem_req_o <= 0;
                    if (op_valid_i) begin
                        busy_o <= 1;
                        src_ptr <= src_addr_i;
                        dst_ptr <= dst_addr_i;
                        remaining <= count_i;
                        cmp_result <= 0;
                        length <= 0;
                        null_found <= 0;
                        
                        case (op_code_i)
                            OP_STRCMP, OP_STRCPY, OP_STRLEN, OP_MEMCMP, OP_MEMCPY: 
                                state <= READ_SRC;
                            OP_MEMSET: 
                                state <= WRITE;
                            default: 
                                state <= DONE;
                        endcase
                    end
                end
                
                READ_SRC: begin
                    mem_addr_o <= src_ptr;
                    mem_we_o <= 0;
                    mem_req_o <= 1;
                    
                    if (mem_ready_i) begin
                        mem_req_o <= 0;
                        src_data <= mem_rdata_i;
                        
                        case (op_code_i)
                            OP_STRLEN: begin
                                // Check for null in each byte
                                if (mem_rdata_i[7:0] == 0)
                                    state <= DONE;
                                else if (mem_rdata_i[15:8] == 0) begin
                                    length <= length + 1;
                                    state <= DONE;
                                end else if (mem_rdata_i[23:16] == 0) begin
                                    length <= length + 2;
                                    state <= DONE;
                                end else if (mem_rdata_i[31:24] == 0) begin
                                    length <= length + 3;
                                    state <= DONE;
                                end else begin
                                    length <= length + 4;
                                    state <= NEXT;
                                end
                            end
                            OP_STRCMP, OP_MEMCMP: state <= READ_DST;
                            OP_STRCPY, OP_MEMCPY: state <= WRITE;
                            default: state <= DONE;
                        endcase
                    end
                end
                
                READ_DST: begin
                    mem_addr_o <= dst_ptr;
                    mem_we_o <= 0;
                    mem_req_o <= 1;
                    
                    if (mem_ready_i) begin
                        mem_req_o <= 0;
                        dst_data <= mem_rdata_i;
                        state <= COMPARE;
                    end
                end
                
                COMPARE: begin
                    // Compare bytes
                    if (src_data != dst_data) begin
                        cmp_result <= ($signed(src_data) < $signed(dst_data)) ? 
                                      32'hFFFFFFFF : 32'h1;
                        state <= DONE;
                    end else if (op_code_i == OP_STRCMP && 
                                (src_data[7:0] == 0 || src_data[15:8] == 0 ||
                                 src_data[23:16] == 0 || src_data[31:24] == 0)) begin
                        cmp_result <= 0;
                        state <= DONE;
                    end else begin
                        state <= NEXT;
                    end
                end
                
                WRITE: begin
                    mem_addr_o <= dst_ptr;
                    mem_wdata_o <= (op_code_i == OP_MEMSET) ? pattern_i : src_data;
                    mem_we_o <= 1;
                    mem_req_o <= 1;
                    
                    if (mem_ready_i) begin
                        mem_req_o <= 0;
                        mem_we_o <= 0;
                        state <= NEXT;
                    end
                end
                
                NEXT: begin
                    src_ptr <= src_ptr + 4;
                    dst_ptr <= dst_ptr + 4;
                    remaining <= remaining - 4;
                    
                    if (remaining <= 4) begin
                        state <= DONE;
                    end else begin
                        state <= READ_SRC;
                    end
                end
                
                DONE: begin
                    case (op_code_i)
                        OP_STRCMP, OP_MEMCMP: result_o <= cmp_result;
                        OP_STRLEN: result_o <= length;
                        OP_STRCPY, OP_MEMCPY: result_o <= dst_addr_i;
                        OP_MEMSET: result_o <= dst_addr_i;
                        default: result_o <= 0;
                    endcase
                    done_o <= 1;
                    busy_o <= 0;
                    state <= IDLE;
                    $display("[STRING] Complete: op=%h result=%h", op_code_i, result_o);
                end
            endcase
        end
    end

endmodule
