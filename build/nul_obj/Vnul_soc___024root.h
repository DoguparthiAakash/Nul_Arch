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
        VL_OUT8(halted,0,0);
        VL_OUT8(illegal_instr,0,0);
        VL_OUT8(retire_valid,0,0);
        VL_OUT8(retire_rd_we,0,0);
        VL_OUT8(retire_rd,2,0);
        VL_OUT8(retire_mem_valid,0,0);
        VL_OUT8(retire_mem_write,0,0);
        VL_OUT8(retire_mem_mask,3,0);
        CData/*2:0*/ nul_soc__DOT__cycle_count;
        CData/*0:0*/ nul_soc__DOT__dmem_valid;
        CData/*0:0*/ nul_soc__DOT__dmem_write;
        CData/*3:0*/ nul_soc__DOT__dmem_byte_en;
        CData/*2:0*/ nul_soc__DOT__core__DOT__state;
        CData/*3:0*/ nul_soc__DOT__core__DOT__flags;
        CData/*3:0*/ nul_soc__DOT__core__DOT__pending_kind;
        CData/*2:0*/ nul_soc__DOT__core__DOT__pending_rd;
        CData/*7:0*/ nul_soc__DOT__core__DOT__pending_opcode;
        CData/*1:0*/ nul_soc__DOT__core__DOT__pending_size;
        CData/*0:0*/ nul_soc__DOT__core__DOT__pending_sign_extend;
        CData/*7:0*/ nul_soc__DOT__core__DOT__opcode;
        CData/*2:0*/ nul_soc__DOT__core__DOT__rd;
        CData/*2:0*/ nul_soc__DOT__core__DOT__ra;
        CData/*1:0*/ nul_soc__DOT__core__DOT__addr_mode;
        CData/*0:0*/ nul_soc__DOT__core__DOT__alu_flags__Vstatic__carry;
        CData/*0:0*/ nul_soc__DOT__core__DOT__alu_flags__Vstatic__overflow;
        CData/*1:0*/ nul_soc__DOT__core__DOT__decoded_access_size;
        CData/*0:0*/ nul_soc__DOT__core__DOT__decoded_sign_extend;
        CData/*0:0*/ nul_soc__DOT__core__DOT__decoded_alignment_ok;
        CData/*3:0*/ nul_soc__DOT__core__DOT__exec_alu_flags;
        CData/*3:0*/ nul_soc__DOT__core__DOT__mem_alu_flags;
        CData/*0:0*/ __Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__Vfuncout;
        CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__2__op;
        CData/*0:0*/ __Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__Vfuncout;
        CData/*7:0*/ __Vfunc_nul_soc__DOT__core__DOT__is_alu_opcode__3__op;
        CData/*3:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__12__Vfuncout;
        CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__12__size;
        CData/*1:0*/ __Vfunc_nul_soc__DOT__core__DOT__store_mask__12__byte_offset;
        CData/*0:0*/ __VstlFirstIteration;
        CData/*0:0*/ __Vtrigprevexpr___TOP__clk__0;
        CData/*0:0*/ __Vtrigprevexpr___TOP__rst_n__0;
        CData/*0:0*/ __VactContinue;
        VL_OUT(tohost,31,0);
        VL_OUT(retire_pc,31,0);
        VL_OUT(retire_instr,31,0);
        VL_OUT(retire_rd_val,31,0);
        VL_OUT(retire_mem_addr,31,0);
        VL_OUT(retire_mem_data,31,0);
        VlWide<32>/*1023:0*/ nul_soc__DOT__program_path;
        IData/*31:0*/ nul_soc__DOT__init_i;
        IData/*31:0*/ nul_soc__DOT__write_i;
        IData/*31:0*/ nul_soc__DOT__dmem_wdata;
        IData/*31:0*/ nul_soc__DOT__dmem_rdata;
        IData/*31:0*/ nul_soc__DOT____Vcellinp__core__imem_rdata_i;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pc;
        IData/*31:0*/ nul_soc__DOT__core__DOT__instr_pc;
        IData/*31:0*/ nul_soc__DOT__core__DOT__instr_q;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_addr;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_store_value;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_left;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_target;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_instr_pc;
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_instr;
    };
    struct {
        IData/*31:0*/ nul_soc__DOT__core__DOT__pending_rmw_result;
        IData/*31:0*/ nul_soc__DOT__core__DOT__signed_displacement;
        IData/*31:0*/ nul_soc__DOT__core__DOT__alu_flags__Vstatic__result;
        IData/*31:0*/ nul_soc__DOT__core__DOT__branch_target__Vstatic__signed_words;
        IData/*31:0*/ nul_soc__DOT__core__DOT__conditional_target__Vstatic__signed_words;
        IData/*31:0*/ nul_soc__DOT__core__DOT__effective_address;
        IData/*31:0*/ nul_soc__DOT__core__DOT__ldi_value;
        IData/*31:0*/ nul_soc__DOT__core__DOT__jump_target_exec;
        IData/*31:0*/ nul_soc__DOT__core__DOT__conditional_target_exec;
        IData/*31:0*/ nul_soc__DOT__core__DOT__isolated_alu_a;
        IData/*31:0*/ nul_soc__DOT__core__DOT__isolated_alu_b;
        IData/*31:0*/ nul_soc__DOT__core__DOT__exec_alu_result;
        IData/*31:0*/ nul_soc__DOT__core__DOT__isolated_mem_alu_a;
        IData/*31:0*/ nul_soc__DOT__core__DOT__isolated_mem_alu_b;
        IData/*31:0*/ nul_soc__DOT__core__DOT__mem_alu_result;
        IData/*31:0*/ nul_soc__DOT__core__DOT__loaded_value;
        IData/*31:0*/ nul_soc__DOT__core__DOT__i;
        IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__7__Vfuncout;
        IData/*31:0*/ __Vfunc_nul_soc__DOT__core__DOT__extend_load__7__data;
        IData/*31:0*/ __VactIterCount;
        VlUnpacked<IData/*31:0*/, 4096> nul_soc__DOT__instr_mem;
        VlUnpacked<IData/*31:0*/, 4096> nul_soc__DOT__data_mem;
        VlUnpacked<IData/*31:0*/, 8> nul_soc__DOT__core__DOT__regs;
        VlUnpacked<CData/*0:0*/, 2> __Vm_traceActivity;
    };
    VlTriggerVec<1> __VstlTriggered;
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
