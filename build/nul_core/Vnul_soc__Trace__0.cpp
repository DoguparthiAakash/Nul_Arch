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
        bufp->chgIData(oldp+0,(vlSelfRef.nul_soc__DOT__init_index),32);
        bufp->chgIData(oldp+1,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__unnamedblk1__DOT__k),32);
    }
    if (VL_UNLIKELY((vlSelfRef.__Vm_traceActivity[1U] 
                     | vlSelfRef.__Vm_traceActivity
                     [3U]))) {
        bufp->chgBit(oldp+2,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req));
        bufp->chgBit(oldp+3,(vlSelfRef.nul_soc__DOT__imem_ready));
        bufp->chgBit(oldp+4,(vlSelfRef.nul_soc__DOT__dmem_ready));
        bufp->chgBit(oldp+5,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush));
        bufp->chgBit(oldp+6,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling));
    }
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[2U])) {
        bufp->chgBit(oldp+7,(vlSelfRef.nul_soc__DOT__imem_waiting));
        bufp->chgCData(oldp+8,(vlSelfRef.nul_soc__DOT__imem_wait_left),8);
        bufp->chgBit(oldp+9,(vlSelfRef.nul_soc__DOT__dmem_waiting));
        bufp->chgCData(oldp+10,(vlSelfRef.nul_soc__DOT__dmem_wait_left),8);
        bufp->chgIData(oldp+11,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                  ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                                  : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))),32);
        bufp->chgIData(oldp+12,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc),32);
        bufp->chgIData(oldp+13,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data),32);
        bufp->chgCData(oldp+14,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3),3);
        bufp->chgBit(oldp+15,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read));
        bufp->chgBit(oldp+16,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg));
        bufp->chgBit(oldp+17,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch));
        bufp->chgBit(oldp+18,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero));
        bufp->chgBit(oldp+19,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond));
        bufp->chgBit(oldp+20,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link));
        bufp->chgIData(oldp+21,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target),32);
        bufp->chgBit(oldp+22,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken));
        bufp->chgIData(oldp+23,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target),32);
        bufp->chgIData(oldp+24,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res),32);
        bufp->chgIData(oldp+25,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data),32);
        bufp->chgIData(oldp+26,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4),32);
        bufp->chgIData(oldp+27,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc),32);
        bufp->chgIData(oldp+28,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr),32);
        bufp->chgIData(oldp+29,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr),32);
        bufp->chgIData(oldp+30,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data),32);
        bufp->chgBit(oldp+31,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg));
        bufp->chgBit(oldp+32,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link));
        bufp->chgBit(oldp+33,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid));
        bufp->chgBit(oldp+34,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid));
        bufp->chgBit(oldp+35,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write));
        bufp->chgCData(oldp+36,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be),4);
        bufp->chgBit(oldp+37,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch));
        bufp->chgBit(oldp+38,((1U & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond) 
                                     | ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                         ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)
                                         : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                             ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                             : ((4U 
                                                 == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                                 ? 
                                                (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                                 : 
                                                ((5U 
                                                  == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                                  ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)
                                                  : 
                                                 ((6U 
                                                   == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                                   ? 
                                                  (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                                   : 
                                                  ((7U 
                                                    == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3)) 
                                                   & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)))))))))));
        bufp->chgIData(oldp+39,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index),32);
        bufp->chgCData(oldp+40,((0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                          >> 2U))),8);
    }
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[3U])) {
        bufp->chgIData(oldp+41,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc),32);
        bufp->chgBit(oldp+42,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req));
        bufp->chgBit(oldp+43,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write));
        bufp->chgCData(oldp+44,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be),4);
        bufp->chgIData(oldp+45,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res),32);
        bufp->chgIData(oldp+46,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata),32);
        bufp->chgBit(oldp+47,(((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc) 
                               & (0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))));
        bufp->chgBit(oldp+48,((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)));
        bufp->chgSData(oldp+49,((0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                           >> 2U))),11);
        bufp->chgSData(oldp+50,((0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                           >> 2U))),11);
        bufp->chgBit(oldp+51,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken));
        bufp->chgIData(oldp+52,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target),32);
        bufp->chgIData(oldp+53,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc),32);
        bufp->chgIData(oldp+54,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr),32);
        bufp->chgBit(oldp+55,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid));
        bufp->chgBit(oldp+56,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid));
        bufp->chgBit(oldp+57,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken));
        bufp->chgIData(oldp+58,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target),32);
        bufp->chgIData(oldp+59,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc),32);
        bufp->chgIData(oldp+60,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1),32);
        bufp->chgIData(oldp+61,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2),32);
        bufp->chgIData(oldp+62,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm),32);
        bufp->chgIData(oldp+63,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr),32);
        bufp->chgCData(oldp+64,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd),5);
        bufp->chgCData(oldp+65,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr),5);
        bufp->chgCData(oldp+66,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr),5);
        bufp->chgCData(oldp+67,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op),4);
        bufp->chgCData(oldp+68,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3),3);
        bufp->chgBit(oldp+69,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write));
        bufp->chgBit(oldp+70,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write));
        bufp->chgBit(oldp+71,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read));
        bufp->chgBit(oldp+72,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal));
        bufp->chgBit(oldp+73,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src));
        bufp->chgBit(oldp+74,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg));
        bufp->chgBit(oldp+75,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch));
        bufp->chgBit(oldp+76,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc));
        bufp->chgBit(oldp+77,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero));
        bufp->chgBit(oldp+78,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link));
        bufp->chgBit(oldp+79,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr));
        bufp->chgBit(oldp+80,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen));
        bufp->chgBit(oldp+81,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken));
        bufp->chgIData(oldp+82,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target),32);
        bufp->chgIData(oldp+83,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr),32);
        bufp->chgCData(oldp+84,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd),5);
        bufp->chgBit(oldp+85,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write));
        bufp->chgBit(oldp+86,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done));
        bufp->chgBit(oldp+87,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid));
        bufp->chgCData(oldp+88,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd),5);
        bufp->chgBit(oldp+89,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write));
        bufp->chgIData(oldp+90,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr)
                                  ? (0xfffffffeU & 
                                     (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
                                      + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm))
                                  : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm 
                                     + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc))),32);
        bufp->chgBit(oldp+91,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall));
        bufp->chgBit(oldp+92,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write));
        bufp->chgBit(oldp+93,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_write));
        bufp->chgBit(oldp+94,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_read));
        bufp->chgBit(oldp+95,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src));
        bufp->chgBit(oldp+96,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg));
        bufp->chgBit(oldp+97,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch));
        bufp->chgBit(oldp+98,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc));
        bufp->chgBit(oldp+99,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero));
        bufp->chgBit(oldp+100,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link));
        bufp->chgBit(oldp+101,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr));
        bufp->chgBit(oldp+102,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak));
        bufp->chgBit(oldp+103,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal));
        bufp->chgCData(oldp+104,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op),4);
        bufp->chgIData(oldp+105,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm),32);
        bufp->chgCData(oldp+106,((7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0xcU))),3);
        bufp->chgCData(oldp+107,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                           >> 0xfU))),5);
        bufp->chgCData(oldp+108,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                           >> 0x14U))),5);
        bufp->chgCData(oldp+109,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                           >> 7U))),5);
        bufp->chgBit(oldp+110,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1));
        bufp->chgBit(oldp+111,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2));
        bufp->chgIData(oldp+112,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data),32);
        bufp->chgCData(oldp+113,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_a),2);
        bufp->chgCData(oldp+114,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_b),2);
        bufp->chgIData(oldp+115,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a),32);
        bufp->chgIData(oldp+116,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in),32);
        bufp->chgIData(oldp+117,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a),32);
        bufp->chgIData(oldp+118,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b),32);
        bufp->chgIData(oldp+119,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res),32);
        bufp->chgBit(oldp+120,((0U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res)));
        bufp->chgIData(oldp+121,((0xfffffffeU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
                                                 + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm))),32);
        bufp->chgCData(oldp+122,((0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                           >> 2U))),8);
        bufp->chgBit(oldp+123,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit));
        bufp->chgCData(oldp+124,((0x7fU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)),7);
        bufp->chgCData(oldp+125,((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                  >> 0x19U)),7);
    }
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[4U])) {
        bufp->chgIData(oldp+126,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0]),32);
        bufp->chgIData(oldp+127,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[1]),32);
        bufp->chgIData(oldp+128,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[2]),32);
        bufp->chgIData(oldp+129,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[3]),32);
        bufp->chgIData(oldp+130,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[4]),32);
        bufp->chgIData(oldp+131,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[5]),32);
        bufp->chgIData(oldp+132,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[6]),32);
        bufp->chgIData(oldp+133,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[7]),32);
        bufp->chgIData(oldp+134,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[8]),32);
        bufp->chgIData(oldp+135,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[9]),32);
        bufp->chgIData(oldp+136,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[10]),32);
        bufp->chgIData(oldp+137,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[11]),32);
        bufp->chgIData(oldp+138,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[12]),32);
        bufp->chgIData(oldp+139,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[13]),32);
        bufp->chgIData(oldp+140,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[14]),32);
        bufp->chgIData(oldp+141,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[15]),32);
        bufp->chgIData(oldp+142,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[16]),32);
        bufp->chgIData(oldp+143,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[17]),32);
        bufp->chgIData(oldp+144,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[18]),32);
        bufp->chgIData(oldp+145,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[19]),32);
        bufp->chgIData(oldp+146,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[20]),32);
        bufp->chgIData(oldp+147,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[21]),32);
        bufp->chgIData(oldp+148,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[22]),32);
        bufp->chgIData(oldp+149,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[23]),32);
        bufp->chgIData(oldp+150,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[24]),32);
        bufp->chgIData(oldp+151,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[25]),32);
        bufp->chgIData(oldp+152,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[26]),32);
        bufp->chgIData(oldp+153,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[27]),32);
        bufp->chgIData(oldp+154,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[28]),32);
        bufp->chgIData(oldp+155,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[29]),32);
        bufp->chgIData(oldp+156,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[30]),32);
        bufp->chgIData(oldp+157,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[31]),32);
    }
    if (VL_UNLIKELY(vlSelfRef.__Vm_traceActivity[5U])) {
        bufp->chgIData(oldp+158,(vlSelfRef.nul_soc__DOT__dmem_rdata),32);
        bufp->chgCData(oldp+159,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte),8);
        bufp->chgSData(oldp+160,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half),16);
        bufp->chgIData(oldp+161,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data),32);
    }
    bufp->chgBit(oldp+162,(vlSelfRef.clk));
    bufp->chgBit(oldp+163,(vlSelfRef.rst_n));
    bufp->chgBit(oldp+164,(vlSelfRef.loader_we_i));
    bufp->chgIData(oldp+165,(vlSelfRef.loader_addr_i),32);
    bufp->chgIData(oldp+166,(vlSelfRef.loader_data_i),32);
    bufp->chgCData(oldp+167,(vlSelfRef.imem_wait_cycles_i),8);
    bufp->chgCData(oldp+168,(vlSelfRef.dmem_wait_cycles_i),8);
    bufp->chgIData(oldp+169,(vlSelfRef.tohost_o),32);
    bufp->chgBit(oldp+170,(vlSelfRef.halted_o));
    bufp->chgBit(oldp+171,(vlSelfRef.illegal_instr_o));
    bufp->chgBit(oldp+172,(vlSelfRef.commit_valid_o));
    bufp->chgIData(oldp+173,(vlSelfRef.commit_pc_o),32);
    bufp->chgIData(oldp+174,(vlSelfRef.commit_instr_o),32);
    bufp->chgBit(oldp+175,(vlSelfRef.commit_reg_write_o));
    bufp->chgCData(oldp+176,(vlSelfRef.commit_rd_o),5);
    bufp->chgIData(oldp+177,(vlSelfRef.commit_rd_val_o),32);
    bufp->chgBit(oldp+178,(vlSelfRef.commit_mem_valid_o));
    bufp->chgBit(oldp+179,(vlSelfRef.commit_mem_write_o));
    bufp->chgCData(oldp+180,(vlSelfRef.commit_mem_be_o),4);
    bufp->chgIData(oldp+181,(vlSelfRef.commit_mem_addr_o),32);
    bufp->chgIData(oldp+182,(vlSelfRef.commit_mem_data_o),32);
    bufp->chgIData(oldp+183,(vlSelfRef.load_use_stall_count_o),32);
    bufp->chgIData(oldp+184,(vlSelfRef.nul_soc__DOT__tohost),32);
    bufp->chgIData(oldp+185,((((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc) 
                               & (0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))
                               ? vlSelfRef.nul_soc__DOT__ram
                              [(0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                          >> 2U))] : 0x13U)),32);
    bufp->chgIData(oldp+186,(vlSelfRef.nul_soc__DOT__word_index),32);
    bufp->chgIData(oldp+187,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)
                               ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                   ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                                   : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))
                               : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken)
                                   ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target
                                   : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))),32);
    bufp->chgIData(oldp+188,(((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0xfU)))
                               ? 0U : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                                        & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                                           == (0x1fU 
                                               & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0xfU))))
                                        ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                                        : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                                       [(0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0xfU))]))),32);
    bufp->chgIData(oldp+189,(((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                               >> 0x14U)))
                               ? 0U : (((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write) 
                                        & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd) 
                                           == (0x1fU 
                                               & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0x14U))))
                                        ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data
                                        : vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file
                                       [(0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                                  >> 0x14U))]))),32);
    bufp->chgBit(oldp+190,(((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
                            & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch))));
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
    vlSymsp->TOP.__Vm_traceActivity[2U] = 0U;
    vlSymsp->TOP.__Vm_traceActivity[3U] = 0U;
    vlSymsp->TOP.__Vm_traceActivity[4U] = 0U;
    vlSymsp->TOP.__Vm_traceActivity[5U] = 0U;
}
