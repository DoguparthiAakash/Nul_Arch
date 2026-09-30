// NUL CISC-style baseline core.
// NUL V0 is a two-address ISA with memory operands and variable-length
// instructions. This core is an in-order, clock-enabled microsequencer.
module nul_core_top (
    input  wire        clk,
    input  wire        rst_n,

    output wire        imem_valid_o,
    output wire [31:0] imem_addr_o,
    input  wire        imem_ready_i,
    input  wire [31:0] imem_rdata_i,

    output wire        dmem_valid_o,
    output wire        dmem_write_o,
    output wire [31:0] dmem_addr_o,
    output wire [31:0] dmem_wdata_o,
    output wire [3:0]  dmem_byte_en_o,
    input  wire        dmem_ready_i,
    input  wire [31:0] dmem_rdata_i,

    output reg         halted_o,
    output reg         illegal_instr_o,

    output reg         retire_valid_o,
    output reg  [31:0] retire_pc_o,
    output reg  [31:0] retire_instr_o,
    output reg         retire_rd_we_o,
    output reg  [2:0]  retire_rd_o,
    output reg  [31:0] retire_rd_val_o,
    output reg         retire_mem_valid_o,
    output reg         retire_mem_write_o,
    output reg  [31:0] retire_mem_addr_o,
    output reg  [31:0] retire_mem_data_o,
    output reg  [3:0]  retire_mem_mask_o
);

    localparam [2:0] ST_FETCH     = 3'd0;
    localparam [2:0] ST_EXEC      = 3'd1;
    localparam [2:0] ST_EXT_FETCH = 3'd2;
    localparam [2:0] ST_MEM       = 3'd3;
    localparam [2:0] ST_RMW_WRITE = 3'd4;
    localparam [2:0] ST_HALTED    = 3'd5;

    localparam [3:0] MEM_LOAD    = 4'd0;
    localparam [3:0] MEM_STORE   = 4'd1;
    localparam [3:0] MEM_ALU     = 4'd2;
    localparam [3:0] MEM_RMW     = 4'd3;
    localparam [3:0] MEM_CALL    = 4'd4;
    localparam [3:0] MEM_RET     = 4'd5;
    localparam [3:0] MEM_PUSH    = 4'd6;
    localparam [3:0] MEM_POP     = 4'd7;

    localparam [1:0] SIZE_BYTE = 2'd0;
    localparam [1:0] SIZE_HALF = 2'd1;
    localparam [1:0] SIZE_WORD = 2'd2;

    // Encodings are part of NUL CISC V0; see docs/NUL_CISC_V0.md.
    localparam [7:0] OP_NOP  = 8'h00;
    localparam [7:0] OP_HALT = 8'h01;
    localparam [7:0] OP_LDI  = 8'h10;
    localparam [7:0] OP_LDIL = 8'h11;
    localparam [7:0] OP_MOV  = 8'h12;
    localparam [7:0] OP_ADD  = 8'h20;
    localparam [7:0] OP_SUB  = 8'h21;
    localparam [7:0] OP_AND  = 8'h22;
    localparam [7:0] OP_OR   = 8'h23;
    localparam [7:0] OP_XOR  = 8'h24;
    localparam [7:0] OP_CMP  = 8'h25;
    localparam [7:0] OP_SHL  = 8'h26;
    localparam [7:0] OP_SHR  = 8'h27;
    localparam [7:0] OP_SAR  = 8'h28;
    localparam [7:0] OP_LDB  = 8'h30;
    localparam [7:0] OP_LDH  = 8'h31;
    localparam [7:0] OP_LDW  = 8'h32;
    localparam [7:0] OP_LDBU = 8'h33;
    localparam [7:0] OP_LDHU = 8'h34;
    localparam [7:0] OP_STB  = 8'h38;
    localparam [7:0] OP_STH  = 8'h39;
    localparam [7:0] OP_STW  = 8'h3a;
    localparam [7:0] OP_ADDM = 8'h3b;
    localparam [7:0] OP_JMP  = 8'h40;
    localparam [7:0] OP_JCC  = 8'h41;
    localparam [7:0] OP_CALL = 8'h48;
    localparam [7:0] OP_RET  = 8'h49;
    localparam [7:0] OP_PUSH = 8'h4a;
    localparam [7:0] OP_POP  = 8'h4b;

    reg [2:0] state;
    reg [31:0] pc;
    reg [31:0] instr_pc;
    reg [31:0] instr_q;
    reg [31:0] regs [0:7];
    // flags are {V,C,N,Z}; R0 is an ordinary writable register.
    reg [3:0] flags;

    reg [3:0]  pending_kind;
    reg [31:0] pending_addr;
    reg [31:0] pending_store_value;
    reg [31:0] pending_left;
    reg [31:0] pending_target;
    reg [2:0]  pending_rd;
    reg [7:0]  pending_opcode;
    reg [1:0]  pending_size;
    reg        pending_sign_extend;
    reg [31:0] pending_instr_pc;
    reg [31:0] pending_instr;
    reg [31:0] pending_rmw_result;

    wire [7:0] opcode = instr_q[31:24];
    wire [2:0] rd = instr_q[23:21];
    wire [2:0] ra = instr_q[20:18];
    wire [2:0] rb = instr_q[17:15];
    wire [1:0] addr_mode = instr_q[14:13];
    wire [12:0] displacement = instr_q[12:0];
    wire [31:0] signed_displacement = {{19{displacement[12]}}, displacement};
    wire [31:0] alu_immediate = {{19{displacement[12]}}, displacement};

    function [31:0] alu_eval;
        input [7:0] op;
        input [31:0] a;
        input [31:0] b;
        begin
            case (op)
                OP_ADD: alu_eval = a + b;
                OP_SUB, OP_CMP: alu_eval = a - b;
                OP_AND: alu_eval = a & b;
                OP_OR:  alu_eval = a | b;
                OP_XOR: alu_eval = a ^ b;
                OP_SHL: alu_eval = a << b[4:0];
                OP_SHR: alu_eval = a >> b[4:0];
                OP_SAR: alu_eval = $signed(a) >>> b[4:0];
                default: alu_eval = 32'b0;
            endcase
        end
    endfunction

    function [3:0] alu_flags;
        input [7:0] op;
        input [31:0] a;
        input [31:0] b;
        reg [31:0] result;
        reg carry;
        reg overflow;
        begin
            result = alu_eval(op, a, b);
            carry = 1'b0;
            overflow = 1'b0;
            case (op)
                OP_ADD: begin
                    carry = (a > (32'hffff_ffff - b));
                    overflow = (~(a[31] ^ b[31])) & (result[31] ^ a[31]);
                end
                OP_SUB, OP_CMP: begin
                    carry = (a >= b);
                    overflow = (a[31] ^ b[31]) & (result[31] ^ a[31]);
                end
                default: begin
                    carry = 1'b0;
                    overflow = 1'b0;
                end
            endcase
            alu_flags = {overflow, carry, result[31], (result == 32'b0)};
        end
    endfunction

    function [31:0] extend_load;
        input [1:0] size;
        input sign_extend;
        input [31:0] data;
        begin
            case (size)
                SIZE_BYTE: extend_load = sign_extend ? {{24{data[7]}}, data[7:0]} : {24'b0, data[7:0]};
                SIZE_HALF: extend_load = sign_extend ? {{16{data[15]}}, data[15:0]} : {16'b0, data[15:0]};
                default:   extend_load = data;
            endcase
        end
    endfunction

    function is_alu_opcode;
        input [7:0] op;
        begin
            is_alu_opcode = (op >= OP_ADD) && (op <= OP_SAR);
        end
    endfunction

    function [3:0] store_mask;
        input [1:0] size;
        input [1:0] byte_offset;
        begin
            case (size)
                SIZE_BYTE: store_mask = 4'b0001 << byte_offset;
                SIZE_HALF: store_mask = 4'b0011 << byte_offset;
                default:   store_mask = 4'b1111;
            endcase
        end
    endfunction

    function [31:0] branch_target;
        input [31:0] base_pc;
        input [23:0] displacement_words;
        reg [31:0] signed_words;
        begin
            signed_words = {{8{displacement_words[23]}}, displacement_words};
            branch_target = base_pc + (signed_words << 2);
        end
    endfunction

    function [31:0] conditional_target;
        input [31:0] base_pc;
        input [19:0] displacement_words;
        reg [31:0] signed_words;
        begin
            signed_words = {{12{displacement_words[19]}}, displacement_words};
            conditional_target = base_pc + (signed_words << 2);
        end
    endfunction

    function branch_condition;
        input [3:0] condition;
        input [3:0] current_flags;
        begin
            case (condition)
                4'd0: branch_condition = current_flags[0];
                4'd1: branch_condition = !current_flags[0];
                4'd2: branch_condition = current_flags[1] ^ current_flags[3];
                4'd3: branch_condition = !(current_flags[1] ^ current_flags[3]);
                4'd4: branch_condition = !current_flags[2];
                4'd5: branch_condition = current_flags[2];
                4'd6: branch_condition = !current_flags[0] && !(current_flags[1] ^ current_flags[3]);
                4'd7: branch_condition = current_flags[0] || (current_flags[1] ^ current_flags[3]);
                default: branch_condition = 1'b0;
            endcase
        end
    endfunction

    wire [31:0] effective_address = regs[ra] + signed_displacement;
    wire [1:0] decoded_access_size = ((opcode == OP_LDB) || (opcode == OP_LDBU) || (opcode == OP_STB)) ? SIZE_BYTE :
                                     ((opcode == OP_LDH) || (opcode == OP_LDHU) || (opcode == OP_STH)) ? SIZE_HALF : SIZE_WORD;
    wire decoded_sign_extend = (opcode == OP_LDB) || (opcode == OP_LDH);
    wire decoded_alignment_ok = (decoded_access_size == SIZE_BYTE) ||
                                ((decoded_access_size == SIZE_HALF) && !effective_address[0]) ||
                                ((decoded_access_size == SIZE_WORD) && (effective_address[1:0] == 2'b00));
    wire [31:0] ldi_value = {{11{instr_q[20]}}, instr_q[20:0]};
    wire [31:0] jump_target_exec = branch_target(instr_pc, instr_q[23:0]);
    wire [31:0] conditional_target_exec = conditional_target(instr_pc, instr_q[19:0]);

    wire [31:0] exec_operand_b = (addr_mode == 2'd0) ? regs[rb] : alu_immediate;
    wire [31:0] isolated_alu_a = (state == ST_EXEC && is_alu_opcode(opcode)) ? regs[rd] : 32'b0;
    wire [31:0] isolated_alu_b = (state == ST_EXEC && is_alu_opcode(opcode) && addr_mode != 2'd2) ? exec_operand_b : 32'b0;
    wire [31:0] exec_alu_result = alu_eval(opcode, isolated_alu_a, isolated_alu_b);
    wire [3:0] exec_alu_flags = alu_flags(opcode, isolated_alu_a, isolated_alu_b);
    wire [31:0] isolated_mem_alu_a = (state == ST_MEM &&
                                      (pending_kind == MEM_ALU || pending_kind == MEM_RMW)) ? pending_left : 32'b0;
    wire [31:0] isolated_mem_alu_b = (state == ST_MEM &&
                                      (pending_kind == MEM_ALU || pending_kind == MEM_RMW)) ?
                                      extend_load(SIZE_WORD, 1'b0, dmem_rdata_i >> {pending_addr[1:0], 3'b000}) : 32'b0;
    wire [31:0] mem_alu_result = alu_eval(pending_opcode, isolated_mem_alu_a, isolated_mem_alu_b);
    wire [3:0] mem_alu_flags = alu_flags(pending_opcode, isolated_mem_alu_a, isolated_mem_alu_b);
    wire [31:0] shifted_mem_data = dmem_rdata_i >> {pending_addr[1:0], 3'b000};
    wire [31:0] loaded_value = extend_load(pending_size, pending_sign_extend, shifted_mem_data);

    assign imem_valid_o = (state == ST_FETCH) || (state == ST_EXT_FETCH);
    assign imem_addr_o = pc;

    assign dmem_valid_o = (state == ST_MEM) || (state == ST_RMW_WRITE);
    assign dmem_write_o = (state == ST_RMW_WRITE) ||
                          ((state == ST_MEM) && ((pending_kind == MEM_STORE) ||
                                                 (pending_kind == MEM_CALL) ||
                                                 (pending_kind == MEM_PUSH)));
    assign dmem_addr_o = {pending_addr[31:2], 2'b00};
    assign dmem_wdata_o = pending_store_value << {pending_addr[1:0], 3'b000};
    assign dmem_byte_en_o = (pending_kind == MEM_RMW || state == ST_RMW_WRITE) ? 4'b1111 :
                            store_mask(pending_size, pending_addr[1:0]);

    task automatic retire_instruction;
        input [31:0] trace_pc;
        input [31:0] trace_instr;
        input        trace_rd_we;
        input [2:0]  trace_rd;
        input [31:0] trace_rd_val;
        input        trace_mem_valid;
        input        trace_mem_write;
        input [31:0] trace_mem_addr;
        input [31:0] trace_mem_data;
        input [3:0]  trace_mem_mask;
        begin
            retire_valid_o <= 1'b1;
            retire_pc_o <= trace_pc;
            retire_instr_o <= trace_instr;
            retire_rd_we_o <= trace_rd_we;
            retire_rd_o <= trace_rd;
            retire_rd_val_o <= trace_rd_val;
            retire_mem_valid_o <= trace_mem_valid;
            retire_mem_write_o <= trace_mem_write;
            retire_mem_addr_o <= trace_mem_addr;
            retire_mem_data_o <= trace_mem_data;
            retire_mem_mask_o <= trace_mem_mask;
        end
    endtask

    integer i;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= ST_FETCH;
            pc <= 32'b0;
            instr_pc <= 32'b0;
            instr_q <= 32'b0;
            flags <= 4'b0;
            halted_o <= 1'b0;
            illegal_instr_o <= 1'b0;
            pending_kind <= MEM_LOAD;
            pending_addr <= 32'b0;
            pending_store_value <= 32'b0;
            pending_left <= 32'b0;
            pending_target <= 32'b0;
            pending_rd <= 3'b0;
            pending_opcode <= OP_ADD;
            pending_size <= SIZE_WORD;
            pending_sign_extend <= 1'b0;
            pending_instr_pc <= 32'b0;
            pending_instr <= 32'b0;
            pending_rmw_result <= 32'b0;
            retire_valid_o <= 1'b0;
            retire_pc_o <= 32'b0;
            retire_instr_o <= 32'b0;
            retire_rd_we_o <= 1'b0;
            retire_rd_o <= 3'b0;
            retire_rd_val_o <= 32'b0;
            retire_mem_valid_o <= 1'b0;
            retire_mem_write_o <= 1'b0;
            retire_mem_addr_o <= 32'b0;
            retire_mem_data_o <= 32'b0;
            retire_mem_mask_o <= 4'b0;
            for (i = 0; i < 8; i = i + 1)
                regs[i] <= 32'b0;
        end else begin
            retire_valid_o <= 1'b0;
            retire_rd_we_o <= 1'b0;
            retire_mem_valid_o <= 1'b0;
            retire_mem_write_o <= 1'b0;
            case (state)
                ST_FETCH: begin
                    if (imem_ready_i) begin
                        instr_q <= imem_rdata_i;
                        instr_pc <= pc;
                        pc <= pc + 32'd4;
                        state <= ST_EXEC;
                    end
                end

                ST_EXT_FETCH: begin
                    if (imem_ready_i) begin
                        regs[pending_rd] <= imem_rdata_i;
                        retire_instruction(pending_instr_pc, pending_instr, 1'b1,
                                           pending_rd, imem_rdata_i, 1'b0, 1'b0,
                                           32'b0, 32'b0, 4'b0);
                        pc <= pc + 32'd4;
                        state <= ST_FETCH;
                    end
                end

                ST_EXEC: begin
                    case (opcode)
                        OP_NOP: begin
                            retire_instruction(instr_pc, instr_q, 1'b0, 3'b0,
                                               32'b0, 1'b0, 1'b0, 32'b0,
                                               32'b0, 4'b0);
                            state <= ST_FETCH;
                        end
                        OP_HALT: begin
                            halted_o <= 1'b1;
                            retire_instruction(instr_pc, instr_q, 1'b0, 3'b0,
                                               32'b0, 1'b0, 1'b0, 32'b0,
                                               32'b0, 4'b0);
                            state <= ST_HALTED;
                        end
                        OP_LDI: begin
                            regs[rd] <= ldi_value;
                            retire_instruction(instr_pc, instr_q, 1'b1, rd,
                                               ldi_value, 1'b0, 1'b0, 32'b0,
                                               32'b0, 4'b0);
                            state <= ST_FETCH;
                        end
                        OP_LDIL: begin
                            pending_rd <= rd;
                            pending_instr_pc <= instr_pc;
                            pending_instr <= instr_q;
                            state <= ST_EXT_FETCH;
                        end
                        OP_MOV: begin
                            regs[rd] <= regs[ra];
                            retire_instruction(instr_pc, instr_q, 1'b1, rd,
                                               regs[ra], 1'b0, 1'b0, 32'b0,
                                               32'b0, 4'b0);
                            state <= ST_FETCH;
                        end
                        OP_ADD, OP_SUB, OP_AND, OP_OR, OP_XOR, OP_CMP,
                        OP_SHL, OP_SHR, OP_SAR: begin
                            if (addr_mode == 2'd3) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else if (addr_mode == 2'd2) begin
                                if (effective_address[1:0] != 2'b00) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    pending_kind <= MEM_ALU;
                                    pending_addr <= effective_address;
                                    pending_left <= regs[rd];
                                    pending_rd <= rd;
                                    pending_opcode <= opcode;
                                    pending_size <= SIZE_WORD;
                                    pending_sign_extend <= 1'b0;
                                    pending_instr_pc <= instr_pc;
                                    pending_instr <= instr_q;
                                    state <= ST_MEM;
                                end
                            end else begin
                                flags <= exec_alu_flags;
                                if (opcode != OP_CMP)
                                    regs[rd] <= exec_alu_result;
                                retire_instruction(instr_pc, instr_q, (opcode != OP_CMP),
                                                   rd, exec_alu_result, 1'b0, 1'b0,
                                                   32'b0, 32'b0, 4'b0);
                                state <= ST_FETCH;
                            end
                        end
                        OP_LDB, OP_LDH, OP_LDW, OP_LDBU, OP_LDHU,
                        OP_STB, OP_STH, OP_STW, OP_ADDM: begin
                            if (!decoded_alignment_ok || ((opcode == OP_ADDM) && (effective_address[1:0] != 2'b00))) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                pending_addr <= effective_address;
                                pending_size <= decoded_access_size;
                                pending_sign_extend <= decoded_sign_extend;
                                pending_instr_pc <= instr_pc;
                                pending_instr <= instr_q;
                                if (opcode == OP_STB || opcode == OP_STH || opcode == OP_STW) begin
                                    pending_kind <= MEM_STORE;
                                    pending_store_value <= regs[rd];
                                    state <= ST_MEM;
                                end else if (opcode == OP_ADDM) begin
                                    pending_kind <= MEM_RMW;
                                    pending_left <= regs[rd];
                                    pending_opcode <= OP_ADD;
                                    pending_size <= SIZE_WORD;
                                    state <= ST_MEM;
                                end else begin
                                    pending_kind <= MEM_LOAD;
                                    pending_rd <= rd;
                                    state <= ST_MEM;
                                end
                            end
                        end
                        OP_JMP: begin
                            pc <= jump_target_exec;
                            retire_instruction(instr_pc, instr_q, 1'b0, 3'b0,
                                               32'b0, 1'b0, 1'b0, 32'b0,
                                               32'b0, 4'b0);
                            state <= ST_FETCH;
                        end
                        OP_JCC: begin
                            if (instr_q[23:20] > 4'd7) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                if (branch_condition(instr_q[23:20], flags))
                                    pc <= conditional_target_exec;
                                retire_instruction(instr_pc, instr_q, 1'b0, 3'b0,
                                                   32'b0, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                                state <= ST_FETCH;
                            end
                        end
                        OP_CALL: begin
                            if (regs[7][1:0] != 2'b00) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                pending_kind <= MEM_CALL;
                                pending_addr <= regs[7] - 32'd4;
                                pending_store_value <= instr_pc + 32'd4;
                                pending_size <= SIZE_WORD;
                                pending_target <= jump_target_exec;
                                pending_instr_pc <= instr_pc;
                                pending_instr <= instr_q;
                                state <= ST_MEM;
                            end
                        end
                        OP_RET: begin
                            if (regs[7][1:0] != 2'b00) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                pending_kind <= MEM_RET;
                                pending_addr <= regs[7];
                                pending_size <= SIZE_WORD;
                                pending_instr_pc <= instr_pc;
                                pending_instr <= instr_q;
                                state <= ST_MEM;
                            end
                        end
                        OP_PUSH: begin
                            if (regs[7][1:0] != 2'b00) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                pending_kind <= MEM_PUSH;
                                pending_addr <= regs[7] - 32'd4;
                                pending_store_value <= regs[rd];
                                pending_size <= SIZE_WORD;
                                pending_instr_pc <= instr_pc;
                                pending_instr <= instr_q;
                                state <= ST_MEM;
                            end
                        end
                        OP_POP: begin
                            if ((rd == 3'd7) || (regs[7][1:0] != 2'b00)) begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end else begin
                                pending_kind <= MEM_POP;
                                pending_addr <= regs[7];
                                pending_rd <= rd;
                                pending_size <= SIZE_WORD;
                                pending_instr_pc <= instr_pc;
                                pending_instr <= instr_q;
                                state <= ST_MEM;
                            end
                        end
                        default: begin
                            illegal_instr_o <= 1'b1;
                            halted_o <= 1'b1;
                            state <= ST_HALTED;
                        end
                    endcase
                end

                ST_MEM: begin
                    if (dmem_ready_i) begin
                        case (pending_kind)
                            MEM_LOAD: begin
                                regs[pending_rd] <= loaded_value;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b1, pending_rd, loaded_value,
                                                   1'b1, 1'b0, pending_addr,
                                                   loaded_value, store_mask(pending_size, pending_addr[1:0]));
                                state <= ST_FETCH;
                            end
                            MEM_STORE: begin
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   store_mask(pending_size, pending_addr[1:0]));
                                state <= ST_FETCH;
                            end
                            MEM_ALU: begin
                                flags <= mem_alu_flags;
                                if (pending_opcode != OP_CMP)
                                    regs[pending_rd] <= mem_alu_result;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   (pending_opcode != OP_CMP), pending_rd,
                                                   mem_alu_result, 1'b1, 1'b0, pending_addr,
                                                   loaded_value, 4'b1111);
                                state <= ST_FETCH;
                            end
                            MEM_RMW: begin
                                pending_rmw_result <= mem_alu_result;
                                pending_store_value <= mem_alu_result;
                                flags <= mem_alu_flags;
                                state <= ST_RMW_WRITE;
                            end
                            MEM_CALL: begin
                                regs[7] <= pending_addr;
                                pc <= pending_target;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   4'b1111);
                                state <= ST_FETCH;
                            end
                            MEM_RET: begin
                                regs[7] <= regs[7] + 32'd4;
                                pc <= loaded_value;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b0,
                                                   pending_addr, loaded_value, 4'b1111);
                                state <= ST_FETCH;
                            end
                            MEM_PUSH: begin
                                regs[7] <= pending_addr;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   4'b1111);
                                state <= ST_FETCH;
                            end
                            MEM_POP: begin
                                regs[pending_rd] <= loaded_value;
                                regs[7] <= regs[7] + 32'd4;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b1, pending_rd, loaded_value,
                                                   1'b1, 1'b0, pending_addr,
                                                   loaded_value, 4'b1111);
                                state <= ST_FETCH;
                            end
                            default: begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end
                        endcase
                    end
                end

                ST_RMW_WRITE: begin
                    if (dmem_ready_i) begin
                        retire_instruction(pending_instr_pc, pending_instr,
                                           1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                           pending_addr, pending_rmw_result, 4'b1111);
                        state <= ST_FETCH;
                    end
                end

                ST_HALTED: begin
                    state <= ST_HALTED;
                end

                default: begin
                    illegal_instr_o <= 1'b1;
                    halted_o <= 1'b1;
                    state <= ST_HALTED;
                end
            endcase
        end
    end

endmodule
