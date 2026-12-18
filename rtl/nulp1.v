// NUL-P1: 5-stage in-order pipeline (IF ID EX MEM WB) for the NUL-mini rev 3 subset (Specified).
// Same ISA subset as nulmini: add sub and or xor, addi andi ori xori, beq bne blt bge bltu bgeu,
// lw sw lui jal jalr; 8 registers; word-only data access. Branches/jumps resolve in EX (2 bubbles when taken).
// Forwarding from MEM and WB into EX; one-cycle stall for load-use. Instruction fetch and data read are combinational.
// ---------------------------------------------------------------- register file (storage only)
module nulp1_rf #(parameter XLEN = 32) (
    input clk, input we, input [2:0] waddr, input [XLEN-1:0] wdata,
    input [2:0] ra1, input [2:0] ra2, output [XLEN-1:0] rd1, output [XLEN-1:0] rd2,
    input [2:0] dbg_sel, output [XLEN-1:0] dbg_reg
);
    reg [XLEN-1:0] rf [0:7];
    always @(posedge clk) if (we) rf[waddr] <= wdata;
    assign rd1 = rf[ra1];
    assign rd2 = rf[ra2];
    assign dbg_reg = (dbg_sel == 0) ? {XLEN{1'b0}} : rf[dbg_sel];
endmodule

// ---------------------------------------------------------------- execute unit (ALU, compare, branch, targets)
module nulp1_exu #(parameter XLEN = 32) (
    input [31:0] inst_e, input [XLEN-1:0] pc_e, input [XLEN-1:0] fa, input [XLEN-1:0] fb, input pred_e,
    output [XLEN-1:0] x_res, output [XLEN-1:0] x_addr, output redirect_raw, output [XLEN-1:0] target
);
    wire [6:0] opc = inst_e[6:0];
    wire [2:0] f3  = inst_e[14:12];
    wire is_op   = (opc == 7'b0110011);
    wire is_imm  = (opc == 7'b0010011);
    wire is_br   = (opc == 7'b1100011);
    wire is_sw   = (opc == 7'b0100011);
    wire is_lui  = (opc == 7'b0110111);
    wire is_jal  = (opc == 7'b1101111);
    wire is_jalr = (opc == 7'b1100111) & (f3 == 3'b000);
    wire [31:0] imm_i = {{20{inst_e[31]}}, inst_e[31:20]};
    wire [31:0] imm_s = {{20{inst_e[31]}}, inst_e[31:25], inst_e[11:7]};
    wire [31:0] imm_b = {{19{inst_e[31]}}, inst_e[31], inst_e[7], inst_e[30:25], inst_e[11:8], 1'b0};
    wire [31:0] imm_u = {inst_e[31:12], 12'b0};
    wire [31:0] imm_j = {{11{inst_e[31]}}, inst_e[31], inst_e[19:12], inst_e[20], inst_e[30:21], 1'b0};
    wire [XLEN-1:0] opb = is_imm ? imm_i[XLEN-1:0] : fb;
    wire s1 = ~(f3[2] & f3[1]);
    wire s0 = ~f3[2] | (f3[1] & ~f3[0]);
    wire sub = is_op & inst_e[30] & (f3 == 3'b000);
    wire [XLEN-1:0] bx  = opb ^ {XLEN{sub}};
    wire [XLEN-1:0] sum = fa + bx + {{(XLEN-1){1'b0}}, sub};
    reg  [XLEN-1:0] y;
    always @* case ({s1, s0})
        2'b00: y = fa & bx;
        2'b01: y = fa | bx;
        2'b10: y = fa ^ bx;
        default: y = sum;
    endcase
    wire eq  = (fa == fb);
    wire ltu = (fa < fb);
    wire lts = ($signed(fa) < $signed(fb));
    reg cond;
    always @* case (f3)
        3'b000: cond = eq;
        3'b001: cond = ~eq;
        3'b100: cond = lts;
        3'b101: cond = ~lts;
        3'b110: cond = ltu;
        3'b111: cond = ~ltu;
        default: cond = 1'b0;
    endcase
    wire [XLEN-1:0] pc4_e = pc_e + {{(XLEN-3){1'b0}}, 3'd4};
    wire [XLEN-1:0] jr_t  = (fa + imm_i[XLEN-1:0]) & ~{{(XLEN-1){1'b0}}, 1'b1};
    // branches: redirect only on a misprediction (static predictor in ID); jal is resolved in ID; jalr always redirects
    assign redirect_raw = (is_br & (cond ^ pred_e)) | is_jalr;
    assign target = is_br ? (cond ? pc_e + imm_b[XLEN-1:0] : pc4_e) : jr_t;
    assign x_res  = is_lui ? imm_u[XLEN-1:0] : (is_jal | is_jalr) ? pc4_e : y;
    assign x_addr = fa + (is_sw ? imm_s[XLEN-1:0] : imm_i[XLEN-1:0]);
endmodule

// ---------------------------------------------------------------- top: control, hazards, pipeline registers
module nulp1 #(parameter XLEN = 32) (
    input                 clk,
    input                 rst,
    output reg [XLEN-1:0] pc_f,
    input      [31:0]     inst_f,
    output     [XLEN-1:0] dmem_addr,
    output     [XLEN-1:0] dmem_wdata,
    output                dmem_we,
    input      [XLEN-1:0] dmem_rdata,
    output                commit_valid,
    output     [XLEN-1:0] commit_pc,
    output     [2:0]      commit_rd,
    output                commit_we,
    output     [XLEN-1:0] commit_val,
    input      [2:0]      dbg_sel,
    output     [XLEN-1:0] dbg_reg
);
    wire [XLEN-1:0] rf_rd1, rf_rd2;

    // ---------------- IF/ID
    reg            v_d;
    reg [XLEN-1:0] pc_d;
    reg [31:0]     inst_d;
    // ---------------- ID/EX
    reg            v_e;
    reg [XLEN-1:0] pc_e, r1_e, r2_e;
    reg [31:0]     inst_e;
    reg            pred_e;
    reg            sm1_e, sw1_e, sm2_e, sw2_e;   // forwarding selects precomputed in ID (MEM / WB source)
    // ---------------- EX/MEM
    reg            v_m, m_we, m_lw, m_sw;
    reg [XLEN-1:0] pc_m, m_alu, m_sd;
    reg [2:0]      m_rd;
    // ---------------- MEM/WB
    reg            v_w, w_we;
    reg [XLEN-1:0] pc_w, w_val;
    reg [2:0]      w_rd;

    // ================= WB
    assign commit_valid = v_w;
    assign commit_pc    = pc_w;
    assign commit_rd    = w_rd;
    assign commit_we    = v_w & w_we;
    assign commit_val   = w_val;
    wire wb_wr = v_w & w_we;

    // ================= ID
    wire [6:0] opc_d = inst_d[6:0];
    wire [2:0] rs1_d = inst_d[17:15];
    wire [2:0] rs2_d = inst_d[22:20];
    wire d_lui = (opc_d == 7'b0110111), d_jal = (opc_d == 7'b1101111);
    wire d_op  = (opc_d == 7'b0110011), d_br  = (opc_d == 7'b1100011), d_sw = (opc_d == 7'b0100011);
    // ID-stage control flow: jal always, conditional branches predicted taken when backward (static predictor)
    wire [31:0] imm_j_d = {{11{inst_d[31]}}, inst_d[31], inst_d[19:12], inst_d[20], inst_d[30:21], 1'b0};
    wire [31:0] imm_b_d = {{19{inst_d[31]}}, inst_d[31], inst_d[7], inst_d[30:25], inst_d[11:8], 1'b0};
    wire pred_d = d_br & inst_d[31];
    wire [XLEN-1:0] id_target = pc_d + (d_jal ? imm_j_d[XLEN-1:0] : imm_b_d[XLEN-1:0]);
    wire uses1_d = ~(d_lui | d_jal);
    wire uses2_d = d_op | d_br | d_sw;

    // EX-stage decode (from inst_e)
    wire [6:0] opc = inst_e[6:0];
    wire [2:0] f3  = inst_e[14:12];
    wire [2:0] rd  = inst_e[9:7];
    wire [2:0] rs1 = inst_e[17:15];
    wire [2:0] rs2 = inst_e[22:20];
    wire is_op   = (opc == 7'b0110011);
    wire is_imm  = (opc == 7'b0010011);
    wire is_br   = (opc == 7'b1100011);
    wire is_lw   = (opc == 7'b0000011);
    wire is_sw   = (opc == 7'b0100011);
    wire is_lui  = (opc == 7'b0110111);
    wire is_jal  = (opc == 7'b1101111);
    wire is_jalr = (opc == 7'b1100111) & (f3 == 3'b000);

    wire load_use = v_e & is_lw & (rd != 0) & v_d &
                    ((uses1_d & (rs1_d == rd)) | (uses2_d & (rs2_d == rd)));

    wire [XLEN-1:0] rd1 = (rs1_d == 0) ? {XLEN{1'b0}} : (wb_wr & (w_rd == rs1_d)) ? w_val : rf_rd1;
    wire [XLEN-1:0] rd2 = (rs2_d == 0) ? {XLEN{1'b0}} : (wb_wr & (w_rd == rs2_d)) ? w_val : rf_rd2;

    // ================= EX
    wire [XLEN-1:0] fa = sm1_e ? m_alu : sw1_e ? w_val : r1_e;
    wire [XLEN-1:0] fb = sm2_e ? m_alu : sw2_e ? w_val : r2_e;
    wire [XLEN-1:0] x_res, x_addr, target;
    wire redirect_raw;
    nulp1_exu #(.XLEN(XLEN)) exu (.inst_e(inst_e), .pc_e(pc_e), .fa(fa), .fb(fb), .pred_e(pred_e),
                                  .x_res(x_res), .x_addr(x_addr), .redirect_raw(redirect_raw), .target(target));
    wire redirect = v_e & redirect_raw;
    wire x_we = (is_op | is_imm | is_lw | is_lui | is_jal | is_jalr) & (rd != 0);
    // forwarding selects for the instruction now in ID (computed one stage early, registered into ID/EX)
    wire sm1_d = v_e & x_we & (rd == rs1_d) & (rs1_d != 0);
    wire sw1_d = v_m & m_we & (m_rd == rs1_d) & (rs1_d != 0);
    wire sm2_d = v_e & x_we & (rd == rs2_d) & (rs2_d != 0);
    wire sw2_d = v_m & m_we & (m_rd == rs2_d) & (rs2_d != 0);

    // ================= MEM
    assign dmem_addr  = m_alu;
    assign dmem_wdata = m_sd;
    assign dmem_we    = v_m & m_sw & ~rst;

    // ================= sequencing
    always @(posedge clk) begin
        if (rst) begin
            pc_f <= {XLEN{1'b0}};
            v_d <= 0; v_e <= 0; v_m <= 0; v_w <= 0;
        end else begin
            // WB
            // MEM -> WB
            v_w <= v_m; pc_w <= pc_m; w_we <= m_we; w_rd <= m_rd;
            w_val <= m_lw ? dmem_rdata : m_alu;
            // EX -> MEM
            v_m <= v_e; pc_m <= pc_e; m_we <= x_we; m_rd <= rd; m_lw <= is_lw; m_sw <= is_sw;
            m_alu <= (is_lw | is_sw) ? x_addr : x_res; m_sd <= fb;
            // ID -> EX, IF -> ID, PC
            // wide data registers depend only on the (early) load-use stall, never on the late redirect
            if (!load_use) begin
                pred_e <= pred_d; pc_e <= pc_d; inst_e <= inst_d; r1_e <= rd1; r2_e <= rd2;
                sm1_e <= sm1_d; sw1_e <= sw1_d; sm2_e <= sm2_d; sw2_e <= sw2_d;
                pc_d <= pc_f; inst_d <= inst_f;
            end
            // valid bits and PC: redirect (from EX) flushes IF/ID and ID/EX
            if (redirect) begin
                v_d <= 0; v_e <= 0; pc_f <= target;
            end else if (load_use) begin
                v_e <= 0;                       // bubble; IF/ID and pc hold
            end else if (v_d & (d_jal | pred_d)) begin
                v_e <= v_d; v_d <= 0; pc_f <= id_target;     // one bubble; the fetched wrong-path word is dropped
            end else begin
                v_e <= v_d; v_d <= 1;
                pc_f <= pc_f + {{(XLEN-3){1'b0}}, 3'd4};
            end
        end
    end

    nulp1_rf #(.XLEN(XLEN)) rfile (.clk(clk), .we(wb_wr), .waddr(w_rd), .wdata(w_val), .ra1(rs1_d), .ra2(rs2_d),
                                   .rd1(rf_rd1), .rd2(rf_rd2), .dbg_sel(dbg_sel), .dbg_reg(dbg_reg));
endmodule
