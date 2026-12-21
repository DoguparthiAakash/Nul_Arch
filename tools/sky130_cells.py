"""Logic functions of the SKY130 HD cells used in prototype/synth_nulmini_8.v, written from the cell names and data-sheet conventions
(Verilog expressions; ~ is NOT). Single source for the browser gate-level viewer and for tools/check_cell_models.py, which proves
the table against the RTL by formal equivalence (so a wrong entry cannot go unnoticed in a cell the netlist uses)."""
# type: (inputs in order, output pin, expression)
CELLS = {
 "clkinv_1": (["A"], "Y", "~A"), "inv_1": (["A"], "Y", "~A"),
 "nor2_1": (["A", "B"], "Y", "~(A|B)"), "nand2_1": (["A", "B"], "Y", "~(A&B)"), "xnor2_1": (["A", "B"], "Y", "~(A^B)"), "xor2_1": (["A", "B"], "X", "A^B"),
 "and2_0": (["A", "B"], "X", "A&B"), "or2_0": (["A", "B"], "X", "A|B"),
 "nand2b_1": (["A_N", "B"], "Y", "~(~A_N&B)"), "nor2b_1": (["A", "B_N"], "Y", "~(A|~B_N)"),
 "nor3_1": (["A", "B", "C"], "Y", "~(A|B|C)"), "nand3_1": (["A", "B", "C"], "Y", "~(A&B&C)"), "and3_1": (["A", "B", "C"], "X", "A&B&C"), "or3_1": (["A", "B", "C"], "X", "A|B|C"),
 "nor3b_1": (["A", "B", "C_N"], "Y", "~(A|B|~C_N)"), "nand3b_1": (["A_N", "B", "C"], "Y", "~(~A_N&B&C)"), "and3b_1": (["A_N", "B", "C"], "X", "~A_N&B&C"),
 "nor4_1": (["A", "B", "C", "D"], "Y", "~(A|B|C|D)"), "nand4_1": (["A", "B", "C", "D"], "Y", "~(A&B&C&D)"), "nor4b_1": (["A", "B", "C", "D_N"], "Y", "~(A|B|C|~D_N)"),
 "nand4bb_1": (["A_N", "B_N", "C", "D"], "Y", "~(~A_N&~B_N&C&D)"),
 "a21oi_1": (["A1", "A2", "B1"], "Y", "~((A1&A2)|B1)"), "a21o_1": (["A1", "A2", "B1"], "X", "(A1&A2)|B1"), "a21boi_0": (["A1", "A2", "B1_N"], "Y", "~((A1&A2)|~B1_N)"),
 "o21ai_0": (["A1", "A2", "B1"], "Y", "~((A1|A2)&B1)"), "o21a_1": (["A1", "A2", "B1"], "X", "(A1|A2)&B1"),
 "o21ba_1": (["A1", "A2", "B1_N"], "X", "(A1|A2)&~B1_N"), "o21bai_1": (["A1", "A2", "B1_N"], "Y", "~((A1|A2)&~B1_N)"),
 "a22o_1": (["A1", "A2", "B1", "B2"], "X", "(A1&A2)|(B1&B2)"), "a22oi_1": (["A1", "A2", "B1", "B2"], "Y", "~((A1&A2)|(B1&B2))"),
 "o22ai_1": (["A1", "A2", "B1", "B2"], "Y", "~((A1|A2)&(B1|B2))"), "o22a_1": (["A1", "A2", "B1", "B2"], "X", "(A1|A2)&(B1|B2)"),
 "o211ai_1": (["A1", "A2", "B1", "C1"], "Y", "~((A1|A2)&B1&C1)"), "a211oi_1": (["A1", "A2", "B1", "C1"], "Y", "~((A1&A2)|B1|C1)"),
 "a31oi_1": (["A1", "A2", "A3", "B1"], "Y", "~((A1&A2&A3)|B1)"), "o31a_1": (["A1", "A2", "A3", "B1"], "X", "(A1|A2|A3)&B1"), "o31ai_1": (["A1", "A2", "A3", "B1"], "Y", "~((A1|A2|A3)&B1)"),
 "o311a_1": (["A1", "A2", "A3", "B1", "C1"], "X", "(A1|A2|A3)&B1&C1"), "a221oi_1": (["A1", "A2", "B1", "B2", "C1"], "Y", "~((A1&A2)|(B1&B2)|C1)"),
 "o32a_1": (["A1", "A2", "A3", "B1", "B2"], "X", "(A1|A2|A3)&(B1|B2)"), "a32oi_1": (["A1", "A2", "A3", "B1", "B2"], "Y", "~((A1&A2&A3)|(B1&B2))"), "a32o_1": (["A1", "A2", "A3", "B1", "B2"], "X", "(A1&A2&A3)|(B1&B2)"),
 "a2111oi_0": (["A1", "A2", "B1", "C1", "D1"], "Y", "~((A1&A2)|B1|C1|D1)"),
 "mux2_1": (["A0", "A1", "S"], "X", "S?A1:A0"), "mux2i_1": (["A0", "A1", "S"], "Y", "~(S?A1:A0)"), "mux4_2": (["A0", "A1", "A2", "A3", "S0", "S1"], "X", "S1?(S0?A3:A2):(S0?A1:A0)"),
 "maj3_1": (["A", "B", "C"], "X", "(A&B)|(A&C)|(B&C)"),
}
FLOPS = {"dfxtp_1": (["D"], "Q"), "edfxtp_1": (["D", "DE"], "Q")}   # positive-edge D flip-flops; edfxtp holds when DE is 0
PREFIX = "sky130_fd_sc_hd__"
def verilog_library():
    out = []
    for t, (ins, o, e) in CELLS.items():
        out.append(f"module {PREFIX}{t}({', '.join(ins)}, {o}); input {', '.join(ins)}; output {o}; assign {o} = {e}; endmodule")
    out.append(f"module {PREFIX}dfxtp_1(CLK, D, Q); input CLK, D; output reg Q; always @(posedge CLK) Q <= D; endmodule")
    out.append(f"module {PREFIX}edfxtp_1(CLK, D, DE, Q); input CLK, D, DE; output reg Q; always @(posedge CLK) if (DE) Q <= D; endmodule")
    return "\n".join(out) + "\n"
def js_expr(e):
    return "(" + e.replace("~", "!") + ")|0"
