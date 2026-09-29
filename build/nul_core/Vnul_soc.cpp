// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Model implementation (design independent parts)

#include "Vnul_soc__pch.h"
#include "verilated_vcd_c.h"

//============================================================
// Constructors

Vnul_soc::Vnul_soc(VerilatedContext* _vcontextp__, const char* _vcname__)
    : VerilatedModel{*_vcontextp__}
    , vlSymsp{new Vnul_soc__Syms(contextp(), _vcname__, this)}
    , clk{vlSymsp->TOP.clk}
    , rst_n{vlSymsp->TOP.rst_n}
    , loader_we_i{vlSymsp->TOP.loader_we_i}
    , imem_wait_cycles_i{vlSymsp->TOP.imem_wait_cycles_i}
    , dmem_wait_cycles_i{vlSymsp->TOP.dmem_wait_cycles_i}
    , halted_o{vlSymsp->TOP.halted_o}
    , illegal_instr_o{vlSymsp->TOP.illegal_instr_o}
    , commit_valid_o{vlSymsp->TOP.commit_valid_o}
    , commit_reg_write_o{vlSymsp->TOP.commit_reg_write_o}
    , commit_rd_o{vlSymsp->TOP.commit_rd_o}
    , commit_mem_valid_o{vlSymsp->TOP.commit_mem_valid_o}
    , commit_mem_write_o{vlSymsp->TOP.commit_mem_write_o}
    , commit_mem_be_o{vlSymsp->TOP.commit_mem_be_o}
    , loader_addr_i{vlSymsp->TOP.loader_addr_i}
    , loader_data_i{vlSymsp->TOP.loader_data_i}
    , tohost_o{vlSymsp->TOP.tohost_o}
    , commit_pc_o{vlSymsp->TOP.commit_pc_o}
    , commit_instr_o{vlSymsp->TOP.commit_instr_o}
    , commit_rd_val_o{vlSymsp->TOP.commit_rd_val_o}
    , commit_mem_addr_o{vlSymsp->TOP.commit_mem_addr_o}
    , commit_mem_data_o{vlSymsp->TOP.commit_mem_data_o}
    , load_use_stall_count_o{vlSymsp->TOP.load_use_stall_count_o}
    , rootp{&(vlSymsp->TOP)}
{
    // Register model with the context
    contextp()->addModel(this);
    contextp()->traceBaseModelCbAdd(
        [this](VerilatedTraceBaseC* tfp, int levels, int options) { traceBaseModel(tfp, levels, options); });
}

Vnul_soc::Vnul_soc(const char* _vcname__)
    : Vnul_soc(Verilated::threadContextp(), _vcname__)
{
}

//============================================================
// Destructor

Vnul_soc::~Vnul_soc() {
    delete vlSymsp;
}

//============================================================
// Evaluation function

#ifdef VL_DEBUG
void Vnul_soc___024root___eval_debug_assertions(Vnul_soc___024root* vlSelf);
#endif  // VL_DEBUG
void Vnul_soc___024root___eval_static(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___eval_initial(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___eval_settle(Vnul_soc___024root* vlSelf);
void Vnul_soc___024root___eval(Vnul_soc___024root* vlSelf);

void Vnul_soc::eval_step() {
    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate Vnul_soc::eval_step\n"); );
#ifdef VL_DEBUG
    // Debug assertions
    Vnul_soc___024root___eval_debug_assertions(&(vlSymsp->TOP));
#endif  // VL_DEBUG
    vlSymsp->__Vm_activity = true;
    vlSymsp->__Vm_deleter.deleteAll();
    if (VL_UNLIKELY(!vlSymsp->__Vm_didInit)) {
        vlSymsp->__Vm_didInit = true;
        VL_DEBUG_IF(VL_DBG_MSGF("+ Initial\n"););
        Vnul_soc___024root___eval_static(&(vlSymsp->TOP));
        Vnul_soc___024root___eval_initial(&(vlSymsp->TOP));
        Vnul_soc___024root___eval_settle(&(vlSymsp->TOP));
    }
    VL_DEBUG_IF(VL_DBG_MSGF("+ Eval\n"););
    Vnul_soc___024root___eval(&(vlSymsp->TOP));
    // Evaluate cleanup
    Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);
}

//============================================================
// Events and timing
bool Vnul_soc::eventsPending() { return false; }

uint64_t Vnul_soc::nextTimeSlot() {
    VL_FATAL_MT(__FILE__, __LINE__, "", "No delays in the design");
    return 0;
}

//============================================================
// Utilities

const char* Vnul_soc::name() const {
    return vlSymsp->name();
}

//============================================================
// Invoke final blocks

void Vnul_soc___024root___eval_final(Vnul_soc___024root* vlSelf);

VL_ATTR_COLD void Vnul_soc::final() {
    Vnul_soc___024root___eval_final(&(vlSymsp->TOP));
}

//============================================================
// Implementations of abstract methods from VerilatedModel

const char* Vnul_soc::hierName() const { return vlSymsp->name(); }
const char* Vnul_soc::modelName() const { return "Vnul_soc"; }
unsigned Vnul_soc::threads() const { return 1; }
void Vnul_soc::prepareClone() const { contextp()->prepareClone(); }
void Vnul_soc::atClone() const {
    contextp()->threadPoolpOnClone();
}
std::unique_ptr<VerilatedTraceConfig> Vnul_soc::traceConfig() const {
    return std::unique_ptr<VerilatedTraceConfig>{new VerilatedTraceConfig{false, false, false}};
};

//============================================================
// Trace configuration

void Vnul_soc___024root__trace_decl_types(VerilatedVcd* tracep);

void Vnul_soc___024root__trace_init_top(Vnul_soc___024root* vlSelf, VerilatedVcd* tracep);

VL_ATTR_COLD static void trace_init(void* voidSelf, VerilatedVcd* tracep, uint32_t code) {
    // Callback from tracep->open()
    Vnul_soc___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vnul_soc___024root*>(voidSelf);
    Vnul_soc__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    if (!vlSymsp->_vm_contextp__->calcUnusedSigs()) {
        VL_FATAL_MT(__FILE__, __LINE__, __FILE__,
            "Turning on wave traces requires Verilated::traceEverOn(true) call before time 0.");
    }
    vlSymsp->__Vm_baseCode = code;
    tracep->pushPrefix(std::string{vlSymsp->name()}, VerilatedTracePrefixType::SCOPE_MODULE);
    Vnul_soc___024root__trace_decl_types(tracep);
    Vnul_soc___024root__trace_init_top(vlSelf, tracep);
    tracep->popPrefix();
}

VL_ATTR_COLD void Vnul_soc___024root__trace_register(Vnul_soc___024root* vlSelf, VerilatedVcd* tracep);

VL_ATTR_COLD void Vnul_soc::traceBaseModel(VerilatedTraceBaseC* tfp, int levels, int options) {
    (void)levels; (void)options;
    VerilatedVcdC* const stfp = dynamic_cast<VerilatedVcdC*>(tfp);
    if (VL_UNLIKELY(!stfp)) {
        vl_fatal(__FILE__, __LINE__, __FILE__,"'Vnul_soc::trace()' called on non-VerilatedVcdC object;"
            " use --trace-fst with VerilatedFst object, and --trace with VerilatedVcd object");
    }
    stfp->spTrace()->addModel(this);
    stfp->spTrace()->addInitCb(&trace_init, &(vlSymsp->TOP));
    Vnul_soc___024root__trace_register(&(vlSymsp->TOP), stfp->spTrace());
}
