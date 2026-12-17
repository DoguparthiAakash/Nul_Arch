// NUL-mini rev 3: RV-lite single-cycle core (Specified).
// Subset: add sub and or xor, addi andi ori xori, beq bne blt bge bltu bgeu,
// lw, sw, lui, jal, jalr. (rev 3 added bne/blt/bge/bltu/bgeu and jalr.)
// 8 registers (low 3 bits of each 5-bit field), x0 reads zero. Word-only data
// access: address low 2 bits ignored. No CSR/traps/misalignment checks.
// Data memory is external and combinational-read, synchronous-write:
//   dmem_addr = rs1 + imm (I-type for lw, S-type for sw); dmem_we pulses with sw.
module nulmini #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input      [31:0]  inst,
    output reg [XLEN-1:0] pc,
    output     [XLEN-1:0] dmem_addr,
    output     [XLEN-1:0] dmem_wdata,
    output             dmem_we,
    input      [XLEN-1:0] dmem_rdata,
    input      [2:0]   dbg_sel,
    output     [XLEN-1:0] dbg_reg
);
    reg [XLEN-1:0] rf [0:7];   // entry 0 is never written; reads of x0 are masked

    wire [6:0] opc = inst[6:0];
    wire [2:0] f3  = inst[14:12];
    wire [2:0] rd  = inst[9:7];
    wire [2:0] rs1 = inst[17:15];
    wire [2:0] rs2 = inst[22:20];

    wire is_op  = (opc == 7'b0110011);
    wire is_imm = (opc == 7'b0010011);
    wire is_br  = (opc == 7'b1100011);
    wire is_lw  = (opc == 7'b0000011);
    wire is_sw  = (opc == 7'b0100011);
    wire is_lui = (opc == 7'b0110111);
    wire is_jal = (opc == 7'b1101111);
    wire is_jalr = (opc == 7'b1100111) & (f3 == 3'b000);

    wire [31:0] imm_i = {{20{inst[31]}}, inst[31:20]};
    wire [31:0] imm_s = {{20{inst[31]}}, inst[31:25], inst[11:7]};
    wire [31:0] imm_b = {{19{inst[31]}}, inst[31], inst[7], inst[30:25], inst[11:8], 1'b0};
    wire [31:0] imm_u = {inst[31:12], 12'b0};
    wire [31:0] imm_j = {{11{inst[31]}}, inst[31], inst[19:12], inst[20], inst[30:21], 1'b0};

    wire [XLEN-1:0] r1 = (rs1 == 0) ? {XLEN{1'b0}} : rf[rs1];
    wire [XLEN-1:0] r2 = (rs2 == 0) ? {XLEN{1'b0}} : rf[rs2];
    wire [XLEN-1:0] opb = is_imm ? imm_i[XLEN-1:0] : r2;

    wire s1 = ~(f3[2] & f3[1]);
    wire s0 = ~f3[2] | (f3[1] & ~f3[0]);
    wire sub = is_op & inst[30] & (f3 == 3'b000);
    wire [XLEN-1:0] bx = opb ^ {XLEN{sub}};
    wire [XLEN-1:0] sum = r1 + bx + {{(XLEN-1){1'b0}}, sub};
    reg  [XLEN-1:0] y;
    always @* case ({s1, s0})
        2'b00: y = r1 & bx;
        2'b01: y = r1 | bx;
        2'b10: y = r1 ^ bx;
        default: y = sum;
    endcase

    wire [XLEN-1:0] pc4 = pc + {{(XLEN-3){1'b0}}, 3'd4};
    wire [XLEN-1:0] wb = is_lw  ? dmem_rdata :
                         is_lui ? imm_u[XLEN-1:0] :
                         (is_jal | is_jalr) ? pc4 : y;
    wire we    = (is_op | is_imm | is_lw | is_lui | is_jal | is_jalr) & (rd != 0);
    wire eq  = (r1 == r2);
    wire ltu = (r1 < r2);
    wire lts = ($signed(r1) < $signed(r2));
    reg  cond;
    always @* case (f3)
        3'b000: cond = eq;
        3'b001: cond = ~eq;
        3'b100: cond = lts;
        3'b101: cond = ~lts;
        3'b110: cond = ltu;
        3'b111: cond = ~ltu;
        default: cond = 1'b0;
    endcase
    wire taken = is_br & cond;
    wire [XLEN-1:0] jr_t = (r1 + imm_i[XLEN-1:0]) & ~{{(XLEN-1){1'b0}}, 1'b1};
    wire [XLEN-1:0] pc_next = taken   ? pc + imm_b[XLEN-1:0] :
                              is_jal  ? pc + imm_j[XLEN-1:0] :
                              is_jalr ? jr_t : pc4;

    assign dmem_addr  = r1 + (is_sw ? imm_s[XLEN-1:0] : imm_i[XLEN-1:0]);
    assign dmem_wdata = r2;
    assign dmem_we    = is_sw & ~rst;

    always @(posedge clk) begin
        pc <= rst ? {XLEN{1'b0}} : pc_next;
        if (we && !rst) rf[rd] <= wb;
    end

    assign dbg_reg = (dbg_sel == 0) ? {XLEN{1'b0}} : rf[dbg_sel];
endmodule
