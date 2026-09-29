// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Tracing implementation internals
#include "verilated_vcd_c.h"
#include "Vnul_soc__Syms.h"


VL_ATTR_COLD void Vnul_soc___024root__trace_init_sub__TOP__0(Vnul_soc___024root* vlSelf, VerilatedVcd* tracep) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_init_sub__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    const int c = vlSymsp->__Vm_baseCode;
    // Body
    tracep->declBit(c+163,0,"clk",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+164,0,"rst_n",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+165,0,"loader_we_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+166,0,"loader_addr_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+167,0,"loader_data_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+168,0,"imem_wait_cycles_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+169,0,"dmem_wait_cycles_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+170,0,"tohost_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+171,0,"halted_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+172,0,"illegal_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+173,0,"commit_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+174,0,"commit_pc_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+175,0,"commit_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+176,0,"commit_reg_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+177,0,"commit_rd_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+178,0,"commit_rd_val_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+179,0,"commit_mem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+180,0,"commit_mem_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+181,0,"commit_mem_be_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+182,0,"commit_mem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+183,0,"commit_mem_data_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+184,0,"load_use_stall_count_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->pushPrefix("nul_soc", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBus(c+192,0,"MEM_WORDS",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+193,0,"TOHOST_ADDR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+163,0,"clk",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+164,0,"rst_n",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+165,0,"loader_we_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+166,0,"loader_addr_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+167,0,"loader_data_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+168,0,"imem_wait_cycles_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+169,0,"dmem_wait_cycles_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+170,0,"tohost_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+171,0,"halted_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+172,0,"illegal_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+173,0,"commit_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+174,0,"commit_pc_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+175,0,"commit_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+176,0,"commit_reg_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+177,0,"commit_rd_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+178,0,"commit_rd_val_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+179,0,"commit_mem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+180,0,"commit_mem_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+181,0,"commit_mem_be_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+182,0,"commit_mem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+183,0,"commit_mem_data_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+184,0,"load_use_stall_count_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+185,0,"tohost",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+3,0,"imem_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+42,0,"imem_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+4,0,"imem_ready",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+186,0,"imem_rdata",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+43,0,"dmem_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+44,0,"dmem_we",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+45,0,"dmem_be",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+46,0,"dmem_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+47,0,"dmem_wdata",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+5,0,"dmem_ready",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+159,0,"dmem_rdata",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+194,0,"INDEX_BITS",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+195,0,"MEM_BYTES",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+48,0,"imem_in_range",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+49,0,"dmem_in_range",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+50,0,"imem_index",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 10,0);
    tracep->declBus(c+51,0,"dmem_index",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 10,0);
    tracep->declBit(c+8,0,"imem_waiting",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+9,0,"imem_wait_left",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBit(c+10,0,"dmem_waiting",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+11,0,"dmem_wait_left",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+187,0,"word_index",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::INTEGER, false,-1, 31,0);
    tracep->declBus(c+1,0,"init_index",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::INTEGER, false,-1, 31,0);
    tracep->pushPrefix("core_top", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBit(c+163,0,"clk",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+164,0,"rst_n",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+3,0,"imem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+42,0,"imem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+4,0,"imem_ready_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+186,0,"imem_rdata_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+43,0,"dmem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+44,0,"dmem_we_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+45,0,"dmem_be_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+46,0,"dmem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+47,0,"dmem_wdata_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+5,0,"dmem_ready_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+159,0,"dmem_rdata_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+171,0,"halted_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+172,0,"illegal_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+173,0,"commit_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+174,0,"commit_pc_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+175,0,"commit_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+176,0,"commit_reg_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+177,0,"commit_rd_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+178,0,"commit_rd_val_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+179,0,"commit_mem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+180,0,"commit_mem_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+181,0,"commit_mem_be_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+182,0,"commit_mem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+183,0,"commit_mem_data_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+184,0,"load_use_stall_count_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+42,0,"core_imem_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+3,0,"core_imem_req",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+46,0,"core_dmem_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+47,0,"core_dmem_wdata",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+44,0,"core_dmem_we",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+43,0,"core_dmem_req",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+45,0,"core_dmem_be",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->pushPrefix("core", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBit(c+163,0,"clk",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+164,0,"rst_n",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+42,0,"imem_addr",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+3,0,"imem_req",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+4,0,"imem_ready",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+186,0,"imem_data",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+46,0,"dmem_addr",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+47,0,"dmem_wdata",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+159,0,"dmem_rdata",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+44,0,"dmem_we",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+43,0,"dmem_req",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+5,0,"dmem_ready",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+45,0,"dmem_be",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBit(c+171,0,"halted_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+172,0,"illegal_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+173,0,"commit_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+174,0,"commit_pc_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+175,0,"commit_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+176,0,"commit_reg_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+177,0,"commit_rd_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+178,0,"commit_rd_val_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+179,0,"commit_mem_valid_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+180,0,"commit_mem_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+181,0,"commit_mem_be_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+182,0,"commit_mem_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+183,0,"commit_mem_data_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+184,0,"load_use_stall_count_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+52,0,"predict_taken",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+53,0,"predict_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+6,0,"mispredict_flush",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+12,0,"correct_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+54,0,"if_id_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+55,0,"if_id_instr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+56,0,"if_id_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+57,0,"id_ex_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+58,0,"if_id_predicted_taken",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+59,0,"if_id_predicted_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+60,0,"id_ex_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+61,0,"id_ex_rs1",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+62,0,"id_ex_rs2",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+63,0,"id_ex_imm",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+64,0,"id_ex_instr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+65,0,"id_ex_rd",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+66,0,"id_ex_rs1_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+67,0,"id_ex_rs2_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+68,0,"id_ex_alu_op",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+69,0,"id_ex_funct3",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBit(c+70,0,"id_ex_reg_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+71,0,"id_ex_mem_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+72,0,"id_ex_mem_read",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+73,0,"id_ex_illegal",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+74,0,"id_ex_alu_src",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+75,0,"id_ex_mem_to_reg",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+76,0,"id_ex_branch",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+77,0,"id_ex_alu_src_a_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+78,0,"id_ex_alu_src_a_zero",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+79,0,"id_ex_link",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+80,0,"id_ex_jalr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+81,0,"ebreak_seen",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+82,0,"id_ex_predicted_taken",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+83,0,"id_ex_predicted_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+13,0,"ex_mem_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+46,0,"ex_mem_alu_res",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+14,0,"ex_mem_dmem_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+84,0,"ex_mem_instr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+85,0,"ex_mem_rd",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+15,0,"ex_mem_funct3",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBit(c+86,0,"ex_mem_reg_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+44,0,"ex_mem_mem_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+16,0,"ex_mem_mem_read",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+17,0,"ex_mem_mem_to_reg",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+87,0,"ex_mem_mem_done",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+88,0,"ex_mem_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+18,0,"ex_mem_branch",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+19,0,"ex_mem_zero",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+20,0,"ex_mem_uncond",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+21,0,"ex_mem_link",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+22,0,"ex_mem_branch_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+23,0,"ex_mem_predicted_taken",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+24,0,"ex_mem_predicted_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+25,0,"mem_wb_alu_res",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+26,0,"mem_wb_mem_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+27,0,"mem_wb_pc_plus4",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+28,0,"mem_wb_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+29,0,"mem_wb_instr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+30,0,"mem_wb_mem_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+31,0,"mem_wb_trace_mem_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+89,0,"mem_wb_rd",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBit(c+90,0,"mem_wb_reg_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+32,0,"mem_wb_mem_to_reg",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+33,0,"mem_wb_link",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+34,0,"mem_wb_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+35,0,"mem_wb_mem_valid",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+36,0,"mem_wb_mem_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+37,0,"mem_wb_mem_be",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+42,0,"pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+188,0,"pc_next",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+38,0,"pc_branch",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+91,0,"branch_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+92,0,"load_use_stall",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+7,0,"is_stalling",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+93,0,"reg_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+94,0,"mem_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+95,0,"mem_read",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+96,0,"alu_src",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+97,0,"mem_to_reg",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+98,0,"branch",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+99,0,"alu_src_a_pc",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+100,0,"alu_src_a_zero",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+101,0,"link",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+102,0,"jalr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+103,0,"ebreak",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+104,0,"decoded_illegal",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+105,0,"alu_op",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+106,0,"imm",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+107,0,"funct3",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBus(c+108,0,"rs1_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+109,0,"rs2_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+110,0,"rd_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBit(c+111,0,"uses_rs1",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+112,0,"uses_rs2",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+189,0,"rs1_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+190,0,"rs2_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->pushPrefix("reg_file", VerilatedTracePrefixType::ARRAY_UNPACKED);
    for (int i = 0; i < 32; ++i) {
        tracep->declBus(c+127+i*1,0,"",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, true,(i+0), 31,0);
    }
    tracep->popPrefix();
    tracep->declBus(c+89,0,"wb_rd_addr",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+113,0,"wb_write_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+90,0,"wb_reg_write",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+114,0,"forward_a",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 1,0);
    tracep->declBus(c+115,0,"forward_b",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 1,0);
    tracep->declBus(c+116,0,"alu_fwd_a",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+117,0,"alu_fwd_b_in",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+118,0,"alu_in_a",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+119,0,"alu_in_b",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+120,0,"alu_res",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+121,0,"alu_zero",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+122,0,"jalr_target",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+160,0,"selected_load_byte",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+161,0,"selected_load_half",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 15,0);
    tracep->declBus(c+162,0,"formatted_load_data",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+15,0,"br_f3",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBit(c+19,0,"br_zero",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+39,0,"pc_branch_qual",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->pushPrefix("alu", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBus(c+68,0,"op_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+118,0,"a_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+119,0,"b_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+120,0,"result_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+196,0,"OP_ADD",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+197,0,"OP_SUB",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+198,0,"OP_AND",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+199,0,"OP_OR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+200,0,"OP_XOR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+201,0,"OP_SLL",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+202,0,"OP_SRL",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+203,0,"OP_SRA",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+204,0,"OP_SLT",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+205,0,"OP_SLTU",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->popPrefix();
    tracep->pushPrefix("bpred", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBus(c+206,0,"TABLE_SIZE",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+207,0,"ADDR_WIDTH",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+163,0,"clk",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+164,0,"rst_n",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+42,0,"fetch_pc_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+52,0,"predict_taken_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+53,0,"predict_target_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+191,0,"update_en_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+13,0,"update_pc_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+38,0,"actual_taken_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+22,0,"actual_target_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBus(c+40,0,"reset_index",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::INTEGER, false,-1, 31,0);
    tracep->declBus(c+123,0,"fetch_idx",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBus(c+41,0,"update_idx",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 7,0);
    tracep->declBit(c+124,0,"btb_hit",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->popPrefix();
    tracep->pushPrefix("decoder", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBus(c+55,0,"instr_i",-1, VerilatedTraceSigDirection::INPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+93,0,"reg_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+94,0,"mem_write_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+95,0,"mem_read_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+96,0,"alu_src_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+97,0,"mem_to_reg_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+98,0,"branch_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+99,0,"alu_src_a_pc_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+100,0,"alu_src_a_zero_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+101,0,"link_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+102,0,"jalr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+103,0,"ebreak_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+104,0,"illegal_instr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+105,0,"alu_op_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+106,0,"imm_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 31,0);
    tracep->declBit(c+111,0,"uses_rs1_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBit(c+112,0,"uses_rs2_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1);
    tracep->declBus(c+108,0,"rs1_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+109,0,"rs2_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+110,0,"rd_addr_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 4,0);
    tracep->declBus(c+107,0,"funct3_o",-1, VerilatedTraceSigDirection::OUTPUT, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBus(c+208,0,"OP_R",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+209,0,"OP_I",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+210,0,"OP_LOAD",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+211,0,"OP_STORE",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+212,0,"OP_BRANCH",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+213,0,"OP_JALR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+214,0,"OP_JAL",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+215,0,"OP_LUI",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+216,0,"OP_AUIPC",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+217,0,"OP_MISC",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+218,0,"OP_SYSTEM",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+196,0,"ALU_ADD",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+197,0,"ALU_SUB",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+198,0,"ALU_AND",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+199,0,"ALU_OR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+200,0,"ALU_XOR",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+201,0,"ALU_SLL",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+202,0,"ALU_SRL",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+203,0,"ALU_SRA",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+204,0,"ALU_SLT",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+205,0,"ALU_SLTU",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::PARAMETER, VerilatedTraceSigType::LOGIC, false,-1, 3,0);
    tracep->declBus(c+125,0,"opcode",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->declBus(c+107,0,"funct3",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 2,0);
    tracep->declBus(c+126,0,"funct7",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::WIRE, VerilatedTraceSigType::LOGIC, false,-1, 6,0);
    tracep->popPrefix();
    tracep->pushPrefix("unnamedblk1", VerilatedTracePrefixType::SCOPE_MODULE);
    tracep->declBus(c+2,0,"k",-1, VerilatedTraceSigDirection::NONE, VerilatedTraceSigKind::VAR, VerilatedTraceSigType::INTEGER, false,-1, 31,0);
    tracep->popPrefix();
    tracep->popPrefix();
    tracep->popPrefix();
    tracep->popPrefix();
}

VL_ATTR_COLD void Vnul_soc___024root__trace_init_top(Vnul_soc___024root* vlSelf, VerilatedVcd* tracep) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_init_top\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    Vnul_soc___024root__trace_init_sub__TOP__0(vlSelf, tracep);
}

VL_ATTR_COLD void Vnul_soc___024root__trace_const_0(void* voidSelf, VerilatedVcd::Buffer* bufp);
VL_ATTR_COLD void Vnul_soc___024root__trace_full_0(void* voidSelf, VerilatedVcd::Buffer* bufp);
void Vnul_soc___024root__trace_chg_0(void* voidSelf, VerilatedVcd::Buffer* bufp);
void Vnul_soc___024root__trace_cleanup(void* voidSelf, VerilatedVcd* /*unused*/);

VL_ATTR_COLD void Vnul_soc___024root__trace_register(Vnul_soc___024root* vlSelf, VerilatedVcd* tracep) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_register\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    tracep->addConstCb(&Vnul_soc___024root__trace_const_0, 0U, vlSelf);
    tracep->addFullCb(&Vnul_soc___024root__trace_full_0, 0U, vlSelf);
    tracep->addChgCb(&Vnul_soc___024root__trace_chg_0, 0U, vlSelf);
    tracep->addCleanupCb(&Vnul_soc___024root__trace_cleanup, vlSelf);
}

VL_ATTR_COLD void Vnul_soc___024root__trace_const_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp);

VL_ATTR_COLD void Vnul_soc___024root__trace_const_0(void* voidSelf, VerilatedVcd::Buffer* bufp) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_const_0\n"); );
    // Init
    Vnul_soc___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vnul_soc___024root*>(voidSelf);
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    // Body
    Vnul_soc___024root__trace_const_0_sub_0((&vlSymsp->TOP), bufp);
}

VL_ATTR_COLD void Vnul_soc___024root__trace_const_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_const_0_sub_0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    uint32_t* const oldp VL_ATTR_UNUSED = bufp->oldp(vlSymsp->__Vm_baseCode);
    // Body
    bufp->fullIData(oldp+192,(0x800U),32);
    bufp->fullIData(oldp+193,(0x100U),32);
    bufp->fullIData(oldp+194,(0xbU),32);
    bufp->fullIData(oldp+195,(0x2000U),32);
    bufp->fullCData(oldp+196,(0U),4);
    bufp->fullCData(oldp+197,(1U),4);
    bufp->fullCData(oldp+198,(2U),4);
    bufp->fullCData(oldp+199,(3U),4);
    bufp->fullCData(oldp+200,(4U),4);
    bufp->fullCData(oldp+201,(5U),4);
    bufp->fullCData(oldp+202,(6U),4);
    bufp->fullCData(oldp+203,(7U),4);
    bufp->fullCData(oldp+204,(8U),4);
    bufp->fullCData(oldp+205,(9U),4);
    bufp->fullIData(oldp+206,(0x100U),32);
    bufp->fullIData(oldp+207,(0x20U),32);
    bufp->fullCData(oldp+208,(0x33U),7);
    bufp->fullCData(oldp+209,(0x13U),7);
    bufp->fullCData(oldp+210,(3U),7);
    bufp->fullCData(oldp+211,(0x23U),7);
    bufp->fullCData(oldp+212,(0x63U),7);
    bufp->fullCData(oldp+213,(0x67U),7);
    bufp->fullCData(oldp+214,(0x6fU),7);
    bufp->fullCData(oldp+215,(0x37U),7);
    bufp->fullCData(oldp+216,(0x17U),7);
    bufp->fullCData(oldp+217,(0xfU),7);
    bufp->fullCData(oldp+218,(0x73U),7);
}

VL_ATTR_COLD void Vnul_soc___024root__trace_full_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp);

VL_ATTR_COLD void Vnul_soc___024root__trace_full_0(void* voidSelf, VerilatedVcd::Buffer* bufp) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_full_0\n"); );
    // Init
    Vnul_soc___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vnul_soc___024root*>(voidSelf);
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    // Body
    Vnul_soc___024root__trace_full_0_sub_0((&vlSymsp->TOP), bufp);
}

VL_ATTR_COLD void Vnul_soc___024root__trace_full_0_sub_0(Vnul_soc___024root* vlSelf, VerilatedVcd::Buffer* bufp) {
    (void)vlSelf;  // Prevent unused variable warning
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vnul_soc___024root__trace_full_0_sub_0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    uint32_t* const oldp VL_ATTR_UNUSED = bufp->oldp(vlSymsp->__Vm_baseCode);
    // Body
    bufp->fullIData(oldp+1,(vlSelfRef.nul_soc__DOT__init_index),32);
    bufp->fullIData(oldp+2,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__unnamedblk1__DOT__k),32);
    bufp->fullBit(oldp+3,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_imem_req));
    bufp->fullBit(oldp+4,(vlSelfRef.nul_soc__DOT__imem_ready));
    bufp->fullBit(oldp+5,(vlSelfRef.nul_soc__DOT__dmem_ready));
    bufp->fullBit(oldp+6,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush));
    bufp->fullBit(oldp+7,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling));
    bufp->fullBit(oldp+8,(vlSelfRef.nul_soc__DOT__imem_waiting));
    bufp->fullCData(oldp+9,(vlSelfRef.nul_soc__DOT__imem_wait_left),8);
    bufp->fullBit(oldp+10,(vlSelfRef.nul_soc__DOT__dmem_waiting));
    bufp->fullCData(oldp+11,(vlSelfRef.nul_soc__DOT__dmem_wait_left),8);
    bufp->fullIData(oldp+12,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                               ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                               : ((IData)(4U) + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))),32);
    bufp->fullIData(oldp+13,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc),32);
    bufp->fullIData(oldp+14,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_dmem_data),32);
    bufp->fullCData(oldp+15,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3),3);
    bufp->fullBit(oldp+16,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_read));
    bufp->fullBit(oldp+17,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_to_reg));
    bufp->fullBit(oldp+18,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch));
    bufp->fullBit(oldp+19,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero));
    bufp->fullBit(oldp+20,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond));
    bufp->fullBit(oldp+21,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_link));
    bufp->fullIData(oldp+22,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target),32);
    bufp->fullBit(oldp+23,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_taken));
    bufp->fullIData(oldp+24,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_predicted_target),32);
    bufp->fullIData(oldp+25,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_alu_res),32);
    bufp->fullIData(oldp+26,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_data),32);
    bufp->fullIData(oldp+27,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc_plus4),32);
    bufp->fullIData(oldp+28,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_pc),32);
    bufp->fullIData(oldp+29,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_instr),32);
    bufp->fullIData(oldp+30,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_addr),32);
    bufp->fullIData(oldp+31,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_trace_mem_data),32);
    bufp->fullBit(oldp+32,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_to_reg));
    bufp->fullBit(oldp+33,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_link));
    bufp->fullBit(oldp+34,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_valid));
    bufp->fullBit(oldp+35,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_valid));
    bufp->fullBit(oldp+36,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_write));
    bufp->fullCData(oldp+37,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_mem_be),4);
    bufp->fullBit(oldp+38,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch));
    bufp->fullBit(oldp+39,((1U & ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_uncond) 
                                  | ((0U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                      ? (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero)
                                      : ((1U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                          ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                          : ((4U == (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_funct3))
                                              ? (~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_zero))
                                              : ((5U 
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
    bufp->fullIData(oldp+40,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__reset_index),32);
    bufp->fullCData(oldp+41,((0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc 
                                       >> 2U))),8);
    bufp->fullIData(oldp+42,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc),32);
    bufp->fullBit(oldp+43,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_req));
    bufp->fullBit(oldp+44,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_write));
    bufp->fullCData(oldp+45,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_be),4);
    bufp->fullIData(oldp+46,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res),32);
    bufp->fullIData(oldp+47,(vlSelfRef.nul_soc__DOT__core_top__DOT__core_dmem_wdata),32);
    bufp->fullBit(oldp+48,(((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc) 
                            & (0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))));
    bufp->fullBit(oldp+49,((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res)));
    bufp->fullSData(oldp+50,((0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                        >> 2U))),11);
    bufp->fullSData(oldp+51,((0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_alu_res 
                                        >> 2U))),11);
    bufp->fullBit(oldp+52,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken));
    bufp->fullIData(oldp+53,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target),32);
    bufp->fullIData(oldp+54,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_pc),32);
    bufp->fullIData(oldp+55,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr),32);
    bufp->fullBit(oldp+56,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_valid));
    bufp->fullBit(oldp+57,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_valid));
    bufp->fullBit(oldp+58,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_taken));
    bufp->fullIData(oldp+59,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_predicted_target),32);
    bufp->fullIData(oldp+60,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc),32);
    bufp->fullIData(oldp+61,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1),32);
    bufp->fullIData(oldp+62,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2),32);
    bufp->fullIData(oldp+63,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm),32);
    bufp->fullIData(oldp+64,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_instr),32);
    bufp->fullCData(oldp+65,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rd),5);
    bufp->fullCData(oldp+66,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs1_addr),5);
    bufp->fullCData(oldp+67,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_rs2_addr),5);
    bufp->fullCData(oldp+68,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_op),4);
    bufp->fullCData(oldp+69,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_funct3),3);
    bufp->fullBit(oldp+70,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_reg_write));
    bufp->fullBit(oldp+71,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_write));
    bufp->fullBit(oldp+72,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_read));
    bufp->fullBit(oldp+73,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_illegal));
    bufp->fullBit(oldp+74,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src));
    bufp->fullBit(oldp+75,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_mem_to_reg));
    bufp->fullBit(oldp+76,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_branch));
    bufp->fullBit(oldp+77,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_pc));
    bufp->fullBit(oldp+78,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_alu_src_a_zero));
    bufp->fullBit(oldp+79,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_link));
    bufp->fullBit(oldp+80,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr));
    bufp->fullBit(oldp+81,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak_seen));
    bufp->fullBit(oldp+82,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_taken));
    bufp->fullIData(oldp+83,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_predicted_target),32);
    bufp->fullIData(oldp+84,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_instr),32);
    bufp->fullCData(oldp+85,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_rd),5);
    bufp->fullBit(oldp+86,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_reg_write));
    bufp->fullBit(oldp+87,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_mem_done));
    bufp->fullBit(oldp+88,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_valid));
    bufp->fullCData(oldp+89,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_rd),5);
    bufp->fullBit(oldp+90,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_wb_reg_write));
    bufp->fullIData(oldp+91,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_jalr)
                               ? (0xfffffffeU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
                                                 + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm))
                               : (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm 
                                  + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_pc))),32);
    bufp->fullBit(oldp+92,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__load_use_stall));
    bufp->fullBit(oldp+93,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_write));
    bufp->fullBit(oldp+94,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_write));
    bufp->fullBit(oldp+95,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_read));
    bufp->fullBit(oldp+96,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src));
    bufp->fullBit(oldp+97,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mem_to_reg));
    bufp->fullBit(oldp+98,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__branch));
    bufp->fullBit(oldp+99,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_pc));
    bufp->fullBit(oldp+100,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_src_a_zero));
    bufp->fullBit(oldp+101,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__link));
    bufp->fullBit(oldp+102,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__jalr));
    bufp->fullBit(oldp+103,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ebreak));
    bufp->fullBit(oldp+104,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__decoded_illegal));
    bufp->fullCData(oldp+105,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_op),4);
    bufp->fullIData(oldp+106,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__imm),32);
    bufp->fullCData(oldp+107,((7U & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                     >> 0xcU))),3);
    bufp->fullCData(oldp+108,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0xfU))),5);
    bufp->fullCData(oldp+109,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 0x14U))),5);
    bufp->fullCData(oldp+110,((0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                                        >> 7U))),5);
    bufp->fullBit(oldp+111,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs1));
    bufp->fullBit(oldp+112,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__uses_rs2));
    bufp->fullIData(oldp+113,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__wb_write_data),32);
    bufp->fullCData(oldp+114,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_a),2);
    bufp->fullCData(oldp+115,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__forward_b),2);
    bufp->fullIData(oldp+116,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a),32);
    bufp->fullIData(oldp+117,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_b_in),32);
    bufp->fullIData(oldp+118,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_a),32);
    bufp->fullIData(oldp+119,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_in_b),32);
    bufp->fullIData(oldp+120,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res),32);
    bufp->fullBit(oldp+121,((0U == vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_res)));
    bufp->fullIData(oldp+122,((0xfffffffeU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__alu_fwd_a 
                                              + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__id_ex_imm))),32);
    bufp->fullCData(oldp+123,((0xffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                        >> 2U))),8);
    bufp->fullBit(oldp+124,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__bpred__DOT__btb_hit));
    bufp->fullCData(oldp+125,((0x7fU & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr)),7);
    bufp->fullCData(oldp+126,((vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
                               >> 0x19U)),7);
    bufp->fullIData(oldp+127,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[0]),32);
    bufp->fullIData(oldp+128,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[1]),32);
    bufp->fullIData(oldp+129,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[2]),32);
    bufp->fullIData(oldp+130,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[3]),32);
    bufp->fullIData(oldp+131,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[4]),32);
    bufp->fullIData(oldp+132,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[5]),32);
    bufp->fullIData(oldp+133,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[6]),32);
    bufp->fullIData(oldp+134,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[7]),32);
    bufp->fullIData(oldp+135,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[8]),32);
    bufp->fullIData(oldp+136,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[9]),32);
    bufp->fullIData(oldp+137,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[10]),32);
    bufp->fullIData(oldp+138,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[11]),32);
    bufp->fullIData(oldp+139,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[12]),32);
    bufp->fullIData(oldp+140,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[13]),32);
    bufp->fullIData(oldp+141,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[14]),32);
    bufp->fullIData(oldp+142,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[15]),32);
    bufp->fullIData(oldp+143,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[16]),32);
    bufp->fullIData(oldp+144,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[17]),32);
    bufp->fullIData(oldp+145,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[18]),32);
    bufp->fullIData(oldp+146,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[19]),32);
    bufp->fullIData(oldp+147,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[20]),32);
    bufp->fullIData(oldp+148,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[21]),32);
    bufp->fullIData(oldp+149,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[22]),32);
    bufp->fullIData(oldp+150,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[23]),32);
    bufp->fullIData(oldp+151,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[24]),32);
    bufp->fullIData(oldp+152,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[25]),32);
    bufp->fullIData(oldp+153,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[26]),32);
    bufp->fullIData(oldp+154,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[27]),32);
    bufp->fullIData(oldp+155,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[28]),32);
    bufp->fullIData(oldp+156,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[29]),32);
    bufp->fullIData(oldp+157,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[30]),32);
    bufp->fullIData(oldp+158,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__reg_file[31]),32);
    bufp->fullIData(oldp+159,(vlSelfRef.nul_soc__DOT__dmem_rdata),32);
    bufp->fullCData(oldp+160,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_byte),8);
    bufp->fullSData(oldp+161,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__selected_load_half),16);
    bufp->fullIData(oldp+162,(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__formatted_load_data),32);
    bufp->fullBit(oldp+163,(vlSelfRef.clk));
    bufp->fullBit(oldp+164,(vlSelfRef.rst_n));
    bufp->fullBit(oldp+165,(vlSelfRef.loader_we_i));
    bufp->fullIData(oldp+166,(vlSelfRef.loader_addr_i),32);
    bufp->fullIData(oldp+167,(vlSelfRef.loader_data_i),32);
    bufp->fullCData(oldp+168,(vlSelfRef.imem_wait_cycles_i),8);
    bufp->fullCData(oldp+169,(vlSelfRef.dmem_wait_cycles_i),8);
    bufp->fullIData(oldp+170,(vlSelfRef.tohost_o),32);
    bufp->fullBit(oldp+171,(vlSelfRef.halted_o));
    bufp->fullBit(oldp+172,(vlSelfRef.illegal_instr_o));
    bufp->fullBit(oldp+173,(vlSelfRef.commit_valid_o));
    bufp->fullIData(oldp+174,(vlSelfRef.commit_pc_o),32);
    bufp->fullIData(oldp+175,(vlSelfRef.commit_instr_o),32);
    bufp->fullBit(oldp+176,(vlSelfRef.commit_reg_write_o));
    bufp->fullCData(oldp+177,(vlSelfRef.commit_rd_o),5);
    bufp->fullIData(oldp+178,(vlSelfRef.commit_rd_val_o),32);
    bufp->fullBit(oldp+179,(vlSelfRef.commit_mem_valid_o));
    bufp->fullBit(oldp+180,(vlSelfRef.commit_mem_write_o));
    bufp->fullCData(oldp+181,(vlSelfRef.commit_mem_be_o),4);
    bufp->fullIData(oldp+182,(vlSelfRef.commit_mem_addr_o),32);
    bufp->fullIData(oldp+183,(vlSelfRef.commit_mem_data_o),32);
    bufp->fullIData(oldp+184,(vlSelfRef.load_use_stall_count_o),32);
    bufp->fullIData(oldp+185,(vlSelfRef.nul_soc__DOT__tohost),32);
    bufp->fullIData(oldp+186,((((0x2000U > vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc) 
                                & (0U == (3U & vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))
                                ? vlSelfRef.nul_soc__DOT__ram
                               [(0x7ffU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc 
                                           >> 2U))]
                                : 0x13U)),32);
    bufp->fullIData(oldp+187,(vlSelfRef.nul_soc__DOT__word_index),32);
    bufp->fullIData(oldp+188,(((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__mispredict_flush)
                                ? ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc_branch)
                                    ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch_target
                                    : ((IData)(4U) 
                                       + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_pc))
                                : ((IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_taken)
                                    ? vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__predict_target
                                    : ((IData)(4U) 
                                       + vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__pc)))),32);
    bufp->fullIData(oldp+189,(((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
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
    bufp->fullIData(oldp+190,(((0U == (0x1fU & (vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__if_id_instr 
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
    bufp->fullBit(oldp+191,(((~ (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__is_stalling)) 
                             & (IData)(vlSelfRef.nul_soc__DOT__core_top__DOT__core__DOT__ex_mem_branch))));
}
