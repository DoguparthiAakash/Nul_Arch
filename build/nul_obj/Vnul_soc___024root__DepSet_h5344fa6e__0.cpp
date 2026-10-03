// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vnul_soc.h for the primary calling header

#include "Vnul_soc__pch.h"
#include "Vnul_soc___024root.h"

void Vnul_soc___024root___eval_act(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

void Vnul_soc___024root___nba_sequent__TOP__0(Vnul_soc___024root* vlSelf);

void Vnul_soc___024root___eval_nba(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((3ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_sequent__TOP__0(vlSelf);
        vlSelfRef.__Vm_traceActivity[1U] = 1U;
    }
}

VL_INLINE_OPT void Vnul_soc___024root___nba_sequent__TOP__0(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_sequent__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__Vfuncout = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__base_pc;
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__base_pc = 0;
    IData/*23:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__displacement_words;
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__displacement_words = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__Vfuncout = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__base_pc;
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__base_pc = 0;
    IData/*19:0*/ __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__displacement_words;
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__displacement_words = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__Vfuncout = 0;
    CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__Vfuncout = 0;
    CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__size;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__size = 0;
    CData/*0:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__sign_extend;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__sign_extend = 0;
    IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_instr = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_instr = 0;
    CData/*0:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_we;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_we = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_data = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_data = 0;
    CData/*3:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_mask;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_mask = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__Vfuncout = 0;
    CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__size;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__size = 0;
    CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__byte_offset;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__byte_offset = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_instr = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_addr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_addr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_data;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_data = 0;
    CData/*3:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_mask;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_mask = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__Vfuncout = 0;
    CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__size;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__size = 0;
    CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__byte_offset;
    __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__byte_offset = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_instr = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd_val = 0;
    CData/*0:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__Vfuncout = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition;
    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition = 0;
    CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags;
    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_instr = 0;
    CData/*0:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_we;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_we = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_instr = 0;
    CData/*0:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_we;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_we = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_instr = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_instr = 0;
    CData/*2:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd_val;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd_val = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_instr = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_pc;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_pc = 0;
    IData/*31:0*/ __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_instr;
    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_instr = 0;
    CData/*2:0*/ __Vdly__nul_soc__DOT__cycle_count;
    __Vdly__nul_soc__DOT__cycle_count = 0;
    CData/*2:0*/ __Vdly__nul_soc__DOT__core__DOT__state;
    __Vdly__nul_soc__DOT__core__DOT__state = 0;
    IData/*31:0*/ __Vdly__nul_soc__DOT__core__DOT__pc;
    __Vdly__nul_soc__DOT__core__DOT__pc = 0;
    IData/*31:0*/ __Vdly__nul_soc__DOT__core__DOT__pending_store_value;
    __Vdly__nul_soc__DOT__core__DOT__pending_store_value = 0;
    CData/*3:0*/ __Vdly__nul_soc__DOT__core__DOT__flags;
    __Vdly__nul_soc__DOT__core__DOT__flags = 0;
    CData/*7:0*/ __VdlyVal__nul_soc__DOT__data_mem__v0;
    __VdlyVal__nul_soc__DOT__data_mem__v0 = 0;
    SData/*11:0*/ __VdlyDim0__nul_soc__DOT__data_mem__v0;
    __VdlyDim0__nul_soc__DOT__data_mem__v0 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__data_mem__v0;
    __VdlySet__nul_soc__DOT__data_mem__v0 = 0;
    CData/*7:0*/ __VdlyVal__nul_soc__DOT__data_mem__v1;
    __VdlyVal__nul_soc__DOT__data_mem__v1 = 0;
    SData/*11:0*/ __VdlyDim0__nul_soc__DOT__data_mem__v1;
    __VdlyDim0__nul_soc__DOT__data_mem__v1 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__data_mem__v1;
    __VdlySet__nul_soc__DOT__data_mem__v1 = 0;
    CData/*7:0*/ __VdlyVal__nul_soc__DOT__data_mem__v2;
    __VdlyVal__nul_soc__DOT__data_mem__v2 = 0;
    SData/*11:0*/ __VdlyDim0__nul_soc__DOT__data_mem__v2;
    __VdlyDim0__nul_soc__DOT__data_mem__v2 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__data_mem__v2;
    __VdlySet__nul_soc__DOT__data_mem__v2 = 0;
    CData/*7:0*/ __VdlyVal__nul_soc__DOT__data_mem__v3;
    __VdlyVal__nul_soc__DOT__data_mem__v3 = 0;
    SData/*11:0*/ __VdlyDim0__nul_soc__DOT__data_mem__v3;
    __VdlyDim0__nul_soc__DOT__data_mem__v3 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__data_mem__v3;
    __VdlySet__nul_soc__DOT__data_mem__v3 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v0;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v0 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v0;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v0 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v0;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v0 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v1;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v1 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v2;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v2 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v2;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v2 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v3;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v3 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v3;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v3 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v4;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v4 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v4;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v4 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v5;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v5 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v5;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v5 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v5;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v5 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v6;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v6 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v6;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v6 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v6;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v6 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v7;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v7 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v7;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v7 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v7;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v7 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v8;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v8 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v8;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v8 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v8;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v8 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v9;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v9 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v9;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v9 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v9;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v9 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v10;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v10 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v10;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v10 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v10;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v10 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core__DOT__regs__v11;
    __VdlyVal__nul_soc__DOT__core__DOT__regs__v11 = 0;
    CData/*2:0*/ __VdlyDim0__nul_soc__DOT__core__DOT__regs__v11;
    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v11 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v11;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v11 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v12;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v12 = 0;
    CData/*0:0*/ __VdlySet__nul_soc__DOT__core__DOT__regs__v13;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v13 = 0;
    // Body
    __Vdly__nul_soc__DOT__cycle_count = vlSelfRef.nul_soc__DOT__cycle_count;
    __VdlySet__nul_soc__DOT__data_mem__v0 = 0U;
    __VdlySet__nul_soc__DOT__data_mem__v1 = 0U;
    __VdlySet__nul_soc__DOT__data_mem__v2 = 0U;
    __VdlySet__nul_soc__DOT__data_mem__v3 = 0U;
    __Vdly__nul_soc__DOT__core__DOT__flags = vlSelfRef.nul_soc__DOT__core__DOT__flags;
    __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
        = vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value;
    __Vdly__nul_soc__DOT__core__DOT__pc = vlSelfRef.nul_soc__DOT__core__DOT__pc;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v0 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v2 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v3 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v4 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v5 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v6 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v7 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v8 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v9 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v10 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v11 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v12 = 0U;
    __VdlySet__nul_soc__DOT__core__DOT__regs__v13 = 0U;
    __Vdly__nul_soc__DOT__core__DOT__state = vlSelfRef.nul_soc__DOT__core__DOT__state;
    if (vlSelfRef.rst_n) {
        if ((((IData)(vlSelfRef.nul_soc__DOT__dmem_valid) 
              & (2U != (IData)(vlSelfRef.nul_soc__DOT__cycle_count))) 
             & (IData)(vlSelfRef.nul_soc__DOT__dmem_write))) {
            if ((0U == (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                        >> 0xeU))) {
                vlSelfRef.nul_soc__DOT__write_i = 4U;
                if ((1U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    __VdlyVal__nul_soc__DOT__data_mem__v0 
                        = (0xffU & vlSelfRef.nul_soc__DOT__dmem_wdata);
                    __VdlyDim0__nul_soc__DOT__data_mem__v0 
                        = (0xfffU & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                     >> 2U));
                    __VdlySet__nul_soc__DOT__data_mem__v0 = 1U;
                }
                if ((2U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    __VdlyVal__nul_soc__DOT__data_mem__v1 
                        = (0xffU & (vlSelfRef.nul_soc__DOT__dmem_wdata 
                                    >> 8U));
                    __VdlyDim0__nul_soc__DOT__data_mem__v1 
                        = (0xfffU & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                     >> 2U));
                    __VdlySet__nul_soc__DOT__data_mem__v1 = 1U;
                }
                if ((4U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    __VdlyVal__nul_soc__DOT__data_mem__v2 
                        = (0xffU & (vlSelfRef.nul_soc__DOT__dmem_wdata 
                                    >> 0x10U));
                    __VdlyDim0__nul_soc__DOT__data_mem__v2 
                        = (0xfffU & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                     >> 2U));
                    __VdlySet__nul_soc__DOT__data_mem__v2 = 1U;
                }
                if ((8U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    __VdlyVal__nul_soc__DOT__data_mem__v3 
                        = (vlSelfRef.nul_soc__DOT__dmem_wdata 
                           >> 0x18U);
                    __VdlyDim0__nul_soc__DOT__data_mem__v3 
                        = (0xfffU & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                     >> 2U));
                    __VdlySet__nul_soc__DOT__data_mem__v3 = 1U;
                }
            }
            if ((0x100U == (0xfffffffcU & vlSelfRef.nul_soc__DOT__core__DOT__pending_addr))) {
                vlSelfRef.nul_soc__DOT__write_i = 4U;
                if ((1U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    vlSelfRef.tohost = ((0xffffff00U 
                                         & vlSelfRef.tohost) 
                                        | (0xffU & vlSelfRef.nul_soc__DOT__dmem_wdata));
                }
                if ((2U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    vlSelfRef.tohost = ((0xffff00ffU 
                                         & vlSelfRef.tohost) 
                                        | (0xff00U 
                                           & vlSelfRef.nul_soc__DOT__dmem_wdata));
                }
                if ((4U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    vlSelfRef.tohost = ((0xff00ffffU 
                                         & vlSelfRef.tohost) 
                                        | (0xff0000U 
                                           & vlSelfRef.nul_soc__DOT__dmem_wdata));
                }
                if ((8U & (IData)(vlSelfRef.nul_soc__DOT__dmem_byte_en))) {
                    vlSelfRef.tohost = ((0xffffffU 
                                         & vlSelfRef.tohost) 
                                        | (0xff000000U 
                                           & vlSelfRef.nul_soc__DOT__dmem_wdata));
                }
            }
        }
        __Vdly__nul_soc__DOT__cycle_count = (7U & ((IData)(1U) 
                                                   + (IData)(vlSelfRef.nul_soc__DOT__cycle_count)));
    } else {
        __Vdly__nul_soc__DOT__cycle_count = 0U;
        vlSelfRef.tohost = 0U;
    }
    if (vlSelfRef.rst_n) {
        vlSelfRef.retire_valid = 0U;
        vlSelfRef.retire_rd_we = 0U;
        vlSelfRef.retire_mem_valid = 0U;
        vlSelfRef.retire_mem_write = 0U;
        if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
            if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
                vlSelfRef.illegal_instr = 1U;
                vlSelfRef.halted = 1U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((2U != (IData)(vlSelfRef.nul_soc__DOT__cycle_count))) {
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_data 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rmw_result;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_addr 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_instr 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_pc 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                vlSelfRef.retire_valid = 1U;
                vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_pc;
                vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_instr;
                vlSelfRef.retire_rd_we = 0U;
                vlSelfRef.retire_rd = 0U;
                vlSelfRef.retire_rd_val = 0U;
                vlSelfRef.retire_mem_valid = 1U;
                vlSelfRef.retire_mem_write = 1U;
                vlSelfRef.retire_mem_addr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_addr;
                vlSelfRef.retire_mem_data = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__13__trace_mem_data;
                vlSelfRef.retire_mem_mask = 0xfU;
                __Vdly__nul_soc__DOT__core__DOT__state = 0U;
            }
        } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
            if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
                if ((2U != (IData)(vlSelfRef.nul_soc__DOT__cycle_count))) {
                    if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                        if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                            if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_data 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_addr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd_val 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_instr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_pc 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                                __VdlyVal__nul_soc__DOT__core__DOT__regs__v0 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                                __VdlyDim0__nul_soc__DOT__core__DOT__regs__v0 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                                __VdlySet__nul_soc__DOT__core__DOT__regs__v0 = 1U;
                                __VdlyVal__nul_soc__DOT__core__DOT__regs__v1 
                                    = ((IData)(4U) 
                                       + vlSelfRef.nul_soc__DOT__core__DOT__regs
                                       [7U]);
                                vlSelfRef.retire_valid = 1U;
                                vlSelfRef.retire_pc 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_pc;
                                vlSelfRef.retire_instr 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_instr;
                                vlSelfRef.retire_rd_we = 1U;
                                vlSelfRef.retire_rd 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd;
                                vlSelfRef.retire_rd_val 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_rd_val;
                                vlSelfRef.retire_mem_valid = 1U;
                                vlSelfRef.retire_mem_write = 0U;
                                vlSelfRef.retire_mem_addr 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_addr;
                                vlSelfRef.retire_mem_data 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__14__trace_mem_data;
                                vlSelfRef.retire_mem_mask = 0xfU;
                                __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                            } else {
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_data 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_addr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_instr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_pc 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                                __VdlyVal__nul_soc__DOT__core__DOT__regs__v2 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                                __VdlySet__nul_soc__DOT__core__DOT__regs__v2 = 1U;
                                vlSelfRef.retire_valid = 1U;
                                vlSelfRef.retire_pc 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_pc;
                                vlSelfRef.retire_instr 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_instr;
                                vlSelfRef.retire_rd_we = 0U;
                                vlSelfRef.retire_rd = 0U;
                                vlSelfRef.retire_rd_val = 0U;
                                vlSelfRef.retire_mem_valid = 1U;
                                vlSelfRef.retire_mem_write = 1U;
                                vlSelfRef.retire_mem_addr 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_addr;
                                vlSelfRef.retire_mem_data 
                                    = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__15__trace_mem_data;
                                vlSelfRef.retire_mem_mask = 0xfU;
                                __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                            }
                        } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_data 
                                = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                            __VdlyVal__nul_soc__DOT__core__DOT__regs__v3 
                                = ((IData)(4U) + vlSelfRef.nul_soc__DOT__core__DOT__regs
                                   [7U]);
                            __VdlySet__nul_soc__DOT__core__DOT__regs__v3 = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                            vlSelfRef.retire_valid = 1U;
                            vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_pc;
                            vlSelfRef.retire_instr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_instr;
                            vlSelfRef.retire_rd_we = 0U;
                            vlSelfRef.retire_rd = 0U;
                            vlSelfRef.retire_rd_val = 0U;
                            vlSelfRef.retire_mem_valid = 1U;
                            vlSelfRef.retire_mem_write = 0U;
                            vlSelfRef.retire_mem_addr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_addr;
                            vlSelfRef.retire_mem_data 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__16__trace_mem_data;
                            vlSelfRef.retire_mem_mask = 0xfU;
                            __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        } else {
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_data 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                            __VdlyVal__nul_soc__DOT__core__DOT__regs__v4 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                            __VdlySet__nul_soc__DOT__core__DOT__regs__v4 = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_target;
                            vlSelfRef.retire_valid = 1U;
                            vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_pc;
                            vlSelfRef.retire_instr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_instr;
                            vlSelfRef.retire_rd_we = 0U;
                            vlSelfRef.retire_rd = 0U;
                            vlSelfRef.retire_rd_val = 0U;
                            vlSelfRef.retire_mem_valid = 1U;
                            vlSelfRef.retire_mem_write = 1U;
                            vlSelfRef.retire_mem_addr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_addr;
                            vlSelfRef.retire_mem_data 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__17__trace_mem_data;
                            vlSelfRef.retire_mem_mask = 0xfU;
                            __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        }
                    } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                        if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_rmw_result 
                                = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result;
                            __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                                = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result;
                            __Vdly__nul_soc__DOT__core__DOT__flags 
                                = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_flags;
                            __Vdly__nul_soc__DOT__core__DOT__state = 4U;
                        } else {
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_data 
                                = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_val 
                                = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd 
                                = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                            if ((0x25U != (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode))) {
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_we = 1U;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_instr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_pc 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                                __VdlyVal__nul_soc__DOT__core__DOT__regs__v5 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result;
                                __VdlyDim0__nul_soc__DOT__core__DOT__regs__v5 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                                __VdlySet__nul_soc__DOT__core__DOT__regs__v5 = 1U;
                            } else {
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_we = 0U;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_instr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_pc 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                            }
                            __Vdly__nul_soc__DOT__core__DOT__flags 
                                = vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_flags;
                            vlSelfRef.retire_valid = 1U;
                            vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_pc;
                            vlSelfRef.retire_instr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_instr;
                            vlSelfRef.retire_rd_we 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_we;
                            vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd;
                            vlSelfRef.retire_rd_val 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_rd_val;
                            vlSelfRef.retire_mem_valid = 1U;
                            vlSelfRef.retire_mem_write = 0U;
                            vlSelfRef.retire_mem_addr 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_addr;
                            vlSelfRef.retire_mem_data 
                                = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__18__trace_mem_data;
                            vlSelfRef.retire_mem_mask = 0xfU;
                            __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        }
                    } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))) {
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__byte_offset 
                            = (3U & vlSelfRef.nul_soc__DOT__core__DOT__pending_addr);
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_data 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_addr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__size 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_size;
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__Vfuncout 
                            = (0xfU & ((0U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__20__size))
                                        ? ((IData)(1U) 
                                           << (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__20__byte_offset))
                                        : ((1U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__20__size))
                                            ? ((IData)(3U) 
                                               << (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__20__byte_offset))
                                            : 0xfU)));
                        vlSelfRef.retire_valid = 1U;
                        vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_pc;
                        vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_instr;
                        vlSelfRef.retire_rd_we = 0U;
                        vlSelfRef.retire_rd = 0U;
                        vlSelfRef.retire_rd_val = 0U;
                        vlSelfRef.retire_mem_valid = 1U;
                        vlSelfRef.retire_mem_write = 1U;
                        vlSelfRef.retire_mem_addr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_addr;
                        vlSelfRef.retire_mem_data = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_data;
                        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_mask 
                            = __Vfunc_nul_soc__DOT__core__DOT__store_mask__20__Vfuncout;
                        vlSelfRef.retire_mem_mask = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__19__trace_mem_mask;
                    } else {
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__byte_offset 
                            = (3U & vlSelfRef.nul_soc__DOT__core__DOT__pending_addr);
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_data 
                            = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_addr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_addr;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd_val 
                            = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                        __VdlyVal__nul_soc__DOT__core__DOT__regs__v6 
                            = vlSelfRef.nul_soc__DOT__core__DOT__loaded_value;
                        __VdlyDim0__nul_soc__DOT__core__DOT__regs__v6 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                        __VdlySet__nul_soc__DOT__core__DOT__regs__v6 = 1U;
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__size 
                            = vlSelfRef.nul_soc__DOT__core__DOT__pending_size;
                        __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__Vfuncout 
                            = (0xfU & ((0U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__22__size))
                                        ? ((IData)(1U) 
                                           << (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__22__byte_offset))
                                        : ((1U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__22__size))
                                            ? ((IData)(3U) 
                                               << (IData)(__Vfunc_nul_soc__DOT__core__DOT__store_mask__22__byte_offset))
                                            : 0xfU)));
                        vlSelfRef.retire_valid = 1U;
                        vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_pc;
                        vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_instr;
                        vlSelfRef.retire_rd_we = 1U;
                        vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd;
                        vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_rd_val;
                        vlSelfRef.retire_mem_valid = 1U;
                        vlSelfRef.retire_mem_write = 0U;
                        vlSelfRef.retire_mem_addr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_addr;
                        vlSelfRef.retire_mem_data = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_data;
                        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_mask 
                            = __Vfunc_nul_soc__DOT__core__DOT__store_mask__22__Vfuncout;
                        vlSelfRef.retire_mem_mask = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__21__trace_mem_mask;
                    }
                }
            } else if ((1U != (3U & (IData)(vlSelfRef.nul_soc__DOT__cycle_count)))) {
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd_val 
                    = vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_instr 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_pc 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc;
                __Vdly__nul_soc__DOT__core__DOT__pc 
                    = ((IData)(4U) + vlSelfRef.nul_soc__DOT__core__DOT__pc);
                __VdlyVal__nul_soc__DOT__core__DOT__regs__v7 
                    = vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i;
                __VdlyDim0__nul_soc__DOT__core__DOT__regs__v7 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_rd;
                __VdlySet__nul_soc__DOT__core__DOT__regs__v7 = 1U;
                vlSelfRef.retire_valid = 1U;
                vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_pc;
                vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_instr;
                vlSelfRef.retire_rd_we = 1U;
                vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd;
                vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__23__trace_rd_val;
                vlSelfRef.retire_mem_valid = 0U;
                vlSelfRef.retire_mem_write = 0U;
                vlSelfRef.retire_mem_addr = 0U;
                vlSelfRef.retire_mem_data = 0U;
                vlSelfRef.retire_mem_mask = 0U;
                __Vdly__nul_soc__DOT__core__DOT__state = 0U;
            }
        } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) {
            if ((0x80U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                vlSelfRef.illegal_instr = 1U;
                vlSelfRef.halted = 1U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((0x40U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                if ((0x20U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((0x10U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            if (((7U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__rd)) 
                                 | (0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__regs
                                           [7U])))) {
                                vlSelfRef.illegal_instr = 1U;
                                vlSelfRef.halted = 1U;
                                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                            } else {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 7U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [7U];
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            }
                        } else if ((0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__regs
                                           [7U]))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 6U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                = (vlSelfRef.nul_soc__DOT__core__DOT__regs
                                   [7U] - (IData)(4U));
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                                = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                        }
                    } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        if ((0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [7U]))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 5U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                [7U];
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                        }
                    } else if ((0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__regs
                                       [7U]))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else {
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 4U;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                            = (vlSelfRef.nul_soc__DOT__core__DOT__regs
                               [7U] - (IData)(4U));
                        __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                            = ((IData)(4U) + vlSelfRef.nul_soc__DOT__core__DOT__instr_pc);
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_target 
                            = vlSelfRef.nul_soc__DOT__core__DOT__jump_target_exec;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                    }
                } else if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    if ((7U < (0xfU & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                       >> 0x14U)))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else {
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        if (([&]() {
                                    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags 
                                        = vlSelfRef.nul_soc__DOT__core__DOT__flags;
                                    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition 
                                        = (0xfU & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                   >> 0x14U));
                                    __Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__Vfuncout 
                                        = ((1U & (~ 
                                                  ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition) 
                                                   >> 3U))) 
                                           && (1U & 
                                               ((4U 
                                                 & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                 ? 
                                                ((2U 
                                                  & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                  ? 
                                                 ((1U 
                                                   & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                   ? 
                                                  ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                   | (((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                       >> 1U) 
                                                      ^ 
                                                      ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                       >> 3U)))
                                                   : 
                                                  ((~ (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags)) 
                                                   & (~ 
                                                      (((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                        >> 1U) 
                                                       ^ 
                                                       ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                        >> 3U)))))
                                                  : 
                                                 ((1U 
                                                   & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                   ? 
                                                  ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                   >> 2U)
                                                   : 
                                                  (~ 
                                                   ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                    >> 2U))))
                                                 : 
                                                ((2U 
                                                  & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                  ? 
                                                 ((1U 
                                                   & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                   ? 
                                                  (~ 
                                                   (((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                     >> 1U) 
                                                    ^ 
                                                    ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                     >> 3U)))
                                                   : 
                                                  (((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                    >> 1U) 
                                                   ^ 
                                                   ((IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags) 
                                                    >> 3U)))
                                                  : 
                                                 ((1U 
                                                   & (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__condition))
                                                   ? 
                                                  (~ (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags))
                                                   : (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__current_flags))))));
                                }(), (IData)(__Vfunc_nul_soc__DOT__core__DOT__branch_condition__24__Vfuncout))) {
                            __Vdly__nul_soc__DOT__core__DOT__pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__conditional_target_exec;
                        }
                        vlSelfRef.retire_valid = 1U;
                        vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_pc;
                        vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__25__trace_instr;
                        vlSelfRef.retire_rd_we = 0U;
                        vlSelfRef.retire_rd = 0U;
                        vlSelfRef.retire_rd_val = 0U;
                        vlSelfRef.retire_mem_valid = 0U;
                        vlSelfRef.retire_mem_write = 0U;
                        vlSelfRef.retire_mem_addr = 0U;
                        vlSelfRef.retire_mem_data = 0U;
                        vlSelfRef.retire_mem_mask = 0U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                    }
                } else {
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_instr 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_pc 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                    __Vdly__nul_soc__DOT__core__DOT__pc 
                        = vlSelfRef.nul_soc__DOT__core__DOT__jump_target_exec;
                    vlSelfRef.retire_valid = 1U;
                    vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_pc;
                    vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__26__trace_instr;
                    vlSelfRef.retire_rd_we = 0U;
                    vlSelfRef.retire_rd = 0U;
                    vlSelfRef.retire_rd_val = 0U;
                    vlSelfRef.retire_mem_valid = 0U;
                    vlSelfRef.retire_mem_write = 0U;
                    vlSelfRef.retire_mem_addr = 0U;
                    vlSelfRef.retire_mem_data = 0U;
                    vlSelfRef.retire_mem_mask = 0U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                }
            } else if ((0x20U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                if ((0x10U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else if ((1U & ((~ (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_alignment_ok)) 
                                          | ((0x3bU 
                                              == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                                             & (0U 
                                                != 
                                                (3U 
                                                 & vlSelfRef.nul_soc__DOT__core__DOT__effective_address)))))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__effective_address;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size 
                                = vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend 
                                = vlSelfRef.nul_soc__DOT__core__DOT__decoded_sign_extend;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            if ((((0x38U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                                  | (0x39U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) 
                                 | (0x3aU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)))) {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 1U;
                                __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            } else if ((0x3bU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 3U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_left 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode = 0x20U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            } else {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 0U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            }
                        }
                    } else if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else if ((1U & ((~ (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_alignment_ok)) 
                                          | ((0x3bU 
                                              == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                                             & (0U 
                                                != 
                                                (3U 
                                                 & vlSelfRef.nul_soc__DOT__core__DOT__effective_address)))))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__effective_address;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size 
                                = vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend 
                                = vlSelfRef.nul_soc__DOT__core__DOT__decoded_sign_extend;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            if ((((0x38U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                                  | (0x39U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) 
                                 | (0x3aU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)))) {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 1U;
                                __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            } else if ((0x3bU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 3U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_left 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                    [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode = 0x20U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            } else {
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 0U;
                                vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                                    = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                                __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                            }
                        }
                    } else if ((1U & ((~ (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_alignment_ok)) 
                                      | ((0x3bU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                                         & (0U != (3U 
                                                   & vlSelfRef.nul_soc__DOT__core__DOT__effective_address)))))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else {
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__effective_address;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_size 
                            = vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend 
                            = vlSelfRef.nul_soc__DOT__core__DOT__decoded_sign_extend;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        if ((((0x38U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)) 
                              | (0x39U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) 
                             | (0x3aU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode)))) {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__pending_store_value 
                                = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                        } else if ((0x3bU == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 3U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_left 
                                = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode = 0x20U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 0U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                                = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                        }
                    }
                } else if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__addr_mode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else if ((2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__addr_mode))) {
                        if ((0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__effective_address))) {
                            vlSelfRef.illegal_instr = 1U;
                            vlSelfRef.halted = 1U;
                            __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                        } else {
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 2U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__effective_address;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_left 
                                = vlSelfRef.nul_soc__DOT__core__DOT__regs
                                [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                                = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode 
                                = vlSelfRef.nul_soc__DOT__core__DOT__opcode;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend = 0U;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                        }
                    } else {
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_val 
                            = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd 
                            = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                        if ((0x25U != (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_we = 1U;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                            __VdlyVal__nul_soc__DOT__core__DOT__regs__v8 
                                = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result;
                            __VdlyDim0__nul_soc__DOT__core__DOT__regs__v8 
                                = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                            __VdlySet__nul_soc__DOT__core__DOT__regs__v8 = 1U;
                        } else {
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_we = 0U;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_instr 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                            __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_pc 
                                = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        }
                        __Vdly__nul_soc__DOT__core__DOT__flags 
                            = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_flags;
                        vlSelfRef.retire_valid = 1U;
                        vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_pc;
                        vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_instr;
                        vlSelfRef.retire_rd_we = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_we;
                        vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd;
                        vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__27__trace_rd_val;
                        vlSelfRef.retire_mem_valid = 0U;
                        vlSelfRef.retire_mem_write = 0U;
                        vlSelfRef.retire_mem_addr = 0U;
                        vlSelfRef.retire_mem_data = 0U;
                        vlSelfRef.retire_mem_mask = 0U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                    }
                } else if ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__addr_mode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__addr_mode))) {
                    if ((0U != (3U & vlSelfRef.nul_soc__DOT__core__DOT__effective_address))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else {
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 2U;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__effective_address;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_left 
                            = vlSelfRef.nul_soc__DOT__core__DOT__regs
                            [vlSelfRef.nul_soc__DOT__core__DOT__rd];
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                            = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode 
                            = vlSelfRef.nul_soc__DOT__core__DOT__opcode;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend = 0U;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vdly__nul_soc__DOT__core__DOT__state = 3U;
                    }
                } else {
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_val 
                        = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result;
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd 
                        = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                    if ((0x25U != (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_we = 1U;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        __VdlyVal__nul_soc__DOT__core__DOT__regs__v9 
                            = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result;
                        __VdlyDim0__nul_soc__DOT__core__DOT__regs__v9 
                            = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                        __VdlySet__nul_soc__DOT__core__DOT__regs__v9 = 1U;
                    } else {
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_we = 0U;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                    }
                    __Vdly__nul_soc__DOT__core__DOT__flags 
                        = vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_flags;
                    vlSelfRef.retire_valid = 1U;
                    vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_pc;
                    vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_instr;
                    vlSelfRef.retire_rd_we = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_we;
                    vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd;
                    vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__28__trace_rd_val;
                    vlSelfRef.retire_mem_valid = 0U;
                    vlSelfRef.retire_mem_write = 0U;
                    vlSelfRef.retire_mem_addr = 0U;
                    vlSelfRef.retire_mem_data = 0U;
                    vlSelfRef.retire_mem_mask = 0U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                }
            } else if ((0x10U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.illegal_instr = 1U;
                    vlSelfRef.halted = 1U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                        vlSelfRef.illegal_instr = 1U;
                        vlSelfRef.halted = 1U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 5U;
                    } else {
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd 
                            = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_instr 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_pc 
                            = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                        __VdlyVal__nul_soc__DOT__core__DOT__regs__v10 
                            = vlSelfRef.nul_soc__DOT__core__DOT__regs
                            [vlSelfRef.nul_soc__DOT__core__DOT__ra];
                        __VdlyDim0__nul_soc__DOT__core__DOT__regs__v10 
                            = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                        __VdlySet__nul_soc__DOT__core__DOT__regs__v10 = 1U;
                        __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd_val 
                            = vlSelfRef.nul_soc__DOT__core__DOT__regs
                            [vlSelfRef.nul_soc__DOT__core__DOT__ra];
                        vlSelfRef.retire_valid = 1U;
                        vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_pc;
                        vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_instr;
                        vlSelfRef.retire_rd_we = 1U;
                        vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd;
                        vlSelfRef.retire_mem_valid = 0U;
                        vlSelfRef.retire_mem_write = 0U;
                        vlSelfRef.retire_mem_addr = 0U;
                        vlSelfRef.retire_mem_data = 0U;
                        vlSelfRef.retire_mem_mask = 0U;
                        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                        vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__29__trace_rd_val;
                    }
                } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                    vlSelfRef.nul_soc__DOT__core__DOT__pending_rd 
                        = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                    vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                    vlSelfRef.nul_soc__DOT__core__DOT__pending_instr 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                    __Vdly__nul_soc__DOT__core__DOT__state = 2U;
                } else {
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd_val 
                        = vlSelfRef.nul_soc__DOT__core__DOT__ldi_value;
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd 
                        = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_instr 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                    __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_pc 
                        = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                    __VdlyVal__nul_soc__DOT__core__DOT__regs__v11 
                        = vlSelfRef.nul_soc__DOT__core__DOT__ldi_value;
                    __VdlyDim0__nul_soc__DOT__core__DOT__regs__v11 
                        = vlSelfRef.nul_soc__DOT__core__DOT__rd;
                    __VdlySet__nul_soc__DOT__core__DOT__regs__v11 = 1U;
                    vlSelfRef.retire_valid = 1U;
                    vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_pc;
                    vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_instr;
                    vlSelfRef.retire_rd_we = 1U;
                    vlSelfRef.retire_rd = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd;
                    vlSelfRef.retire_rd_val = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__30__trace_rd_val;
                    vlSelfRef.retire_mem_valid = 0U;
                    vlSelfRef.retire_mem_write = 0U;
                    vlSelfRef.retire_mem_addr = 0U;
                    vlSelfRef.retire_mem_data = 0U;
                    vlSelfRef.retire_mem_mask = 0U;
                    __Vdly__nul_soc__DOT__core__DOT__state = 0U;
                }
            } else if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                vlSelfRef.illegal_instr = 1U;
                vlSelfRef.halted = 1U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                vlSelfRef.illegal_instr = 1U;
                vlSelfRef.halted = 1U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                vlSelfRef.illegal_instr = 1U;
                vlSelfRef.halted = 1U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core__DOT__opcode))) {
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_instr 
                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_pc 
                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                vlSelfRef.halted = 1U;
                vlSelfRef.retire_valid = 1U;
                vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_pc;
                vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__31__trace_instr;
                vlSelfRef.retire_rd_we = 0U;
                vlSelfRef.retire_rd = 0U;
                vlSelfRef.retire_rd_val = 0U;
                vlSelfRef.retire_mem_valid = 0U;
                vlSelfRef.retire_mem_write = 0U;
                vlSelfRef.retire_mem_addr = 0U;
                vlSelfRef.retire_mem_data = 0U;
                vlSelfRef.retire_mem_mask = 0U;
                __Vdly__nul_soc__DOT__core__DOT__state = 5U;
            } else {
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_instr 
                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_q;
                __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_pc 
                    = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
                vlSelfRef.retire_valid = 1U;
                vlSelfRef.retire_pc = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_pc;
                vlSelfRef.retire_instr = __Vtask_nul_soc__DOT__core__DOT__retire_instruction__32__trace_instr;
                vlSelfRef.retire_rd_we = 0U;
                vlSelfRef.retire_rd = 0U;
                vlSelfRef.retire_rd_val = 0U;
                vlSelfRef.retire_mem_valid = 0U;
                vlSelfRef.retire_mem_write = 0U;
                vlSelfRef.retire_mem_addr = 0U;
                vlSelfRef.retire_mem_data = 0U;
                vlSelfRef.retire_mem_mask = 0U;
                __Vdly__nul_soc__DOT__core__DOT__state = 0U;
            }
        } else if ((1U != (3U & (IData)(vlSelfRef.nul_soc__DOT__cycle_count)))) {
            vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                = vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i;
            vlSelfRef.nul_soc__DOT__core__DOT__instr_pc 
                = vlSelfRef.nul_soc__DOT__core__DOT__pc;
            __Vdly__nul_soc__DOT__core__DOT__state = 1U;
            __Vdly__nul_soc__DOT__core__DOT__pc = ((IData)(4U) 
                                                   + vlSelfRef.nul_soc__DOT__core__DOT__pc);
        }
    } else {
        __VdlySet__nul_soc__DOT__core__DOT__regs__v12 = 1U;
        vlSelfRef.nul_soc__DOT__core__DOT__i = 8U;
        __Vdly__nul_soc__DOT__core__DOT__state = 0U;
        __Vdly__nul_soc__DOT__core__DOT__pc = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__instr_pc = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__instr_q = 0U;
        __Vdly__nul_soc__DOT__core__DOT__flags = 0U;
        vlSelfRef.halted = 0U;
        vlSelfRef.illegal_instr = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_kind = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_addr = 0U;
        __Vdly__nul_soc__DOT__core__DOT__pending_store_value = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_left = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_target = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_rd = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode = 0x20U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_size = 2U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_instr = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__pending_rmw_result = 0U;
        vlSelfRef.retire_valid = 0U;
        vlSelfRef.retire_pc = 0U;
        vlSelfRef.retire_instr = 0U;
        vlSelfRef.retire_rd_we = 0U;
        vlSelfRef.retire_rd = 0U;
        vlSelfRef.retire_rd_val = 0U;
        vlSelfRef.retire_mem_valid = 0U;
        vlSelfRef.retire_mem_write = 0U;
        vlSelfRef.retire_mem_addr = 0U;
        vlSelfRef.retire_mem_data = 0U;
        vlSelfRef.retire_mem_mask = 0U;
        __VdlySet__nul_soc__DOT__core__DOT__regs__v13 = 1U;
    }
    if (__VdlySet__nul_soc__DOT__data_mem__v0) {
        vlSelfRef.nul_soc__DOT__data_mem[__VdlyDim0__nul_soc__DOT__data_mem__v0] 
            = ((0xffffff00U & vlSelfRef.nul_soc__DOT__data_mem
                [__VdlyDim0__nul_soc__DOT__data_mem__v0]) 
               | (IData)(__VdlyVal__nul_soc__DOT__data_mem__v0));
    }
    if (__VdlySet__nul_soc__DOT__data_mem__v1) {
        vlSelfRef.nul_soc__DOT__data_mem[__VdlyDim0__nul_soc__DOT__data_mem__v1] 
            = ((0xffff00ffU & vlSelfRef.nul_soc__DOT__data_mem
                [__VdlyDim0__nul_soc__DOT__data_mem__v1]) 
               | ((IData)(__VdlyVal__nul_soc__DOT__data_mem__v1) 
                  << 8U));
    }
    if (__VdlySet__nul_soc__DOT__data_mem__v2) {
        vlSelfRef.nul_soc__DOT__data_mem[__VdlyDim0__nul_soc__DOT__data_mem__v2] 
            = ((0xff00ffffU & vlSelfRef.nul_soc__DOT__data_mem
                [__VdlyDim0__nul_soc__DOT__data_mem__v2]) 
               | ((IData)(__VdlyVal__nul_soc__DOT__data_mem__v2) 
                  << 0x10U));
    }
    if (__VdlySet__nul_soc__DOT__data_mem__v3) {
        vlSelfRef.nul_soc__DOT__data_mem[__VdlyDim0__nul_soc__DOT__data_mem__v3] 
            = ((0xffffffU & vlSelfRef.nul_soc__DOT__data_mem
                [__VdlyDim0__nul_soc__DOT__data_mem__v3]) 
               | ((IData)(__VdlyVal__nul_soc__DOT__data_mem__v3) 
                  << 0x18U));
    }
    vlSelfRef.nul_soc__DOT__core__DOT__flags = __Vdly__nul_soc__DOT__core__DOT__flags;
    vlSelfRef.nul_soc__DOT__cycle_count = __Vdly__nul_soc__DOT__cycle_count;
    vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value 
        = __Vdly__nul_soc__DOT__core__DOT__pending_store_value;
    vlSelfRef.nul_soc__DOT__core__DOT__pc = __Vdly__nul_soc__DOT__core__DOT__pc;
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v0) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v0] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v0;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[7U] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v1;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v2) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[7U] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v2;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v3) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[7U] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v3;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v4) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[7U] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v4;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v5) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v5] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v5;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v6) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v6] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v6;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v7) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v7] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v7;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v8) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v8] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v8;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v9) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v9] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v9;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v10) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v10] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v10;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v11) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[__VdlyDim0__nul_soc__DOT__core__DOT__regs__v11] 
            = __VdlyVal__nul_soc__DOT__core__DOT__regs__v11;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v12) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[0U] = 0U;
    }
    if (__VdlySet__nul_soc__DOT__core__DOT__regs__v13) {
        vlSelfRef.nul_soc__DOT__core__DOT__regs[1U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[2U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[3U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[4U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[5U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[6U] = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__regs[7U] = 0U;
    }
    vlSelfRef.nul_soc__DOT__core__DOT__state = __Vdly__nul_soc__DOT__core__DOT__state;
    vlSelfRef.nul_soc__DOT__dmem_wdata = (vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value 
                                          << (0x18U 
                                              & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                                 << 3U)));
    vlSelfRef.nul_soc__DOT__dmem_rdata = ((0U == (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                                  >> 0xeU))
                                           ? vlSelfRef.nul_soc__DOT__data_mem
                                          [(0xfffU 
                                            & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                               >> 2U))]
                                           : 0U);
    vlSelfRef.nul_soc__DOT__dmem_valid = ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                          | (4U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)));
    vlSelfRef.nul_soc__DOT__dmem_write = ((4U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                          | ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                             & ((1U 
                                                 == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
                                                | ((4U 
                                                    == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
                                                   | (6U 
                                                      == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))))));
    vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i 
        = ((((0U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
             | (2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) 
            & (IData)((0U == (0xffffc003U & vlSelfRef.nul_soc__DOT__core__DOT__pc))))
            ? vlSelfRef.nul_soc__DOT__instr_mem[(0xfffU 
                                                 & (vlSelfRef.nul_soc__DOT__core__DOT__pc 
                                                    >> 2U))]
            : 1U);
    vlSelfRef.nul_soc__DOT__dmem_byte_en = (((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
                                             | (4U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)))
                                             ? 0xfU
                                             : ([&]() {
                vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__byte_offset 
                    = (3U & vlSelfRef.nul_soc__DOT__core__DOT__pending_addr);
                vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__size 
                    = vlSelfRef.nul_soc__DOT__core__DOT__pending_size;
                vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__Vfuncout 
                    = (0xfU & ((0U == (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__size))
                                ? ((IData)(1U) << (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__byte_offset))
                                : ((1U == (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__size))
                                    ? ((IData)(3U) 
                                       << (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__byte_offset))
                                    : 0xfU)));
            }(), (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__Vfuncout)));
    vlSelfRef.nul_soc__DOT__core__DOT__opcode = (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                 >> 0x18U);
    vlSelfRef.nul_soc__DOT__core__DOT__rd = (7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                   >> 0x15U));
    vlSelfRef.nul_soc__DOT__core__DOT__addr_mode = 
        (3U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
               >> 0xdU));
    vlSelfRef.nul_soc__DOT__core__DOT__ldi_value = 
        (((- (IData)((1U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                            >> 0x14U)))) << 0x15U) 
         | (0x1fffffU & vlSelfRef.nul_soc__DOT__core__DOT__instr_q));
    vlSelfRef.nul_soc__DOT__core__DOT__ra = (7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                   >> 0x12U));
    vlSelfRef.nul_soc__DOT__core__DOT__decoded_sign_extend 
        = ((0x30U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                      >> 0x18U)) | (0x31U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                              >> 0x18U)));
    vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size 
        = (((0x30U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                       >> 0x18U)) | ((0x33U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                >> 0x18U)) 
                                     | (0x38U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                  >> 0x18U))))
            ? 0U : (((0x31U == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                >> 0x18U)) | ((0x34U 
                                               == (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                   >> 0x18U)) 
                                              | (0x39U 
                                                 == 
                                                 (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                  >> 0x18U))))
                     ? 1U : 2U));
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__displacement_words 
        = (0xffffffU & vlSelfRef.nul_soc__DOT__core__DOT__instr_q);
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__base_pc 
        = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
    vlSelfRef.nul_soc__DOT__core__DOT__branch_target__Vstatic__signed_words 
        = (((- (IData)((1U & (__Vfunc_nul_soc__DOT__core__DOT__branch_target__0__displacement_words 
                              >> 0x17U)))) << 0x18U) 
           | __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__displacement_words);
    __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__Vfuncout 
        = (__Vfunc_nul_soc__DOT__core__DOT__branch_target__0__base_pc 
           + VL_SHIFTL_III(32,32,32, vlSelfRef.nul_soc__DOT__core__DOT__branch_target__Vstatic__signed_words, 2U));
    vlSelfRef.nul_soc__DOT__core__DOT__jump_target_exec 
        = __Vfunc_nul_soc__DOT__core__DOT__branch_target__0__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__displacement_words 
        = (0xfffffU & vlSelfRef.nul_soc__DOT__core__DOT__instr_q);
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__base_pc 
        = vlSelfRef.nul_soc__DOT__core__DOT__instr_pc;
    vlSelfRef.nul_soc__DOT__core__DOT__conditional_target__Vstatic__signed_words 
        = (((- (IData)((1U & (__Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__displacement_words 
                              >> 0x13U)))) << 0x14U) 
           | __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__displacement_words);
    __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__Vfuncout 
        = (__Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__base_pc 
           + VL_SHIFTL_III(32,32,32, vlSelfRef.nul_soc__DOT__core__DOT__conditional_target__Vstatic__signed_words, 2U));
    vlSelfRef.nul_soc__DOT__core__DOT__conditional_target_exec 
        = __Vfunc_nul_soc__DOT__core__DOT__conditional_target__1__Vfuncout;
    vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_a 
        = (((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
            & ((2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
               | (3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))))
            ? vlSelfRef.nul_soc__DOT__core__DOT__pending_left
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_a 
        = (((1U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
            & ([&]() {
                    vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__op 
                        = (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                           >> 0x18U);
                    vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__Vfuncout 
                        = ((0x20U <= (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__op)) 
                           & (0x28U >= (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__op)));
                }(), (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__Vfuncout)))
            ? vlSelfRef.nul_soc__DOT__core__DOT__regs
           [(7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                   >> 0x15U))] : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__signed_displacement 
        = (((- (IData)((1U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                              >> 0xcU)))) << 0xdU) 
           | (0x1fffU & vlSelfRef.nul_soc__DOT__core__DOT__instr_q));
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data 
        = (vlSelfRef.nul_soc__DOT__dmem_rdata >> (0x18U 
                                                  & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                                     << 3U)));
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__sign_extend 
        = vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__size 
        = vlSelfRef.nul_soc__DOT__core__DOT__pending_size;
    __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__Vfuncout 
        = ((0U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__size))
            ? ((IData)(__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__sign_extend)
                ? (((- (IData)((1U & (__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data 
                                      >> 7U)))) << 8U) 
                   | (0xffU & __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data))
                : (0xffU & __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data))
            : ((1U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__size))
                ? ((IData)(__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__sign_extend)
                    ? (((- (IData)((1U & (__Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data 
                                          >> 0xfU)))) 
                        << 0x10U) | (0xffffU & __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data))
                    : (0xffffU & __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data))
                : __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__data));
    vlSelfRef.nul_soc__DOT__core__DOT__loaded_value 
        = __Vfunc_nul_soc__DOT__core__DOT__extend_load__11__Vfuncout;
    vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_b 
        = (((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
            & ((2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
               | (3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))))
            ? ([&]() {
                vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__data 
                    = (vlSelfRef.nul_soc__DOT__dmem_rdata 
                       >> (0x18U & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                    << 3U)));
                vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__Vfuncout 
                    = vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__data;
            }(), vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__Vfuncout)
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__effective_address 
        = (vlSelfRef.nul_soc__DOT__core__DOT__regs[
           (7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                  >> 0x12U))] + vlSelfRef.nul_soc__DOT__core__DOT__signed_displacement);
    vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_b 
        = ((((1U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
             & ([&]() {
                        vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__op 
                            = (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                               >> 0x18U);
                        vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__Vfuncout 
                            = ((0x20U <= (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__op)) 
                               & (0x28U >= (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__op)));
                    }(), (IData)(vlSelfRef.__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__Vfuncout))) 
            & (2U != (3U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                            >> 0xdU)))) ? ((0U == (3U 
                                                   & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                      >> 0xdU)))
                                            ? vlSelfRef.nul_soc__DOT__core__DOT__regs
                                           [(7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                                   >> 0xfU))]
                                            : vlSelfRef.nul_soc__DOT__core__DOT__signed_displacement)
            : 0U);
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op 
        = vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__Vfuncout 
        = (((((((((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)) 
                  | ((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)) 
                     || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)))) 
                 | (0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))) 
                | (0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))) 
               | (0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))) 
              | (0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))) 
             | (0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))) 
            | (0x28U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)))
            ? ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                   + __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)
                : (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)) 
                    || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op)))
                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                       - __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)
                    : ((0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                           & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)
                        : ((0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                            ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                               | __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)
                            : ((0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)
                                : ((0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                                       << (0x1fU & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b))
                                    : ((0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__op))
                                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a 
                                           >> (0x1fU 
                                               & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b))
                                        : VL_SHIFTRS_III(32,32,5, __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__a, 
                                                         (0x1fU 
                                                          & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__b)))))))))
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_eval__8__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op 
        = vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__Vfuncout 
        = (((((((((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)) 
                  | ((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)) 
                     || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)))) 
                 | (0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))) 
                | (0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))) 
               | (0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))) 
              | (0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))) 
             | (0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))) 
            | (0x28U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)))
            ? ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                   + __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)
                : (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)) 
                    || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op)))
                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                       - __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)
                    : ((0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                           & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)
                        : ((0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                            ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                               | __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)
                            : ((0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)
                                : ((0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                                       << (0x1fU & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b))
                                    : ((0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__op))
                                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a 
                                           >> (0x1fU 
                                               & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b))
                                        : VL_SHIFTRS_III(32,32,5, __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__a, 
                                                         (0x1fU 
                                                          & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__b)))))))))
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_eval__10__Vfuncout;
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry = 0U;
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow = 0U;
    if ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op))) {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry 
            = (__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a 
               > ((IData)(0xffffffffU) - __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b));
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow 
            = (1U & ((~ ((__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a 
                          ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b) 
                         >> 0x1fU)) & ((vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                                        ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a) 
                                       >> 0x1fU)));
    } else if (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op)) 
                || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__op)))) {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry 
            = (__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a 
               >= __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b);
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow 
            = (((__Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a 
                 ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__b) 
                & (vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__a)) 
               >> 0x1fU);
    } else {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow = 0U;
    }
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__Vfuncout 
        = ((((IData)(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow) 
             << 3U) | ((IData)(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry) 
                       << 2U)) | ((2U & (vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                                         >> 0x1eU)) 
                                  | (0U == vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result)));
    vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_flags 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__9__Vfuncout;
    vlSelfRef.nul_soc__DOT__core__DOT__decoded_alignment_ok 
        = ((0U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size)) 
           | (((~ vlSelfRef.nul_soc__DOT__core__DOT__effective_address) 
               & (1U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size))) 
              | ((2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size)) 
                 & (0U == (3U & vlSelfRef.nul_soc__DOT__core__DOT__effective_address)))));
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op 
        = (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
           >> 0x18U);
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__Vfuncout 
        = (((((((((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)) 
                  | ((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)) 
                     || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)))) 
                 | (0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))) 
                | (0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))) 
               | (0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))) 
              | (0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))) 
             | (0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))) 
            | (0x28U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)))
            ? ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                   + __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)
                : (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)) 
                    || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op)))
                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                       - __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)
                    : ((0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                           & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)
                        : ((0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                            ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                               | __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)
                            : ((0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)
                                : ((0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                                       << (0x1fU & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b))
                                    : ((0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__op))
                                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a 
                                           >> (0x1fU 
                                               & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b))
                                        : VL_SHIFTRS_III(32,32,5, __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__a, 
                                                         (0x1fU 
                                                          & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__b)))))))))
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_eval__4__Vfuncout;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a 
        = vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op 
        = (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
           >> 0x18U);
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op;
    __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__Vfuncout 
        = (((((((((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)) 
                  | ((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)) 
                     || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)))) 
                 | (0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))) 
                | (0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))) 
               | (0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))) 
              | (0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))) 
             | (0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))) 
            | (0x28U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)))
            ? ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                   + __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)
                : (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)) 
                    || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op)))
                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                       - __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)
                    : ((0x22U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                           & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)
                        : ((0x23U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                            ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                               | __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)
                            : ((0x24U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                                ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)
                                : ((0x26U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                                    ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                                       << (0x1fU & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b))
                                    : ((0x27U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__op))
                                        ? (__Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a 
                                           >> (0x1fU 
                                               & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b))
                                        : VL_SHIFTRS_III(32,32,5, __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__a, 
                                                         (0x1fU 
                                                          & __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__b)))))))))
            : 0U);
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_eval__6__Vfuncout;
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry = 0U;
    vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow = 0U;
    if ((0x20U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op))) {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry 
            = (__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a 
               > ((IData)(0xffffffffU) - __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b));
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow 
            = (1U & ((~ ((__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a 
                          ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b) 
                         >> 0x1fU)) & ((vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                                        ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a) 
                                       >> 0x1fU)));
    } else if (((0x21U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op)) 
                || (0x25U == (IData)(__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__op)))) {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry 
            = (__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a 
               >= __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b);
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow 
            = (((__Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a 
                 ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__b) 
                & (vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                   ^ __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__a)) 
               >> 0x1fU);
    } else {
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry = 0U;
        vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow = 0U;
    }
    __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__Vfuncout 
        = ((((IData)(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow) 
             << 3U) | ((IData)(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry) 
                       << 2U)) | ((2U & (vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result 
                                         >> 0x1eU)) 
                                  | (0U == vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result)));
    vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_flags 
        = __Vfunc_nul_soc__DOT__core__DOT__alu_flags__5__Vfuncout;
}

void Vnul_soc___024root___eval_triggers__act(Vnul_soc___024root* vlSelf);

bool Vnul_soc___024root___eval_phase__act(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_phase__act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    VlTriggerVec<2> __VpreTriggered;
    CData/*0:0*/ __VactExecute;
    // Body
    Vnul_soc___024root___eval_triggers__act(vlSelf);
    __VactExecute = vlSelfRef.__VactTriggered.any();
    if (__VactExecute) {
        __VpreTriggered.andNot(vlSelfRef.__VactTriggered, vlSelfRef.__VnbaTriggered);
        vlSelfRef.__VnbaTriggered.thisOr(vlSelfRef.__VactTriggered);
        Vnul_soc___024root___eval_act(vlSelf);
    }
    return (__VactExecute);
}

bool Vnul_soc___024root___eval_phase__nba(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_phase__nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = vlSelfRef.__VnbaTriggered.any();
    if (__VnbaExecute) {
        Vnul_soc___024root___eval_nba(vlSelf);
        vlSelfRef.__VnbaTriggered.clear();
    }
    return (__VnbaExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__nba(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__act(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG

void Vnul_soc___024root___eval(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VnbaIterCount = 0U;
    __VnbaContinue = 1U;
    while (__VnbaContinue) {
        if (VL_UNLIKELY((0x64U < __VnbaIterCount))) {
#ifdef VL_DEBUG
            Vnul_soc___024root___dump_triggers__nba(vlSelf);
#endif
            VL_FATAL_MT("Nul_Cpu/tb/nul_soc.v", 2, "", "NBA region did not converge.");
        }
        __VnbaIterCount = ((IData)(1U) + __VnbaIterCount);
        __VnbaContinue = 0U;
        vlSelfRef.__VactIterCount = 0U;
        vlSelfRef.__VactContinue = 1U;
        while (vlSelfRef.__VactContinue) {
            if (VL_UNLIKELY((0x64U < vlSelfRef.__VactIterCount))) {
#ifdef VL_DEBUG
                Vnul_soc___024root___dump_triggers__act(vlSelf);
#endif
                VL_FATAL_MT("Nul_Cpu/tb/nul_soc.v", 2, "", "Active region did not converge.");
            }
            vlSelfRef.__VactIterCount = ((IData)(1U) 
                                         + vlSelfRef.__VactIterCount);
            vlSelfRef.__VactContinue = 0U;
            if (Vnul_soc___024root___eval_phase__act(vlSelf)) {
                vlSelfRef.__VactContinue = 1U;
            }
        }
        if (Vnul_soc___024root___eval_phase__nba(vlSelf)) {
            __VnbaContinue = 1U;
        }
    }
}

#ifdef VL_DEBUG
void Vnul_soc___024root___eval_debug_assertions(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_debug_assertions\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY((vlSelfRef.clk & 0xfeU))) {
        Verilated::overWidthError("clk");}
    if (VL_UNLIKELY((vlSelfRef.rst_n & 0xfeU))) {
        Verilated::overWidthError("rst_n");}
}
#endif  // VL_DEBUG
