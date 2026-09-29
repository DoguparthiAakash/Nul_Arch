// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vnul_soc.h for the primary calling header

#include "Vnul_soc__pch.h"
#include "Vnul_soc___024root.h"

void Vnul_soc___024root___ico_sequent__TOP__0(Vnul_soc___024root* vlSelf);

void Vnul_soc___024root___eval_ico(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_ico\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1ULL & vlSelfRef.__VicoTriggered.word(0U))) {
        Vnul_soc___024root___ico_sequent__TOP__0(vlSelf);
        vlSelfRef.__Vm_traceActivity[1U] = 1U;
    }
}

VL_INLINE_OPT void Vnul_soc___024root___ico_sequent__TOP__0(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___ico_sequent__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6;
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6 = 0;
    // Body
    vlSelfRef.nul_soc__DOT__imem_ready = ((0U == (IData)(vlSelfRef.imem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__imem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__imem_wait_left))));
    vlSelfRef.nul_soc__DOT__dmem_ready = ((0U == (IData)(vlSelfRef.dmem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__dmem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__dmem_wait_left))));
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)) 
           & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req 
        = ((~ (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall) 
                | (IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6)) 
               | ((IData)(vlSelfRef.halted_o) | ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak) 
                                                 & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid))))) 
           & (IData)(vlSelfRef.rst_n));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling 
        = (((~ (IData)(vlSelfRef.nul_soc__DOT__imem_ready)) 
            & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req)) 
           | (IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch) 
              & (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch) 
                  != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken)) 
                 | ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch) 
                    & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target 
                       != vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target)))));
    vlSelfRef.illegal_instr_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal) 
                                 & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid) 
                                    & ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
                                       & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_next 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)
            ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))
            : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target
                : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)));
}

void Vnul_soc___024root___eval_triggers__ico(Vnul_soc___024root* vlSelf);

bool Vnul_soc___024root___eval_phase__ico(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_phase__ico\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __VicoExecute;
    // Body
    Vnul_soc___024root___eval_triggers__ico(vlSelf);
    __VicoExecute = vlSelfRef.__VicoTriggered.any();
    if (__VicoExecute) {
        Vnul_soc___024root___eval_ico(vlSelf);
    }
    return (__VicoExecute);
}

void Vnul_soc___024root___eval_act(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

void Vnul_soc___024root___nba_sequent__TOP__0(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___nba_sequent__TOP__1(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___nba_sequent__TOP__2(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___nba_sequent__TOP__3(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___nba_comb__TOP__0(Vnul_soc___024root* vlSelf);

void Vnul_soc___024root___eval_nba(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((3ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_sequent__TOP__0(vlSelf);
        vlSelfRef.__Vm_traceActivity[2U] = 1U;
    }
    if ((1ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_sequent__TOP__1(vlSelf);
    }
    if ((3ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_sequent__TOP__2(vlSelf);
        vlSelfRef.__Vm_traceActivity[3U] = 1U;
    }
    if ((1ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_sequent__TOP__3(vlSelf);
        vlSelfRef.__Vm_traceActivity[4U] = 1U;
    }
    if ((3ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vnul_soc___024root___nba_comb__TOP__0(vlSelf);
        vlSelfRef.__Vm_traceActivity[5U] = 1U;
    }
}

VL_INLINE_OPT void Vnul_soc___024root___nba_sequent__TOP__0(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_sequent__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __Vdly__nul_soc__DOT__imem_waiting;
    __Vdly__nul_soc__DOT__imem_waiting = 0;
    CData/*0:0*/ __Vdly__nul_soc__DOT__dmem_waiting;
    __Vdly__nul_soc__DOT__dmem_waiting = 0;
    CData/*1:0*/ __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0;
    __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0;
    __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0 = 0;
    IData/*31:0*/ __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0;
    __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v1;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v1 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v1;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v1 = 0;
    CData/*7:0*/ __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v1;
    __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v1 = 0;
    // Body
    __Vdly__nul_soc__DOT__imem_waiting = vlSelfRef.nul_soc__DOT__imem_waiting;
    __Vdly__nul_soc__DOT__dmem_waiting = vlSelfRef.nul_soc__DOT__dmem_waiting;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write;
    vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd 
        = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
    if (vlSelfRef.rst_n) {
        if (((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
             & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch))) {
            __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0 
                = ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht
                    [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                               >> 2U))]) ? ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht
                                             [(0xffU 
                                               & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                                  >> 2U))])
                                             ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                                 ? 3U
                                                 : 2U)
                                             : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                                 ? 3U
                                                 : 1U))
                    : ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht
                        [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                   >> 2U))]) ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                                 ? 2U
                                                 : 0U)
                        : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                            ? 1U : 0U)));
            __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0 
                = (0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                            >> 2U));
            vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht.enqueue(__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v0));
            if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch) {
                __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0 
                    = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target;
                __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0 
                    = (0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                >> 2U));
                vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb.enqueue(__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v0));
                __VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0 
                    = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc;
                __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0 
                    = (0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                >> 2U));
                vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags.enqueue(__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v0));
            }
        }
    } else {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index = 0U;
        while (VL_GTS_III(32, 0x100U, vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index)) {
            __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v1 
                = (0xffU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index);
            vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht.enqueue(1U, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht__v1));
            __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v1 
                = (0xffU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index);
            vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb.enqueue(0U, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb__v1));
            __VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v1 
                = (0xffU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index);
            vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags.enqueue(0xffffffffU, (IData)(__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags__v1));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index 
                = ((IData)(1U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index);
        }
    }
    if (vlSelfRef.rst_n) {
        if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall) {
            vlSelfRef.load_use_stall_count_o = ((IData)(1U) 
                                                + vlSelfRef.load_use_stall_count_o);
        }
        if ((1U & ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req)) 
                   | (IData)(vlSelfRef.nul_soc__DOT__imem_ready)))) {
            __Vdly__nul_soc__DOT__imem_waiting = 0U;
        } else if (vlSelfRef.nul_soc__DOT__imem_waiting) {
            if ((0U != (IData)(vlSelfRef.nul_soc__DOT__imem_wait_left))) {
                vlSelfRef.nul_soc__DOT__imem_wait_left 
                    = (0xffU & ((IData)(vlSelfRef.nul_soc__DOT__imem_wait_left) 
                                - (IData)(1U)));
            }
        } else {
            __Vdly__nul_soc__DOT__imem_waiting = 1U;
            vlSelfRef.nul_soc__DOT__imem_wait_left 
                = vlSelfRef.imem_wait_cycles_i;
        }
        if ((1U & ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req)) 
                   | (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)))) {
            __Vdly__nul_soc__DOT__dmem_waiting = 0U;
        } else if (vlSelfRef.nul_soc__DOT__dmem_waiting) {
            if ((0U != (IData)(vlSelfRef.nul_soc__DOT__dmem_wait_left))) {
                vlSelfRef.nul_soc__DOT__dmem_wait_left 
                    = (0xffU & ((IData)(vlSelfRef.nul_soc__DOT__dmem_wait_left) 
                                - (IData)(1U)));
            }
        } else {
            __Vdly__nul_soc__DOT__dmem_waiting = 1U;
            vlSelfRef.nul_soc__DOT__dmem_wait_left 
                = vlSelfRef.dmem_wait_cycles_i;
        }
        if (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
             & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4 
                = ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc);
            if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write) {
                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write = 1U;
                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data 
                    = vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata;
            } else {
                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write = 0U;
                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data 
                    = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data;
            }
        } else if ((1U & (~ ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) 
                             | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done))))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data 
                = vlSelfRef.nul_soc__DOT__dmem_rdata;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4 
                = ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc);
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data = 0U;
        }
    } else {
        vlSelfRef.load_use_stall_count_o = 0U;
        __Vdly__nul_soc__DOT__imem_waiting = 0U;
        vlSelfRef.nul_soc__DOT__imem_wait_left = 0U;
        __Vdly__nul_soc__DOT__dmem_waiting = 0U;
        vlSelfRef.nul_soc__DOT__dmem_wait_left = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr = 0x13U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4 = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data = 0U;
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid 
        = ((IData)(vlSelfRef.rst_n) && ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
                                        & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid 
        = ((IData)(vlSelfRef.rst_n) && (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
                                         & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready))
                                         ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid)
                                         : ((1U & (~ 
                                                   ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) 
                                                    | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done)))) 
                                            && (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid))));
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr = 0x13U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid = 0U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write = 0U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3 = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read = 0U;
    } else if ((1U & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)))) {
        if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero 
                = (0U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res);
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read;
        }
    }
    vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht.commit(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht);
    vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb.commit(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb);
    vlSelfRef.__VdlyCommitQueuenul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags.commit(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags);
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc = 0U;
    } else if ((1U & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)))) {
        if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target 
                = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr)
                    ? (0xfffffffeU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
                                      + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm))
                    : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm 
                       + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc;
        }
    }
    vlSelfRef.nul_soc__DOT__imem_waiting = __Vdly__nul_soc__DOT__imem_waiting;
    vlSelfRef.nul_soc__DOT__dmem_waiting = __Vdly__nul_soc__DOT__dmem_waiting;
    vlSelfRef.commit_instr_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr;
    vlSelfRef.commit_mem_be_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be;
    vlSelfRef.commit_valid_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid;
    vlSelfRef.commit_mem_valid_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid) 
                                    & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid));
    vlSelfRef.commit_mem_addr_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr;
    vlSelfRef.commit_pc_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc;
    vlSelfRef.commit_mem_write_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write;
    vlSelfRef.commit_mem_data_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond) 
              | ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                  ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)
                  : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                      ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                      : ((4U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                          ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                          : ((5U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                              ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)
                              : ((6U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                  ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                  : ((7U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3)) 
                                     & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)))))))));
}

VL_INLINE_OPT void Vnul_soc___024root___nba_sequent__TOP__1(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_sequent__TOP__1\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.__VdlySet__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 = 0U;
    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v0 = 0U;
    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v1 = 0U;
    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v2 = 0U;
    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v3 = 0U;
    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v4 = 0U;
    if ((((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
          & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)) 
         & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write))) {
        if ((0x100U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)) {
            vlSelfRef.nul_soc__DOT__word_index = 4U;
            if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                vlSelfRef.nul_soc__DOT__tohost = ((0xffffff00U 
                                                   & vlSelfRef.nul_soc__DOT__tohost) 
                                                  | (0xffU 
                                                     & vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata));
            }
            if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                vlSelfRef.nul_soc__DOT__tohost = ((0xffff00ffU 
                                                   & vlSelfRef.nul_soc__DOT__tohost) 
                                                  | (0xff00U 
                                                     & vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata));
            }
            if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                vlSelfRef.nul_soc__DOT__tohost = ((0xff00ffffU 
                                                   & vlSelfRef.nul_soc__DOT__tohost) 
                                                  | (0xff0000U 
                                                     & vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata));
            }
            if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                vlSelfRef.nul_soc__DOT__tohost = ((0xffffffU 
                                                   & vlSelfRef.nul_soc__DOT__tohost) 
                                                  | (0xff000000U 
                                                     & vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata));
            }
        } else if ((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)) {
            vlSelfRef.nul_soc__DOT__word_index = 4U;
        }
        if ((0x100U != vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)) {
            if ((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)) {
                if ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                    vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v1 
                        = (0xffU & vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata);
                    vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v1 
                        = (0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                     >> 2U));
                    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v1 = 1U;
                }
                if ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                    vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v2 
                        = (0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata 
                                    >> 8U));
                    vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v2 
                        = (0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                     >> 2U));
                    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v2 = 1U;
                }
                if ((4U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                    vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v3 
                        = (0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata 
                                    >> 0x10U));
                    vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v3 
                        = (0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                     >> 2U));
                    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v3 = 1U;
                }
                if ((8U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be))) {
                    vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v4 
                        = (vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata 
                           >> 0x18U);
                    vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v4 
                        = (0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                     >> 2U));
                    vlSelfRef.__VdlySet__nul_soc__DOT__ram__v4 = 1U;
                }
            }
        }
    }
    if (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
         & (0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd)))) {
        vlSelfRef.__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data;
        vlSelfRef.__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd;
        vlSelfRef.__VdlySet__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 = 1U;
    }
    if (((IData)(vlSelfRef.loader_we_i) & (0x800U > vlSelfRef.loader_addr_i))) {
        vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v0 
            = vlSelfRef.loader_data_i;
        vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v0 
            = (0x7ffU & vlSelfRef.loader_addr_i);
        vlSelfRef.__VdlySet__nul_soc__DOT__ram__v0 = 1U;
    }
    vlSelfRef.tohost_o = vlSelfRef.nul_soc__DOT__tohost;
}

VL_INLINE_OPT void Vnul_soc___024root___nba_sequent__TOP__2(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_sequent__TOP__2\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1;
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6;
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h7d6a6d63__0;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h7d6a6d63__0 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_0;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_0 = 0;
    CData/*0:0*/ nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_1;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_1 = 0;
    // Body
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res = 0U;
    } else if ((1U & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)))) {
        if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res;
        }
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be 
        = (0xfU & ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                    ? ((IData)(1U) << (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res))
                    : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                        ? ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)
                            ? 0xcU : 3U) : 0xfU)));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata 
        = VL_SHIFTL_III(32,32,32, vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data, 
                        VL_SHIFTL_III(32,32,32, (3U 
                                                 & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res), 3U));
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr = 0x13U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr = 0U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1 = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2 = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3 = 0U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr = 0U;
        vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr = 0U;
    } else {
        if ((1U & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)))) {
            if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write 
                    = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write;
            }
        }
        if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1 
                = ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr))
                    ? 0U : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                             & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                                == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr)))
                             ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                             : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                            [vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr]));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2 
                = ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr))
                    ? 0U : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                             & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                                == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr)))
                             ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                             : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                            [vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr]));
        } else if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr = 0x13U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1 = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2 = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3 = 0U;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr = 0U;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr = 0U;
        } else if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr = 0x13U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch = 0U;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal = 0U;
        } else if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1 
                = ((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                    >> 0xfU))) ? 0U
                    : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                        & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                           == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0xfU))))
                        ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                        : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                       [(0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 0xfU))]));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2 
                = ((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                    >> 0x14U))) ? 0U
                    : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                        & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                           == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x14U))))
                        ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                        : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                       [(0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 0x14U))]));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd 
                = (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                            >> 7U));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3 
                = (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                         >> 0xcU));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal 
                = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal) 
                   & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid));
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_write;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_read;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr;
            if (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak) 
                 & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid))) {
                vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen = 1U;
            }
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken;
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target;
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr 
                = (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                            >> 0xfU));
            vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr 
                = (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                            >> 0x14U));
        }
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link)
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4
            : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data
                : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write 
        = ((IData)(vlSelfRef.rst_n) && (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
                                         & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready))
                                         ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write)
                                         : ((1U & (~ 
                                                   ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) 
                                                    | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done)))) 
                                            && (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write))));
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr = 0x13U;
    } else if ((((((~ (IData)(vlSelfRef.halted_o)) 
                   & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling))) 
                  & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall))) 
                 & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req)) 
                & (IData)(vlSelfRef.nul_soc__DOT__imem_ready))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid = 1U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
            = (((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc) 
                & (0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))
                ? vlSelfRef.nul_soc__DOT__ram[(0x7ffU 
                                               & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                                  >> 2U))]
                : 0x13U);
    }
    if (vlSelfRef.rst_n) {
        if (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
             & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
        } else if ((1U & (~ ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) 
                             | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done))))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
        }
    } else {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd = 0U;
    }
    if ((1U & ((~ (IData)(vlSelfRef.rst_n)) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done = 0U;
    } else if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling) {
        if (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req) 
             & (IData)(vlSelfRef.nul_soc__DOT__dmem_ready))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done = 1U;
        }
    } else if ((1U & (~ (IData)(vlSelfRef.halted_o)))) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done = 0U;
    }
    if (vlSelfRef.rst_n) {
        if ((1U & (((~ (IData)(vlSelfRef.halted_o)) 
                    & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling))) 
                   & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall))))) {
            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_next;
        }
        if ((((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid) 
              & (0x100073U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr)) 
             & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)))) {
            vlSelfRef.halted_o = 1U;
        }
    } else {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc = 0U;
        vlSelfRef.halted_o = 0U;
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd;
    vlSelfRef.nul_soc__DOT__imem_ready = ((0U == (IData)(vlSelfRef.imem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__imem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__imem_wait_left))));
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write) 
           & (0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd)));
    vlSelfRef.commit_reg_write_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                                    & (0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd)));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak = 0U;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_1 
        = ((4U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                         >> 0xcU))) | (5U == (7U & 
                                              (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0xcU))));
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_0 
        = ((0U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                         >> 0xcU))) | (1U == (7U & 
                                              (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0xcU))));
    if (vlSelfRef.commit_reg_write_o) {
        vlSelfRef.commit_rd_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd;
        vlSelfRef.commit_rd_val_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data;
    } else {
        vlSelfRef.commit_rd_o = 0U;
        vlSelfRef.commit_rd_val_o = 0U;
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_b 
        = (((IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1) 
            & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd) 
               == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr)))
            ? 2U : (((IData)(vlSelfRef.commit_reg_write_o) 
                     & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr) 
                        == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd)))
                     ? 1U : 0U));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_a 
        = (((IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1) 
            & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd) 
               == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr)))
            ? 2U : (((IData)(vlSelfRef.commit_reg_write_o) 
                     & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr) 
                        == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd)))
                     ? 1U : 0U));
    vlSelfRef.nul_soc__DOT__dmem_ready = ((0U == (IData)(vlSelfRef.dmem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__dmem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__dmem_wait_left))));
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0 
        = ((IData)(nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_0) 
           | ((IData)(nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_1) 
              | ((6U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                               >> 0xcU))) | (7U == 
                                             (7U & 
                                              (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0xcU))))));
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0 
        = ((IData)(nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_0) 
           | (2U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                           >> 0xcU))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in 
        = ((2U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_b))
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res
            : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_b))
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
        = ((2U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_a))
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res
            : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_a))
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done)) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read) 
              | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write)));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit 
        = (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags
           [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                      >> 2U))] == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc);
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_write = 0U;
    nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h7d6a6d63__0 
        = ((IData)(nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0) 
           | (IData)(nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgRegularize_he845e225_0_1));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src)
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm
            : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in);
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc)
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc
            : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero)
                ? 0U : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a));
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)) 
           & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req));
    if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken 
            = (1U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht
                     [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                >> 2U))] >> 1U));
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target 
            = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb
            [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                       >> 2U))];
    } else {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken = 0U;
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target = 0U;
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr 
        = vlSelfRef.__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_read = 0U;
    if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                  >> 6U)))) {
        if ((0x20U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
            if ((0x10U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero = 1U;
                            }
                        }
                    }
                }
            }
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 4U)))) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 2U)))) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_write = 1U;
                                }
                            }
                        }
                    }
                }
            }
        }
        if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                      >> 5U)))) {
            if ((0x10U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc = 1U;
                            }
                        }
                    }
                }
            }
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 4U)))) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 2U)))) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h7d6a6d63__0) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg = 1U;
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_read = 1U;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 1U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2 = 0U;
    if ((0x40U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
        if ((0x20U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 4U)))) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0xcU)))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr = 1U;
                                }
                            }
                        }
                    }
                    if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 2U)))) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op 
                                        = ((0x4000U 
                                            & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)
                                            ? ((0x2000U 
                                                & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)
                                                ? 9U
                                                : 8U)
                                            : ((0x2000U 
                                                & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)
                                                ? 9U
                                                : 1U));
                                }
                            }
                        }
                    }
                }
                if ((8U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link = 1U;
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch = 1U;
                            }
                        }
                    }
                } else if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                              >> 0xcU)))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link = 1U;
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch = 1U;
                            }
                        }
                    }
                } else if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch = 1U;
                        }
                    }
                }
            }
            if ((0x10U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 3U)))) {
                    if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 2U)))) {
                        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0x100073U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak = 1U;
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                }
                            }
                        }
                    }
                }
            } else if ((8U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                                = ((((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                 >> 0x1fU))) 
                                     << 0x15U) | (0x100000U 
                                                  & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                     >> 0xbU))) 
                                   | (((0xff000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr) 
                                       | (0x800U & 
                                          (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                           >> 9U))) 
                                      | (0x7feU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x14U))));
                        }
                    }
                }
            } else if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((0U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                          >> 0xcU)))) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                                = (((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x1fU))) 
                                    << 0xcU) | (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x14U));
                        }
                    }
                }
            } else if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h232a9f74__0) {
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2 = 1U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                            = (((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x1fU))) 
                                << 0xdU) | (((0x1000U 
                                              & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                 >> 0x13U)) 
                                             | (0x800U 
                                                & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   << 4U))) 
                                            | ((0x7e0U 
                                                & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x14U)) 
                                               | (0x1eU 
                                                  & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                     >> 7U)))));
                    }
                }
            }
        }
    } else if ((0x20U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
        if ((0x10U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 3U)))) {
                if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                              >> 2U)))) {
                    if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0x4000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                    if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                        if ((0U == 
                                             (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                              >> 0x19U))) {
                                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 2U;
                                        }
                                    } else if ((0U 
                                                == 
                                                (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                 >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 3U;
                                    }
                                } else if ((0x1000U 
                                            & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                    if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 6U;
                                    } else if ((0x20U 
                                                == 
                                                (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                 >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 7U;
                                    }
                                } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 4U;
                                }
                            } else if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                    if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 9U;
                                    }
                                } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 8U;
                                }
                            } else if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 5U;
                                }
                            } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 0U;
                            } else if ((0x20U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 1U;
                            }
                        }
                    }
                }
                if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                                = (0xfffff000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr);
                        }
                    }
                } else if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((0x4000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                    if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                    }
                                } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                }
                            } else if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                } else if ((0x20U == 
                                            (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                             >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                }
                            } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            }
                        } else if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                                }
                            } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            }
                        } else if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            }
                        } else if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                           >> 0x19U))) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                        } else if ((0x20U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                              >> 0x19U))) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                        }
                        if ((1U & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal)))) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2 = 1U;
                        }
                    }
                }
            }
        } else if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                             >> 3U)))) {
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 2U)))) {
                if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h02ba6cd6__0) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2 = 1U;
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                                = (((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                >> 0x1fU))) 
                                    << 0xcU) | ((0xfe0U 
                                                 & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                    >> 0x14U)) 
                                                | (0x1fU 
                                                   & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                      >> 7U))));
                        }
                    }
                }
            }
        }
    } else if ((0x10U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
        if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                      >> 3U)))) {
            if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                          >> 2U)))) {
                if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((0x4000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op 
                                    = ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)
                                        ? 2U : 3U);
                            } else if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 6U;
                                } else if ((0x20U == 
                                            (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                             >> 0x19U))) {
                                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 7U;
                                }
                            } else {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 4U;
                            }
                        } else if ((0x2000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op 
                                = ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)
                                    ? 9U : 8U);
                        } else if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0U == (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 5U;
                            }
                        } else {
                            vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op = 0U;
                        }
                    }
                }
            }
            if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                            = (0xfffff000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr);
                    }
                }
            } else if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                        = (((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x1fU))) 
                            << 0xcU) | (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x14U));
                    if ((0x4000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                        if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                      >> 0xdU)))) {
                            if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                                if ((0U != (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                            >> 0x19U))) {
                                    if ((0x20U != (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                   >> 0x19U))) {
                                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 1U;
                                    }
                                }
                            }
                        }
                    } else if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                         >> 0xdU)))) {
                        if ((0x1000U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                            if ((0U != (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x19U))) {
                                vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 1U;
                            }
                        }
                    }
                    if (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal) {
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 0U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 0U;
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm = 0U;
                    } else {
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                    }
                }
            }
        }
    } else if ((8U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
        if ((4U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
            if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                    if ((0U == (7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                      >> 0xcU)))) {
                        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                    }
                }
            }
        }
    } else if ((1U & (~ (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                         >> 2U)))) {
        if ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
            if ((1U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)) {
                if (nul_soc__DOT__core_top__DOT__core__DOT__decoder__DOT____VdfgExtracted_h7d6a6d63__0) {
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = 0U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write = 1U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src = 1U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = 1U;
                    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm 
                        = (((- (IData)((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x1fU))) 
                            << 0xcU) | (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x14U));
                }
            }
        }
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res 
        = ((8U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
            ? ((4U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                ? 0U : ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                         ? 0U : ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                                  ? (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                                     < vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)
                                  : VL_LTS_III(32, vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a, vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b))))
            : ((4U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                ? ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                    ? ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                        ? VL_SHIFTRS_III(32,32,5, vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a, 
                                         (0x1fU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b))
                        : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           >> (0x1fU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)))
                    : ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                        ? (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           << (0x1fU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b))
                        : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           ^ vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)))
                : ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                    ? ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                        ? (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           | vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)
                        : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b))
                    : ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op))
                        ? (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           - vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)
                        : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a 
                           + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b)))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write) 
              & ((0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd)) 
                 & (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1) 
                     & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd) 
                        == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                     >> 0xfU)))) | 
                    ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2) 
                     & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd) 
                        == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                     >> 0x14U))))))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req 
        = ((~ (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall) 
                | (IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6)) 
               | ((IData)(vlSelfRef.halted_o) | ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak) 
                                                 & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid))))) 
           & (IData)(vlSelfRef.rst_n));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling 
        = (((~ (IData)(vlSelfRef.nul_soc__DOT__imem_ready)) 
            & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req)) 
           | (IData)(nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch) 
              & (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch) 
                  != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken)) 
                 | ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch) 
                    & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target 
                       != vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target)))));
    vlSelfRef.illegal_instr_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal) 
                                 & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid) 
                                    & ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
                                       & (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_next 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)
            ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))
            : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target
                : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)));
}

VL_INLINE_OPT void Vnul_soc___024root___nba_sequent__TOP__3(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_sequent__TOP__3\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (vlSelfRef.__VdlySet__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0) {
        vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[vlSelfRef.__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0] 
            = vlSelfRef.__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0;
    }
    if (vlSelfRef.__VdlySet__nul_soc__DOT__ram__v0) {
        vlSelfRef.nul_soc__DOT__ram[vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v0] 
            = vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v0;
    }
    if (vlSelfRef.__VdlySet__nul_soc__DOT__ram__v1) {
        vlSelfRef.nul_soc__DOT__ram[vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v1] 
            = ((0xffffff00U & vlSelfRef.nul_soc__DOT__ram
                [vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v1]) 
               | (IData)(vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v1));
    }
    if (vlSelfRef.__VdlySet__nul_soc__DOT__ram__v2) {
        vlSelfRef.nul_soc__DOT__ram[vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v2] 
            = ((0xffff00ffU & vlSelfRef.nul_soc__DOT__ram
                [vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v2]) 
               | ((IData)(vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v2) 
                  << 8U));
    }
    if (vlSelfRef.__VdlySet__nul_soc__DOT__ram__v3) {
        vlSelfRef.nul_soc__DOT__ram[vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v3] 
            = ((0xff00ffffU & vlSelfRef.nul_soc__DOT__ram
                [vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v3]) 
               | ((IData)(vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v3) 
                  << 0x10U));
    }
    if (vlSelfRef.__VdlySet__nul_soc__DOT__ram__v4) {
        vlSelfRef.nul_soc__DOT__ram[vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v4] 
            = ((0xffffffU & vlSelfRef.nul_soc__DOT__ram
                [vlSelfRef.__VdlyDim0__nul_soc__DOT__ram__v4]) 
               | ((IData)(vlSelfRef.__VdlyVal__nul_soc__DOT__ram__v4) 
                  << 0x18U));
    }
}

VL_INLINE_OPT void Vnul_soc___024root___nba_comb__TOP__0(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___nba_comb__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.nul_soc__DOT__dmem_rdata = ((0x2000U 
                                           > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)
                                           ? vlSelfRef.nul_soc__DOT__ram
                                          [(0x7ffU 
                                            & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                               >> 2U))]
                                           : 0U);
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte 
        = (0xffU & ((0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res))
                     ? vlSelfRef.nul_soc__DOT__dmem_rdata
                     : ((1U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res))
                         ? (vlSelfRef.nul_soc__DOT__dmem_rdata 
                            >> 8U) : ((2U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res))
                                       ? (vlSelfRef.nul_soc__DOT__dmem_rdata 
                                          >> 0x10U)
                                       : (vlSelfRef.nul_soc__DOT__dmem_rdata 
                                          >> 0x18U)))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half 
        = (0xffffU & ((2U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)
                       ? (vlSelfRef.nul_soc__DOT__dmem_rdata 
                          >> 0x10U) : vlSelfRef.nul_soc__DOT__dmem_rdata));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data 
        = ((4U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
            ? ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                ? vlSelfRef.nul_soc__DOT__dmem_rdata
                : ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                    ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half)
                    : (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte)))
            : ((2U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                ? vlSelfRef.nul_soc__DOT__dmem_rdata
                : ((1U & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                    ? (((- (IData)((1U & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half) 
                                          >> 0xfU)))) 
                        << 0x10U) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half))
                    : (((- (IData)((1U & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte) 
                                          >> 7U)))) 
                        << 8U) | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte)))));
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
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__ico(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG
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
    IData/*31:0*/ __VicoIterCount;
    CData/*0:0*/ __VicoContinue;
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VicoIterCount = 0U;
    vlSelfRef.__VicoFirstIteration = 1U;
    __VicoContinue = 1U;
    while (__VicoContinue) {
        if (VL_UNLIKELY((0x64U < __VicoIterCount))) {
#ifdef VL_DEBUG
            Vnul_soc___024root___dump_triggers__ico(vlSelf);
#endif
            VL_FATAL_MT("Nul_Cpu/tb/nul_soc.v", 2, "", "Input combinational region did not converge.");
        }
        __VicoIterCount = ((IData)(1U) + __VicoIterCount);
        __VicoContinue = 0U;
        if (Vnul_soc___024root___eval_phase__ico(vlSelf)) {
            __VicoContinue = 1U;
        }
        vlSelfRef.__VicoFirstIteration = 0U;
    }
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
    if (VL_UNLIKELY((vlSelfRef.loader_we_i & 0xfeU))) {
        Verilated::overWidthError("loader_we_i");}
}
#endif  // VL_DEBUG
