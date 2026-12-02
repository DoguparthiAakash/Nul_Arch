// NUL Hybrid V1 core.
//
// V0 compatibility: every NUL CISC V0 instruction keeps its encoding and
// architectural behaviour, including the two-word LDIL form.
//
// V1 additions:
//   - A fixed opcode map drives fetch length and execution class.
//   - A two-entry instruction queue overlaps fetch with execute.
//   - Fetch stops after a control-transfer instruction, so the front end does
//     not chase a path that has not been committed.
//   - Only the payload words named by the map are fetched and written into the
//     queue. Empty queue entries and inactive units stay idle.
//   - Compact CISC forms: fused compare/branch, indexed load/store, general
//     memory read-modify-write, load-effective-address, and conditional move.
//
// The core remains in-order and non-speculative. It is a functional and
// activity-reduction prototype, not a claim of measured ARM-class PPA.

module nul_core_v1 (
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

    // ------------------------------------------------------------------
    // Execution states
    // ------------------------------------------------------------------
    localparam [1:0] ST_RUN       = 2'd0;
    localparam [1:0] ST_MEM       = 2'd1;
    localparam [1:0] ST_RMW_WRITE = 2'd2;
    localparam [1:0] ST_HALTED    = 2'd3;

    // ------------------------------------------------------------------
    // Fetch states
    // ------------------------------------------------------------------
    localparam       F_IDLE   = 1'b0;
    localparam       F_ACTIVE = 1'b1;

    // ------------------------------------------------------------------
    // Memory work kinds
    // ------------------------------------------------------------------
    localparam [3:0] MEM_LOAD  = 4'd0;
    localparam [3:0] MEM_STORE = 4'd1;
    localparam [3:0] MEM_ALU   = 4'd2;
    localparam [3:0] MEM_RMW   = 4'd3;
    localparam [3:0] MEM_CALL  = 4'd4;
    localparam [3:0] MEM_RET   = 4'd5;
    localparam [3:0] MEM_PUSH  = 4'd6;
    localparam [3:0] MEM_POP   = 4'd7;

    localparam [1:0] SIZE_BYTE = 2'd0;
    localparam [1:0] SIZE_HALF = 2'd1;
    localparam [1:0] SIZE_WORD = 2'd2;

    // ------------------------------------------------------------------
    // Opcodes (V0 plus V1 additions)
    // ------------------------------------------------------------------
    localparam [7:0] OP_NOP    = 8'h00;
    localparam [7:0] OP_HALT   = 8'h01;
    localparam [7:0] OP_LDI    = 8'h10;
    localparam [7:0] OP_LDIL   = 8'h11;
    localparam [7:0] OP_MOV    = 8'h12;
    localparam [7:0] OP_ADD    = 8'h20;
    localparam [7:0] OP_SUB    = 8'h21;
    localparam [7:0] OP_AND    = 8'h22;
    localparam [7:0] OP_OR     = 8'h23;
    localparam [7:0] OP_XOR    = 8'h24;
    localparam [7:0] OP_CMP    = 8'h25;
    localparam [7:0] OP_SHL    = 8'h26;
    localparam [7:0] OP_SHR    = 8'h27;
    localparam [7:0] OP_SAR    = 8'h28;
    localparam [7:0] OP_LDB    = 8'h30;
    localparam [7:0] OP_LDH    = 8'h31;
    localparam [7:0] OP_LDW    = 8'h32;
    localparam [7:0] OP_LDBU   = 8'h33;
    localparam [7:0] OP_LDHU   = 8'h34;
    localparam [7:0] OP_STB    = 8'h38;
    localparam [7:0] OP_STH    = 8'h39;
    localparam [7:0] OP_STW    = 8'h3a;
    localparam [7:0] OP_ADDM   = 8'h3b;
    localparam [7:0] OP_JMP    = 8'h40;
    localparam [7:0] OP_JCC    = 8'h41;
    localparam [7:0] OP_CALL   = 8'h48;
    localparam [7:0] OP_RET    = 8'h49;
    localparam [7:0] OP_PUSH   = 8'h4a;
    localparam [7:0] OP_POP    = 8'h4b;
    localparam [7:0] OP_CMPBR  = 8'h50;
    localparam [7:0] OP_CMPBRL = 8'h51;
    localparam [7:0] OP_LDWX   = 8'h52;
    localparam [7:0] OP_STWX   = 8'h53;
    localparam [7:0] OP_RMEM   = 8'h54;
    localparam [7:0] OP_LEA    = 8'h55;
    localparam [7:0] OP_CMOV   = 8'h56;

    // ------------------------------------------------------------------
    // Architectural state
    // ------------------------------------------------------------------
    reg [1:0]  state;
    reg [31:0] regs [0:7];
    reg [3:0]  flags;                  // {V,C,N,Z}; R0 is writable.

    // Pending memory / multi-cycle operation state.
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

    // ------------------------------------------------------------------
    // Front end: fetch engine
    // ------------------------------------------------------------------
    reg        f_state;
    reg [1:0]  f_index;
    reg [31:0] f_pc;
    // V1.0 map entries are one or two words wide. The fetch path is written
    // so a future map entry can widen this array without changing the queue.
    reg [31:0] f_words [0:1];
    reg [1:0]  f_len;
    reg        f_control;
    reg        fetch_stop;

    wire [1:0] fetch_len;
    /* verilator lint_off UNUSEDSIGNAL */
    wire [2:0] fetch_class;
    wire       fetch_control;
    wire       fetch_legal;
    /* verilator lint_on UNUSEDSIGNAL */

    nul_decode_map u_fetch_map (
        .opcode     (imem_rdata_i[31:24]),
        .len_words  (fetch_len),
        .unit_class (fetch_class),
        .is_control (fetch_control),
        .is_legal   (fetch_legal)
    );

    // ------------------------------------------------------------------
    // Two-entry instruction queue. Each entry stores only the words that
    // the fixed map declared for that instruction.
    // ------------------------------------------------------------------
    reg [31:0] q_w0 [0:1];
    reg [31:0] q_w1 [0:1];
    reg [31:0] q_pc [0:1];
    reg [1:0]  q_len [0:1];
    reg [1:0]  q_count;
    reg        q_head;
    reg        q_tail;

    wire        queue_has = (q_count != 2'd0);
    wire [31:0] iq_w0 = q_w0[q_head];
    wire [31:0] iq_w1 = q_w1[q_head];
    wire [31:0] iq_pc = q_pc[q_head];
    wire [1:0]  iq_len = q_len[q_head];

    // ------------------------------------------------------------------
    // Redirect handshake between execute and fetch
    // ------------------------------------------------------------------
    reg        redirect_valid;
    reg [31:0] redirect_pc;

    // A transfer occurs when valid && ready. Address and payload-index state
    // remain stable while waiting.
    wire fetch_space = (q_count < 2'd2);
    wire fetch_can_start = (f_state == F_IDLE) && fetch_space && !fetch_stop &&
                           !redirect_valid && !halted_o;
    assign imem_valid_o = !redirect_valid && !halted_o &&
                          ((f_state == F_ACTIVE) || fetch_can_start);
    assign imem_addr_o = (f_state == F_IDLE) ? f_pc :
                         (f_pc + {28'b0, f_index, 2'b00});
    wire fetch_handshake = imem_valid_o && imem_ready_i;
    wire fetch_first = (f_state == F_IDLE) && fetch_handshake;
    wire fetch_final = (f_state == F_ACTIVE) && fetch_handshake &&
                       (f_index == (f_len - 2'd1)) && (q_count < 2'd2);
    wire enq = !redirect_valid &&
               ((fetch_first && (fetch_len == 2'd1)) || fetch_final);
    wire [31:0] enq_w0 = (f_state == F_IDLE) ? imem_rdata_i : f_words[0];
    wire [31:0] enq_w1 = ((f_state == F_ACTIVE) && (f_index == 2'd1)) ?
                         imem_rdata_i : f_words[1];
    wire [1:0]  enq_len = (f_state == F_IDLE) ? fetch_len : f_len;

    // ------------------------------------------------------------------
    // Helpers
    // ------------------------------------------------------------------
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
                SIZE_BYTE: extend_load = sign_extend ? {{24{data[7]}}, data[7:0]} :
                                                       {24'b0, data[7:0]};
                SIZE_HALF: extend_load = sign_extend ? {{16{data[15]}}, data[15:0]} :
                                                       {16'b0, data[15:0]};
                default:   extend_load = data;
            endcase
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
                4'd6: branch_condition = !current_flags[0] &&
                                          !(current_flags[1] ^ current_flags[3]);
                4'd7: branch_condition = current_flags[0] ||
                                          (current_flags[1] ^ current_flags[3]);
                default: branch_condition = 1'b0;
            endcase
        end
    endfunction

    function [7:0] rmem_opcode;
        input [3:0] select;
        begin
            case (select)
                4'd0: rmem_opcode = OP_ADD;
                4'd1: rmem_opcode = OP_SUB;
                4'd2: rmem_opcode = OP_AND;
                4'd3: rmem_opcode = OP_OR;
                4'd4: rmem_opcode = OP_XOR;
                4'd5: rmem_opcode = OP_SHL;
                4'd6: rmem_opcode = OP_SHR;
                4'd7: rmem_opcode = OP_SAR;
                default: rmem_opcode = OP_ADD;
            endcase
        end
    endfunction

    // ------------------------------------------------------------------
    // Decode of the queue head
    // ------------------------------------------------------------------
    wire [7:0]  opcode = iq_w0[31:24];
    wire [2:0]  rd = iq_w0[23:21];
    wire [2:0]  ra = iq_w0[20:18];
    wire [2:0]  rb = iq_w0[17:15];
    wire [1:0]  addr_mode = iq_w0[14:13];
    wire [12:0] displacement = iq_w0[12:0];
    wire [31:0] signed_displacement = {{19{displacement[12]}}, displacement};
    wire [31:0] alu_immediate = {{19{displacement[12]}}, displacement};

    wire [3:0]  cmpb_cond = iq_w0[17:14];
    wire [3:0]  cmov_cond = iq_w0[17:14];
    wire [13:0] short_displacement = iq_w0[13:0];
    wire [31:0] cmpb_short_offset = {{18{short_displacement[13]}}, short_displacement};
    wire [31:0] cmpb_short_target = iq_pc + (cmpb_short_offset << 2);
    wire [31:0] cmpb_long_target = iq_pc + (iq_w1 << 2);

    wire [31:0] ldi_value = {{11{iq_w0[20]}}, iq_w0[20:0]};
    wire [31:0] jump_target_exec = branch_target(iq_pc, iq_w0[23:0]);
    wire [31:0] conditional_target_exec = conditional_target(iq_pc, iq_w0[19:0]);

    wire [2:0]  rmem_base = iq_w0[19:17];
    wire [2:0]  rmem_src = iq_w0[16:14];
    wire [3:0]  rmem_sel = iq_w0[23:20];
    wire [7:0]  rmem_op = rmem_opcode(rmem_sel);
    wire [31:0] rmem_addr = regs[rmem_base] + signed_displacement;

    wire [2:0]  xbase = iq_w0[20:18];
    wire [2:0]  xindex = iq_w0[17:15];
    wire [1:0]  xscale = iq_w0[14:13];
    wire [31:0] indexed_address = regs[xbase] + (regs[xindex] << xscale) +
                                  signed_displacement;

    wire [31:0] cmov_source = iq_w0[13] ? {{19{iq_w0[12]}}, iq_w0[12:0]} :
                                          regs[iq_w0[20:18]];

    wire [31:0] exec_operand_b = (addr_mode == 2'd0) ? regs[rb] : alu_immediate;
    wire        alu_reg_op = (opcode >= OP_ADD) && (opcode <= OP_SAR);
    wire [31:0] isolated_alu_a = (state == ST_RUN && queue_has && alu_reg_op) ?
                                 regs[rd] : 32'b0;
    wire [31:0] isolated_alu_b = (state == ST_RUN && queue_has && alu_reg_op &&
                                  (addr_mode != 2'd2)) ? exec_operand_b : 32'b0;
    wire [31:0] exec_alu_result = alu_eval(opcode, isolated_alu_a, isolated_alu_b);
    wire [3:0]  exec_alu_flags = alu_flags(opcode, isolated_alu_a, isolated_alu_b);

    wire        cmpb_active = (state == ST_RUN && queue_has &&
                               ((opcode == OP_CMPBR) || (opcode == OP_CMPBRL)));
    wire [3:0]  cmpb_flags = cmpb_active ? alu_flags(OP_CMP, regs[rd], regs[ra]) :
                                           4'b0;

    wire [1:0]  decoded_access_size =
        ((opcode == OP_LDB) || (opcode == OP_LDBU) || (opcode == OP_STB)) ? SIZE_BYTE :
        ((opcode == OP_LDH) || (opcode == OP_LDHU) || (opcode == OP_STH)) ? SIZE_HALF :
        SIZE_WORD;
    wire        decoded_sign_extend = (opcode == OP_LDB) || (opcode == OP_LDH);
    wire [31:0] effective_address = regs[ra] + signed_displacement;
    wire        decoded_alignment_ok = (decoded_access_size == SIZE_BYTE) ||
                                       ((decoded_access_size == SIZE_HALF) &&
                                        !effective_address[0]) ||
                                       ((decoded_access_size == SIZE_WORD) &&
                                        (effective_address[1:0] == 2'b00));
    wire        indexed_alignment_ok = (indexed_address[1:0] == 2'b00);

    // ------------------------------------------------------------------
    // Memory-phase ALU. MEM_ALU uses Rd as the left operand; MEM_RMW uses
    // the memory word as the left operand so SUB/SHR read naturally as
    // memory = memory op register.
    // ------------------------------------------------------------------
    wire [31:0] shifted_mem_data = dmem_rdata_i >> {pending_addr[1:0], 3'b000};
    wire [31:0] loaded_value = extend_load(pending_size, pending_sign_extend,
                                           shifted_mem_data);
    wire [31:0] isolated_mem_alu_a = (state == ST_MEM && pending_kind == MEM_ALU) ?
                                     pending_left :
                                     (state == ST_MEM && pending_kind == MEM_RMW) ?
                                     shifted_mem_data : 32'b0;
    wire [31:0] isolated_mem_alu_b = (state == ST_MEM && pending_kind == MEM_ALU) ?
                                     shifted_mem_data :
                                     (state == ST_MEM && pending_kind == MEM_RMW) ?
                                     pending_store_value : 32'b0;
    wire [31:0] mem_alu_result = alu_eval(pending_opcode, isolated_mem_alu_a,
                                          isolated_mem_alu_b);
    wire [3:0]  mem_alu_flags = alu_flags(pending_opcode, isolated_mem_alu_a,
                                          isolated_mem_alu_b);

    // ------------------------------------------------------------------
    // Data-memory interface
    // ------------------------------------------------------------------
    assign dmem_valid_o = (state == ST_MEM) || (state == ST_RMW_WRITE);
    assign dmem_write_o = (state == ST_RMW_WRITE) ||
                          ((state == ST_MEM) && ((pending_kind == MEM_STORE) ||
                                                 (pending_kind == MEM_CALL) ||
                                                 (pending_kind == MEM_PUSH)));
    assign dmem_addr_o = {pending_addr[31:2], 2'b00};
    assign dmem_wdata_o = pending_store_value << {pending_addr[1:0], 3'b000};
    assign dmem_byte_en_o = ((pending_kind == MEM_RMW) || (state == ST_RMW_WRITE)) ?
                            4'b1111 : store_mask(pending_size, pending_addr[1:0]);

    // ------------------------------------------------------------------
    // Retire record
    // ------------------------------------------------------------------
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

    // ------------------------------------------------------------------
    // Fetch engine and fixed-map payload sequencing
    // ------------------------------------------------------------------
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            f_state <= F_IDLE;
            f_index <= 2'd0;
            f_pc <= 32'b0;
            f_len <= 2'd1;
            f_control <= 1'b0;
            fetch_stop <= 1'b0;
            f_words[0] <= 32'b0;
            f_words[1] <= 32'b0;
        end else if (redirect_valid) begin
            f_state <= F_IDLE;
            f_index <= 2'd0;
            f_pc <= redirect_pc;
            f_len <= 2'd1;
            f_control <= 1'b0;
            fetch_stop <= 1'b0;
        end else if (fetch_handshake) begin
            if (f_state == F_IDLE) begin
                f_words[0] <= imem_rdata_i;
                f_len <= fetch_len;
                f_control <= fetch_control;
                if (fetch_len == 2'd1) begin
                    f_pc <= f_pc + 32'd4;
                    if (fetch_control)
                        fetch_stop <= 1'b1;
                end else begin
                    f_state <= F_ACTIVE;
                    f_index <= 2'd1;
                end
            end else begin
                f_words[f_index[0]] <= imem_rdata_i;
                if (f_index == (f_len - 2'd1)) begin
                    f_pc <= f_pc + {28'b0, f_len, 2'b00};
                    if (f_control)
                        fetch_stop <= 1'b1;
                    f_state <= F_IDLE;
                    f_index <= 2'd0;
                end else begin
                    f_index <= f_index + 2'd1;
                end
            end
        end
    end

    wire deq = (state == ST_RUN) && queue_has && !redirect_valid && !halted_o;

    // ------------------------------------------------------------------
    // Instruction queue
    // ------------------------------------------------------------------
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            q_count <= 2'd0;
            q_head <= 1'b0;
            q_tail <= 1'b0;
            q_w0[0] <= 32'b0;
            q_w0[1] <= 32'b0;
            q_w1[0] <= 32'b0;
            q_w1[1] <= 32'b0;
            q_pc[0] <= 32'b0;
            q_pc[1] <= 32'b0;
            q_len[0] <= 2'd1;
            q_len[1] <= 2'd1;
        end else if (redirect_valid) begin
            q_count <= 2'd0;
            q_head <= 1'b0;
            q_tail <= 1'b0;
        end else begin
            if (enq) begin
                q_w0[q_tail] <= enq_w0;
                q_w1[q_tail] <= enq_w1;
                q_pc[q_tail] <= f_pc;
                q_len[q_tail] <= enq_len;
                q_tail <= ~q_tail;
            end
            if (deq)
                q_head <= ~q_head;
            case ({enq, deq})
                2'b10: q_count <= q_count + 2'd1;
                2'b01: q_count <= q_count - 2'd1;
                default: q_count <= q_count;
            endcase
        end
    end

    // ------------------------------------------------------------------
    // Execute stage
    // ------------------------------------------------------------------
    // A queue entry is accepted for execution as soon as it reaches the head.
    // Simple ALU ops retire in that same cycle; memory ops copy their
    // descriptors into the pending registers and enter ST_MEM.

    integer i;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= ST_RUN;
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
            redirect_valid <= 1'b0;
            redirect_pc <= 32'b0;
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
            redirect_valid <= 1'b0;

            case (state)
                ST_RUN: begin
                    if (queue_has && !redirect_valid && !halted_o) begin
                        case (opcode)
                            OP_NOP: begin
                                retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                   32'b0, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                            end
                            OP_HALT: begin
                                halted_o <= 1'b1;
                                retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                   32'b0, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                                state <= ST_HALTED;
                            end
                            OP_LDI: begin
                                regs[rd] <= ldi_value;
                                retire_instruction(iq_pc, iq_w0, 1'b1, rd,
                                                   ldi_value, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                            end
                            OP_LDIL: begin
                                regs[rd] <= iq_w1;
                                retire_instruction(iq_pc, iq_w0, 1'b1, rd,
                                                   iq_w1, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                            end
                            OP_MOV: begin
                                regs[rd] <= regs[ra];
                                retire_instruction(iq_pc, iq_w0, 1'b1, rd,
                                                   regs[ra], 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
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
                                        pending_instr_pc <= iq_pc;
                                        pending_instr <= iq_w0;
                                        state <= ST_MEM;
                                    end
                                end else begin
                                    flags <= exec_alu_flags;
                                    if (opcode != OP_CMP)
                                        regs[rd] <= exec_alu_result;
                                    retire_instruction(iq_pc, iq_w0,
                                                       (opcode != OP_CMP), rd,
                                                       exec_alu_result, 1'b0,
                                                       1'b0, 32'b0, 32'b0,
                                                       4'b0);
                                end
                            end
                            OP_LDB, OP_LDH, OP_LDW, OP_LDBU, OP_LDHU,
                            OP_STB, OP_STH, OP_STW, OP_ADDM: begin
                                if (!decoded_alignment_ok ||
                                    ((opcode == OP_ADDM) &&
                                     (effective_address[1:0] != 2'b00))) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    pending_addr <= effective_address;
                                    pending_size <= decoded_access_size;
                                    pending_sign_extend <= decoded_sign_extend;
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
                                    if (opcode == OP_STB || opcode == OP_STH ||
                                        opcode == OP_STW) begin
                                        pending_kind <= MEM_STORE;
                                        pending_store_value <= regs[rd];
                                        state <= ST_MEM;
                                    end else if (opcode == OP_ADDM) begin
                                        pending_kind <= MEM_RMW;
                                        pending_store_value <= regs[rd];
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
                                redirect_valid <= 1'b1;
                                redirect_pc <= jump_target_exec;
                                retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                   32'b0, 1'b0, 1'b0, 32'b0,
                                                   32'b0, 4'b0);
                            end
                            OP_JCC: begin
                                if (iq_w0[23:20] > 4'd7) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    redirect_valid <= 1'b1;
                                    redirect_pc <= branch_condition(iq_w0[23:20],
                                                                    flags) ?
                                                   conditional_target_exec :
                                                   (iq_pc + 32'd4);
                                    retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                       32'b0, 1'b0, 1'b0,
                                                       32'b0, 32'b0, 4'b0);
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
                                    pending_store_value <= iq_pc + {28'b0, iq_len, 2'b00};
                                    pending_size <= SIZE_WORD;
                                    pending_target <= jump_target_exec;
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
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
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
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
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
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
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
                                    state <= ST_MEM;
                                end
                            end
                            OP_CMPBR: begin
                                if (cmpb_cond > 4'd7) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    flags <= cmpb_flags;
                                    redirect_valid <= 1'b1;
                                    redirect_pc <= branch_condition(cmpb_cond,
                                                                    cmpb_flags) ?
                                                   cmpb_short_target :
                                                   (iq_pc + 32'd4);
                                    retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                       32'b0, 1'b0, 1'b0,
                                                       32'b0, 32'b0, 4'b0);
                                end
                            end
                            OP_CMPBRL: begin
                                if (cmpb_cond > 4'd7) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    flags <= cmpb_flags;
                                    redirect_valid <= 1'b1;
                                    redirect_pc <= branch_condition(cmpb_cond,
                                                                    cmpb_flags) ?
                                                   cmpb_long_target :
                                                   (iq_pc + 32'd8);
                                    retire_instruction(iq_pc, iq_w0, 1'b0, 3'b0,
                                                       32'b0, 1'b0, 1'b0,
                                                       32'b0, 32'b0, 4'b0);
                                end
                            end
                            OP_LDWX: begin
                                if (!indexed_alignment_ok) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    pending_kind <= MEM_LOAD;
                                    pending_addr <= indexed_address;
                                    pending_rd <= rd;
                                    pending_size <= SIZE_WORD;
                                    pending_sign_extend <= 1'b0;
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
                                    state <= ST_MEM;
                                end
                            end
                            OP_STWX: begin
                                if (!indexed_alignment_ok) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    pending_kind <= MEM_STORE;
                                    pending_addr <= indexed_address;
                                    pending_store_value <= regs[rd];
                                    pending_size <= SIZE_WORD;
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
                                    state <= ST_MEM;
                                end
                            end
                            OP_RMEM: begin
                                if ((rmem_sel > 4'd7) || (rmem_addr[1:0] != 2'b00)) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    pending_kind <= MEM_RMW;
                                    pending_addr <= rmem_addr;
                                    pending_store_value <= regs[rmem_src];
                                    pending_opcode <= rmem_op;
                                    pending_size <= SIZE_WORD;
                                    pending_sign_extend <= 1'b0;
                                    pending_instr_pc <= iq_pc;
                                    pending_instr <= iq_w0;
                                    state <= ST_MEM;
                                end
                            end
                            OP_LEA: begin
                                regs[rd] <= regs[ra] + signed_displacement;
                                retire_instruction(iq_pc, iq_w0, 1'b1, rd,
                                                   regs[ra] + signed_displacement,
                                                   1'b0, 1'b0, 32'b0, 32'b0,
                                                   4'b0);
                            end
                            OP_CMOV: begin
                                if (cmov_cond > 4'd7) begin
                                    illegal_instr_o <= 1'b1;
                                    halted_o <= 1'b1;
                                    state <= ST_HALTED;
                                end else begin
                                    if (branch_condition(cmov_cond, flags))
                                        regs[rd] <= cmov_source;
                                    retire_instruction(iq_pc, iq_w0,
                                                       branch_condition(cmov_cond,
                                                                        flags),
                                                       rd, cmov_source, 1'b0,
                                                       1'b0, 32'b0, 32'b0,
                                                       4'b0);
                                end
                            end
                            default: begin
                                illegal_instr_o <= 1'b1;
                                halted_o <= 1'b1;
                                state <= ST_HALTED;
                            end
                        endcase
                    end
                end

                ST_MEM: begin
                    if (dmem_ready_i) begin
                        case (pending_kind)
                            MEM_LOAD: begin
                                regs[pending_rd] <= loaded_value;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b1, pending_rd, loaded_value,
                                                   1'b1, 1'b0, pending_addr,
                                                   loaded_value,
                                                   store_mask(pending_size,
                                                              pending_addr[1:0]));
                                state <= ST_RUN;
                            end
                            MEM_STORE: begin
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   store_mask(pending_size,
                                                              pending_addr[1:0]));
                                state <= ST_RUN;
                            end
                            MEM_ALU: begin
                                flags <= mem_alu_flags;
                                if (pending_opcode != OP_CMP)
                                    regs[pending_rd] <= mem_alu_result;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   (pending_opcode != OP_CMP),
                                                   pending_rd, mem_alu_result,
                                                   1'b1, 1'b0, pending_addr,
                                                   loaded_value, 4'b1111);
                                state <= ST_RUN;
                            end
                            MEM_RMW: begin
                                pending_rmw_result <= mem_alu_result;
                                pending_store_value <= mem_alu_result;
                                flags <= mem_alu_flags;
                                state <= ST_RMW_WRITE;
                            end
                            MEM_CALL: begin
                                regs[7] <= pending_addr;
                                redirect_valid <= 1'b1;
                                redirect_pc <= pending_target;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   4'b1111);
                                state <= ST_RUN;
                            end
                            MEM_RET: begin
                                regs[7] <= regs[7] + 32'd4;
                                redirect_valid <= 1'b1;
                                redirect_pc <= loaded_value;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b0,
                                                   pending_addr, loaded_value,
                                                   4'b1111);
                                state <= ST_RUN;
                            end
                            MEM_PUSH: begin
                                regs[7] <= pending_addr;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b0, 3'b0, 32'b0, 1'b1, 1'b1,
                                                   pending_addr, pending_store_value,
                                                   4'b1111);
                                state <= ST_RUN;
                            end
                            MEM_POP: begin
                                regs[pending_rd] <= loaded_value;
                                regs[7] <= regs[7] + 32'd4;
                                retire_instruction(pending_instr_pc, pending_instr,
                                                   1'b1, pending_rd, loaded_value,
                                                   1'b1, 1'b0, pending_addr,
                                                   loaded_value, 4'b1111);
                                state <= ST_RUN;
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
                                           pending_addr, pending_rmw_result,
                                           4'b1111);
                        state <= ST_RUN;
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
