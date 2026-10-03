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

extern const VlWide<32>/*1023:0*/ Vnul_soc__ConstPool__CONST_hd6b7ba52_0;

VL_ATTR_COLD void Vnul_soc___024root___eval_initial__TOP(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_initial__TOP\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    VlWide<3>/*95:0*/ __Vtemp_2;
    // Body
    vlSelfRef.nul_soc__DOT__program_path[0U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0U];
    vlSelfRef.nul_soc__DOT__program_path[1U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[1U];
    vlSelfRef.nul_soc__DOT__program_path[2U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[2U];
    vlSelfRef.nul_soc__DOT__program_path[3U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[3U];
    vlSelfRef.nul_soc__DOT__program_path[4U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[4U];
    vlSelfRef.nul_soc__DOT__program_path[5U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[5U];
    vlSelfRef.nul_soc__DOT__program_path[6U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[6U];
    vlSelfRef.nul_soc__DOT__program_path[7U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[7U];
    vlSelfRef.nul_soc__DOT__program_path[8U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[8U];
    vlSelfRef.nul_soc__DOT__program_path[9U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[9U];
    vlSelfRef.nul_soc__DOT__program_path[0xaU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xaU];
    vlSelfRef.nul_soc__DOT__program_path[0xbU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xbU];
    vlSelfRef.nul_soc__DOT__program_path[0xcU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xcU];
    vlSelfRef.nul_soc__DOT__program_path[0xdU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xdU];
    vlSelfRef.nul_soc__DOT__program_path[0xeU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xeU];
    vlSelfRef.nul_soc__DOT__program_path[0xfU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0xfU];
    vlSelfRef.nul_soc__DOT__program_path[0x10U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x10U];
    vlSelfRef.nul_soc__DOT__program_path[0x11U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x11U];
    vlSelfRef.nul_soc__DOT__program_path[0x12U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x12U];
    vlSelfRef.nul_soc__DOT__program_path[0x13U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x13U];
    vlSelfRef.nul_soc__DOT__program_path[0x14U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x14U];
    vlSelfRef.nul_soc__DOT__program_path[0x15U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x15U];
    vlSelfRef.nul_soc__DOT__program_path[0x16U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x16U];
    vlSelfRef.nul_soc__DOT__program_path[0x17U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x17U];
    vlSelfRef.nul_soc__DOT__program_path[0x18U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x18U];
    vlSelfRef.nul_soc__DOT__program_path[0x19U] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x19U];
    vlSelfRef.nul_soc__DOT__program_path[0x1aU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1aU];
    vlSelfRef.nul_soc__DOT__program_path[0x1bU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1bU];
    vlSelfRef.nul_soc__DOT__program_path[0x1cU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1cU];
    vlSelfRef.nul_soc__DOT__program_path[0x1dU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1dU];
    vlSelfRef.nul_soc__DOT__program_path[0x1eU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1eU];
    vlSelfRef.nul_soc__DOT__program_path[0x1fU] = Vnul_soc__ConstPool__CONST_hd6b7ba52_0[0x1fU];
    vlSelfRef.nul_soc__DOT__init_i = 0U;
    while (VL_GTS_III(32, 0x1000U, vlSelfRef.nul_soc__DOT__init_i)) {
        vlSelfRef.nul_soc__DOT__instr_mem[(0xfffU & vlSelfRef.nul_soc__DOT__init_i)] = 0U;
        vlSelfRef.nul_soc__DOT__data_mem[(0xfffU & vlSelfRef.nul_soc__DOT__init_i)] = 0U;
        vlSelfRef.nul_soc__DOT__init_i = ((IData)(1U) 
                                          + vlSelfRef.nul_soc__DOT__init_i);
    }
    __Vtemp_2[0U] = 0x6d3d2573U;
    __Vtemp_2[1U] = 0x6f677261U;
    __Vtemp_2[2U] = 0x7072U;
    if (VL_UNLIKELY(VL_VALUEPLUSARGS_INW(1024, VL_CVT_PACK_STR_NW(3, __Vtemp_2), 
                                         vlSelfRef.nul_soc__DOT__program_path))) {
        VL_READMEM_N(true, 32, 4096, 0, VL_CVT_PACK_STR_NW(32, vlSelfRef.nul_soc__DOT__program_path)
                     ,  &(vlSelfRef.nul_soc__DOT__instr_mem)
                     , 0, ~0ULL);
    }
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
    // Body
    vlSelfRef.nul_soc__DOT__dmem_valid = ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                          | (4U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)));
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
    vlSelfRef.nul_soc__DOT__dmem_write = ((4U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                          | ((3U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                                             & ((1U 
                                                 == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
                                                | ((4U 
                                                    == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind)) 
                                                   | (6U 
                                                      == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind))))));
    vlSelfRef.nul_soc__DOT__dmem_wdata = (vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value 
                                          << (0x18U 
                                              & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                                 << 3U)));
    vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i 
        = ((((0U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
             | (2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state))) 
            & (IData)((0U == (0xffffc003U & vlSelfRef.nul_soc__DOT__core__DOT__pc))))
            ? vlSelfRef.nul_soc__DOT__instr_mem[(0xfffU 
                                                 & (vlSelfRef.nul_soc__DOT__core__DOT__pc 
                                                    >> 2U))]
            : 1U);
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
    vlSelfRef.nul_soc__DOT__dmem_rdata = ((0U == (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                                  >> 0xeU))
                                           ? vlSelfRef.nul_soc__DOT__data_mem
                                          [(0xfffU 
                                            & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                               >> 2U))]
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
}

VL_ATTR_COLD void Vnul_soc___024root___ctor_var_reset(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___ctor_var_reset\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelf->clk = VL_RAND_RESET_I(1);
    vlSelf->rst_n = VL_RAND_RESET_I(1);
    vlSelf->halted = VL_RAND_RESET_I(1);
    vlSelf->illegal_instr = VL_RAND_RESET_I(1);
    vlSelf->tohost = VL_RAND_RESET_I(32);
    vlSelf->retire_valid = VL_RAND_RESET_I(1);
    vlSelf->retire_pc = VL_RAND_RESET_I(32);
    vlSelf->retire_instr = VL_RAND_RESET_I(32);
    vlSelf->retire_rd_we = VL_RAND_RESET_I(1);
    vlSelf->retire_rd = VL_RAND_RESET_I(3);
    vlSelf->retire_rd_val = VL_RAND_RESET_I(32);
    vlSelf->retire_mem_valid = VL_RAND_RESET_I(1);
    vlSelf->retire_mem_write = VL_RAND_RESET_I(1);
    vlSelf->retire_mem_addr = VL_RAND_RESET_I(32);
    vlSelf->retire_mem_data = VL_RAND_RESET_I(32);
    vlSelf->retire_mem_mask = VL_RAND_RESET_I(4);
    for (int __Vi0 = 0; __Vi0 < 4096; ++__Vi0) {
        vlSelf->nul_soc__DOT__instr_mem[__Vi0] = VL_RAND_RESET_I(32);
    }
    for (int __Vi0 = 0; __Vi0 < 4096; ++__Vi0) {
        vlSelf->nul_soc__DOT__data_mem[__Vi0] = VL_RAND_RESET_I(32);
    }
    VL_RAND_RESET_W(1024, vlSelf->nul_soc__DOT__program_path);
    vlSelf->nul_soc__DOT__init_i = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__write_i = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__cycle_count = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__dmem_valid = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__dmem_write = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__dmem_wdata = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__dmem_byte_en = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__dmem_rdata = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT____Vcellinp__core__imem_rdata_i = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__state = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core__DOT__pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__instr_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__instr_q = VL_RAND_RESET_I(32);
    for (int __Vi0 = 0; __Vi0 < 8; ++__Vi0) {
        vlSelf->nul_soc__DOT__core__DOT__regs[__Vi0] = VL_RAND_RESET_I(32);
    }
    vlSelf->nul_soc__DOT__core__DOT__flags = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core__DOT__pending_kind = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core__DOT__pending_addr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_store_value = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_left = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_target = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_rd = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core__DOT__pending_opcode = VL_RAND_RESET_I(8);
    vlSelf->nul_soc__DOT__core__DOT__pending_size = VL_RAND_RESET_I(2);
    vlSelf->nul_soc__DOT__core__DOT__pending_sign_extend = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core__DOT__pending_instr_pc = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_instr = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__pending_rmw_result = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__opcode = VL_RAND_RESET_I(8);
    vlSelf->nul_soc__DOT__core__DOT__rd = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core__DOT__ra = VL_RAND_RESET_I(3);
    vlSelf->nul_soc__DOT__core__DOT__addr_mode = VL_RAND_RESET_I(2);
    vlSelf->nul_soc__DOT__core__DOT__signed_displacement = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__alu_flags__Vstatic__result = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core__DOT__branch_target__Vstatic__signed_words = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__conditional_target__Vstatic__signed_words = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__effective_address = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__decoded_access_size = VL_RAND_RESET_I(2);
    vlSelf->nul_soc__DOT__core__DOT__decoded_sign_extend = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core__DOT__decoded_alignment_ok = VL_RAND_RESET_I(1);
    vlSelf->nul_soc__DOT__core__DOT__ldi_value = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__jump_target_exec = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__conditional_target_exec = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__isolated_alu_a = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__isolated_alu_b = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__exec_alu_result = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__exec_alu_flags = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core__DOT__isolated_mem_alu_a = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__isolated_mem_alu_b = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__mem_alu_result = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__mem_alu_flags = VL_RAND_RESET_I(4);
    vlSelf->nul_soc__DOT__core__DOT__loaded_value = VL_RAND_RESET_I(32);
    vlSelf->nul_soc__DOT__core__DOT__i = VL_RAND_RESET_I(32);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__Vfuncout = VL_RAND_RESET_I(1);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__op = VL_RAND_RESET_I(8);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__Vfuncout = VL_RAND_RESET_I(1);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__op = VL_RAND_RESET_I(8);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__Vfuncout = VL_RAND_RESET_I(32);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__extend_load__7__data = VL_RAND_RESET_I(32);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__Vfuncout = VL_RAND_RESET_I(4);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__size = VL_RAND_RESET_I(2);
    vlSelf->__Vfunc_nul_soc__DOT__core__DOT__store_mask__12__byte_offset = VL_RAND_RESET_I(2);
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = VL_RAND_RESET_I(1);
    vlSelf->__Vtrigprevexpr___TOP__rst_n__0 = VL_RAND_RESET_I(1);
    for (int __Vi0 = 0; __Vi0 < 2; ++__Vi0) {
        vlSelf->__Vm_traceActivity[__Vi0] = 0;
    }
}
