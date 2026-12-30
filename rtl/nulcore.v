// NUL-N1: first NUL-ISA v0.1 core in RTL. All 75 instructions (incl. Zmm ldm/stm, which take one cycle per register), two zero-overhead hardware loops (loop0/loop1).
// Single-cycle, in-order, one instruction per clock, no pipeline, no caches. NUL-PRIV level 1 (Zpriv): kernel/user mode, control
// registers, syscall, eret and one timer interrupt (docs/architecture/NUL_PRIV.md).
// Memory interface: combinational instruction read (of the NEXT pc, registered inside the core) and word-aligned combinational data read (as in rtl/nulmini.v),
// byte strobes on writes. Purpose: be the golden RTL for NUL-ISA (checked against isa/nulisa.py by tools/cosim_nulcore.py).
// Not a speed or power claim: multiply, madd and the four-way dot product take two cycles (partial products are registered), which shortens the critical path; still an area-first baseline.
// Divide (Zdiv) is iterative: 33 cycles per divide (x/0 answers at once), the instruction retires once. Other instructions take one cycle (ldm/stm one per register).
// Reserved encodings (illegal opcode/function, reserved fields) set trap and halt the core; misaligned accesses ignore the low
// address bits (reserved in v0.1, the reference simulator raises an error there, so tests never do it).
module nulcore (
    input             clk,
    input             rst,
    output     [31:0] imem_addr,
    input      [31:0] imem_data,
    output     [31:0] dmem_addr,     // byte address of the access (low bits give the byte lane)
    output     [31:0] dmem_wdata,    // already shifted into the byte lane
    output      [3:0] dmem_we,       // byte write strobes
    input      [31:0] dmem_rdata,    // word at {dmem_addr[31:2], 2'b00}
    output reg        halted,        // hlt executed (or trap)
    output reg        trap,          // reserved encoding executed
    output reg [31:0] retired,       // instructions executed (the hlt counts, as in the reference simulator)
    output            sleep,         // high while a wfi is waiting for the timer: the clock may be gated
    output reg [31:0] loopbacks      // loop-backs taken by the hardware loop controller (no instruction fetched for them)
);
    parameter RESET_PC = 32'h8000_0000;

    // ---------------------------------------------------------------- NUL-PRIV control registers
    reg [3:0]  c_status;                       // [0] IE  [1] PIE  [2] kernel mode  [3] previous mode kernel
    reg [31:0] c_cause, c_epc, c_tvec, c_scratch, c_timecmp;

    reg [31:0] pc;
    reg [31:0] rf [0:31];
    // Zmm (ldm/stm): one word per cycle; the instruction retires on its last cycle. mb holds the start address after cycle 0.
    reg        mbusy;
    reg [5:0]  m_idx;
    reg [31:0] mb;
    // Instruction register: the word for the next cycle is read now, at the address pc will have after this cycle (pc_n), and registered,
    // so the instruction input no longer starts the long decode/execute path. Behaviour is unchanged except that a store into the very next
    // instruction word is not seen (that word has already been fetched); the reference simulator does not model this and tests avoid it.
    reg [31:0] ir;
    wire       commit_c = !halted && !irq && !(is_mm && !mm_bad && !m_last) && !wfi_sleep && !mul_stall && !div_stall;
    wire [31:0] pc_n = rst ? RESET_PC : (!halted && irq) ? c_tvec : commit_c ? nxt2 : pc;
    assign imem_addr = pc_n;
    always @(posedge clk) ir <= imem_data;

    // ---------------------------------------------------------------- decode
    wire [31:0] inst = ir;
    wire [5:0]  op   = inst[31:26];
    wire [4:0]  fd   = inst[25:21];          // rd, or first source of B / CB / loop, or store data
    wire [4:0]  fs1  = inst[20:16];
    wire [4:0]  fs2  = inst[15:11];
    wire [4:0]  frc  = inst[10:6];
    wire [1:0]  st   = inst[10:9];
    wire [4:0]  sh   = inst[8:4];
    wire [3:0]  fn4  = inst[3:0];
    wire [15:0] imm  = inst[15:0];
    wire [31:0] simm = {{16{imm[15]}}, imm};
    wire [31:0] zimm = {16'b0, imm};

    wire [31:0] ra = (fs1 == 0) ? 32'b0 : rf[fs1];
    wire [31:0] rb = (fs2 == 0) ? 32'b0 : rf[fs2];
    wire [31:0] rc = (frc == 0) ? 32'b0 : rf[frc];
    wire [31:0] rd_v = (fd == 0) ? 32'b0 : rf[fd];   // store data, B/CB/loop first operand

    function [31:0] shifter(input [31:0] v, input [1:0] t, input [4:0] n);
        reg [63:0] dbl;
        begin
            dbl = {v, v};
            case (t)
                2'd0:    shifter = v << n;
                2'd1:    shifter = v >> n;
                2'd2:    shifter = $signed(v) >>> n;
                default: shifter = dbl[{1'b0, n} +: 32];   // rotate right
            endcase
        end
    endfunction

    // ---------------------------------------------------------------- execute
    wire [31:0] x = shifter(rb, st, sh);                     // R-format shifted second operand
    wire [4:0]  vn = rb[4:0];
    wire [63:0] rorv_w = {ra, ra} >> vn;                     // rotate right by a register amount: low 32 bits
    wire signed [31:0] sa = ra, sx_ = x;
    // Multiply class (mul, madd, sdot) takes two cycles: the first registers the partial products, the second adds them (shorter critical path).
    wire        is_mulc = ((op == 6'h00) && (fn4 == 4'd9)) || ((op == 6'h02) && (inst[5:0] == 6'd1 || inst[5:0] == 6'd2));
    reg         mdone; reg [31:0] m_p0, m_p1;
    wire        mul_stall = is_mulc && !mdone;
    wire [31:0] mop = (op == 6'h02) ? rb : x;
    wire [31:0] mlo = ra * {16'b0, mop[15:0]};
    wire [31:0] mhi = {16'b0, ra[15:0]} * {16'b0, mop[31:16]};
    wire [31:0] mmul = m_p0 + {m_p1[15:0], 16'b0};
    wire [31:0] p_mul  = mmul;
    // Zdiv: iterative restoring divider, one quotient bit per cycle (32 cycles plus one to start), instead of four combinational dividers.
    // The instruction stays in place until done; a divide by zero is answered at once (x div 0, selected in the result mux).
    wire        is_div  = (op == 6'h00) && (fn4 >= 4'd10) && (fn4 <= 4'd13);
    wire        div_sgn = (fn4 == 4'd11) || (fn4 == 4'd13);
    wire [31:0] div_d   = (x == 0) ? 32'd1 : x;
    reg         dbusy, dneg_q, dneg_r; reg [5:0] dcnt; reg [31:0] dq, dden; reg [31:0] drm;
    wire        div_ready = dbusy && dcnt == 6'd0;
    wire        div_stall = is_div && (x != 0) && !div_ready;
    wire [32:0] d_t   = {drm, dq[31]};
    wire        d_ge  = d_t >= {1'b0, dden};
    wire [31:0] div_q = dneg_q ? -dq : dq;
    wire [31:0] div_r = dneg_r ? -drm : drm;
    wire [31:0] s_q = div_q, s_r = div_r, u_q = div_q, u_r = div_r;
    wire        sdiv_ovf = (ra == 32'h8000_0000) && (x == 32'hFFFF_FFFF);
    wire [31:0] p_madd = rc + mmul;
    // four-way signed int8 dot product with accumulate
    wire signed [7:0] a0 = ra[7:0], a1 = ra[15:8], a2 = ra[23:16], a3 = ra[31:24];
    // Zp: four signed 8-bit lanes
    wire signed [7:0] pa0 = ra[7:0], pa1 = ra[15:8], pa2 = ra[23:16], pa3 = ra[31:24];
    wire signed [7:0] pb0 = rb[7:0], pb1 = rb[15:8], pb2 = rb[23:16], pb3 = rb[31:24];
    function [7:0] satadd8(input signed [7:0] x, input signed [7:0] y);
        reg signed [8:0] t; begin t = x + y; satadd8 = (t > 9'sd127) ? 8'h7F : (t < -9'sd128) ? 8'h80 : t[7:0]; end
    endfunction
    function [7:0] smax8(input signed [7:0] x, input signed [7:0] y); smax8 = (x > y) ? x : y; endfunction
    wire [31:0] zp_add = {pa3 + pb3, pa2 + pb2, pa1 + pb1, pa0 + pb0};
    wire [31:0] zp_sub = {pa3 - pb3, pa2 - pb2, pa1 - pb1, pa0 - pb0};
    wire [31:0] zp_sat = {satadd8(pa3, pb3), satadd8(pa2, pb2), satadd8(pa1, pb1), satadd8(pa0, pb0)};
    wire [31:0] zp_max = {smax8(pa3, pb3), smax8(pa2, pb2), smax8(pa1, pb1), smax8(pa0, pb0)};
    wire [31:0] zp_hsum = {{24{pa0[7]}}, pa0} + {{24{pa1[7]}}, pa1} + {{24{pa2[7]}}, pa2} + {{24{pa3[7]}}, pa3};
    wire signed [7:0] b0 = rb[7:0], b1 = rb[15:8], b2 = rb[23:16], b3 = rb[31:24];
    wire signed [31:0] dot01 = a0 * b0 + a1 * b1, dot23 = a2 * b2 + a3 * b3;
    wire [31:0] p_sdot = rc + m_p0 + m_p1;

    // unary bit operations
    reg [31:0] clz_v, ctz_v, pop_v;
    integer i;
    always @* begin
        clz_v = 32; ctz_v = 32; pop_v = 0;
        for (i = 0; i < 32; i = i + 1) begin
            if (ra[i]) clz_v = 31 - i;                      // last assignment wins: highest set bit
            pop_v = pop_v + {31'b0, ra[i]};
        end
        for (i = 31; i >= 0; i = i - 1) if (ra[i]) ctz_v = i; // lowest set bit
    end
    // bitfield extract
    wire [4:0]  bf_lsb = inst[4:0];
    wire [4:0]  bf_wm1 = inst[9:5];
    wire [31:0] bf_sh  = ra >> bf_lsb;
    wire [31:0] bf_mask = (32'hFFFF_FFFF >> (5'd31 - bf_wm1));
    wire [31:0] bf_u   = bf_sh & bf_mask;
    wire [31:0] bf_s   = bf_u | ((bf_sh[bf_wm1]) ? ~bf_mask : 32'b0);

    // effective address
    wire [31:0] ea_imm = ra + simm;
    wire [31:0] ea_x   = ra + (rb << sh);
    wire is_ldx = (op == 6'h18), is_stx = (op == 6'h19), is_lwp = (op == 6'h1A), is_swp = (op == 6'h1B);
    wire is_ld = (op >= 6'h10 && op <= 6'h14);
    wire is_st = (op >= 6'h15 && op <= 6'h17);
    // Zmm: fields first = fd, base = fs1, last = fs2, write-back = inst[0]
    wire is_stm = (op == 6'h3A), is_ldm = (op == 6'h3B), is_mm = is_stm | is_ldm;
    wire        m_wb   = inst[0];
    wire [5:0]  m_n    = {1'b0, fs2} - {1'b0, fd} + 6'd1;
    wire [31:0] m_a0   = (m_wb && is_stm) ? ra - {24'b0, m_n, 2'b00} : ra;
    wire [31:0] m_base = mbusy ? mb : m_a0;
    wire [4:0]  m_reg  = fd + m_idx[4:0];
    wire        m_last = (m_idx + 6'd1 == m_n);
    wire        mm_bad = is_mm && ((fd > fs2) || (inst[10:1] != 10'b0) || (m_wb && fs1 >= fd && fs1 <= fs2) || (m_a0[1:0] != 2'b00));
    wire [31:0] m_addr = m_base + {24'b0, m_idx, 2'b00};
    wire is_amo = (op == 6'h1D);
    wire [31:0] ea = is_amo ? ra : is_mm ? m_addr : (is_ldx | is_stx) ? ea_x : (is_lwp | is_swp) ? ra : ea_imm;
    assign dmem_addr = ea;
    wire [1:0] lane = ea[1:0];
    wire [31:0] rsh = dmem_rdata >> {lane, 3'b000};
    reg [31:0] ld_v;
    always @* begin
        case (op)
            6'h11: ld_v = {{16{rsh[15]}}, rsh[15:0]};     // lh
            6'h12: ld_v = {16'b0, rsh[15:0]};             // lhu
            6'h13: ld_v = {{24{rsh[7]}}, rsh[7:0]};       // lb
            6'h14: ld_v = {24'b0, rsh[7:0]};              // lbu
            default: ld_v = dmem_rdata;                   // lw, lwx, lwp
        endcase
    end
    // Za: atomic word operations. dmem_rdata is the old word; the store of the new word happens in the same cycle (one retirement)
    wire        amo_ok  = is_amo && (fn4 <= 4'd2) && (ra[1:0] == 2'b00);
    wire        cas_hit = (dmem_rdata == rd_v);
    wire [31:0] amo_new = (fn4 == 4'd1) ? dmem_rdata + rb : rb;                   // amoadd : cas / amoswap
    wire        amo_st  = amo_ok && (fn4 != 4'd0 || cas_hit);
    wire do_store = is_st | is_stx | is_swp | (is_stm & !mm_bad) | amo_st;
    wire [3:0] strobe_base = (op == 6'h17) ? 4'b0001 : (op == 6'h16) ? 4'b0011 : 4'b1111;   // sb, sh, word
    assign dmem_we = (do_store && !halted && !rst) ? (strobe_base << lane) : 4'b0000;
    wire [31:0] m_st_v = (m_reg == 0) ? 32'b0 : rf[m_reg];
    assign dmem_wdata = (is_amo ? amo_new : is_mm ? m_st_v : rd_v) << {lane, 3'b000};

    // main result mux
    reg [31:0] wr; reg wr_en; reg illegal;
    always @* begin
        wr = 32'b0; wr_en = 1'b0; illegal = 1'b0;
        case (op)
            6'h00: begin wr_en = 1;
                case (fn4)
                    4'd0: wr = ra + x;         4'd1: wr = ra - x;
                    4'd2: wr = ra & x;         4'd3: wr = ra | x;
                    4'd4: wr = ra ^ x;         4'd5: wr = ra & ~x;
                    4'd6: wr = ra | ~x;        4'd7: wr = {31'b0, sa < sx_};
                    4'd8: wr = {31'b0, ra < x}; 4'd9: wr = p_mul;
                    4'd10: wr = (x == 0) ? 32'b0 : u_q;                                      // udiv, x/0 = 0
                    4'd11: wr = (x == 0) ? 32'b0 : sdiv_ovf ? ra : s_q;                      // sdiv, INT_MIN/-1 = INT_MIN
                    4'd12: wr = (x == 0) ? ra : u_r;                                         // urem, x%0 = x
                    4'd13: wr = (x == 0) ? ra : sdiv_ovf ? 32'b0 : s_r;                      // srem, sign of the dividend
                    default: begin wr_en = 0; illegal = 1; end
                endcase end
            6'h01: begin wr_en = 1;
                case (inst[1:0])
                    2'd0: wr = ra << vn;  2'd1: wr = ra >> vn;
                    2'd2: wr = $signed(ra) >>> vn;
                    default: wr = rorv_w[31:0];
                endcase end
            6'h02: begin wr_en = 1;
                case (inst[5:0])
                    6'd0: wr = (rc != 0) ? ra : rb;   6'd1: wr = p_madd;   6'd2: wr = p_sdot;
                    default: begin wr_en = 0; illegal = 1; end
                endcase end
            6'h03: begin wr_en = 1;
                case (fn4)
                    4'd0: wr = clz_v;  4'd1: wr = ctz_v;  4'd2: wr = pop_v;
                    4'd3: wr = {ra[7:0], ra[15:8], ra[23:16], ra[31:24]};
                    4'd4: wr = {{24{ra[7]}}, ra[7:0]};  4'd5: wr = {{16{ra[15]}}, ra[15:0]};
                    default: begin wr_en = 0; illegal = 1; end
                endcase end
            6'h1C: begin wr_en = 1;
                case (fn4)
                    4'd0: wr = zp_add;  4'd1: wr = zp_sub;  4'd2: wr = zp_sat;  4'd3: wr = zp_max;  4'd8: wr = zp_hsum;
                    default: begin wr_en = 0; illegal = 1; end
                endcase end
            6'h1D: begin if (amo_ok) begin wr_en = 1; wr = dmem_rdata; end else illegal = 1; end
            6'h04: begin wr_en = 1; wr = bf_u; end
            6'h05: begin wr_en = 1; wr = bf_s; end
            6'h08: begin wr_en = 1; wr = ra + simm; end
            6'h09: begin wr_en = 1; wr = {31'b0, $signed(ra) < $signed(simm)}; end
            6'h0A: begin wr_en = 1; wr = {31'b0, ra < simm}; end
            6'h0B: begin wr_en = 1; wr = ra & zimm; end
            6'h0C: begin wr_en = 1; wr = ra | zimm; end
            6'h0D: begin wr_en = 1; wr = ra ^ zimm; end
            6'h0E: begin wr_en = 1; wr = {imm, 16'b0}; end
            6'h10, 6'h11, 6'h12, 6'h13, 6'h14, 6'h18, 6'h1A: begin wr_en = 1; wr = ld_v; end
            6'h15, 6'h16, 6'h17, 6'h19, 6'h1B: ;
            6'h3A, 6'h3B: begin if (mm_bad) illegal = 1; end   // stm, ldm: registers are written in the state update
            6'h20, 6'h21, 6'h22, 6'h23, 6'h24, 6'h25, 6'h26, 6'h27, 6'h28, 6'h2A, 6'h2C, 6'h2D, 6'h3F: ;
            6'h36: begin wr_en = 1; wr = csr_rd; end          // csrr
            6'h37, 6'h38, 6'h39, 6'h3C: ;                     // csrw, syscall, eret, wfi
            6'h30, 6'h31, 6'h32, 6'h33, 6'h34, 6'h35: ;
            6'h29: begin wr_en = 1; wr = pc + 4; end        // bl (written to r30 below)
            6'h2B: begin wr_en = 1; wr = pc + 4; end        // blr
            default: illegal = 1;
        endcase
    end
    wire is_priv_op = (op == 6'h36) || (op == 6'h37) || (op == 6'h39) || (op == 6'h3C);
    wire csr_bad    = (op == 6'h36 || op == 6'h37) && (imm[15:3] != 0 || imm[2:0] == 3'd7);
    wire priv_ill   = is_priv_op && (!c_status[2] || csr_bad);      // user mode or unknown register: illegal-instruction trap
    wire is_sysc    = (op == 6'h38);
    wire irq        = c_status[0] && (retired >= c_timecmp) && !lv0 && !lv1 && !mbusy;   // a multi-register instruction is not interrupted
    // wfi: wait (time keeps counting one per idle cycle) until the compare value is reached; then the timer interrupt is taken.
    reg slept;                                // the interrupt that ends a wfi returns to the instruction after it
    wire wfi_sleep  = (op == 6'h3C) && !priv_ill && c_status[0] && (c_timecmp != 32'hFFFF_FFFF) && (retired < c_timecmp) && !lv0 && !lv1 && !halted;
    assign sleep    = wfi_sleep;
    wire arch_trap  = irq || priv_ill || is_sysc;
    wire is_link = (op == 6'h29) || (op == 6'h2B);
    wire [4:0] waddr = is_link ? 5'd30 : fd;
    wire we_main = wr_en && (waddr != 0) && !halted && !rst && !arch_trap;
    // post-increment base update (lwp / swp)
    wire [31:0] base_new = ra + simm;
    wire we_base = (is_lwp | is_swp) && (fs1 != 0) && !halted && !rst;

    // ---------------------------------------------------------------- next pc and hardware loops
    wire eq  = (rd_v == ra), lt = ($signed(rd_v) < $signed(ra)), ltu = (rd_v < ra), z = (rd_v == 0);
    wire [31:0] boff = {{14{imm[15]}}, imm, 2'b00};
    wire [31:0] joff = {{4{inst[25]}}, inst[25:0], 2'b00};
    reg taken;
    always @* begin
        case (op)
            6'h20: taken = eq;   6'h21: taken = !eq;  6'h22: taken = lt;  6'h23: taken = !lt;
            6'h24: taken = ltu;  6'h25: taken = !ltu; 6'h26: taken = z;   6'h27: taken = !z;
            default: taken = 1'b0;
        endcase
    end
    // Zbi: compare with an 8-bit immediate and branch (op 0x30..0x35), imm = inst[20:13], offset = inst[12:0] words
    wire is_bi = (op >= 6'h30 && op <= 6'h35);
    wire [31:0] bimm_s = {{24{inst[20]}}, inst[20:13]};
    wire [31:0] bimm_u = {24'b0, inst[20:13]};
    wire [31:0] bioff  = {{17{inst[12]}}, inst[12:0], 2'b00};
    reg bi_taken;
    always @* begin
        case (op)
            6'h30: bi_taken = (rd_v == bimm_s);
            6'h31: bi_taken = (rd_v != bimm_s);
            6'h32: bi_taken = ($signed(rd_v) < $signed(bimm_s));
            6'h33: bi_taken = !($signed(rd_v) < $signed(bimm_s));
            6'h34: bi_taken = (rd_v < bimm_u);
            6'h35: bi_taken = !(rd_v < bimm_u);
            default: bi_taken = 1'b0;
        endcase
    end
    wire is_loop = (op == 6'h2C) || (op == 6'h2D);
    wire is_cbr  = (op >= 6'h20 && op <= 6'h27);

    reg [31:0] csr_rd;
    always @* begin
        case (imm[2:0])
            3'd0: csr_rd = {28'b0, c_status};  3'd1: csr_rd = c_cause;  3'd2: csr_rd = c_epc;  3'd3: csr_rd = c_tvec;
            3'd4: csr_rd = c_scratch;          3'd5: csr_rd = retired;  default: csr_rd = c_timecmp;
        endcase
    end
    reg [31:0] nxt;
    always @* begin
        nxt = pc + 4;
        if (priv_ill) nxt = c_tvec;
        else if (is_sysc) nxt = c_tvec;
        else if (op == 6'h39) nxt = c_epc;
        if (is_cbr && taken) nxt = pc + boff;
        else if (is_bi && bi_taken) nxt = pc + bioff;
        else if (op == 6'h28 || op == 6'h29) nxt = pc + joff;
        else if (op == 6'h2A || op == 6'h2B) nxt = ra;
        else if (is_loop && rd_v == 0) nxt = pc + boff;
    end

    reg        lv0, lv1;                          // loop slots: valid, count, body start, end (exclusive)
    reg [31:0] lc0, lc1, ls0, ls1, le0, le1;
    reg        n_lv0, n_lv1; reg [31:0] n_lc0, n_lc1, n_ls0, n_ls1, n_le0, n_le1, nxt2; reg jumped;
    always @* begin
        n_lv0 = lv0; n_lv1 = lv1; n_lc0 = lc0; n_lc1 = lc1; n_ls0 = ls0; n_ls1 = ls1; n_le0 = le0; n_le1 = le1;
        nxt2 = nxt; jumped = 1'b0;
        if (is_loop && rd_v != 0) begin               // arm a slot; the count register itself is not changed
            if (op == 6'h2C) begin n_lv0 = 1; n_lc0 = rd_v; n_ls0 = pc + 4; n_le0 = pc + boff; end
            else             begin n_lv1 = 1; n_lc1 = rd_v; n_ls1 = pc + 4; n_le1 = pc + boff; end
        end
        // innermost loop (slot 1) first; a loop-back costs no instruction
        if (n_lv1 && nxt2 == n_le1) begin
            if (n_lc1 > 1) begin n_lc1 = n_lc1 - 1; nxt2 = n_ls1; jumped = 1'b1; end
            else n_lv1 = 1'b0;
        end
        if (!jumped && n_lv0 && nxt2 == n_le0) begin
            if (n_lc0 > 1) begin n_lc0 = n_lc0 - 1; nxt2 = n_ls0; jumped = 1'b1; end
            else n_lv0 = 1'b0;
        end
    end

    // ---------------------------------------------------------------- state update
    always @(posedge clk) begin
        if (rst) begin
            mbusy <= 0; m_idx <= 0; mb <= 0; dbusy <= 0; dcnt <= 0; mdone <= 0; slept <= 0;
            pc <= RESET_PC; halted <= 0; trap <= 0; retired <= 0; loopbacks <= 0;
            lv0 <= 0; lv1 <= 0; lc0 <= 0; lc1 <= 0; ls0 <= 0; ls1 <= 0; le0 <= 0; le1 <= 0;
            c_status <= 4'b0100; c_cause <= 0; c_epc <= 0; c_tvec <= 0; c_scratch <= 0; c_timecmp <= 32'hFFFF_FFFF;
        end else if (!halted && irq) begin
            dbusy <= 0; mdone <= 0;
            c_epc <= slept ? pc + 4 : pc; slept <= 0; c_cause <= 32'h8000_0001; c_status <= {c_status[2], 1'b1, c_status[0], 1'b0} | 4'b0100;   // PK=K, K=1, PIE=IE, IE=0
            pc <= c_tvec;
        end else if (!halted && is_mm && !mm_bad && !m_last) begin   // middle of ldm/stm: move one word, stay on this instruction
            mbusy <= 1; mb <= m_base; m_idx <= m_idx + 6'd1;
            if (is_ldm && m_reg != 0) rf[m_reg] <= dmem_rdata;
        end else if (!halted && wfi_sleep) begin                      // asleep: no instruction, only the time counter runs
            retired <= retired + 1; slept <= 1;
        end else if (!halted && mul_stall) begin                     // multiply class, first cycle: register the partial products
            mdone <= 1;
            if (op == 6'h02 && inst[5:0] == 6'd2) begin m_p0 <= dot01; m_p1 <= dot23; end
            else begin m_p0 <= mlo; m_p1 <= mhi; end
        end else if (!halted && div_stall) begin                     // iterative divide in progress: stay on this instruction
            if (!dbusy) begin
                dbusy <= 1; dcnt <= 6'd32; drm <= 0;
                dq <= (div_sgn && ra[31]) ? -ra : ra; dden <= (div_sgn && div_d[31]) ? -div_d : div_d;
                dneg_q <= div_sgn && (ra[31] ^ div_d[31]); dneg_r <= div_sgn && ra[31];
            end else begin
                drm <= d_ge ? d_t[31:0] - dden : d_t[31:0]; dq <= {dq[30:0], d_ge}; dcnt <= dcnt - 6'd1;
            end
        end else if (!halted) begin
            mbusy <= 0; m_idx <= 0; dbusy <= 0; mdone <= 0;
            if (is_mm && !mm_bad) begin
                if (is_ldm && m_reg != 0) rf[m_reg] <= dmem_rdata;
                if (m_wb && fs1 != 0) rf[fs1] <= is_stm ? m_base : m_base + {24'b0, m_n, 2'b00};
            end
            if (we_base) rf[fs1] <= base_new;
            if (we_main) rf[waddr] <= wr;               // later write wins; lwp requires rd != base, so no overlap
            pc <= nxt2;
            if (priv_ill) begin c_epc <= pc; c_cause <= 32'd2; c_status <= {c_status[2], 1'b1, c_status[0], 1'b0} | 4'b0100; end
            else if (is_sysc) begin c_epc <= pc + 4; c_cause <= 32'd1; c_status <= {c_status[2], 1'b1, c_status[0], 1'b0} | 4'b0100; end
            else if (op == 6'h39) c_status <= {1'b0, c_status[3], 1'b1, c_status[1]};        // K=PK, PK=0, PIE=1, IE=PIE
            else if (op == 6'h37) case (imm[2:0])
                3'd0: c_status <= ra[3:0];  3'd1: c_cause <= ra;  3'd2: c_epc <= ra;  3'd3: c_tvec <= ra;
                3'd4: c_scratch <= ra;      3'd6: c_timecmp <= ra;  default: ;
            endcase
            retired <= retired + 1;
            if (jumped) loopbacks <= loopbacks + 1;
            lv0 <= n_lv0; lv1 <= n_lv1; lc0 <= n_lc0; lc1 <= n_lc1; ls0 <= n_ls0; ls1 <= n_ls1; le0 <= n_le0; le1 <= n_le1;
            if (op == 6'h3F) halted <= 1;
            if (illegal) begin trap <= 1; halted <= 1; end
        end
    end
endmodule
