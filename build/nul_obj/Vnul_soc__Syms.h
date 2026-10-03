// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table internal header
//
// Internal details; most calling programs do not need this header,
// unless using verilator public meta comments.

#ifndef VERILATED_VNUL_SOC__SYMS_H_
#define VERILATED_VNUL_SOC__SYMS_H_  // guard

#include "verilated.h"

// INCLUDE MODEL CLASS

#include "Vnul_soc.h"

// INCLUDE MODULE CLASSES
#include "Vnul_soc___024root.h"

// SYMS CLASS (contains all model state)
class alignas(VL_CACHE_LINE_BYTES)Vnul_soc__Syms final : public VerilatedSyms {
  public:
    // INTERNAL STATE
    Vnul_soc* const __Vm_modelp;
    bool __Vm_activity = false;  ///< Used by trace routines to determine change occurred
    uint32_t __Vm_baseCode = 0;  ///< Used by trace routines when tracing multiple models
    VlDeleter __Vm_deleter;
    bool __Vm_didInit = false;

    // MODULE INSTANCE STATE
    Vnul_soc___024root             TOP;

    // CONSTRUCTORS
    Vnul_soc__Syms(VerilatedContext* contextp, const char* namep, Vnul_soc* modelp);
    ~Vnul_soc__Syms();

    // METHODS
    const char* name() { return TOP.name(); }
};

#endif  // guard
