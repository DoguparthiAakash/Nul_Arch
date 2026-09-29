// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vnul_soc.h for the primary calling header

#include "Vnul_soc__pch.h"
#include "Vnul_soc__Syms.h"
#include "Vnul_soc___024root.h"

void Vnul_soc___024root___ctor_var_reset(Vnul_soc___024root* vlSelf);

Vnul_soc___024root::Vnul_soc___024root(Vnul_soc__Syms* symsp, const char* v__name)
    : VerilatedModule{v__name}
    , vlSymsp{symsp}
 {
    // Reset structure values
    Vnul_soc___024root___ctor_var_reset(this);
}

void Vnul_soc___024root::__Vconfigure(bool first) {
    (void)first;  // Prevent unused variable warning
}

Vnul_soc___024root::~Vnul_soc___024root() {
}
