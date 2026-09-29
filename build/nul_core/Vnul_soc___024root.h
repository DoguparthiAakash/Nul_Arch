// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design internal header
// See Vnul_soc.h for the primary calling header

#ifndef VERILATED_VNUL_SOC___024ROOT_H_
#define VERILATED_VNUL_SOC___024ROOT_H_  // guard

#include "verilated.h"


class Vnul_soc__Syms;

class alignas(VL_CACHE_LINE_BYTES) Vnul_soc___024root final : public VerilatedModule {
  public:

    // DESIGN SPECIFIC STATE
    // Anonymous structures to workaround compiler member-count bugs
    struct {
        VL_IN8(clk,0,0);
        VL_IN8(rst_n,0,0);
        VL_IN8(loader_we_i,0,0);
        VL_IN8(imem_wait_cycles_i,7,0);
        VL_IN8(dmem_wait_cycles_i,7,0);
        VL_OUT8(halted_o,0,0);
        VL_OUT8(illegal_instr_o,0,0);
        VL_OUT8(commit_valid_o,0,0);
        VL_OUT8(commit_reg_write_o,0,0);
        VL_OUT8(commit_rd_o,4,0);
        VL_OUT8(commit_mem_valid_o,0,0);
        VL_OUT8(commit_mem_write_o,0,0);
        VL_OUT8(commit_mem_be_o,3,0);
        CData/*0:0*/ nul_soc__DOT__imem_ready;
        CData/*0:0*/ nul_soc__DOT__dmem_ready;
        CData/*0:0*/ nul_soc__DOT__imem_waiting;
        CData/*7:0*/ nul_soc__DOT__imem_wait_left;
        CData/*0:0*/ nul_soc__DOT__dmem_waiting;
        CData/*7:0*/ nul_soc__DOT__dmem_wait_left;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core_imem_req;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core_dmem_req;
        CData/*3:0*/ nul_soc__DOT__core_top__DOT__core_dmem_be;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__predict_taken;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken;
        CData/*4:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd;
        CData/*4:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr;
        CData/*4:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr;
        CData/*3:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op;
        CData/*2:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken;
        CData/*4:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
        CData/*2:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken;
        CData/*4:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid;
    };
    struct {
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write;
        CData/*3:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__pc_branch;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__is_stalling;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__reg_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_write;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_read;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_src;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__branch;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__link;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__jalr;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ebreak;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal;
        CData/*3:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_op;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2;
        CData/*1:0*/ nul_soc__DOT__core_top__DOT__core__DOT__forward_a;
        CData/*1:0*/ nul_soc__DOT__core_top__DOT__core__DOT__forward_b;
        CData/*7:0*/ nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte;
        CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit;
        CData/*0:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen;
        CData/*4:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr;
        CData/*4:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr;
        CData/*0:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write;
        CData/*0:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid;
        CData/*4:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__ram__v0;
        CData/*7:0*/ __VdlyVal__nul_soc__DOT__ram__v1;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__ram__v1;
        CData/*7:0*/ __VdlyVal__nul_soc__DOT__ram__v2;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__ram__v2;
        CData/*7:0*/ __VdlyVal__nul_soc__DOT__ram__v3;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__ram__v3;
        CData/*7:0*/ __VdlyVal__nul_soc__DOT__ram__v4;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__ram__v4;
        CData/*4:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0;
        CData/*0:0*/ __VdlySet__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0;
        CData/*0:0*/ __VstlFirstIteration;
        CData/*0:0*/ __VicoFirstIteration;
        CData/*0:0*/ __Vtrigprevexpr___TOP__clk__0;
        CData/*0:0*/ __Vtrigprevexpr___TOP__rst_n__0;
        CData/*0:0*/ __VactContinue;
        SData/*15:0*/ nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half;
        SData/*10:0*/ __VdlyDim0__nul_soc__DOT__ram__v0;
        SData/*10:0*/ __VdlyDim0__nul_soc__DOT__ram__v1;
        SData/*10:0*/ __VdlyDim0__nul_soc__DOT__ram__v2;
        SData/*10:0*/ __VdlyDim0__nul_soc__DOT__ram__v3;
        SData/*10:0*/ __VdlyDim0__nul_soc__DOT__ram__v4;
        VL_IN(loader_addr_i,31,0);
        VL_IN(loader_data_i,31,0);
        VL_OUT(tohost_o,31,0);
        VL_OUT(commit_pc_o,31,0);
        VL_OUT(commit_instr_o,31,0);
        VL_OUT(commit_rd_val_o,31,0);
        VL_OUT(commit_mem_addr_o,31,0);
        VL_OUT(commit_mem_data_o,31,0);
        VL_OUT(load_use_stall_count_o,31,0);
        IData/*31:0*/ nul_soc__DOT__tohost;
        IData/*31:0*/ nul_soc__DOT__dmem_rdata;
        IData/*31:0*/ nul_soc__DOT__word_index;
    };
    struct {
        IData/*31:0*/ nul_soc__DOT__init_index;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core_dmem_wdata;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__predict_target;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__pc;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__pc_next;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__imm;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__alu_res;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__unnamedblk1__DOT__k;
        IData/*31:0*/ nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index;
        IData/*31:0*/ __Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
        IData/*31:0*/ __VdlyVal__nul_soc__DOT__ram__v0;
        IData/*31:0*/ __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0;
        IData/*31:0*/ __VactIterCount;
        VlUnpacked<IData/*31:0*/, 2048> nul_soc__DOT__ram;
        VlUnpacked<IData/*31:0*/, 32> nul_soc__DOT__core_top__DOT__core__DOT__reg_file;
        VlUnpacked<CData/*1:0*/, 256> nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht;
        VlUnpacked<IData/*31:0*/, 256> nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb;
        VlUnpacked<IData/*31:0*/, 256> nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags;
        VlUnpacked<CData/*0:0*/, 6> __Vm_traceActivity;
    };
    VlNBACommitQueue<VlUnpacked<CData/*1:0*/, 256>, false, CData/*1:0*/, 1> __VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht;
    VlNBACommitQueue<VlUnpacked<IData/*31:0*/, 256>, false, IData/*31:0*/, 1> __VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb;
    VlNBACommitQueue<VlUnpacked<IData/*31:0*/, 256>, false, IData/*31:0*/, 1> __VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags;
    VlTriggerVec<1> __VstlTriggered;
    VlTriggerVec<1> __VicoTriggered;
    VlTriggerVec<2> __VactTriggered;
    VlTriggerVec<2> __VnbaTriggered;

    // INTERNAL VARIABLES
    Vnul_soc__Syms* const vlSymsp;

    // CONSTRUCTORS
    Vnul_soc___024root(Vnul_soc__Syms* symsp, const char* v__name);
    ~Vnul_soc___024root();
    VL_UNCOPYABLE(Vnul_soc___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
