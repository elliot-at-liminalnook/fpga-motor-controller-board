// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vdual_top.h for the primary calling header

#include "Vdual_top__pch.h"

VL_ATTR_COLD void Vdual_top___024root___eval_static(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_static\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    {
        // Inlined CFunc: _eval_static__TOP
        vlSelfRef.dual_top__DOT__por = 0U;
        const uint64_t __VscopeHash = VL_MURMUR64_HASH(vlSelf->vlNamep);
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 1275671415179536859ull);
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__last = 0ULL;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__fault = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__last = 0ULL;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 5020103287982244636ull);
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__last = 0ULL;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__fault = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__last = 0ULL;
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__fault = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__last = 0ULL;
    }
    vlSelfRef.__Vtrigprevexpr___TOP__clk__0 = vlSelfRef.__VprimaryPorts.clk;
    vlSelfRef.__Vtrigprevexpr___TOP__hold__0 = vlSelfRef.__VprimaryPorts.hold;
    vlSelfRef.__Vtrigprevexpr___TOP__nfault__0 = vlSelfRef.__VprimaryPorts.nfault;
    vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_a__0 
        = vlSelfRef.__VprimaryPorts.adc_miso_a;
    vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_b__0 
        = vlSelfRef.__VprimaryPorts.adc_miso_b;
    vlSelfRef.__Vtrigprevexpr___TOP__enc_a__0 = vlSelfRef.__VprimaryPorts.enc_a;
    vlSelfRef.__Vtrigprevexpr___TOP__enc_b__0 = vlSelfRef.__VprimaryPorts.enc_b;
    vlSelfRef.__Vtrigprevexpr___TOP__enc_z__0 = vlSelfRef.__VprimaryPorts.enc_z;
    vlSelfRef.__Vtrigprevexpr___TOP__trip__0 = vlSelfRef.__VprimaryPorts.trip;
    vlSelfRef.__Vtrigprevexpr___TOP__can_rx__0 = vlSelfRef.__VprimaryPorts.can_rx;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ident__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__mul__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk;
    vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk__0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk;
}

VL_ATTR_COLD void Vdual_top___024root___eval_initial(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_initial\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    {
        // Inlined CFunc: _eval_initial__TOP
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__logic_present = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__logic_present = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_brs = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_dlc = 3U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_id = 0x0111U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_brs = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_dlc = 3U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_id = 0x0101U;
        vlSelfRef.__VprimaryPorts.cs_drv_n = 3U;
        vlSelfRef.dual_top__DOT__cs_drv_n = 3U;
        VL_READMEM_N(true, 16, 1024, 0, "sin1024.hex"s
                     ,  &(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom)
                     , 0, ~0ULL);
        VL_READMEM_N(true, 16, 1024, 0, "sin1024.hex"s
                     ,  &(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom)
                     , 0, ~0ULL);
    }
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__stl(const ::VlUnpacked<::QData/*63:0*/, 1> &triggers, const ::std::string &tag);
#endif  // VL_DEBUG
VL_ATTR_COLD bool Vdual_top___024root___trigger_anySet__stl(const ::VlUnpacked<::QData/*63:0*/, 1> &in);
VL_ATTR_COLD void Vdual_top___024root___stl_comb__TOP__0(Vdual_top___024root* vlSelf);

VL_ATTR_COLD bool Vdual_top___024root___eval_stl(Vdual_top___024root* vlSelf, ::CData/*0:0*/ firstIteration) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_stl\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ __VstlExecute;
    // Body
    vlSelfRef.__VstlTriggered[0U] = ((0xfffffffffffffffeULL 
                                      & vlSelfRef.__VstlTriggered[0U]) 
                                     | (::IData)((::IData)(firstIteration)));
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vdual_top___024root___dump_triggers__stl(vlSelfRef.__VstlTriggered, "stl"s);
    }
#endif
    __VstlExecute = Vdual_top___024root___trigger_anySet__stl(vlSelfRef.__VstlTriggered);
    if (__VstlExecute) {
        {
            // Inlined CFunc: _eval_body__stl
            if ((((1ULL & vlSelfRef.__VstlTriggered[0U])) != 0ULL)) {
                Vdual_top___024root___stl_comb__TOP__0(vlSelf);
            }
        }
    }
    return (__VstlExecute);
}

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__stl(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__stl\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vdual_top___024root___dump_triggers__stl(vlSelfRef.__VstlTriggered, "stl"s);
#endif
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &triggers, const ::std::string &tag);
#endif  // VL_DEBUG

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__ico(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__ico\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vdual_top___024root___dump_triggers__ico(vlSelfRef.__VicoTriggered, "ico"s);
#endif
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__act(const ::VlUnpacked<::QData/*63:0*/, 1> &triggers, const ::std::string &tag);
#endif  // VL_DEBUG

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__act(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__act\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vdual_top___024root___dump_triggers__act(vlSelfRef.__VactTriggered, "act"s);
#endif
}

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__nba(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__nba\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vdual_top___024root___dump_triggers__act(vlSelfRef.__VnbaTriggered, "nba"s);
#endif
}

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__obs(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__obs\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__react(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_dump_triggers__react\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vdual_top___024root___eval_final(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_final\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__stl(const ::VlUnpacked<::QData/*63:0*/, 1> &triggers, const ::std::string &tag) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___dump_triggers__stl\n"); );
    // Body
    if ((1U & (~ (::IData)(Vdual_top___024root___trigger_anySet__stl(triggers))))) {
        VL_DBG_MSGS("         No '" + tag + "' region triggers active\n");
    }
    if ((1U & (::IData)(triggers[0U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 0 is active: Internal 'stl' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD bool Vdual_top___024root___trigger_anySet__stl(const ::VlUnpacked<::QData/*63:0*/, 1> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___trigger_anySet__stl\n"); );
    // Locals
    ::IData/*31:0*/ n;
    // Body
    n = 0U;
    do {
        if (in[n]) {
            return (1U);
        }
        n = ((::IData)(1U) + n);
    } while ((1U > n));
    return (0U);
}

extern const ::VlWide<24>/*767:0*/ Vdual_top__ConstPool__CONST_0;

VL_ATTR_COLD void Vdual_top___024root___stl_comb__TOP__0(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___stl_comb__TOP__0\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
    dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok = 0;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run;
    dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run = 0;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run;
    dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61 = 0;
    ::SData/*11:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63 = 0;
    ::CData/*0:0*/ __Vdfg_Regularize_4151;
    __Vdfg_Regularize_4151 = 0;
    ::CData/*0:0*/ __Vdfg_Regularize_4160;
    __Vdfg_Regularize_4160 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    ::IData/*31:0*/ __VExpandSel_WordIdx_3;
    ::IData/*31:0*/ __VExpandSel_WordIdx_4;
    ::IData/*31:0*/ __VExpandSel_WordIdx_5;
    ::IData/*31:0*/ __VExpandSel_WordIdx_6;
    ::IData/*31:0*/ __VExpandSel_WordIdx_7;
    ::IData/*31:0*/ __VExpandSel_WordIdx_8;
    ::IData/*31:0*/ __VExpandSel_WordIdx_9;
    ::IData/*31:0*/ __VExpandSel_WordIdx_10;
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
    vlSelfRef.__VprimaryPorts.wdt_kick = vlSelfRef.dual_top__DOT__wdt_kick;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__passive 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__passive 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced;
    vlSelfRef.dual_top__DOT__hold = vlSelfRef.__VprimaryPorts.hold;
    vlSelfRef.dual_top__DOT__s_flags = vlSelfRef.dual_top__DOT__ident__DOT__flags;
    vlSelfRef.dual_top__DOT__s_ds = vlSelfRef.dual_top__DOT__ident__DOT__r_ds;
    vlSelfRef.dual_top__DOT__ident__DOT__ds_size = 
        (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds))
                         ? ((::IData)(1U) + (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))
                         : (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)));
    vlSelfRef.dual_top__DOT__s_dvq = vlSelfRef.dual_top__DOT__ident__DOT__r_dvq;
    vlSelfRef.dual_top__DOT__s_moved = vlSelfRef.dual_top__DOT__ident__DOT__r_moved;
    vlSelfRef.dual_top__DOT__s_tau = vlSelfRef.dual_top__DOT__ident__DOT__r_tau;
    vlSelfRef.dual_top__DOT__s_di = vlSelfRef.dual_top__DOT__ident__DOT__r_di;
    vlSelfRef.dual_top__DOT__s_dv = vlSelfRef.dual_top__DOT__ident__DOT__r_dv;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__electrical 
        = (0x0000fff8U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turned 
                          << 3U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__valley 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__valley;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__sample;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sample 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample_late;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sense_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_s;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__start 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__go;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__la;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ha;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lb;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hb;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lc;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hc;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iclamp 
        = (((0U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                    >> 0x0000001eU)))) 
            | (7U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                      >> 0x0000001eU)))))
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum)
            : ((1U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                >> 0x00000020U))) ? 0xc0000000U
                : 0x3fffffffU));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__electrical 
        = (0x0000fff8U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turned 
                          << 3U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__valley 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__valley;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__sample;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sample 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample_late;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sense_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_s;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__start 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__go;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__la;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ha;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lb;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hb;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iclamp 
        = (((0U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                    >> 0x0000001eU)))) 
            | (7U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                      >> 0x0000001eU)))))
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum)
            : ((1U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                >> 0x00000020U))) ? 0xc0000000U
                : 0x3fffffffU));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc;
    vlSelfRef.dual_top__DOT__ident__DOT__sh = (0x0000ffffU 
                                               & (vlSelfRef.dual_top__DOT__ident__DOT__sh_acc 
                                                  >> 8U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__error 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__error;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busoff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rec 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tec 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_raddr 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_dlc;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_valid;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_wdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_waddr 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_we 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_req;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__error 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__error;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busoff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rec 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tec 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_raddr 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_dlc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_valid;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_wdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_waddr 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_we 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_req;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next17 
        = (0x0001ffffU & ((0x0001685bU & (- (::IData)(
                                                      ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                                                       ^ 
                                                       (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 
                                                        >> 0x00000010U))))) 
                          ^ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 
                             << 1U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next21 
        = (0x001fffffU & ((0x00102899U & (- (::IData)(
                                                      ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                                                       ^ 
                                                       (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 
                                                        >> 0x00000014U))))) 
                          ^ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 
                             << 1U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next17 
        = (0x0001ffffU & ((0x0001685bU & (- (::IData)(
                                                      ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                                                       ^ 
                                                       (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 
                                                        >> 0x00000010U))))) 
                          ^ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 
                             << 1U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next21 
        = (0x001fffffU & ((0x00102899U & (- (::IData)(
                                                      ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                                                       ^ 
                                                       (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 
                                                        >> 0x00000014U))))) 
                          ^ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 
                             << 1U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle_out 
        = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle) 
                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_d 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_q 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle_out 
        = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle) 
                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_d 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_q 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq))));
    __VExpandSel_WordIdx_1 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_1];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_1)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_1)]);
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
    __VExpandSel_WordIdx_3 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_3];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_3)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_3)]);
    __VExpandSel_WordIdx_4 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_4];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_4)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_4)]);
    __VExpandSel_WordIdx_5 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_5];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_5)];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_5)]);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__alive) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__lp) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__step 
        = (1U & VL_REDXOR_32((3U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa) 
                                     ^ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb)) 
                                    >> 1U))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__fwd 
        = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa) 
                  >> 1U) ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb) 
                            >> 2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__alive) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__lp) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__step 
        = (1U & VL_REDXOR_32((3U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa) 
                                     ^ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb)) 
                                    >> 1U))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__fwd 
        = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa) 
                  >> 1U) ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb) 
                            >> 2U)));
    vlSelfRef.dual_top__DOT__ident__DOT__drift = (0x0001ffffU 
                                                  & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__avg)) 
                                                     - 
                                                     VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__prev))));
    vlSelfRef.dual_top__DOT__ident__DOT__rem_next = 
        ((0x0001fffffffffffeULL & (vlSelfRef.dual_top__DOT__ident__DOT__rem 
                                   << 1U)) | (::QData)((::IData)(
                                                                 (1U 
                                                                  & (::IData)(
                                                                              (vlSelfRef.dual_top__DOT__ident__DOT__num 
                                                                               >> 0x0000002fU))))));
    vlSelfRef.dual_top__DOT__ident__DOT__di = (0x0000ffffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2) 
                                                  - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i1)));
    vlSelfRef.dual_top__DOT__ident__DOT__sh_next = 
        (0x00ffffffU & (vlSelfRef.dual_top__DOT__ident__DOT__sh_acc 
                        + vlSelfRef.dual_top__DOT__ident__DOT__sh_q));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_ 
        = ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
               >> 1U)) & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_was));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_ 
        = ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
               >> 1U)) & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_was));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__new_same 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
            == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))
            ? (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same)))
            : 1U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx) 
              != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__new_same 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
            == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))
            ? (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same)))
            : 1U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx) 
              != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fast 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fast 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpw 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpw 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now 
        = ((0x0000000eU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh 
                           << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now 
        = ((0x0000000eU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh 
                           << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ident__DOT__back = (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n) 
                                                    - (::IData)(0x0bf0U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_rdata;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_rdata;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QI(37,28, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_inc)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QI(37,28, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_inc)));
    vlSelfRef.dual_top__DOT__ident__DOT__mu_b = ((0x00010000U 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2) 
                                                     << 1U)) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2));
    vlSelfRef.dual_top__DOT__trip = vlSelfRef.__VprimaryPorts.trip;
    vlSelfRef.dual_top__DOT__nfault = vlSelfRef.__VprimaryPorts.nfault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QQ(37,36, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QQ(37,36, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term)));
    vlSelfRef.dual_top__DOT__s_angle = vlSelfRef.dual_top__DOT__ident__DOT__angle_f;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_pw 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_pw 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ident__DOT__mu_a = vlSelfRef.dual_top__DOT__ident__DOT__n;
    if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
            vlSelfRef.dual_top__DOT__ident__DOT__mu_b 
                = vlSelfRef.dual_top__DOT__ident__DOT__r_tau;
            vlSelfRef.dual_top__DOT__ident__DOT__mu_a 
                = (0x00ffffffU & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__ki_w));
        } else if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
            vlSelfRef.dual_top__DOT__ident__DOT__mu_b = 0x00000283U;
            vlSelfRef.dual_top__DOT__ident__DOT__mu_a 
                = (0x00ffffffU & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__ki_w));
        } else {
            vlSelfRef.dual_top__DOT__ident__DOT__mu_b = 0x000000a1U;
            vlSelfRef.dual_top__DOT__ident__DOT__mu_a 
                = ((0U != (0x0007ffffU & (::IData)(
                                                   (vlSelfRef.dual_top__DOT__ident__DOT__kpt 
                                                    >> 0x1dU))))
                    ? 0x00ffffffU : (0x00ffffffU & (::IData)(
                                                             (vlSelfRef.dual_top__DOT__ident__DOT__kpt 
                                                              >> 5U))));
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip_reset 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip_reset 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_mosi 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_mosi 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_cs_n 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_cs_n 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_sclk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_sclk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved 
        = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position 
           - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__pos_then);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved 
        = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position 
           - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__pos_then);
    vlSelfRef.dual_top__DOT__ident__DOT__mu_w = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__s_steer = vlSelfRef.dual_top__DOT__ident__DOT__steer;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r))));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_tx 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_tx 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16 
        = (0x0000ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut 
                          >> 0x0000000fU));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16 
        = (0x0000ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut 
                          >> 0x0000000fU));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_step 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_then))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_step 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_then))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_test 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_test 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req;
    vlSelfRef.dual_top__DOT__can_rx = vlSelfRef.__VprimaryPorts.can_rx;
    vlSelfRef.dual_top__DOT__enc_z = vlSelfRef.__VprimaryPorts.enc_z;
    vlSelfRef.dual_top__DOT__enc_b = vlSelfRef.__VprimaryPorts.enc_b;
    vlSelfRef.dual_top__DOT__enc_a = vlSelfRef.__VprimaryPorts.enc_a;
    vlSelfRef.dual_top__DOT__adc_miso_b = vlSelfRef.__VprimaryPorts.adc_miso_b;
    vlSelfRef.dual_top__DOT__adc_miso_a = vlSelfRef.__VprimaryPorts.adc_miso_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inl 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
            << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                       << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inl 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
            << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                       << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inh 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
            << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                       << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inh 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
            << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                       << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)));
    vlSelfRef.dual_top__DOT__s_ki = vlSelfRef.dual_top__DOT__ident__DOT__ki;
    vlSelfRef.dual_top__DOT__s_kp = vlSelfRef.dual_top__DOT__ident__DOT__kp;
    vlSelfRef.dual_top__DOT__s_dir = vlSelfRef.dual_top__DOT__ident__DOT__dir;
    vlSelfRef.dual_top__DOT__s_offset = vlSelfRef.dual_top__DOT__ident__DOT__offset;
    vlSelfRef.dual_top__DOT__s_pairs = vlSelfRef.dual_top__DOT__ident__DOT__pairs;
    vlSelfRef.dual_top__DOT__s_kff = vlSelfRef.dual_top__DOT__ident__DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__p_loop 
        = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vdid 
           + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vqiq);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__p_loop 
        = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vdid 
           + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vqiq);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha 
        = (0x0000ffffU & VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__valpha), 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha 
        = (0x0000ffffU & VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__valpha), 1U));
    vlSelfRef.dual_top__DOT__s_load_f = vlSelfRef.dual_top__DOT__ident__DOT__load_f;
    vlSelfRef.dual_top__DOT__s_load_m = vlSelfRef.dual_top__DOT__ident__DOT__load_m;
    vlSelfRef.dual_top__DOT__s_load = vlSelfRef.dual_top__DOT__ident__DOT__load;
    vlSelfRef.dual_top__DOT__s_vd = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__dc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__dc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__hdr_tx 
        = (0x00000080U | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_id) 
                           << 0x0000000aU) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_brs) 
                                               << 5U) 
                                              | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive) 
                                                  << 4U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_dlc)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
           ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__hdr_tx 
        = (0x00000080U | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_id) 
                           << 0x0000000aU) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_brs) 
                                               << 5U) 
                                              | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive) 
                                                  << 4U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_dlc)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
           ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
              >> 1U));
    vlSelfRef.dual_top__DOT__s_id = vlSelfRef.dual_top__DOT__ident__DOT__id_ref;
    vlSelfRef.dual_top__DOT__s_open = vlSelfRef.dual_top__DOT__ident__DOT__open;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__brake 
        = (VL_LTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn))
            ? 0xf83eU : (0x07c2U & (- (::IData)(VL_GTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__brake 
        = (VL_LTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn))
            ? 0xf83eU : (0x07c2U & (- (::IData)(VL_GTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_flags 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_moved 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_moved;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_tau 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tau;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ds 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ds;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dvq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dvq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_di 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_di;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dv 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dv;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_flags 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_moved 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_moved;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_tau 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tau;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ds 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ds;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dvq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dvq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_di 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_di;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dv 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dv;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__da;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__da;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__db;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__db;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_sense 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_link 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_over 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_sense 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_link 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_over 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready;
    vlSelfRef.dual_top__DOT__s_iq = vlSelfRef.dual_top__DOT__ident__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state;
    vlSelfRef.dual_top__DOT__clk = vlSelfRef.__VprimaryPorts.clk;
    vlSelfRef.dual_top__DOT__rst = (1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__por) 
                                             >> 8U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state));
    vlSelfRef.dual_top__DOT__s_active = vlSelfRef.dual_top__DOT__ident__DOT__active;
    vlSelfRef.dual_top__DOT__ident__DOT__mul_bad = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ident__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fast;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fast;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp 
        = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpw);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp 
        = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpw);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len_now 
        = ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
            ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                        ? 0x40U : 0x30U) : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                                             ? 0x20U
                                             : 0x18U))
                : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                        ? 0x14U : 0x10U) : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))
                                             ? 0x0cU
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now))))
            : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len_now 
        = ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
            ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                        ? 0x40U : 0x30U) : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                                             ? 0x20U
                                             : 0x18U))
                : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                        ? 0x14U : 0x10U) : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))
                                             ? 0x0cU
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now))))
            : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now));
    vlSelfRef.dual_top__DOT__done = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_done) 
                                      << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_done));
    __VExpandSel_WordIdx_6 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_6];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_6)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_6)]);
    __VExpandSel_WordIdx_7 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_7];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_7)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_7)]);
    __VExpandSel_WordIdx_8 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_8];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_8)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_8)]);
    __VExpandSel_WordIdx_9 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_9];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_9)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_9)]);
    __VExpandSel_WordIdx_10 = (((::IData)(0x00000060U) 
                                * (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__was)) 
                               >> 5U);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_10];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_10)];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_10)]);
    vlSelfRef.dual_top__DOT__ident__DOT__step = (0x000000ffU 
                                                 & ((0x0800U 
                                                     > (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))
                                                     ? 
                                                    ((::IData)(1U) 
                                                     + 
                                                     (0x0000007fU 
                                                      & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n) 
                                                         >> 4U)))
                                                     : 
                                                    ((0x0bf0U 
                                                      > (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))
                                                      ? 0x80U
                                                      : 
                                                     ((::IData)(0x80U) 
                                                      - 
                                                      (0x0000007fU 
                                                       & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__back) 
                                                          >> 4U))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__hi) 
            << 8U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__hi) 
            << 8U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b 
        = ((0x00020000U & (vlSelfRef.dual_top__DOT__ident__DOT__mu_b 
                           << 1U)) | vlSelfRef.dual_top__DOT__ident__DOT__mu_b);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__trip));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__trip) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nfault 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__nfault));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nfault 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__nfault) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_angle 
        = vlSelfRef.dual_top__DOT__s_angle;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_angle 
        = vlSelfRef.dual_top__DOT__s_angle;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p 
        = (0x00000003ffffffffULL & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_pw);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p 
        = (0x00000003ffffffffULL & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_pw);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a 
        = ((0x06000000U & ((- (::IData)((1U & (vlSelfRef.dual_top__DOT__ident__DOT__mu_a 
                                               >> 0x00000018U)))) 
                           << 0x00000019U)) | vlSelfRef.dual_top__DOT__ident__DOT__mu_a);
    vlSelfRef.dual_top__DOT__trip_reset = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip_reset) 
                                            << 1U) 
                                           | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip_reset));
    vlSelfRef.dual_top__DOT__adc_mosi = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_mosi) 
                                          << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_mosi));
    vlSelfRef.dual_top__DOT__adc_cs_n = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_cs_n) 
                                          << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_cs_n));
    vlSelfRef.dual_top__DOT__adc_sclk = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_sclk) 
                                          << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_sclk));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__offset;
    vlSelfRef.dual_top__DOT__ident__DOT__mu = (0x000003ffffffffffULL 
                                               & vlSelfRef.dual_top__DOT__ident__DOT__mu_w);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_force 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_steer));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_force 
        = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_steer));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__prod 
        = (0x00001fffffffffffULL & ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__fault))
                                     ? (0x0000000040000000ULL 
                                        ^ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right)
                                     : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__fault))
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__plain
                                         : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__fault))
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__last
                                             : ((4U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__fault))
                                                 ? 
                                                (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p 
                                                 + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right)
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod 
        = (0x00001fffffffffffULL & ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                     ? (0x0000000040000000ULL 
                                        ^ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)
                                     : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain
                                         : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__last
                                             : ((4U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                                 ? 
                                                (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
                                                 + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__prod 
        = (0x00001fffffffffffULL & ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__fault))
                                     ? (0x0000000040000000ULL 
                                        ^ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right)
                                     : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__fault))
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__plain
                                         : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__fault))
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__last
                                             : ((4U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__fault))
                                                 ? 
                                                (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p 
                                                 + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right)
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod 
        = (0x00001fffffffffffULL & ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                     ? (0x0000000040000000ULL 
                                        ^ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)
                                     : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain
                                         : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__last
                                             : ((4U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__fault))
                                                 ? 
                                                (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
                                                 + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right)))));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__prod 
        = (0x00001fffffffffffULL & ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__fault))
                                     ? (0x0000000040000000ULL 
                                        ^ vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right)
                                     : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__fault))
                                         ? vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__plain
                                         : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__fault))
                                             ? vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__last
                                             : ((4U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__fault))
                                                 ? 
                                                (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__p 
                                                 + vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right)
                                                 : vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right)))));
    vlSelfRef.dual_top__DOT__tx = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_tx) 
                                    << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_tx));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_back 
        = (0x01ffffffU & VL_MULS_III(25, (::IData)(0x0000001bU), 
                                     (0x01ffffffU & 
                                      VL_EXTENDS_II(25,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_step))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_back 
        = (0x01ffffffU & VL_MULS_III(25, (::IData)(0x0000001bU), 
                                     (0x01ffffffU & 
                                      VL_EXTENDS_II(25,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_step))));
    vlSelfRef.dual_top__DOT__itest_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_test) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_test));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__run_req;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__run_req;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_rx 
        = vlSelfRef.dual_top__DOT__can_rx;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_rx 
        = vlSelfRef.dual_top__DOT__can_rx;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_z 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_z));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_z 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_z) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_b 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_b));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_b 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_b) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_a 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_a));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_a 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_a) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_b 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__adc_miso_b));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_b 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__adc_miso_b) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_a 
        = (1U & (::IData)(vlSelfRef.dual_top__DOT__adc_miso_a));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_a 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__adc_miso_a) 
                 >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inl 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inl;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inl 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inl;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inh 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inh;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inh 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inh;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__s_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__s_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__s_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__s_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__s_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__s_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__s_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__s_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__s_pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__s_pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__s_kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__s_kff;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_f 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load_f));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_f 
        = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load_f));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_m 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load_m));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_m 
        = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load_m));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load 
        = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_load));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vd 
        = vlSelfRef.dual_top__DOT__s_vd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vd 
        = vlSelfRef.dual_top__DOT__s_vd;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_c;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8)));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic_read 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_c;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63)));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic_read 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sc 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray) 
            << 1U) | (1U & VL_REDXOR_4(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sc 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray) 
            << 1U) | (1U & VL_REDXOR_4(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_id 
        = vlSelfRef.dual_top__DOT__s_id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_id 
        = vlSelfRef.dual_top__DOT__s_id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_open 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_open));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_open 
        = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_open));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_count 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_count 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbus;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_a;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2)));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_a;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57)));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__speed;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_b;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5)));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_b;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
        = (0x0003ffffU & (((::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59) 
                           << 4U) - (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60)));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58 
        = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
            ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id;
    vlSelfRef.dual_top__DOT__start_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start) 
                                         << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq 
        = vlSelfRef.dual_top__DOT__s_iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq 
        = vlSelfRef.dual_top__DOT__s_iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_checked;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__stopping 
        = (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__stopping 
        = (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state));
    vlSelfRef.dual_top__DOT__ident__DOT__clk = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk 
        = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk 
        = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk 
        = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk 
        = vlSelfRef.dual_top__DOT__clk;
    vlSelfRef.dual_top__DOT__ident__DOT__rst = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_active));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active 
        = ((::IData)(vlSelfRef.dual_top__DOT__s_active) 
           & (::IData)(vlSelfRef.dual_top__DOT__sel));
    vlSelfRef.dual_top__DOT__s_mul_bad = vlSelfRef.dual_top__DOT__ident__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__s_mul_checked = vlSelfRef.dual_top__DOT__ident__DOT__mul_checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w 
        = (0x00000003ffffffffULL & VL_SHIFTRS_QQI(34,34,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p, 8U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w 
        = (0x00000003ffffffffULL & VL_SHIFTRS_QQI(34,34,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p, 8U));
    vlSelfRef.__VprimaryPorts.trip_reset = vlSelfRef.dual_top__DOT__trip_reset;
    vlSelfRef.__VprimaryPorts.adc_mosi = vlSelfRef.dual_top__DOT__adc_mosi;
    vlSelfRef.__VprimaryPorts.adc_cs_n = vlSelfRef.dual_top__DOT__adc_cs_n;
    vlSelfRef.__VprimaryPorts.adc_sclk = vlSelfRef.dual_top__DOT__adc_sclk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rel 
        = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count) 
                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__offset)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rel 
        = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count) 
                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__offset)));
    vlSelfRef.dual_top__DOT__ident__DOT__area = (0x000000ffffffffffULL 
                                                 & (vlSelfRef.dual_top__DOT__ident__DOT__mu 
                                                    - 
                                                    (0x000003ffffffffffULL 
                                                     & VL_EXTENDS_QQ(42,40, vlSelfRef.dual_top__DOT__ident__DOT__sum))));
    vlSelfRef.dual_top__DOT__can_tx = (3U == (::IData)(vlSelfRef.dual_top__DOT__tx));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g1;
    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mb 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__ma 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g1;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mb 
            = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))
                ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mv
                : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err);
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__ma 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g2;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g1;
    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mb 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__ma 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g1;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mb 
            = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))
                ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mv
                : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err);
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__ma 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g2;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_rx 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_rx;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_rx 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_rx;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__z 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_z;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__z 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_z;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room 
        = (0x0001ffffU & (VL_LTES_III(32, 0U, VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt)))
                           ? ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max)))
                               ? 0x00007fffU : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max)) 
                                                - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt))))
                           : ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max)))
                               ? 0x00007fffU : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt)) 
                                                + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room 
        = (0x0001ffffU & (VL_LTES_III(32, 0U, VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt)))
                           ? ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max)))
                               ? 0x00007fffU : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max)) 
                                                - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt))))
                           : ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max)))
                               ? 0x00007fffU : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt)) 
                                                + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max))))));
    vlSelfRef.dual_top__DOT__inl = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inl) 
                                     << 3U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inl));
    vlSelfRef.dual_top__DOT__inh = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inh) 
                                     << 3U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inh));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kff;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_f 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_f;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_f 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_f;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_m 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_m;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_m 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_m;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd_set 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vd) 
           & (- (::IData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd_set 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vd) 
           & (- (::IData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now)
                  ? (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))
                  : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                      ? ((0x14U >= (0x0000001fU & ((::IData)(0x14U) 
                                                   - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)))) 
                         && (1U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__hdr_tx 
                                   >> (0x0000001fU 
                                       & ((::IData)(0x14U) 
                                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))))))
                      : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                          ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_rd) 
                             >> (7U & ((::IData)(7U) 
                                       - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i))))
                          : ((4U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)) 
                             | ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))
                                 ? (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))
                                 : ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))
                                     ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sc) 
                                        >> (3U & ((::IData)(3U) 
                                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))))
                                     : (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh 
                                        >> 0x00000014U))))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now)
                  ? (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))
                  : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                      ? ((0x14U >= (0x0000001fU & ((::IData)(0x14U) 
                                                   - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)))) 
                         && (1U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__hdr_tx 
                                   >> (0x0000001fU 
                                       & ((::IData)(0x14U) 
                                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))))))
                      : ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                          ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_rd) 
                             >> (7U & ((::IData)(7U) 
                                       - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i))))
                          : ((4U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)) 
                             | ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))
                                 ? (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))
                                 : ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))
                                     ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sc) 
                                        >> (3U & ((::IData)(3U) 
                                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))))
                                     : (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh 
                                        >> 0x00000014U))))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open 
        = (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed)) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_open)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open 
        = (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed)) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_open)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_tick;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_tick;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt 
        = (3U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w 
        = (0x0001ffffU & (((0x0000ff00U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux)) 
                           - (0x00003fc0U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux) 
                                             >> 2U))) 
                          + ((0x000001feU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux) 
                                             >> 7U)) 
                             + (0x000003fcU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux) 
                                               >> 6U)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode 
        = (3U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux) 
                 >> 2U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt 
        = (3U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w 
        = (0x0001ffffU & (((0x0000ff00U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux)) 
                           - (0x00003fc0U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux) 
                                             >> 2U))) 
                          + ((0x000001feU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux) 
                                             >> 7U)) 
                             + (0x000003fcU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux) 
                                               >> 6U)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode 
        = (3U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux) 
                 >> 2U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw 
        = (0x00003fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count) 
                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__last)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_count 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw 
        = (0x00003fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count) 
                          - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__last)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_count 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_count;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ia 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ia 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed;
    vlSelfRef.dual_top__DOT__speed_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ib 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum 
        = (0x0001ffffU & (- (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia)) 
                             + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__left_over 
        = (0x0003ffffU & (((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia))) 
                           + ((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib))) 
                              + (0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last))))) 
                          - (0x01ffffffU & VL_SHIFTRS_III(25,25,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_back, 8U))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ib 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ib 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum 
        = (0x0001ffffU & (- (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia)) 
                             + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__left_over 
        = (0x0003ffffU & (((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia))) 
                           + ((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib))) 
                              + (0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last))))) 
                          - (0x01ffffffU & VL_SHIFTRS_III(25,25,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_back, 8U))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ib 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__position 
        = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position);
    vlSelfRef.dual_top__DOT__pos_v = (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position)) 
                                       << 0x00000020U) 
                                      | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__position 
        = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id;
    vlSelfRef.dual_top__DOT__id_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id) 
                                      << 0x00000010U) 
                                     | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id;
    vlSelfRef.dual_top__DOT__pick = (1U & ((::IData)(vlSelfRef.dual_top__DOT__s_active)
                                            ? (::IData)(vlSelfRef.dual_top__DOT__sel)
                                            : (::IData)(
                                                        (2U 
                                                         == (::IData)(vlSelfRef.dual_top__DOT__start_v)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vq;
    __Vdfg_Regularize_4151 = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd) 
                              > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vq;
    __Vdfg_Regularize_4160 = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd) 
                              > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__clk 
        = vlSelfRef.dual_top__DOT__ident__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk;
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__rst 
        = vlSelfRef.dual_top__DOT__ident__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_cmd)) 
                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_cmd)) 
                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fpga_en 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run;
    dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run) 
           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fpga_en 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run;
    dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run) 
           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b 
        = (0x0001ffffU & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut)
                           : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                               ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut)
                                       : 0x00006edaU)
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut))
                               : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id)))
                                   : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kff))
                                       : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active)
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq)
            : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__stopping)
                ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__brake)
                : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a 
        = (0x0001ffffU & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                           ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw))
                           : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                               ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw))
                                       : VL_SHIFTRS_III(17,32,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__p_loop, 0x0000000fU))
                                   : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw)))
                               : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd)))
                                   : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw)))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b 
        = (0x0001ffffU & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut)
                           : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                               ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut)
                                       : 0x00006edaU)
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut))
                               : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id)))
                                   : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kff))
                                       : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active)
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq)
            : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__stopping)
                ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__brake)
                : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a 
        = (0x0001ffffU & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                           ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw))
                           : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                               ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw))
                                       : VL_SHIFTRS_III(17,32,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__p_loop, 0x0000000fU))
                                   : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw)))
                               : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd)))
                                   : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn))
                                       : VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw)))))));
    dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__s_mul_bad)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_mul_checked));
    vlSelfRef.__VprimaryPorts.can_tx = vlSelfRef.dual_top__DOT__can_tx;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n 
        = (0x0003ffffU & (VL_SHIFTRS_III(18,18,32, 
                                         (0x0003ffffU 
                                          & VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room)), 3U) 
                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n 
        = (0x0003ffffU & (VL_SHIFTRS_III(18,18,32, 
                                         (0x0003ffffU 
                                          & VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room)), 3U) 
                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut)));
    vlSelfRef.__VprimaryPorts.inl = vlSelfRef.dual_top__DOT__inl;
    vlSelfRef.__VprimaryPorts.inh = vlSelfRef.dual_top__DOT__inh;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b 
        = ((0x00020000U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b 
                           << 1U)) | vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b 
        = ((0x00020000U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b 
                           << 1U)) | vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b);
    vlSelfRef.__Vdfg_Regularize_4161 = (((- (::IData)(
                                                      (1U 
                                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target) 
                                                          >> 0x0000000fU)))) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target));
    vlSelfRef.__Vdfg_Regularize_4152 = (((- (::IData)(
                                                      (1U 
                                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target) 
                                                          >> 0x0000000fU)))) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim 
        = ((0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))
            ? 0x00007fffU : (0x0000ffffU & (VL_GTS_III(32, 0U, 
                                                       VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit)))
                                             ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim 
        = ((0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))
            ? 0x00007fffU : (0x0000ffffU & (VL_GTS_III(32, 0U, 
                                                       VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit)))
                                             ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))));
    vlSelfRef.dual_top__DOT__tick_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tick) 
                                        << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tick));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_max 
        = ((0x00007fffU < vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w)
            ? 0x00007fffU : (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_max 
        = ((0x00007fffU < vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w)
            ? 0x00007fffU : (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__step 
        = (0x00003fffU & (VL_LTS_III(32, 0x00001000U, 
                                     VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw)))
                           ? (VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw)) 
                              - (::IData)(0x2000U))
                           : (VL_GTS_III(32, 0xfffff000U, 
                                         VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw)))
                               ? ((::IData)(0x2000U) 
                                  + VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw)))
                               : VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__step 
        = (0x00003fffU & (VL_LTS_III(32, 0x00001000U, 
                                     VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw)))
                           ? (VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw)) 
                              - (::IData)(0x2000U))
                           : (VL_GTS_III(32, 0xfffff000U, 
                                         VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw)))
                               ? ((::IData)(0x2000U) 
                                  + VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw)))
                               : VL_EXTENDS_II(14,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw)))));
    vlSelfRef.dual_top__DOT__count_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_count) 
                                         << 0x0000000dU) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_count));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ic)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ib)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 4U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 5U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 6U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 9U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x0000000aU)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n 
                                = (1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                            >> 0x0000000cU)));
                            if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t1)));
                            } else {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t3)));
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                            }
                        }
                    }
                }
            }
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0x49e7U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id_ref)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq_ref)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                        if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d 
                                                  >> 0x0fU));
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pd)));
                        } else {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q 
                                                  >> 0x0fU));
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pqw);
                        }
                    }
                }
            }
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x0000001eU)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x0000001fU)))) {
                if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U]))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                  >> 1U)))) {
                        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__a)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__c)));
                        }
                    }
                }
            }
        }
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])
                        ? 0x6edaU : 0x9126U);
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vbeta;
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__e)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ne)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mn)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mx)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc)));
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                      >> 0x0000000cU)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 0x0000000dU)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                              >> 0x00000013U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                  >> 0x00000016U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x00000017U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x00000018U)))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
        }
    } else {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                      >> 0x0000001bU)))) {
            if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            }
        }
        if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ic)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ib)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 4U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 5U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 6U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 9U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x0000000aU)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n 
                                = (1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                            >> 0x0000000cU)));
                            if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t1)));
                            } else {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t3)));
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                    = (0x0001ffffU 
                                       & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                            }
                        }
                    }
                }
            }
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0x49e7U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id_ref)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq_ref)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                        if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d 
                                                  >> 0x0fU));
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pd)));
                        } else {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q 
                                                  >> 0x0fU));
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pqw);
                        }
                    }
                }
            }
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x0000001eU)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x0000001fU)))) {
                if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U]))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                  >> 1U)))) {
                        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__a)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__c)));
                        }
                    }
                }
            }
        }
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])
                        ? 0x6edaU : 0x9126U);
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vbeta;
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__e)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ne)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mn)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mx)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc)));
        }
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                      >> 0x0000000cU)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 0x0000000dU)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                              >> 0x00000013U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                  >> 0x00000016U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x00000017U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x00000018U)))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
        }
    } else {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                      >> 0x0000001bU)))) {
            if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                    = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
            }
        }
        if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__speed = (0x0000ffffU 
                                                  & (vlSelfRef.dual_top__DOT__speed_v 
                                                     >> 
                                                     ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                                      << 4U)));
    vlSelfRef.dual_top__DOT__ident__DOT__id = (0x0000ffffU 
                                               & (vlSelfRef.dual_top__DOT__id_v 
                                                  >> 
                                                  ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                                   << 4U)));
    vlSelfRef.dual_top__DOT__ident__DOT__start = (1U 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__start_v) 
                                                     >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
    vlSelfRef.dual_top__DOT__ident__DOT__i_test = (0x0000ffffU 
                                                   & (vlSelfRef.dual_top__DOT__itest_v 
                                                      >> 
                                                      ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                                       << 4U)));
    vlSelfRef.dual_top__DOT__ident__DOT__position = (::IData)(
                                                              (vlSelfRef.dual_top__DOT__pos_v 
                                                               >> 
                                                               ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                                                << 5U)));
    if (__Vdfg_Regularize_4151) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbig 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbig 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd;
    }
    vlSelfRef.dual_top__DOT__vq_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_vq) 
                                      << 0x00000010U) 
                                     | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_vq));
    if (__Vdfg_Regularize_4160) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbig 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbig 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total 
        = (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)
            ? 0x00008000U : (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)
                              ? 0x00007fffU : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total 
        = (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)
            ? 0x00008000U : (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)
                              ? 0x00007fffU : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run 
        = dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__hold 
        = (1U & ((~ (::IData)(dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run)) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed) 
           & (::IData)(dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run));
    vlSelfRef.dual_top__DOT__fpga_en = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fpga_en) 
                                         << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fpga_en));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run 
        = dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__hold 
        = (1U & ((~ (::IData)(dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run)) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed) 
           & (::IData)(dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_mul_ok 
        = dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_mul_ok 
        = dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err_now 
        = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode))
            ? (vlSelfRef.__Vdfg_Regularize_4161 - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position)
            : (vlSelfRef.__Vdfg_Regularize_4161 - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err_now 
        = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode))
            ? (vlSelfRef.__Vdfg_Regularize_4152 - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position)
            : (vlSelfRef.__Vdfg_Regularize_4152 - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b 
        = ((0x00030000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_lim 
        = (0x0000ffffU & (VL_GTS_IQQ(38, (0x0000003fffffffffULL 
                                          & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next)), 
                                     (0x0000003fffffffffULL 
                                      & VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))))
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)
                           : (VL_LTS_IQQ(38, (0x0000003fffffffffULL 
                                              & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next)), 
                                         (0x0000003fffffffffULL 
                                          & (- VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)))))
                               ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))
                               : (::IData)((0x0000003fffffffffULL 
                                            & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__stuck 
        = ((VL_GTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now, 
                       (0x0000001fffffffffULL & VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)))) 
            & VL_LTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err))) 
           | (VL_LTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now, 
                         (0x0000001fffffffffULL & (- 
                                                   VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))))) 
              & VL_GTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b 
        = ((0x00030000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_lim 
        = (0x0000ffffU & (VL_GTS_IQQ(38, (0x0000003fffffffffULL 
                                          & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next)), 
                                     (0x0000003fffffffffULL 
                                      & VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))))
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)
                           : (VL_LTS_IQQ(38, (0x0000003fffffffffULL 
                                              & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next)), 
                                         (0x0000003fffffffffULL 
                                          & (- VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)))))
                               ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))
                               : (::IData)((0x0000003fffffffffULL 
                                            & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__stuck 
        = ((VL_GTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now, 
                       (0x0000001fffffffffULL & VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)))) 
            & VL_LTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err))) 
           | (VL_LTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now, 
                         (0x0000001fffffffffULL & (- 
                                                   VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))))) 
              & VL_GTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err))));
    vlSelfRef.dual_top__DOT__ident__DOT__tick = (1U 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__tick_v) 
                                                    >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
    vlSelfRef.dual_top__DOT__ident__DOT__count = ((0x19U 
                                                   >= 
                                                   (0x0000001fU 
                                                    & ((::IData)(0x0000000dU) 
                                                       * (::IData)(vlSelfRef.dual_top__DOT__pick))))
                                                   ? 
                                                  (0x00001fffU 
                                                   & (vlSelfRef.dual_top__DOT__count_v 
                                                      >> 
                                                      (0x0000001fU 
                                                       & ((::IData)(0x0000000dU) 
                                                          * (::IData)(vlSelfRef.dual_top__DOT__pick)))))
                                                   : 0U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a 
        = ((0x07ff0000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a 
        = ((0x07ff0000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n));
    vlSelfRef.dual_top__DOT__ident__DOT__tol = (0x0000ffffU 
                                                & ((::IData)(6U) 
                                                   + 
                                                   VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 9U)));
    vlSelfRef.dual_top__DOT__ident__DOT__moved = (vlSelfRef.dual_top__DOT__ident__DOT__position 
                                                  - vlSelfRef.dual_top__DOT__ident__DOT__p0);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vmag 
        = (0x0001ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbig) 
                          + (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall) 
                              >> 2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall) 
                                        >> 3U))));
    vlSelfRef.dual_top__DOT__ident__DOT__vq = (0x0000ffffU 
                                               & (vlSelfRef.dual_top__DOT__vq_v 
                                                  >> 
                                                  ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                                   << 4U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vmag 
        = (0x0001ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbig) 
                          + (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall) 
                              >> 2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall) 
                                        >> 3U))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid 
        = (0x0003ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total))
                           ? (- ((0x00030000U & ((- (::IData)(
                                                              (1U 
                                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total) 
                                                                  >> 0x0000000fU)))) 
                                                 << 0x00000010U)) 
                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total)))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid 
        = (0x0003ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total))
                           ? (- ((0x00030000U & ((- (::IData)(
                                                              (1U 
                                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total) 
                                                                  >> 0x0000000fU)))) 
                                                 << 0x00000010U)) 
                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total)))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__hold 
        = (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_enabled 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going) 
           & (1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state)));
    vlSelfRef.__VprimaryPorts.fpga_en = vlSelfRef.dual_top__DOT__fpga_en;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__hold 
        = (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_enabled 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going) 
           & (1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a 
        = ((0x07fe0000U & ((- (::IData)((1U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a 
                                               >> 0x00000010U)))) 
                           << 0x00000011U)) | vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a 
        = ((0x07fe0000U & ((- (::IData)((1U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a 
                                               >> 0x00000010U)))) 
                           << 0x00000011U)) | vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_checked) 
           & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_bad)) 
              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_checked) 
                 & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_bad)) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_mul_ok)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_checked) 
           & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_bad)) 
              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_checked) 
                 & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_bad)) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_mul_ok)))));
    vlSelfRef.dual_top__DOT__ident__DOT__moved_abs 
        = ((vlSelfRef.dual_top__DOT__ident__DOT__moved 
            >> 0x0000001fU) ? (- vlSelfRef.dual_top__DOT__ident__DOT__moved)
            : vlSelfRef.dual_top__DOT__ident__DOT__moved);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw)) 
                          + VL_SHIFTRS_III(18,18,32, 
                                           (0x0003ffffU 
                                            & ((::IData)(0x0000799aU) 
                                               - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vmag)), 5U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw)) 
                          + VL_SHIFTRS_III(18,18,32, 
                                           (0x0003ffffU 
                                            & ((::IData)(0x0000799aU) 
                                               - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vmag)), 5U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1 
        = (0x0003ffffU & ((VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max)) 
                           - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid, 2U)) 
                          - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid, 3U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max)) 
                          - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1 
        = (0x0003ffffU & ((VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max)) 
                           - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid, 2U)) 
                          - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid, 3U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max)) 
                          - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_enabled 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_enabled;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_enabled 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_enabled;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run_req 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready) 
              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run_req) 
                 & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2)) 
                    & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped)) 
                       & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__status 
        = ((((4U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok)) 
                    << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake) 
                                << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready))) 
            << 8U) | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped) 
                          << 3U) | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_sense) 
                                    << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2) 
                                                << 1U) 
                                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_link))) 
                       << 4U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_over) 
                                  << 3U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run) 
                                             << 2U) 
                                            | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run_req 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready) 
              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run_req) 
                 & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2)) 
                    & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped)) 
                       & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__status 
        = ((((4U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok)) 
                    << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake) 
                                << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready))) 
            << 8U) | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped) 
                          << 3U) | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_sense) 
                                    << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2) 
                                                << 1U) 
                                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_link))) 
                       << 4U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_over) 
                                  << 3U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run) 
                                             << 2U) 
                                            | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim2 
        = (0x000fffffU & ((VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i) 
                           << 1U) + (VL_SHIFTRS_III(20,20,32, 
                                                    (0x000fffffU 
                                                     & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i)), 1U) 
                                     + VL_SHIFTRS_III(20,20,32, 
                                                      (0x000fffffU 
                                                       & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i)), 3U))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim2 
        = (0x000fffffU & ((VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i) 
                           << 1U) + (VL_SHIFTRS_III(20,20,32, 
                                                    (0x000fffffU 
                                                     & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i)), 1U) 
                                     + VL_SHIFTRS_III(20,20,32, 
                                                      (0x000fffffU 
                                                       & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i)), 3U))));
    vlSelfRef.dual_top__DOT__en_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_enabled) 
                                      << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_enabled));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__status 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__status;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__status 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__status;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim 
        = (0x0000ffffU & ((VL_GTES_III(18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid)
                            ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1
                            : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim2) 
                          & (- (::IData)(VL_LTS_III(32, 0U, 
                                                    VL_EXTENDS_II(32,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i))))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_id;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked 
            = (0x0000ffffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq));
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked 
            = (0x0000ffffU & (VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim))
                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim)
                               : (VL_LTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16), 
                                             (0x0000ffffU 
                                              & (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim))))
                                   ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16))));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim 
        = (0x0000ffffU & ((VL_GTES_III(18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid)
                            ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1
                            : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim2) 
                          & (- (::IData)(VL_LTS_III(32, 0U, 
                                                    VL_EXTENDS_II(32,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i))))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_id;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked 
            = (0x0000ffffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq));
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked 
            = (0x0000ffffU & (VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim))
                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim)
                               : (VL_LTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16), 
                                             (0x0000ffffU 
                                              & (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim))))
                                   ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16))));
    }
    vlSelfRef.dual_top__DOT__ident__DOT__enabled = 
        (1U & ((::IData)(vlSelfRef.dual_top__DOT__en_v) 
               >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__status 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__status;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__status 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__status;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rd 
        = (0x0000ffffU & ((0x00000020U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                           ? ((- (::IData)((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))))) 
                              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max) 
                                 & ((- (::IData)((1U 
                                                  & (~ 
                                                     ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                      >> 3U))))) 
                                    & ((- (::IData)(
                                                    (1U 
                                                     & (~ 
                                                        ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                         >> 2U))))) 
                                       & ((- (::IData)(
                                                       (1U 
                                                        & (~ 
                                                           ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                            >> 4U))))) 
                                          & (- (::IData)(
                                                         (1U 
                                                          & (~ 
                                                             ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                              >> 1U))))))))))
                           : ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                               ? ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                   ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__vbus)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_flags)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ds))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dvq)
                                               : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_moved)))
                                   : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_tau)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_di))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dv)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))))))))
                               : ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                   ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__position)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__speed))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__angle)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__status))))
                                   : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))))))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))))))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rd 
        = (0x0000ffffU & ((0x00000020U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                           ? ((- (::IData)((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))))) 
                              & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max) 
                                 & ((- (::IData)((1U 
                                                  & (~ 
                                                     ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                      >> 3U))))) 
                                    & ((- (::IData)(
                                                    (1U 
                                                     & (~ 
                                                        ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                         >> 2U))))) 
                                       & ((- (::IData)(
                                                       (1U 
                                                        & (~ 
                                                           ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                            >> 4U))))) 
                                          & (- (::IData)(
                                                         (1U 
                                                          & (~ 
                                                             ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                              >> 1U))))))))))
                           : ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                               ? ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                   ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__vbus)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_flags)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ds))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dvq)
                                               : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_moved)))
                                   : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_tau)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_di))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dv)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))))))))
                               : ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                   ? ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__position)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__speed))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1)))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__angle)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq))
                                           : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__status))))
                                   : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                       ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))))))
                                       : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                           ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                               ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp)
                                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd))
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd) 
                                              & (- (::IData)(
                                                             (1U 
                                                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))))))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__gap 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__gap 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced))));
}

bool Vdual_top___024root___trigger_anySet__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &in);

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &triggers, const ::std::string &tag) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___dump_triggers__ico\n"); );
    // Body
    if ((1U & (~ (::IData)(Vdual_top___024root___trigger_anySet__ico(triggers))))) {
        VL_DBG_MSGS("         No '" + tag + "' region triggers active\n");
    }
    if ((1U & (::IData)(triggers[0U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 0 is active: @( clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 1U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 1 is active: @( hold)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 2U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 2 is active: @( nfault)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 3U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 3 is active: @( adc_miso_a)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 4U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 4 is active: @( adc_miso_b)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 5U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 5 is active: @( enc_a)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 6U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 6 is active: @( enc_b)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 7U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 7 is active: @( enc_z)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 8U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 8 is active: @( trip)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 9U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 9 is active: @( can_rx)\n");
    }
    if ((1U & (::IData)(triggers[1U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 64 is active: Internal 'ico' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

bool Vdual_top___024root___trigger_anySet__act(const ::VlUnpacked<::QData/*63:0*/, 1> &in);

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__act(const ::VlUnpacked<::QData/*63:0*/, 1> &triggers, const ::std::string &tag) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___dump_triggers__act\n"); );
    // Body
    if ((1U & (~ (::IData)(Vdual_top___024root___trigger_anySet__act(triggers))))) {
        VL_DBG_MSGS("         No '" + tag + "' region triggers active\n");
    }
    if ((1U & (::IData)(triggers[0U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 0 is active: @(posedge dual_top.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 1U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 1 is active: @(posedge dual_top.ch[1].core.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 2U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 2 is active: @(posedge dual_top.ch[1].core.pwm.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 3U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 3 is active: @(posedge dual_top.ch[1].core.pwm.dc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 4U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 4 is active: @(posedge dual_top.ch[1].core.pwm.db.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 5U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 5 is active: @(posedge dual_top.ch[1].core.pwm.da.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 6U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 6 is active: @(posedge dual_top.ch[1].core.foc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 7U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 7 is active: @(posedge dual_top.ch[1].core.foc.mul.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 8U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 8 is active: @(posedge dual_top.ch[1].core.mul.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 9U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 9 is active: @(posedge dual_top.ch[1].core.safe.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000aU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 10 is active: @(posedge dual_top.ch[1].core.move.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000bU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 11 is active: @(posedge dual_top.ch[1].core.enc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000cU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 12 is active: @(posedge dual_top.ch[1].core.adc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000dU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 13 is active: @(posedge dual_top.ch[0].core.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000eU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 14 is active: @(posedge dual_top.ch[0].core.pwm.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000000fU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 15 is active: @(posedge dual_top.ch[0].core.pwm.dc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000010U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 16 is active: @(posedge dual_top.ch[0].core.pwm.db.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000011U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 17 is active: @(posedge dual_top.ch[0].core.pwm.da.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000012U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 18 is active: @(posedge dual_top.ch[0].core.foc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000013U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 19 is active: @(posedge dual_top.ch[0].core.foc.mul.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000014U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 20 is active: @(posedge dual_top.ch[0].core.mul.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000015U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 21 is active: @(posedge dual_top.ch[0].core.safe.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000016U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 22 is active: @(posedge dual_top.ch[0].core.move.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000017U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 23 is active: @(posedge dual_top.ch[0].core.enc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000018U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 24 is active: @(posedge dual_top.ch[0].core.adc.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x00000019U)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 25 is active: @(posedge dual_top.ident.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000001aU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 26 is active: @(posedge dual_top.ident.mul.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000001bU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 27 is active: @(posedge dual_top.ch[1].regs.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000001cU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 28 is active: @(posedge dual_top.ch[1].regs.can.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000001dU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 29 is active: @(posedge dual_top.ch[0].regs.clk)\n");
    }
    if ((1U & (::IData)((triggers[0U] >> 0x0000001eU)))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 30 is active: @(posedge dual_top.ch[0].regs.can.clk)\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vdual_top___024root___ctor_var_reset(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___ctor_var_reset\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    const uint64_t __VscopeHash = VL_MURMUR64_HASH(vlSelf->vlNamep);
    vlSelf->__VprimaryPorts.clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16707436170211756652ull);
    vlSelf->__VprimaryPorts.hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14274422376466277814ull);
    vlSelf->__VprimaryPorts.inh = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 16389560847303511257ull);
    vlSelf->__VprimaryPorts.inl = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 8984949429200318925ull);
    vlSelf->__VprimaryPorts.fpga_en = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 6306678279381648041ull);
    vlSelf->__VprimaryPorts.cs_drv_n = 3U;
    ;
    vlSelf->__VprimaryPorts.nfault = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 16683861830519914692ull);
    vlSelf->__VprimaryPorts.adc_sclk = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 1714490995011176050ull);
    vlSelf->__VprimaryPorts.adc_cs_n = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 2346471232405813762ull);
    vlSelf->__VprimaryPorts.adc_mosi = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 12347818863847591431ull);
    vlSelf->__VprimaryPorts.adc_miso_a = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 7800816838033622238ull);
    vlSelf->__VprimaryPorts.adc_miso_b = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 4931292350327040897ull);
    vlSelf->__VprimaryPorts.enc_a = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 13494312467043783058ull);
    vlSelf->__VprimaryPorts.enc_b = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 10681394556844495827ull);
    vlSelf->__VprimaryPorts.enc_z = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 59785607614650499ull);
    vlSelf->__VprimaryPorts.trip = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 11307657773870706519ull);
    vlSelf->__VprimaryPorts.trip_reset = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 4715805231152602441ull);
    vlSelf->__VprimaryPorts.can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4310275101284551396ull);
    vlSelf->__VprimaryPorts.can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10826831059448138380ull);
    vlSelf->__VprimaryPorts.wdt_kick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7833058689499582433ull);
    vlSelf->dual_top__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2455045722920790623ull);
    vlSelf->dual_top__DOT__hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16283433586009500474ull);
    vlSelf->dual_top__DOT__inh = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 10465012181915763574ull);
    vlSelf->dual_top__DOT__inl = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 17311586631559567947ull);
    vlSelf->dual_top__DOT__fpga_en = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 14573340653703945454ull);
    vlSelf->dual_top__DOT__cs_drv_n = 3U;
    ;
    vlSelf->dual_top__DOT__nfault = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5911411078230690821ull);
    vlSelf->dual_top__DOT__adc_sclk = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 1811735567234737227ull);
    vlSelf->dual_top__DOT__adc_cs_n = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 470203670289841776ull);
    vlSelf->dual_top__DOT__adc_mosi = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 193178196644739561ull);
    vlSelf->dual_top__DOT__adc_miso_a = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 1454826112258904917ull);
    vlSelf->dual_top__DOT__adc_miso_b = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5826326512967900582ull);
    vlSelf->dual_top__DOT__enc_a = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 4442849211894742827ull);
    vlSelf->dual_top__DOT__enc_b = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 15113814335008807175ull);
    vlSelf->dual_top__DOT__enc_z = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 17033132654235471023ull);
    vlSelf->dual_top__DOT__trip = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 318934404306749916ull);
    vlSelf->dual_top__DOT__trip_reset = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 11530885687164827748ull);
    vlSelf->dual_top__DOT__can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2495548291829346890ull);
    vlSelf->dual_top__DOT__can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14237115259018664902ull);
    vlSelf->dual_top__DOT__wdt_kick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7820997712503444496ull);
    vlSelf->dual_top__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9012065962914666197ull);
    vlSelf->dual_top__DOT__tx = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 9000341176099841080ull);
    vlSelf->dual_top__DOT__done = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 15571954120820514037ull);
    vlSelf->dual_top__DOT__start_v = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 2968167109695468277ull);
    vlSelf->dual_top__DOT__tick_v = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 4685477313949001235ull);
    vlSelf->dual_top__DOT__en_v = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5549966037139657151ull);
    vlSelf->dual_top__DOT__itest_v = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 10788456922839587379ull);
    vlSelf->dual_top__DOT__id_v = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 3696151741875372407ull);
    vlSelf->dual_top__DOT__vq_v = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4544040518524465589ull);
    vlSelf->dual_top__DOT__speed_v = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 17091454668517080374ull);
    vlSelf->dual_top__DOT__pos_v = VL_SCOPED_RAND_RESET_Q(64, __VscopeHash, 8029441843413936319ull);
    vlSelf->dual_top__DOT__count_v = VL_SCOPED_RAND_RESET_I(26, __VscopeHash, 10801337069068878033ull);
    vlSelf->dual_top__DOT__s_active = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12536497604958182975ull);
    vlSelf->dual_top__DOT__s_open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8351729430781027610ull);
    vlSelf->dual_top__DOT__s_steer = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8541436864756460150ull);
    vlSelf->dual_top__DOT__s_load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 796929312080183341ull);
    vlSelf->dual_top__DOT__s_load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2109224724126498600ull);
    vlSelf->dual_top__DOT__s_load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1692913704344313515ull);
    vlSelf->dual_top__DOT__s_dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10450539563283790123ull);
    vlSelf->dual_top__DOT__s_mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15309923095927908344ull);
    vlSelf->dual_top__DOT__s_mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14516514770823956171ull);
    vlSelf->dual_top__DOT__s_angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14351839110560507061ull);
    vlSelf->dual_top__DOT__s_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4847129066179202781ull);
    vlSelf->dual_top__DOT__s_vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11779342899811900312ull);
    vlSelf->dual_top__DOT__s_id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3332852117058478684ull);
    vlSelf->dual_top__DOT__s_iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6492566994877472935ull);
    vlSelf->dual_top__DOT__s_kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11331176105204833833ull);
    vlSelf->dual_top__DOT__s_kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15468418543325700201ull);
    vlSelf->dual_top__DOT__s_ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10678670281871792544ull);
    vlSelf->dual_top__DOT__s_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1632069403966350478ull);
    vlSelf->dual_top__DOT__s_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3120547301130978849ull);
    vlSelf->dual_top__DOT__s_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4737133582316429395ull);
    vlSelf->dual_top__DOT__s_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7346498305009397478ull);
    vlSelf->dual_top__DOT__s_pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 11292679748154542980ull);
    vlSelf->dual_top__DOT__s_offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 1497214285798148038ull);
    vlSelf->dual_top__DOT__s_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 3744858009930683450ull);
    vlSelf->dual_top__DOT__s_flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 788247621332709774ull);
    vlSelf->dual_top__DOT__sel = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17720581431852016219ull);
    vlSelf->dual_top__DOT__pick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15880662985928067299ull);
    vlSelf->dual_top__DOT__turn = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15065132179467539374ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1305186506901076601ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10194836698216712425ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3350522122366777117ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8999029051179068801ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 622475038734699707ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13615856357581110613ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13822500986406599955ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10969531845705332580ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3170537286751763664ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13989275213331901683ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16900128486393039408ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9156960299371836048ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12422921778596556590ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 12531281935938045871ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3156580621859167644ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10357319077990450117ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7317888120056833892ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 10684150390516893955ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 10868039055345331873ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 11331144302382190601ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 8170158586303380308ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 17643229084886446110ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2352856744302328692ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2604775294845108310ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7069854340037787775ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9311926573035166039ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 995662171114150877ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7876940351972069532ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6757136530537936609ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3769884419297483448ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15636487835829056138ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4691560935235806588ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12664797834110980183ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__i_test = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5430157438683662878ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16325345924505651469ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13753346092591014246ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2038458389348042523ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15370567141461919971ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17424185938905968348ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8169015811403286317ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5658743660878603097ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 13664571722567869097ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 12614964046267694799ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12887004303373660152ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_enabled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13614544940190256280ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8153014591999022596ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__ident_count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 2778942858664262672ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2256241877059949942ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15365796820299828752ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1413062518519545434ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10240798225932416128ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2069937422986454320ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14339288976890237766ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16568380740685917947ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10985913105171059422ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16832021720707596476ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15798726745783863466ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16687319403669493262ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6017913540590008356ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12501605675132385406ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4790325989314860920ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2630446169268695697ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5053422107950961241ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 842396300440307842ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 10353904462562002528ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 1514452394722178485ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 2702301793143834662ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 10343264474799860863ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 10791423848361208059ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6495184550119339127ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18380793269276979693ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4148074396839104857ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14995376385119941990ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6081939893686345512ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14968187125542967751ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5032567669827914653ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8676583016587450374ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18284234652229162535ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12906014337210605314ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11750794609021931330ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__i_test = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17845226003952868445ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11285139553644649829ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6366357960288989929ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2990094166195719470ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4534940284998245355ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6564887150056898747ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6699124159278843609ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12933345861722630221ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 11065467310183159205ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 11625058413596767778ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14432598863176318074ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_enabled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17333928696438804730ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5030027921331293138ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__ident_count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 3467558093166024892ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5847340514373337909ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18376711743047015554ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inh = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 162749587614878031ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inl = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 5270249520063409332ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fpga_en = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11411069165122947756ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nfault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1010653475588771702ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_sclk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17220716429805552460ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_cs_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13084112755024750166ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_mosi = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2588791524700895894ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14892004283810575557ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13061045971006763755ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4658375484339173818ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6381100435163303330ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_z = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16074753746704068041ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14660291823212779112ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip_reset = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8286580799463950688ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1286775496444838978ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3139032026033188445ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14229921099880464624ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6230677371811557294ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9276340919713777444ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13496553114757174944ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15822768783138898688ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2677633033446036591ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12624376137709087407ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10023613045519994987ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7264776616372216221ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9387805840206223472ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10662826031537714927ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11639446419446813754ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 8411791612878531080ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 1250932494089446829ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16074735065979674422ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11723473353442780420ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10098042291556878264ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_enabled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13259993669452665992ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12462884011153556501ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 6734368422234366513ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11144824720315038279ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15617427449539449712ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_force = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17760867635217988432ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6344365204080556155ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_mul_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 403945176552700595ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7765967181149172536ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18245308885029619821ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4495481641324730262ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 730346763170941334ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7618517196982430969ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16096649298315487124ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6535286671466500006ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16006356100470882729ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 12736831830710664493ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 16053626850015000269ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8499233278092510035ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2656919195118287304ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__valley = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13744354161665724888ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17364510285866969217ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3898109246525289140ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9466680444785717107ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_over = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5737906865286647627ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_link = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8732402421031101911ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_sense = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4835493294249494151ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 7900431848202249706ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 15355053431220766418ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 13422670689354431147ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 14845066601911710924ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 1895469118228201638ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 15596897565851482211ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 4706875278679034778ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 1696687463173496254ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2626979871409092299ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18300065494206482901ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15967598862430355449ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11418729030663334307ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1966237304631218575ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 10211524482954331070ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 2416304612409226334ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 4808130634420224958ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_a = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15330257953700728858ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_b = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 651722905632368905ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_c = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2245419345625351902ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 7764862509704139755ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3818960079105292894ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 2181807974096262502ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8146363402482826395ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8586461708556660268ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic_read = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1815193431648168505ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 4396192171944627676ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17208215507434040224ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_then = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 230432297059106462ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2706890713690129585ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_step = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 1879593804597097027ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_back = VL_SCOPED_RAND_RESET_I(25, __VscopeHash, 8954762982303496556ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__left_over = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 8125258389345356467ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8009314930766216224ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sense_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6939024229629508065ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sum_off = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2587156126931159519ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample_late = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13477932957746130178ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 15731115841837886008ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 14610656064298457224ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rel = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 2910654302510675413ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turned = VL_SCOPED_RAND_RESET_I(19, __VscopeHash, 17532585689876221851ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__electrical = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2153086494292509190ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_then = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 457279766212555070ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14333691937506614708ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18250655855890314779ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 10758703010457220064ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 12996286096156232337ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 4950961827098352825ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_pw = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 7886803562715924782ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12027684068196398065ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 731476182818449268ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 787572178602996064ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6710042990630793698ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p = VL_SCOPED_RAND_RESET_Q(34, __VscopeHash, 7244189788249391462ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1292106881707843893ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vdid = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 10976758500049033199ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vqiq = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 10550991216697688740ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 15789303446548398835ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__p_loop = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4976025476182190996ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9831685431172129925ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w = VL_SCOPED_RAND_RESET_Q(34, __VscopeHash, 1735136281023797259ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 12876879120799840230ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14081984802699425482ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 15511808657105422569ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__stopping = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7083147289693975390ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__brake = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14513515447865114312ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7142067178225104282ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 18075737127322897891ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 8198305914036248183ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1 = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 18200462041301082939ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim2 = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 13059419265832395636ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12428242350624606931ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12472006364787234205ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12930930855518380078ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10071360063892862075ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7487267565778470636ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbig = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5914318799147698817ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15941830796192663634ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vmag = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 9070652748233270146ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 756768219655562901ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13364167836660743480ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1159177525507579183ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 10691049673944567556ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8738223078700409609ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 17521697789122891069ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2318212121830115932ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2602032075888873741ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__gap = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 3514248835956638706ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf1 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3930718405238698384ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17352396343568615827ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t1 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17004985586304443612ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7944826504014945094ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1551391855803464243ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14441613265814895299ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3444302769548138172ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 16194754671249257780ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 11356121615812610955ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9028329361754306731ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__go = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3975045465690648023ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_s = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12196591613013423526ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9768197658068559740ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13978152820785544785ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4108443981493042776ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 5042752659383714144ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 8644278988910516978ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 16746401436134815133ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inh = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 1238117427899834133ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inl = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 6795483180227953695ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1786909491248158173ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__valley = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3919400555709161822ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 14569737700732212663ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ca = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 10359138722716684401ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cb = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 9240285501346615838ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cc = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 13805683746055977410ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13494439831446849477ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ha = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14669875053456647664ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8735939265039808608ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1116971637728291901ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__la = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3939192077484947147ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7523395359254063879ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15629461939906914342ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17270787635145769482ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17665557724778354614ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 801473980001151801ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6671203345082956651ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7958474379979076737ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5463253961955360210ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 5316174271226065751ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15547819183676873076ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6515979621399031992ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1430471299593934352ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15406560770788692456ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11823464389490092266ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18358626716081194726ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 10541135649290269529ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4542461658412228377ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7427361608932385055ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9343912181037873971ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6188842609646940446ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6893036590112624638ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13791948887566949736ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 14586844406965806713ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17502250356190200113ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15583675381677765207ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4450675906223921367ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10425239512517147589ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7397885530050387488ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6311996789946781153ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8508091151722188790ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17735751749309817627ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12344554875065888094ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15330453794840424734ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17059161831913136408ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4293635485376762332ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2478984676290547172ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd_set = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5444338559236803704ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6233343414073176587ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle_out = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6172163184908823150ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17714136100711804420ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1922489495704061875ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10362400312255512422ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1579785569488089803ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 10998199424321425023ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 12459004315678896644ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 17929490893274467697ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4413526936223828235ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 824965971639525633ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13822057298108250450ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom[0] = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10035314174789635207ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom[0]), 1024);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr = VL_SCOPED_RAND_RESET_I(10, __VscopeHash, 12925193390499247230ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14832669462238855629ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3221404050721423402ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5474627168001919263ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17212743502993343506ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p12 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15279447700015582463ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 9220055349887594161ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpw = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 17087861138026814063ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4540067112833897178ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16435380151790792376ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 5362035580801359996ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 12942479394236962891ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 8903618934904601623ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7995288983546566029ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sum = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 1561209601537279384ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13483214293400711261ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 7870031217730571835ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 16356358112160860648ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum = VL_SCOPED_RAND_RESET_Q(33, __VscopeHash, 10220780803734689686ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iclamp = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 14341436795937020541ull);
    VL_SCOPED_RAND_RESET_W(66, vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh, __VscopeHash, 17501877992576170614ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16149249710003479500ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3435162804898757636ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t3 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14495639547304356879ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11906085950098476970ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4285423070739346340ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4911165955118445501ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16544273159970386487ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__a = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6843612145171565067ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__c = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16041190761102775945ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__valpha = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1371479053303585540ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vbeta = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 355107064212843997ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__e = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13551065226593322533ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ne = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13354783629491830152ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4808647199259813467ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18054142646440890283ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7263875622845955818ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mx = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15487252181047559286ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mn = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9705845783524166446ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15607842293392122556ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17053189562356494869ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gac = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6460174657288704484ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gbc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14392667301518716862ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 15875719021425929798ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 3373887320982470958ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 13594530441120939389ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ca = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14638616407876018441ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2863082933464690404ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15460097882598582164ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pqw = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 4718089187430605159ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10190405685800406153ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8189710741289052716ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_d = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10763999392497637249ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_q = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11571044675511013636ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6695864696993447811ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 3800276658601441315ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 7655350019349740708ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4152119643229847947ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12485512721224837276ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9934284729494440015ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 15096427066772464121ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 16481994033299746592ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 12083362550560683943ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11033210018597807646ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3418173651500087310ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 8835433514850120ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 10844676753045423746ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 5807420397208536128ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 628731640237107569ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put, __VscopeHash, 1751384055666608418ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__was = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2717166274673444159ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due, __VscopeHash, 11533244664982395801ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 3638776129494498541ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 17897450665173768728ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12150626562110706244ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14572307767384876803ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 13860493526479667556ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 17456439599231623084ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 4147318363738254939ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3522163138438116053ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8327133840285883324ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 9976958289104222414ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 1850982654242402701ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__prod = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 10902527445619104560ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 9188254318773419872ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put, __VscopeHash, 1846127193242373266ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__was = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 11828773764726113969ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due, __VscopeHash, 15115635459427712673ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 14233682882071345255ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__plain = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 9907907534025770971ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15436748853072625970ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3764094230105012579ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9104870729724003940ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11938905948385271021ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__logic_present = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8845764556373681295ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8114017225323834408ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18319726216084495882ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18413453508941846243ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10987476805623039706ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7269521097583458636ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13408505212621973243ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2059613099618708506ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2135338799496540430ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9194350332603620878ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12325173620906200161ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6869747963255686471ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 14007192041467454908ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6133448090624074207ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1798219391602223660ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1673085440011151675ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13623983066983542389ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2538717216776877581ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9759036856757343068ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__seen = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1531463718463461852ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 5232390121246966603ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 14523403816398635212ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__lp = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 12839473517187676244ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__alive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17126333039370783255ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramp_end = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9970876324259394151ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__at_zero = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 158752456631701013ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ov = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 741346057705832178ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tripped = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1401652599841483426ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_long = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7495279053375506582ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18152134431692411640ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5152963102852019337ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11018563991918835649ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13904379873142473080ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13554933010060372964ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6398872340933262545ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1799049865859511908ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 8152509301171863611ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 14420274133819501606ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16489004838797220146ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17630466442750019785ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12919919554147136628ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 305071015301005396ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16897519399936725318ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 7938952900772803419ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9266972137747489886ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__last = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 3355233339880998203ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 10232246451330198447ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__pos_then = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 5936629774261635391ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 8797304558421734103ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw = VL_SCOPED_RAND_RESET_I(14, __VscopeHash, 10714301745913887502ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__step = VL_SCOPED_RAND_RESET_I(14, __VscopeHash, 11211302934034813854ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11449453829116788696ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 8077932578648178048ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err_now = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 6617061580292935598ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 3789585998753441185ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mv = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 4059189726537066385ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__ma = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5898080099517969836ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mb = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 9252992050839149495ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k = VL_SCOPED_RAND_RESET_I(5, __VscopeHash, 15587914726961299471ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 6522856682568239124ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 1166304789878490585ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 7365981222422841158ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 17098310429575306579ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__d_term = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 17142683678261716045ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_inc = VL_SCOPED_RAND_RESET_I(28, __VscopeHash, 5249193628884076427ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 10595452836427575366ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next = VL_SCOPED_RAND_RESET_Q(37, __VscopeHash, 6902666305311241586ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12677076228886991298ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now = VL_SCOPED_RAND_RESET_Q(37, __VscopeHash, 3198275657977443741ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__stuck = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12202828455733235358ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17779385021293928618ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11303513094548127168ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5571092831224251771ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11311357817997884960ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__z = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6216298002251285050ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 8029810402117110779ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 12870642417874316343ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 4694448266873257610ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2837806193570967969ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__step = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9424238255115745371ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__fwd = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15871881634350561776ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12301312911332961781ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10522387737957624507ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7969199528668157428ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5420257528275713708ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15141878695884945339ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15466400073526759634ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1216814912745747737ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4279801699927049426ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12051974181813774944ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__da = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 7426962930422433820ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__db = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 16976437576410196692ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__dc = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 1707520058014259949ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 17476202396118315398ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6298230150018685270ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 380536719367452457ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 10213966616895685227ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 5487052636177010397ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5718741457197802941ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 7415940352390993595ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 855109715625700488ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__skip = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11341345541018915843ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 6079166822835319975ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 13786750892712660918ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out = VL_SCOPED_RAND_RESET_I(24, __VscopeHash, 6875356849487171895ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 10852798844419696305ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 8047345824976325236ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 149849960694029245ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4456882171202358231ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inh = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 6333500661385492661ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inl = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2978029352723058735ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fpga_en = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17250686850933077565ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nfault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12767705129745138461ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_sclk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8349914058021985925ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_cs_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1819430426493505170ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_mosi = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16232853305385788414ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13595896640936744698ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15840292079455554143ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2129013245166971201ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17214112265250264224ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_z = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1998621507993398730ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12122818963513155046ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip_reset = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12477695452604595155ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17939774748186271133ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17802887345709211120ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11855933841154665939ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8015223821792072385ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12527667413508017371ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9549046036061740177ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9711957951433368449ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11664649520066061008ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15852223743589728924ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15935572915301270978ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10115927209136990048ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16993995246128696736ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 683901018573605033ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12613160912433477876ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 10548622306701342130ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 10423038493984763921ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8650265461431644525ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9191908642799260718ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8912773266202690610ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_enabled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6579349988988180154ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15858046135712380622ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 6915460913180590210ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2009170320738580126ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4387524465000917692ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_force = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17211540351580506790ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11076768250641363340ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_mul_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6641233476290213690ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9224978567493727215ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16947586657533256899ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15596675125314868465ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12264141872730836317ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4851773554154162122ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12981918430566534023ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10082020171496647817ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1128950525597104201ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 11139160535581262783ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 3925072049639059761ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3467058961049474476ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7431556928153096159ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__valley = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9232598595142630182ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12376967002692533397ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16058687394773340244ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13453695463593100852ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_over = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1931985371591736289ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_link = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4775359094771903590ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_sense = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9212457269070415064ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 9408503857905150832ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 3060362375233465161ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 8510091064312296916ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2 = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 11313347812475815985ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 14247443095622212706ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 8782472987732642636ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 817539676721325261ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 935571556410945942ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 328568752588890884ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 332921985231709813ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11729662875740882691ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11242826972598461064ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7261650296467568127ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 7179713330925038200ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 11038200807319595930ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 3104096336736834951ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_a = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14166011807695750104ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_b = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13345749127778876346ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_c = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10474457511433314389ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 5645226852866178616ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4798138843017786359ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 17740590845544328574ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16125779893791174615ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12379595371497888336ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic_read = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 988614160553475224ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 10550084463147920513ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2141634638420226750ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_then = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3418972657956077828ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 14704046144648020065ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_step = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 9500633810094906972ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_back = VL_SCOPED_RAND_RESET_I(25, __VscopeHash, 1833387643528366077ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__left_over = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 6666450400387365887ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1325194416282963305ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sense_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10062730344300407864ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sum_off = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3876381953333567861ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample_late = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4932749800844920179ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 9262649443061458217ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 6208039801151312446ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rel = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 6205526520491673448ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turned = VL_SCOPED_RAND_RESET_I(19, __VscopeHash, 8067841916748004686ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__electrical = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15565178462509224437ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_then = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14427968895934940392ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17050813719865221811ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13659679568722949227ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 10824485068325221653ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 13321194038001052102ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 2615244525312675330ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_pw = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 3651132507563608363ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16869081870306241419ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17517006688280167438ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11862232426956962846ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16814885557942567488ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p = VL_SCOPED_RAND_RESET_Q(34, __VscopeHash, 3906578640765624901ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3458470971792478838ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vdid = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 5491269929143241973ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vqiq = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 11643401832952160741ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 10882979364669217539ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__p_loop = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 18211771070886158138ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14246326576872899400ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w = VL_SCOPED_RAND_RESET_Q(34, __VscopeHash, 13195974193428284413ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 3572937088480097332ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7732759286830564833ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 2546676128495544925ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__stopping = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8510102824180984838ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__brake = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6388369329825506638ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11224659499265297861ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 12300327316004370952ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 893383461807671365ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1 = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 10366229801519209363ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim2 = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 7324945201047435751ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7033286203836856542ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2238139762924441309ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15552805530143171929ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10489819715943179256ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14127111559758940635ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbig = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12254887240246844524ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6680140919459224644ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vmag = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 17759671481018415217ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 14481515748414893635ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15192001157884527625ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15845103401329429943ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 5700165331884471604ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15863814105266843196ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 17926832406163988983ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9863932548605665680ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17481420335234798307ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__gap = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 11284158161601719771ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf1 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18409122142030882715ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13406620521703961490ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t1 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1613846381341499173ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7132981925537415567ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9078268952525492618ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17863250952567108542ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 893506486316720804ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 468220913661971654ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 6929636523436941417ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5806263098485760776ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__go = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12810690496589526633ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_s = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3524445490408355598ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3565641289235296966ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13826691414369426976ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18234367836370432541ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 14842218384675696212ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 1702310045795829571ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 2262868926601770323ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inh = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 8297994249822722901ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inl = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 17821799066638258947ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10257898424374015114ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__valley = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14077780744411110477ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 4317941873378305268ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ca = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 9927966872441454941ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cb = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 14245069417015388719ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cc = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 12607389203449875489ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15850902873193244286ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ha = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12340193276329108534ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9375230731559366894ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7180175236389656544ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__la = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17544337975402634037ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16700101191205834447ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4959412355465790825ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13256354509697667907ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6874196465005759225ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15478526566773856356ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10213173784535211290ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13408449972851107632ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14948796164972103972ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 9300806082657752684ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7961265561285102454ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9376988614837457235ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18204496152980959867ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7365355962539887565ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10806495045737482093ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7399942016835555889ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 16424857479052214830ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 97698771709622539ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13660716567485821353ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3780000925812948680ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9907337714865503798ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17366845567673147019ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1086699570515240830ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 16613559910313793697ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15558609881217094329ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4917476131193540820ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 939571037472852627ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15715170935112749567ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15998664914488275483ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7135364107920277310ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3826971866152144808ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1799540594463138938ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12265876595017540112ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7923769060296350255ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14143598602380877862ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12824306932580799682ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2070567569076220279ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd_set = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8102930858372685120ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 451783636141349242ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle_out = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17725075202681553267ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1030197459405402984ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10659856099250251403ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5232707706453155655ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15296689158822775276ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_a = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 7802492883915428355ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_b = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 1292911424879703997ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_c = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 10936502604591022698ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3325549914490357989ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3339882920618857468ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4761247804570573962ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom[0] = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8813458643084793866ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom[0]), 1024);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr = VL_SCOPED_RAND_RESET_I(10, __VscopeHash, 3554348481511757579ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6096938589666165176ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 101551123432288993ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 862323163482349402ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17079238786387283965ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p12 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 30103269747780527ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 18223425588103852104ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpw = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 10908093630953759929ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8053915525737532797ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16848233679021088469ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 250243530288075789ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 382969625236281247ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 8872618905782820147ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 163543525848209046ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sum = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 4282402639732998921ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10941508162799160663ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 16904674912410803418ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4477494884125908068ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum = VL_SCOPED_RAND_RESET_Q(33, __VscopeHash, 6119294592994543736ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iclamp = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 3064637293525618818ull);
    VL_SCOPED_RAND_RESET_W(66, vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh, __VscopeHash, 12817594180532653940ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17379759890290701785ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8215898921506769130ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t3 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8291688168108559902ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3222856874541179380ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11355075785559536407ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5831372817670083423ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13487070917556737465ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__a = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7442276091175045764ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__c = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8763095944790363288ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__valpha = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15802444220128674988ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vbeta = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12606165001921225232ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__e = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7432973001231389505ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ne = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14386325456462213580ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10558393433893397658ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15371281682530248235ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5840939685886982483ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mx = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12551462396042282059ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mn = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12877987371188698796ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7963746447985928470ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5791018351040478889ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gac = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2481835663955241815ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gbc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11635338211020325372ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 2443727918011092133ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 4382027588349130575ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc = VL_SCOPED_RAND_RESET_I(15, __VscopeHash, 1402575839427413889ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ca = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12155786389850771808ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14597674516717962333ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cc = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15523807061147334157ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pqw = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 5689097759900879530ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14370736545771366215ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 281248459345573420ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_d = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15189323405303591586ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_q = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12837798939921257840ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13021171191297613333ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 10587536472182769231ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 14490685729924670455ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1580952127165932922ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1943177280460508990ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15212056740637652138ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 5686175719624233703ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 6151488108215369749ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 3123124935782913263ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6100812166837858051ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11426980996904651535ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 16011648743970056607ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 17018163860966820355ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 4431097124015706667ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 5708391363170216424ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put, __VscopeHash, 2201274636649798126ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__was = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 10159064212090539814ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due, __VscopeHash, 14143982387628945650ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 2205590352211894200ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 11832165478585381985ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6464686356534284191ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11616264871445560179ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 12824356289120177750ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 11234720029275196792ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 14527230137176709880ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10168212680164207477ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1610186591597090638ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 17718207372698059511ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 5179913771855922673ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__prod = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 3035885966676177583ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 10474951605641832996ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put, __VscopeHash, 9481394022448673055ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__was = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 8973759276788243375ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due, __VscopeHash, 5918084927974174584ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 16924293072292353317ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__plain = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 4167148599783898494ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15089683175116950683ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3139595488371803970ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13905569037621646339ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12994736544148898373ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__logic_present = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2127050532004518699ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5915447479444691925ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6165147091294370968ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4329388389646048957ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1823826117774200856ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ia = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9847885059747655359ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ib = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13145829809239279703ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ic = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11547552107337398654ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4884356522220014445ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16074457637523898237ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2655038169397007832ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13845139284700926080ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 12392338950697353739ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17915137171437218171ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16996820381119560169ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8979461797601871186ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16263473655206245184ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4468183389629487021ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6062252390071191068ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__seen = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5686378041494441419ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 11880613608828932666ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 8070948421909425174ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__lp = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 5342041594377141690ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__alive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11522210369654174690ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramp_end = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6910117413709030069ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__at_zero = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1007205678777494867ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ov = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14463083047124064814ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tripped = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15584272383431941454ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_long = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9177303269966088793ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14939490100376818915ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15133111406945127327ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2163428574346031519ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 568347781173333583ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 591367632931074743ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7430311953733723563ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__hold = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13019343071732836857ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 8466547219717593496ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 12123420608558560308ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 895234957387926864ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2225785740886084378ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15437972797000794819ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13736221115172135386ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9110588770646738522ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 14788359913238041520ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5246085213740431608ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__last = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 15759225430573367221ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 3364177056251493636ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__pos_then = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 8026682856120881523ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 2353643540508124393ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw = VL_SCOPED_RAND_RESET_I(14, __VscopeHash, 10564592502480484285ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__step = VL_SCOPED_RAND_RESET_I(14, __VscopeHash, 2909363351012968810ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6661099771415432701ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 1810407393088335418ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err_now = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 103659594703166845ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 1072861259540930353ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mv = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 5604673010551871528ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__ma = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2434726789424514505ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mb = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 11131634043173953728ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k = VL_SCOPED_RAND_RESET_I(5, __VscopeHash, 15297154820297792843ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 15326318102171579582ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 12716070615410736708ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 11038235055257928981ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 12347844433435167328ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__d_term = VL_SCOPED_RAND_RESET_Q(36, __VscopeHash, 1221224757277557816ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_inc = VL_SCOPED_RAND_RESET_I(28, __VscopeHash, 15431900797966752899ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 13944762025076284581ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next = VL_SCOPED_RAND_RESET_Q(37, __VscopeHash, 7356912250530027405ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_lim = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10004004454878487310ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now = VL_SCOPED_RAND_RESET_Q(37, __VscopeHash, 18294439841195209110ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__stuck = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13355959857668450121ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 283452004408024142ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6970875589204511579ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16891855134210138197ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7842735530293242512ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__z = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2142097416009745400ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 6166563014513462344ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 12982079387296911900ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 11360182052861851332ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 3091905041747296679ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__step = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15505584307333359194ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__fwd = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4187238583358225291ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6350777641242573629ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10878321189170137600ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sample = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15099196264080713478ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 1434832190739332840ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4674770649865774909ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4647351051753912087ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11848131755642195599ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7298248626871131007ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13259870594889119467ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__da = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 2028308146785961303ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__db = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 972218036303994617ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__dc = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 9548441682930396143ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 13221918923976086543ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9289266140507086248ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11852855077036747202ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 16178849872625300005ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 15971114374196922142ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 10356636216292374298ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 8760775159776180723ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12203777949191045039ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__skip = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7402299191572825400ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 10648166028642282853ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 633151534456075492ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out = VL_SCOPED_RAND_RESET_I(24, __VscopeHash, 17270848236654307365ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 1016185137113697156ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 11422277025240224575ull);
    vlSelf->dual_top__DOT__ident__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7627503580319755433ull);
    vlSelf->dual_top__DOT__ident__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3730571121950697690ull);
    vlSelf->dual_top__DOT__ident__DOT__tick = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5185333543568804322ull);
    vlSelf->dual_top__DOT__ident__DOT__start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12039691619193662470ull);
    vlSelf->dual_top__DOT__ident__DOT__enabled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10995412557613283359ull);
    vlSelf->dual_top__DOT__ident__DOT__i_test = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13990853078562435325ull);
    vlSelf->dual_top__DOT__ident__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9200579483073294933ull);
    vlSelf->dual_top__DOT__ident__DOT__vq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16397020948725470794ull);
    vlSelf->dual_top__DOT__ident__DOT__position = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 13503394571873731866ull);
    vlSelf->dual_top__DOT__ident__DOT__count = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 7637248725199111829ull);
    vlSelf->dual_top__DOT__ident__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17221949944318341723ull);
    vlSelf->dual_top__DOT__ident__DOT__active = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4761459383278695673ull);
    vlSelf->dual_top__DOT__ident__DOT__open = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4565969214720240940ull);
    vlSelf->dual_top__DOT__ident__DOT__steer = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12324261846979899852ull);
    vlSelf->dual_top__DOT__ident__DOT__angle_f = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4555103264558225326ull);
    vlSelf->dual_top__DOT__ident__DOT__vd_set = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18011091798525045728ull);
    vlSelf->dual_top__DOT__ident__DOT__id_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8566635106603372559ull);
    vlSelf->dual_top__DOT__ident__DOT__iq_ref = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3264585415399159716ull);
    vlSelf->dual_top__DOT__ident__DOT__load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8341098690270156031ull);
    vlSelf->dual_top__DOT__ident__DOT__load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8151929579998542854ull);
    vlSelf->dual_top__DOT__ident__DOT__load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8487825809817734138ull);
    vlSelf->dual_top__DOT__ident__DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10806277325355487824ull);
    vlSelf->dual_top__DOT__ident__DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 2475412500287113536ull);
    vlSelf->dual_top__DOT__ident__DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 4555688263581672704ull);
    vlSelf->dual_top__DOT__ident__DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5819434413346889213ull);
    vlSelf->dual_top__DOT__ident__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13712075385252414426ull);
    vlSelf->dual_top__DOT__ident__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9417422186060099600ull);
    vlSelf->dual_top__DOT__ident__DOT__r_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15554726979059296802ull);
    vlSelf->dual_top__DOT__ident__DOT__r_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16989073127542339619ull);
    vlSelf->dual_top__DOT__ident__DOT__r_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7858925359612036559ull);
    vlSelf->dual_top__DOT__ident__DOT__r_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4993942962371687375ull);
    vlSelf->dual_top__DOT__ident__DOT__r_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2230035177277631226ull);
    vlSelf->dual_top__DOT__ident__DOT__r_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7835935568523081657ull);
    vlSelf->dual_top__DOT__ident__DOT__flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 11898215771113374458ull);
    vlSelf->dual_top__DOT__ident__DOT__mul_checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12368984509846589131ull);
    vlSelf->dual_top__DOT__ident__DOT__mul_bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4414658821403998759ull);
    vlSelf->dual_top__DOT__ident__DOT__st = VL_SCOPED_RAND_RESET_I(5, __VscopeHash, 17854318646851162915ull);
    vlSelf->dual_top__DOT__ident__DOT__acc = VL_SCOPED_RAND_RESET_I(22, __VscopeHash, 13956435959013328134ull);
    vlSelf->dual_top__DOT__ident__DOT__avg = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13878921474426871841ull);
    vlSelf->dual_top__DOT__ident__DOT__prev = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4806922852465253255ull);
    vlSelf->dual_top__DOT__ident__DOT__blk = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 6318154444312643432ull);
    vlSelf->dual_top__DOT__ident__DOT__blocks = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 565462141785970396ull);
    vlSelf->dual_top__DOT__ident__DOT__settled = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11977781801812399628ull);
    vlSelf->dual_top__DOT__ident__DOT__fresh = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3972160143991884995ull);
    vlSelf->dual_top__DOT__ident__DOT__tol = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17658834026373247990ull);
    vlSelf->dual_top__DOT__ident__DOT__calm = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 4469737995723124095ull);
    vlSelf->dual_top__DOT__ident__DOT__late = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8529171107940489028ull);
    vlSelf->dual_top__DOT__ident__DOT__ds_size = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10768092670193028059ull);
    vlSelf->dual_top__DOT__ident__DOT__n_stop = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 887332179115424880ull);
    vlSelf->dual_top__DOT__ident__DOT__where = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16544458258720803668ull);
    vlSelf->dual_top__DOT__ident__DOT__still = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16651427747386161802ull);
    vlSelf->dual_top__DOT__ident__DOT__drift = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 16505062133726803115ull);
    vlSelf->dual_top__DOT__ident__DOT__num = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 1105553461776175145ull);
    vlSelf->dual_top__DOT__ident__DOT__num_in = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 16921748751253332580ull);
    vlSelf->dual_top__DOT__ident__DOT__quo = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 13584660908854225784ull);
    vlSelf->dual_top__DOT__ident__DOT__den = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 12207975658155128734ull);
    vlSelf->dual_top__DOT__ident__DOT__rem = VL_SCOPED_RAND_RESET_Q(49, __VscopeHash, 14382181870932428421ull);
    vlSelf->dual_top__DOT__ident__DOT__bit_n = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 14085114517781581198ull);
    vlSelf->dual_top__DOT__ident__DOT__div_busy = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15282984109858002326ull);
    vlSelf->dual_top__DOT__ident__DOT__div_go = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9388296092606209838ull);
    vlSelf->dual_top__DOT__ident__DOT__rem_next = VL_SCOPED_RAND_RESET_Q(49, __VscopeHash, 14057694508485530148ull);
    vlSelf->dual_top__DOT__ident__DOT__va = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4730732150026052255ull);
    vlSelf->dual_top__DOT__ident__DOT__vb = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10970768913825612637ull);
    vlSelf->dual_top__DOT__ident__DOT__i1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5148473962155346891ull);
    vlSelf->dual_top__DOT__ident__DOT__i2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4097257249881942682ull);
    vlSelf->dual_top__DOT__ident__DOT__vq_f = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16146691719961095363ull);
    vlSelf->dual_top__DOT__ident__DOT__vqa = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6030779325225678637ull);
    vlSelf->dual_top__DOT__ident__DOT__sa = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10398092755792413495ull);
    vlSelf->dual_top__DOT__ident__DOT__sum = VL_SCOPED_RAND_RESET_Q(40, __VscopeHash, 14936298413102039607ull);
    vlSelf->dual_top__DOT__ident__DOT__n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13681750168832177432ull);
    vlSelf->dual_top__DOT__ident__DOT__wait_n = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7980779312535999358ull);
    vlSelf->dual_top__DOT__ident__DOT__p0 = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 13919753258313463548ull);
    vlSelf->dual_top__DOT__ident__DOT__kp_w = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 10597843533134707421ull);
    vlSelf->dual_top__DOT__ident__DOT__ki_w = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 13850372281798467384ull);
    vlSelf->dual_top__DOT__ident__DOT__slower = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2751330217184778003ull);
    vlSelf->dual_top__DOT__ident__DOT__got_a = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6292070841269813218ull);
    vlSelf->dual_top__DOT__ident__DOT__waiting = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14968331736494112732ull);
    vlSelf->dual_top__DOT__ident__DOT__back = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13495697079196076423ull);
    vlSelf->dual_top__DOT__ident__DOT__step = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7449074441022859694ull);
    vlSelf->dual_top__DOT__ident__DOT__mu_a = VL_SCOPED_RAND_RESET_I(25, __VscopeHash, 571919406223746768ull);
    vlSelf->dual_top__DOT__ident__DOT__mu_b = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 6054625064179422622ull);
    vlSelf->dual_top__DOT__ident__DOT__mu_w = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 1818660826012670088ull);
    vlSelf->dual_top__DOT__ident__DOT__mu = VL_SCOPED_RAND_RESET_Q(42, __VscopeHash, 5696257803686655248ull);
    vlSelf->dual_top__DOT__ident__DOT__gstep = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 13473201212141365959ull);
    vlSelf->dual_top__DOT__ident__DOT__kpt = VL_SCOPED_RAND_RESET_Q(48, __VscopeHash, 3432596033837111676ull);
    vlSelf->dual_top__DOT__ident__DOT__area = VL_SCOPED_RAND_RESET_Q(40, __VscopeHash, 456338658434891455ull);
    vlSelf->dual_top__DOT__ident__DOT__moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 4931421935473043090ull);
    vlSelf->dual_top__DOT__ident__DOT__moved_abs = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 15789566667566170891ull);
    vlSelf->dual_top__DOT__ident__DOT__di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 17317785714063764219ull);
    vlSelf->dual_top__DOT__ident__DOT__rep = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 7052234903968860273ull);
    vlSelf->dual_top__DOT__ident__DOT__sh_q = VL_SCOPED_RAND_RESET_I(24, __VscopeHash, 8579141431720460232ull);
    vlSelf->dual_top__DOT__ident__DOT__sh_acc = VL_SCOPED_RAND_RESET_I(24, __VscopeHash, 16732132397445883623ull);
    vlSelf->dual_top__DOT__ident__DOT__sh_next = VL_SCOPED_RAND_RESET_I(24, __VscopeHash, 9210046910936772035ull);
    vlSelf->dual_top__DOT__ident__DOT__sh = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9901623401044360962ull);
    vlSelf->dual_top__DOT__ident__DOT__area_acc = VL_SCOPED_RAND_RESET_Q(44, __VscopeHash, 15843408903483784986ull);
    vlSelf->dual_top__DOT__ident__DOT__di_acc = VL_SCOPED_RAND_RESET_I(20, __VscopeHash, 8422204586991568880ull);
    vlSelf->dual_top__DOT__ident__DOT__slot = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 16136798592248895863ull);
    vlSelf->dual_top__DOT__ident__DOT__old = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1613207623863505739ull);
    vlSelf->dual_top__DOT__ident__DOT__travel = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10476933682955922027ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16459203866869030462ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1174924533714981191ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__a = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 5586789214964665306ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__b = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 16587544262929153777ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__p = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 322374562971112989ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__checked = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5912409811949448668ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__bad = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 772659014598733358ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__a_r = VL_SCOPED_RAND_RESET_I(27, __VscopeHash, 14101053920499737525ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__b_r = VL_SCOPED_RAND_RESET_I(18, __VscopeHash, 1357067457072478800ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__prod = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 13551876094392983040ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 7999611988242687833ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ident__DOT__mul__DOT__put, __VscopeHash, 6309352035580360909ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__was = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 10053117056039736387ull);
    VL_SCOPED_RAND_RESET_W(90, vlSelf->dual_top__DOT__ident__DOT__mul__DOT__due, __VscopeHash, 5481111735760903840ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__right = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 8245468403945421976ull);
    vlSelf->dual_top__DOT__ident__DOT__mul__DOT__plain = VL_SCOPED_RAND_RESET_Q(45, __VscopeHash, 2198698201549704748ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 114984650966189825ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16399097878263969999ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1523886401223945885ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11783745174196823416ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 561555715746222605ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17536292113748927626ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2334065525630153461ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18048045976726543003ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6957966666456413960ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5246672119500995644ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5979801994925658600ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3285377764364993490ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15913752675160306147ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11982349934750810672ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 831021557504402937ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 2723814938691619494ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 2287648158553805310ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 39257707631086317ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14973838521245080175ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10233331978311649546ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4066908786817143477ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2570278925366771798ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11296451389987213409ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15370309467988720752ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6802014279681761508ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4649187443720382382ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3270561315780595708ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16464012157676299616ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 3902888336698229751ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 4886294219640733706ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16173273971147866299ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11312071119141751849ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15105013705142894233ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11913327551164971893ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 11669750277460443042ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13901536638549335519ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3309437865062518308ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5098219332668219616ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 8960943892713677754ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 11173829919454767210ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 7658200449782492842ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15783189202138261979ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__position = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14418862603220348498ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18000897930754247568ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18206410910979460632ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16991580542969688838ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14401546743484633453ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7733518228137585898ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7369284071201320374ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__passive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5908918428427275203ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busoff = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5982210354705499692ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__error = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3139017637013760758ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 8799529299334313818ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 11811640327250521213ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 14478095170589437682ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rec = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 489078109467420522ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tec = VL_SCOPED_RAND_RESET_I(9, __VscopeHash, 8606130074911766520ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5007187249949002880ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14008028449636313813ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 7953448288655443998ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 10035192391127643497ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 13141620455614528097ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 1011977538803170757ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7627256243447864386ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__hi = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 8150966930898931345ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4554206789666597419ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__held = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10940502257388811441ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18037550823573076921ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 39701726233242524ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 17667424170379351794ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15356595269928159308ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12853340965191909959ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1346572036279967133ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8828546311782279228ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2531339297394349531ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 281987761128314571ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 12418992846090570189ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 6872958575283122311ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_brs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12637335395814916445ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3476185836781423122ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 9360897175586263513ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 1631665538208960187ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6296151745346734792ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_valid = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18336021799903067860ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 17080644835267837572ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 16826944651440200441ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_raddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 1297316863079725210ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_rdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 17071304340926519220ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec = VL_SCOPED_RAND_RESET_I(9, __VscopeHash, 3692236354330727987ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 578986277483765589ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12016861263421779407ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13845704558416066784ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__error = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13309598135745285977ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem[0] = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7469409214916988107ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem[0]), 64);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem[0] = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 10831414354386680077ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem[0]), 64);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_rd = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 13704177944978047137ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4923424129248632448ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 11001252860803754638ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 5158398338777617511ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 13507926871791023761ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 7100199599610227763ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_was = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10500919101388376258ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 1817446674669467408ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_was = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15402205407282855056ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 17296998748296300103ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 6606545744702219650ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 5670325027758392919ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sjw = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 2137386695953774101ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__late_lim = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 11989086523379359381ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 17107259695021389523ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11456988687051644601ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12929936012884185634ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17889249374929053799ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17709549711874233672ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6862649773199928145ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17421057515587252485ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_ = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13930186376737939844ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 10072715187839237615ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 946639998912768599ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 14417979702034956556ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 14938327661158659006ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 14230514229550534109ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 5491946204509679934ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k = VL_SCOPED_RAND_RESET_I(5, __VscopeHash, 10463712359197697421ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 8696013936092729083ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7116340636940603908ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15061254507283691725ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__use21 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2774663331166382973ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8573193169669655443ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8021632122180492432ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4024581380307519394ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6326930485784433006ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_brs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10180044643735349242ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 11299407304588798942ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 11512952871483939839ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 6777963639991925209ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 224158219019224085ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 18106548106714799618ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 10844734758068846887ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 1092728721096719523ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__hdr_tx = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 4492914971134313486ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 17028425233270591480ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 17500652835104536736ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next17 = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 16382551685430233216ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next21 = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 3042562778606253234ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__new_same = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 2246235010459138854ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 11977743535123582824ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len_now = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 1290928913470354778ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3228148682078504609ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8603569000400633147ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16633501051357161294ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8850590287944479153ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17733583660604507093ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2958469310233506107ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sof = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8160420629853414424ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13850020182121181260ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17897913343528096698ull);
    vlSelf->dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2952494700260168721ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14703100839883927532ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2699645496633106208ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15904456388475171174ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4746416821960050084ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16977919100016085557ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9358811786755940271ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6045660802557538104ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9499114830436732781ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18308774443590063080ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7827406101670050043ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9619907636729424263ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 10911588367710769468ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9448332957142698898ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2 = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8874541606246898020ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3250097464825075915ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 8790469797060513018ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 10846929335794410097ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6291191417751555760ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15707405804130151153ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18255475848221416572ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 580943774242678586ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_m = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4538708934681133112ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_f = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14501221912569276390ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5873292539706570895ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9526200278007317403ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7441776927624271409ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6423636689503339359ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7505761361432062749ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_pairs = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 17556548028490592081ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_offset = VL_SCOPED_RAND_RESET_I(13, __VscopeHash, 11932463066777173031ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dir = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13687457593082730154ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kp = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 15772518538246311338ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ki = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 12531798421565210771ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dv = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8370708241974646249ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_di = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8297120006742712305ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dvq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 14234277679397662314ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ds = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 6304389903314714337ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_tau = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 13331646923122751819ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_moved = VL_SCOPED_RAND_RESET_I(32, __VscopeHash, 8574558631108771933ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_flags = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 11524542920417031196ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__vbus = VL_SCOPED_RAND_RESET_I(12, __VscopeHash, 7419511443394687320ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__speed = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8553847896588360395ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__position = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 648976186861109145ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__status = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 18441458028346499301ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 9684918428782559423ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8037522926279060589ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__angle = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8426131207332028047ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3665072653972637024ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11677024236975970159ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__passive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10122012217589742577ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busoff = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8828293081394044368ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__error = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 6585623468330132046ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 11626401703008356518ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 5932996501691644384ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 12973442004566200893ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rec = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7179289103345381948ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tec = VL_SCOPED_RAND_RESET_I(9, __VscopeHash, 16630029263729794993ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11994213555705894722ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9644161229291213225ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 8867150572391145615ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 5427519282103148847ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 8057393014163717768ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 6776653113892142367ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 1215075238937447671ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__hi = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 17835017046878503164ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rd = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4763927084741684145ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__held = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 5165996588110967695ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10744975929057456443ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9696632761822091123ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 2478536040965040199ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 7824362110659160289ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 150218531798890486ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2405747711263764998ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_rx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10141431292917799085ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3852329889811856898ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_req = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 4785821497035763430ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 14683192206838261348ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 4805963033436330526ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_brs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15418816770221920357ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12154038335342477438ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 2897059700048900044ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 15397248020081881148ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_done = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 833592357997907510ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_valid = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8760538774520037789ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 9787636892470039600ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 17694809172076650978ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_raddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 1820157659651988785ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_rdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7244632789473777560ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec = VL_SCOPED_RAND_RESET_I(9, __VscopeHash, 12401549442922085360ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 694908000950474843ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5275743679720553343ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 436813054617619065ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__error = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14445339176364769146ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem[0] = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 5680631483910956542ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem[0]), 64);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem[0] = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 2431757294835200454ull);
    VL_UNPACKED_FILL(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem.data(), sizeof(vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem[0]), 64);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_rd = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 3595601826463375470ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_we = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14003811253952781659ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_waddr = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 321110712228230574ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_wdata = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 13750325228799176015ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 12159686662099439816ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs = VL_SCOPED_RAND_RESET_I(2, __VscopeHash, 8555607674589231731ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_was = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9743710250730693525ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14636195577911398759ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_was = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 18288602131781813327ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 4934982752441486730ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 12131275164210379934ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 12857215566207318664ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sjw = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 10277871862907602442ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__late_lim = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 3706484451989628407ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 12669347677095463983ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9345346002543066074ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9349096356230432093ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 5327824515125954328ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12060000322715860217ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2611257293517757822ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 12363756397836741093ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_ = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14891518678995903612ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 6446071708778477906ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n = VL_SCOPED_RAND_RESET_I(6, __VscopeHash, 7764077045416864966ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 6757421517605369586ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 11562572323015136190ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 7247442211043275544ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 7709960381415501044ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k = VL_SCOPED_RAND_RESET_I(5, __VscopeHash, 15175354925119843605ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 5118675825143291615ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13211494829184328282ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 9684191244549459904ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__use21 = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15685394131894167309ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16504351031506129607ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 17956928669999470154ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 11006697056847435618ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10323600543998556627ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_brs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14120316603156922906ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_id = VL_SCOPED_RAND_RESET_I(11, __VscopeHash, 7198962285552839165ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_dlc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 3993226355014906529ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 6514654679578391595ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 10629918407670045342ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 10677398950831601261ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 16175311615448697042ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte = VL_SCOPED_RAND_RESET_I(8, __VscopeHash, 7743957219123922610ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__hdr_tx = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 17455395529189886194ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 3771448975175057879ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sc = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 10294658063950536473ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next17 = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 13986584155571002308ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next21 = VL_SCOPED_RAND_RESET_I(21, __VscopeHash, 10581370880519968434ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__new_same = VL_SCOPED_RAND_RESET_I(3, __VscopeHash, 15366386615296527967ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 3523716889032219082ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len_now = VL_SCOPED_RAND_RESET_I(7, __VscopeHash, 16701985559212142544ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13394378348747415183ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 13186211481082023669ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2683755358104540650ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 10997200506171098645ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 15773374639103606077ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14461364025659401433ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sof = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 8422790016511259583ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 3495833431140839747ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_tx = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14785241337357199737ull);
    vlSelf->dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack_r = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 7818891119864496615ull);
    vlSelf->__Vdfg_Regularize_4152 = 0;
    vlSelf->__Vdfg_Regularize_4161 = 0;
    vlSelf->__VstlTriggered[0] = 0;
    VL_UNPACKED_FILL(vlSelf->__VstlTriggered.data(), sizeof(vlSelf->__VstlTriggered[0]), 1);
    vlSelf->__VicoTriggered[0] = 0;
    VL_UNPACKED_FILL(vlSelf->__VicoTriggered.data(), sizeof(vlSelf->__VicoTriggered[0]), 2);
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__hold__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__nfault__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__adc_miso_a__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__adc_miso_b__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__enc_a__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__enc_b__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__enc_z__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__trip__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__can_rx__0 = 0;
    vlSelf->__VactTriggered[0] = 0;
    VL_UNPACKED_FILL(vlSelf->__VactTriggered.data(), sizeof(vlSelf->__VactTriggered[0]), 1);
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__mul__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk__0 = 0;
    vlSelf->__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk__0 = 0;
    vlSelf->__VnbaTriggered[0] = 0;
    VL_UNPACKED_FILL(vlSelf->__VnbaTriggered.data(), sizeof(vlSelf->__VnbaTriggered[0]), 1);
}
