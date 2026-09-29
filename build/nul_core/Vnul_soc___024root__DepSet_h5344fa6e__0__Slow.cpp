// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vnul_soc.h for the primary calling header

#include "Vnul_soc__pch.h"
#include "Vnul_soc___024root.h"

VL_ATTR_COLD void Vnul_soc___024root___eval_static(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_static\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vnul_soc___024root___eval_initial__TOP(Vnul_soc___024root* vlSelf);
VL_ATTR_COLD void Vnul_soc___024root____Vm_traceActivitySetAll(Vnul_soc___024root* vlSelf);

VL_ATTR_COLD void Vnul_soc___024root___eval_initial(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_initial\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    Vnul_soc___024root___eval_initial__TOP(vlSelf);
    Vnul_soc___024root____Vm_traceActivitySetAll(vlSelf);
    vlSelfRef.__Vtrigprevexpr___TOP__clk__0 = vlSelfRef.clk;
    vlSelfRef.__Vtrigprevexpr___TOP__rst_n__0 = vlSelfRef.rst_n;
}

VL_ATTR_COLD void Vnul_soc___024root___eval_initial__TOP(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_initial__TOP\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.nul_soc__DOT__tohost = 0U;
    vlSelfRef.nul_soc__DOT__init_index = 0U;
    while (VL_GTS_III(32, 0x800U, vlSelfRef.nul_soc__DOT__init_index)) {
        vlSelfRef.nul_soc__DOT__ram[(0x7ffU & vlSelfRef.nul_soc__DOT__init_index)] = 0x13U;
        vlSelfRef.nul_soc__DOT__init_index = ((IData)(1U) 
                                              + vlSelfRef.nul_soc__DOT__init_index);
    }
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[1U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[2U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[3U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[4U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[5U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[6U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[7U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[8U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[9U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xaU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xbU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xcU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xdU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xeU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0xfU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x10U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x11U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x12U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x13U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x14U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x15U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x16U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x17U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x18U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x19U] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1aU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1bU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1cU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1dU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1eU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0x1fU] = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__unnamedblk1__DOT__k = 0x20U;
}

VL_ATTR_COLD void Vnul_soc___024root___eval_final(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_final\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__stl(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG
VL_ATTR_COLD bool Vnul_soc___024root___eval_phase__stl(Vnul_soc___024root* vlSelf);

VL_ATTR_COLD void Vnul_soc___024root___eval_settle(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_settle\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    IData/*31:0*/ __VstlIterCount;
    CData/*0:0*/ __VstlContinue;
    // Body
    __VstlIterCount = 0U;
    vlSelfRef.__VstlFirstIteration = 1U;
    __VstlContinue = 1U;
    while (__VstlContinue) {
        if (VL_UNLIKELY((0x64U < __VstlIterCount))) {
#ifdef VL_DEBUG
            Vnul_soc___024root___dump_triggers__stl(vlSelf);
#endif
            VL_FATAL_MT("Nul_Cpu/tb/nul_soc.v", 2, "", "Settle region did not converge.");
        }
        __VstlIterCount = ((IData)(1U) + __VstlIterCount);
        __VstlContinue = 0U;
        if (Vnul_soc___024root___eval_phase__stl(vlSelf)) {
            __VstlContinue = 1U;
        }
        vlSelfRef.__VstlFirstIteration = 0U;
    }
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__stl(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___dump_triggers__stl\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1U & (~ vlSelfRef.__VstlTriggered.any()))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelfRef.__VstlTriggered.word(0U))) {
        VL_DBG_MSGF("         'stl' region trigger index 0 is active: Internal 'stl' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vnul_soc___024root___stl_sequent__TOP__0(Vnul_soc___024root* vlSelf);

VL_ATTR_COLD void Vnul_soc___024root___eval_stl(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_stl\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1ULL & vlSelfRef.__VstlTriggered.word(0U))) {
        Vnul_soc___024root___stl_sequent__TOP__0(vlSelf);
        Vnul_soc___024root____Vm_traceActivitySetAll(vlSelf);
    }
}

VL_ATTR_COLD void Vnul_soc___024root___stl_sequent__TOP__0(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___stl_sequent__TOP__0\n"); );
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
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero = 0U;
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc = 0U;
    vlSelfRef.tohost_o = vlSelfRef.nul_soc__DOT__tohost;
    vlSelfRef.commit_valid_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid;
    vlSelfRef.commit_pc_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc;
    vlSelfRef.commit_instr_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr;
    vlSelfRef.commit_mem_write_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write;
    vlSelfRef.commit_mem_be_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be;
    vlSelfRef.commit_mem_addr_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr;
    vlSelfRef.commit_mem_data_o = vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data;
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
    vlSelfRef.commit_mem_valid_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid) 
                                    & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid));
    vlSelfRef.nul_soc__DOT__dmem_rdata = ((0x2000U 
                                           > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)
                                           ? vlSelfRef.nul_soc__DOT__ram
                                          [(0x7ffU 
                                            & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                               >> 2U))]
                                           : 0U);
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit 
        = (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags
           [(0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                      >> 2U))] == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc);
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
    vlSelfRef.nul_soc__DOT__imem_ready = ((0U == (IData)(vlSelfRef.imem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__imem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__imem_wait_left))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link)
            ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4
            : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg)
                ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data
                : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak = 0U;
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_1 
        = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write) 
           & (0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd)));
    vlSelfRef.commit_reg_write_o = ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                                    & (0U != (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd)));
    vlSelfRef.nul_soc__DOT__dmem_ready = ((0U == (IData)(vlSelfRef.dmem_wait_cycles_i)) 
                                          | ((IData)(vlSelfRef.nul_soc__DOT__dmem_waiting) 
                                             & (0U 
                                                == (IData)(vlSelfRef.nul_soc__DOT__dmem_wait_left))));
    vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done)) 
           & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read) 
              | (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write)));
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
    nul_soc__DOT__core_top__DOT__core__DOT____VdfgRegularize_hb0f04aef_0_6 
        = ((~ (IData)(vlSelfRef.nul_soc__DOT__dmem_ready)) 
           & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req));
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

VL_ATTR_COLD void Vnul_soc___024root___eval_triggers__stl(Vnul_soc___024root* vlSelf);

VL_ATTR_COLD bool Vnul_soc___024root___eval_phase__stl(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_phase__stl\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __VstlExecute;
    // Body
    Vnul_soc___024root___eval_triggers__stl(vlSelf);
    __VstlExecute = vlSelfRef.__VstlTriggered.any();
    if (__VstlExecute) {
        Vnul_soc___024root___eval_stl(vlSelf);
    }
    return (__VstlExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__ico(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___dump_triggers__ico\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1U & (~ vlSelfRef.__VicoTriggered.any()))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelfRef.__VicoTriggered.word(0U))) {
        VL_DBG_MSGF("         'ico' region trigger index 0 is active: Internal 'ico' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__act(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___dump_triggers__act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1U & (~ vlSelfRef.__VactTriggered.any()))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelfRef.__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 0 is active: @(posedge clk)\n");
    }
    if ((2ULL & vlSelfRef.__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 1 is active: @(negedge rst_n)\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__nba(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___dump_triggers__nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1U & (~ vlSelfRef.__VnbaTriggered.any()))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 0 is active: @(posedge clk)\n");
    }
    if ((2ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 1 is active: @(negedge rst_n)\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vnul_soc___024root____Vm_traceActivitySetAll(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root____Vm_traceActivitySetAll\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.__Vm_traceActivity[0U] = 1U;
    vlSelfRef.__Vm_traceActivity[1U] = 1U;
    vlSelfRef.__Vm_traceActivity[2U] = 1U;
    vlSelfRef.__Vm_traceActivity[3U] = 1U;
    vlSelfRef.__Vm_traceActivity[4U] = 1U;
    vlSelfRef.__Vm_traceActivity[5U] = 1U;
}

VL_ATTR_COLD void Vnul_soc___024root___ctor_var_reset(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___ctor_var_reset\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelf->clk = VL_RAND_RESET_I(1);
    vlSelf->rst_n = VL_RAND_RESET_I(1);
    vlSelf->loader_we_i = VL_RAND_RESET_I(1);
    vlSelf->loader_addr_i = VL_RAND_RESET_I(32);
    vlSelf->loader_data_i = VL_RAND_RESET_I(32);
    vlSelf->imem_wait_cycles_i = VL_RAND_RESET_I(8);
    vlSelf->dmem_wait_cycles_i = VL_RAND_RESET_I(8);
    vlSelf->tohost_o = VL_RAND_RESET_I(32);
    vlSelf->halted_o = VL_RAND_RESET_I(1);
    vlSelf->illegal_instr_o = VL_RAND_RESET_I(1);
    vlSelf->commit_valid_o = VL_RAND_RESET_I(1);
    vlSelf->commit_pc_o = VL_RAND_RESET_I(32);
    vlSelf->commit_instr_o = VL_RAND_RESET_I(32);
    vlSelf->commit_reg_write_o = VL_RAND_RESET_I(1);
    vlSelf->commit_rd_o = VL_RAND_RESET_I(5);
    vlSelf->commit_rd_val_o = VL_RAND_RESET_I(32);
    vlSelf->commit_mem_valid_o = VL_RAND_RESET_I(1);
    vlSelf->commit_mem_write_o = VL_RAND_RESET_I(1);
    vlSelf->commit_mem_be_o = VL_RAND_RESET_I(4);
    vlSelf->commit_mem_addr_o = VL_RAND_RESET_I(32);
    vlSelf->commit_mem_data_o = VL_RAND_RESET_I(32);
    vlSelf->load_use_stall_count_o = VL_RAND_RESET_I(32);
    for (int __Vi0 = 0; __Vi0 < 2048; ++__Vi0) {
        vlSelf->nul_soc__DOT__ram[__Vi0] = VL_RAND_RESET_I(32);
    }
    vlSelf->nul_soc__DOT__tohost = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__imem_ready = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__dmem_ready = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__dmem_rdata = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__imem_waiting = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__imem_wait_left = VL_RAND_RESET_I(8);
    vlSelf->nul_soc__DOT__dmem_waiting = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__dmem_wait_left = VL_RAND_RESET_I(8);
    vlSelf->nul_soc__DOT__word_index = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__init_index = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core_imem_req = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core_dmem_wdata = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core_dmem_req = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core_dmem_be = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__predict_taken = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__predict_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1 = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2 = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd = VL_RAND_RESET_I(5);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr = VL_RAND_RESET_I(5);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr = VL_RAND_RESET_I(5);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3 = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd = VL_RAND_RESET_I(5);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3 = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4 = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd = VL_RAND_RESET_I(5);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__pc_next = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__pc_branch = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__is_stalling = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__reg_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_read = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_src = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__branch = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__link = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__jalr = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__ebreak = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_op = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__imm = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1 = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2 = VL_RAND_RESET_I(1);
    for (int __Vi0 = 0; __Vi0 < 32; ++__Vi0) {
        vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__reg_file[__Vi0] = VL_RAND_RESET_I(32);
    }
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__forward_a = VL_RAND_RESET_I(2);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__forward_b = VL_RAND_RESET_I(2);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__alu_res = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte = VL_RAND_RESET_I(8);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half = VL_RAND_RESET_I(16);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__unnamedblk1__DOT__k = VL_RAND_RESET_I(32);
    for (int __Vi0 = 0; __Vi0 < 256; ++__Vi0) {
        vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__bht[__Vi0] = VL_RAND_RESET_I(2);
    }
    for (int __Vi0 = 0; __Vi0 < 256; ++__Vi0) {
        vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb[__Vi0] = VL_RAND_RESET_I(32);
    }
    for (int __Vi0 = 0; __Vi0 < 256; ++__Vi0) {
        vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__tags[__Vi0] = VL_RAND_RESET_I(32);
    }
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit = VL_RAND_RESET_I(1);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen = VL_RAND_RESET_I(1);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr = VL_RAND_RESET_I(5);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr = VL_RAND_RESET_I(5);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write = VL_RAND_RESET_I(1);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr = VL_RAND_RESET_I(32);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid = VL_RAND_RESET_I(1);
    vlSelf->__Vdly__nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd = VL_RAND_RESET_I(5);
    vlSelf->__VdlyVal__nul_soc__DOT__ram__v0 = VL_RAND_RESET_I(32);
    vlSelf->__VdlyDim0__nul_soc__DOT__ram__v0 = VL_RAND_RESET_I(11);
    vlSelf->__VdlySet__nul_soc__DOT__ram__v0 = 0;
    vlSelf->__VdlyVal__nul_soc__DOT__ram__v1 = VL_RAND_RESET_I(8);
    vlSelf->__VdlyDim0__nul_soc__DOT__ram__v1 = VL_RAND_RESET_I(11);
    vlSelf->__VdlySet__nul_soc__DOT__ram__v1 = 0;
    vlSelf->__VdlyVal__nul_soc__DOT__ram__v2 = VL_RAND_RESET_I(8);
    vlSelf->__VdlyDim0__nul_soc__DOT__ram__v2 = VL_RAND_RESET_I(11);
    vlSelf->__VdlySet__nul_soc__DOT__ram__v2 = 0;
    vlSelf->__VdlyVal__nul_soc__DOT__ram__v3 = VL_RAND_RESET_I(8);
    vlSelf->__VdlyDim0__nul_soc__DOT__ram__v3 = VL_RAND_RESET_I(11);
    vlSelf->__VdlySet__nul_soc__DOT__ram__v3 = 0;
    vlSelf->__VdlyVal__nul_soc__DOT__ram__v4 = VL_RAND_RESET_I(8);
    vlSelf->__VdlyDim0__nul_soc__DOT__ram__v4 = VL_RAND_RESET_I(11);
    vlSelf->__VdlySet__nul_soc__DOT__ram__v4 = 0;
    vlSelf->__VdlyVal__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 = VL_RAND_RESET_I(32);
    vlSelf->__VdlyDim0__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 = VL_RAND_RESET_I(5);
    vlSelf->__VdlySet__nul_soc__DOT__core_top__DOT__core__DOT__reg_file__v0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = VL_RAND_RESET_I(1);
    vlSelf->__Vtrigprevexpr___TOP__rst_n__0 = VL_RAND_RESET_I(1);
    for (int __Vi0 = 0; __Vi0 < 6; ++__Vi0) {
        vlSelf->__Vm_traceActivity[__Vi0] = 0;
    }
}
