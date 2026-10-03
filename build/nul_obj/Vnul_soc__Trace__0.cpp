// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Tracing implementation internals
#include "verilated_vcd_c.h"
#include "Vnul_soc__Syms.h"


void Vnul_soc___024root__trace_chg_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp);

void Vnul_soc___024root__trace_chg_0(void* voidSelf, VerilatedVcd::Buffer* bufp) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_chg_0\n"); );
    // Init
    Vnul_soc___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vnul_soc___024root*>(voidSelf);
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    if (VL_UNLIKELY(!vlSymsp->__Vm_activity)) return;
    // Body
    Vnul_soc___024root__trace_chg_0_sub_0((&vlSymsp->TOP), bufp);
}

void Vnul_soc___024root__trace_chg_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_chg_0_sub_0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    uint32_t* const oldp VL_ATTR_UNUSED = bufp->oldp(vlSymsp->__Vm_baseCode + 1);
    // Body
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[0U])) {
        bufp->chgWData(oldp+0,(vlSelfRef.nul_soc__DOT__program_path),1024);
        bufp->chgIData(oldp+32,(vlSelfRef.nul_soc__DOT__init_i),32);
    }
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[1U])) {
        bufp->chgIData(oldp+33,(vlSelfRef.nul_soc__DOT__write_i),32);
        bufp->chgCData(oldp+34,(vlSelfRef.nul_soc__DOT__cycle_count),3);
        bufp->chgBit(oldp+35,((1U != (3U & (IData)(vlSelfRef.nul_soc__DOT__cycle_count)))));
        bufp->chgBit(oldp+36,((2U != (IData)(vlSelfRef.nul_soc__DOT__cycle_count))));
        bufp->chgBit(oldp+37,(((0U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)) 
                               | (2U == (IData)(vlSelfRef.nul_soc__DOT__core__DOT__state)))));
        bufp->chgIData(oldp+38,(vlSelfRef.nul_soc__DOT__core__DOT__pc),32);
        bufp->chgBit(oldp+39,(vlSelfRef.nul_soc__DOT__dmem_valid));
        bufp->chgBit(oldp+40,(vlSelfRef.nul_soc__DOT__dmem_write));
        bufp->chgIData(oldp+41,((0xfffffffcU & vlSelfRef.nul_soc__DOT__core__DOT__pending_addr)),32);
        bufp->chgIData(oldp+42,(vlSelfRef.nul_soc__DOT__dmem_wdata),32);
        bufp->chgCData(oldp+43,(vlSelfRef.nul_soc__DOT__dmem_byte_en),4);
        bufp->chgIData(oldp+44,(vlSelfRef.nul_soc__DOT__dmem_rdata),32);
        bufp->chgIData(oldp+45,(vlSelfRef.nul_soc__DOT____Vcellinp__core__imem_rdata_i),32);
        bufp->chgCData(oldp+46,(vlSelfRef.nul_soc__DOT__core__DOT__state),3);
        bufp->chgIData(oldp+47,(vlSelfRef.nul_soc__DOT__core__DOT__instr_pc),32);
        bufp->chgIData(oldp+48,(vlSelfRef.nul_soc__DOT__core__DOT__instr_q),32);
        bufp->chgIData(oldp+49,(vlSelfRef.nul_soc__DOT__core__DOT__regs[0]),32);
        bufp->chgIData(oldp+50,(vlSelfRef.nul_soc__DOT__core__DOT__regs[1]),32);
        bufp->chgIData(oldp+51,(vlSelfRef.nul_soc__DOT__core__DOT__regs[2]),32);
        bufp->chgIData(oldp+52,(vlSelfRef.nul_soc__DOT__core__DOT__regs[3]),32);
        bufp->chgIData(oldp+53,(vlSelfRef.nul_soc__DOT__core__DOT__regs[4]),32);
        bufp->chgIData(oldp+54,(vlSelfRef.nul_soc__DOT__core__DOT__regs[5]),32);
        bufp->chgIData(oldp+55,(vlSelfRef.nul_soc__DOT__core__DOT__regs[6]),32);
        bufp->chgIData(oldp+56,(vlSelfRef.nul_soc__DOT__core__DOT__regs[7]),32);
        bufp->chgCData(oldp+57,(vlSelfRef.nul_soc__DOT__core__DOT__flags),4);
        bufp->chgCData(oldp+58,(vlSelfRef.nul_soc__DOT__core__DOT__pending_kind),4);
        bufp->chgIData(oldp+59,(vlSelfRef.nul_soc__DOT__core__DOT__pending_addr),32);
        bufp->chgIData(oldp+60,(vlSelfRef.nul_soc__DOT__core__DOT__pending_store_value),32);
        bufp->chgIData(oldp+61,(vlSelfRef.nul_soc__DOT__core__DOT__pending_left),32);
        bufp->chgIData(oldp+62,(vlSelfRef.nul_soc__DOT__core__DOT__pending_target),32);
        bufp->chgCData(oldp+63,(vlSelfRef.nul_soc__DOT__core__DOT__pending_rd),3);
        bufp->chgCData(oldp+64,(vlSelfRef.nul_soc__DOT__core__DOT__pending_opcode),8);
        bufp->chgCData(oldp+65,(vlSelfRef.nul_soc__DOT__core__DOT__pending_size),2);
        bufp->chgBit(oldp+66,(vlSelfRef.nul_soc__DOT__core__DOT__pending_sign_extend));
        bufp->chgIData(oldp+67,(vlSelfRef.nul_soc__DOT__core__DOT__pending_instr_pc),32);
        bufp->chgIData(oldp+68,(vlSelfRef.nul_soc__DOT__core__DOT__pending_instr),32);
        bufp->chgIData(oldp+69,(vlSelfRef.nul_soc__DOT__core__DOT__pending_rmw_result),32);
        bufp->chgCData(oldp+70,((vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                 >> 0x18U)),8);
        bufp->chgCData(oldp+71,((7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                       >> 0x15U))),3);
        bufp->chgCData(oldp+72,((7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                       >> 0x12U))),3);
        bufp->chgCData(oldp+73,((7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                       >> 0xfU))),3);
        bufp->chgCData(oldp+74,((3U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                       >> 0xdU))),2);
        bufp->chgSData(oldp+75,((0x1fffU & vlSelfRef.nul_soc__DOT__core__DOT__instr_q)),13);
        bufp->chgIData(oldp+76,(vlSelfRef.nul_soc__DOT__core__DOT__signed_displacement),32);
        bufp->chgIData(oldp+77,(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__result),32);
        bufp->chgBit(oldp+78,(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry));
        bufp->chgBit(oldp+79,(vlSelfRef.nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow));
        bufp->chgIData(oldp+80,(vlSelfRef.nul_soc__DOT__core__DOT__branch_target__Vstatic__signed_words),32);
        bufp->chgIData(oldp+81,(vlSelfRef.nul_soc__DOT__core__DOT__conditional_target__Vstatic__signed_words),32);
        bufp->chgIData(oldp+82,(vlSelfRef.nul_soc__DOT__core__DOT__effective_address),32);
        bufp->chgCData(oldp+83,(vlSelfRef.nul_soc__DOT__core__DOT__decoded_access_size),2);
        bufp->chgBit(oldp+84,(vlSelfRef.nul_soc__DOT__core__DOT__decoded_sign_extend));
        bufp->chgBit(oldp+85,(vlSelfRef.nul_soc__DOT__core__DOT__decoded_alignment_ok));
        bufp->chgIData(oldp+86,(vlSelfRef.nul_soc__DOT__core__DOT__ldi_value),32);
        bufp->chgIData(oldp+87,(vlSelfRef.nul_soc__DOT__core__DOT__jump_target_exec),32);
        bufp->chgIData(oldp+88,(vlSelfRef.nul_soc__DOT__core__DOT__conditional_target_exec),32);
        bufp->chgIData(oldp+89,(((0U == (3U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                               >> 0xdU)))
                                  ? vlSelfRef.nul_soc__DOT__core__DOT__regs
                                 [(7U & (vlSelfRef.nul_soc__DOT__core__DOT__instr_q 
                                         >> 0xfU))]
                                  : vlSelfRef.nul_soc__DOT__core__DOT__signed_displacement)),32);
        bufp->chgIData(oldp+90,(vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_a),32);
        bufp->chgIData(oldp+91,(vlSelfRef.nul_soc__DOT__core__DOT__isolated_alu_b),32);
        bufp->chgIData(oldp+92,(vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_result),32);
        bufp->chgCData(oldp+93,(vlSelfRef.nul_soc__DOT__core__DOT__exec_alu_flags),4);
        bufp->chgIData(oldp+94,(vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_a),32);
        bufp->chgIData(oldp+95,(vlSelfRef.nul_soc__DOT__core__DOT__isolated_mem_alu_b),32);
        bufp->chgIData(oldp+96,(vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_result),32);
        bufp->chgCData(oldp+97,(vlSelfRef.nul_soc__DOT__core__DOT__mem_alu_flags),4);
        bufp->chgIData(oldp+98,((vlSelfRef.nul_soc__DOT__dmem_rdata 
                                 >> (0x18U & (vlSelfRef.nul_soc__DOT__core__DOT__pending_addr 
                                              << 3U)))),32);
        bufp->chgIData(oldp+99,(vlSelfRef.nul_soc__DOT__core__DOT__loaded_value),32);
        bufp->chgIData(oldp+100,(vlSelfRef.nul_soc__DOT__core__DOT__i),32);
    }
    bufp->chgBit(oldp+101,(vlSelfRef.clk));
    bufp->chgBit(oldp+102,(vlSelfRef.rst_n));
    bufp->chgBit(oldp+103,(vlSelfRef.halted));
    bufp->chgBit(oldp+104,(vlSelfRef.illegal_instr));
    bufp->chgIData(oldp+105,(vlSelfRef.tohost),32);
    bufp->chgBit(oldp+106,(vlSelfRef.retire_valid));
    bufp->chgIData(oldp+107,(vlSelfRef.retire_pc),32);
    bufp->chgIData(oldp+108,(vlSelfRef.retire_instr),32);
    bufp->chgBit(oldp+109,(vlSelfRef.retire_rd_we));
    bufp->chgCData(oldp+110,(vlSelfRef.retire_rd),3);
    bufp->chgIData(oldp+111,(vlSelfRef.retire_rd_val),32);
    bufp->chgBit(oldp+112,(vlSelfRef.retire_mem_valid));
    bufp->chgBit(oldp+113,(vlSelfRef.retire_mem_write));
    bufp->chgIData(oldp+114,(vlSelfRef.retire_mem_addr),32);
    bufp->chgIData(oldp+115,(vlSelfRef.retire_mem_data),32);
    bufp->chgCData(oldp+116,(vlSelfRef.retire_mem_mask),4);
}

void Vnul_soc___024root__trace_cleanup(void* voidSelf, VerilatedVcd* /*unused*/) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_cleanup\n"); );
    // Init
    Vnul_soc___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vnul_soc___024root*>(voidSelf);
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    // Body
    vlSymsp->__Vm_activity = false;
    vlSymsp->TOP.__Vm_traceActivity[0U] = 0U;
    vlSymsp->TOP.__Vm_traceActivity[1U] = 0U;
}
