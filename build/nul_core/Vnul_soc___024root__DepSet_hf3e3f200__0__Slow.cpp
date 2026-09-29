// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vnul_soc.h for the primary calling header

#include "Vnul_soc__pch.h"
#include "Vnul_soc__Syms.h"
#include "Vnul_soc___024root.h"

#ifdef VL_DEBUG
VL_ATTR_COLD void Vnul_soc___024root___dump_triggers__stl(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG

VL_ATTR_COLD void Vnul_soc___024root___eval_triggers__stl(Vnul_soc___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root___eval_triggers__stl\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.__VstlTriggered.set(0U, (IData)(vlSelfRef.__VstlFirstIteration));
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vnul_soc___024root___dump_triggers__stl(vlSelf);
    }
#endif
}
