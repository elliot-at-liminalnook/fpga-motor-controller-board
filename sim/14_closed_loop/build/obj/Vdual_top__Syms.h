// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table internal header
//
// Internal details; most calling programs do not need this header,
// unless using verilator public meta comments.

#ifndef VERILATED_VDUAL_TOP__SYMS_H_
#define VERILATED_VDUAL_TOP__SYMS_H_  // guard

#include "verilated.h"

// INCLUDE MODEL CLASS

#include "Vdual_top.h"

// INCLUDE MODULE CLASSES
#include "Vdual_top___024root.h"

// DPI TYPES for DPI Export callbacks (Internal use)

// SYMS CLASS (contains all model state)
class alignas(VL_CACHE_LINE_BYTES) Vdual_top__Syms final : public VerilatedSyms {
  public:
    // INTERNAL STATE
    Vdual_top* const __Vm_modelp;
    const bool __Vm_isRoot;
    std::string __Vm_topNames[2];
    VlDeleter __Vm_deleter;
    bool& __Vm_didInit;

    // MODULE INSTANCE STATE
    union {
        struct {
            Vdual_top___024root            TOP;
        } vlInst;
    };

    // SCOPE NAMES
    ::VerilatedScope* __Vscopep_TOP;
    ::VerilatedScope* __Vscopep_dual_top;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET__;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__adc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__enc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__foc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__foc__mul;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__move;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__mul;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__pwm;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__pwm__da;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__pwm__db;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__pwm__dc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____core__safe;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____regs;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__0__KET____regs__can;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET__;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__adc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__enc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__foc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__foc__mul;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__move;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__mul;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__pwm;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__pwm__da;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__pwm__db;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__pwm__dc;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____core__safe;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____regs;
    ::VerilatedScope* __Vscopep_dual_top__ch__BRA__1__KET____regs__can;
    ::VerilatedScope* __Vscopep_dual_top__ident;
    ::VerilatedScope* __Vscopep_dual_top__ident__mul;

    // CONSTRUCTORS
    Vdual_top__Syms(VerilatedContext* contextp, Vdual_top* modelp, const char* namep, bool isRoot);
    ~Vdual_top__Syms();

    // METHODS
    const char* name() const { return vlInst.TOP.vlNamep; }
};

#endif  // guard
