// NUL-mini: RV-lite single-cycle core (Specified; behaviourally identical to
// circuits/core.py). Subset: add sub and or xor, addi andi ori xori, beq.
// 8 registers (low 3 bits of each field), x0 reads zero, no loads/stores.
module nulmini #(parameter XLEN = 8) (
    input              clk,
    input              rst,
    input      [31:0]  inst,
    output reg [XLEN-1:0] pc,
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

    wire [31:0] imm_i = {{20{inst[31]}}, inst[31:20]};
    wire [31:0] imm_b = {{19{inst[31]}}, inst[31], inst[7], inst[30:25], inst[11:8], 1'b0};

    wire [XLEN-1:0] r1 = (rs1 == 0) ? {XLEN{1'b0}} : rf[rs1];
    wire [XLEN-1:0] r2 = (rs2 == 0) ? {XLEN{1'b0}} : rf[rs2];
    wire [XLEN-1:0] opb = is_imm ? imm_i[XLEN-1:0] : r2;

    // same funct3 -> operation decode as the transistor-level model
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

    wire we    = (is_op | is_imm) & (rd != 0);
    wire taken = is_br & (f3 == 3'b000) & (r1 == r2);
    wire [XLEN-1:0] pc_next = taken ? pc + imm_b[XLEN-1:0] : pc + {{(XLEN-3){1'b0}}, 3'd4};

    always @(posedge clk) begin
        pc <= rst ? {XLEN{1'b0}} : pc_next;
        if (we && !rst) rf[rd] <= y;
    end

    assign dbg_reg = (dbg_sel == 0) ? {XLEN{1'b0}} : rf[dbg_sel];
endmodule
