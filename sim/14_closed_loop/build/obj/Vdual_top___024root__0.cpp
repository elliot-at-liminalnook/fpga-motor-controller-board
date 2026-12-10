// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vdual_top.h for the primary calling header

#include "Vdual_top__pch.h"

void Vdual_top___024root___eval_sample(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_sample\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &triggers, const ::std::string &tag);
#endif  // VL_DEBUG
bool Vdual_top___024root___trigger_anySet__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &in);
void Vdual_top___024root___eval_body__ico(Vdual_top___024root* vlSelf);

bool Vdual_top___024root___eval_ico(Vdual_top___024root* vlSelf, ::CData/*0:0*/ firstIteration) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_ico\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ __VicoExecute;
    // Body
    vlSelfRef.__VicoTriggered[1U] = ((0xfffffffffffffffeULL 
                                      & vlSelfRef.__VicoTriggered[1U]) 
                                     | (::IData)((::IData)(firstIteration)));
    {
        // Inlined CFunc: _eval_triggers_vec__ico
        vlSelfRef.__VicoTriggered[0U] = (::QData)((::IData)(
                                                            (((((::IData)(vlSelfRef.__VprimaryPorts.can_rx) 
                                                                != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__can_rx__0)) 
                                                               << 9U) 
                                                              | (((::IData)(vlSelfRef.__VprimaryPorts.trip) 
                                                                  != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__trip__0)) 
                                                                 << 8U)) 
                                                             | (((((((::IData)(vlSelfRef.__VprimaryPorts.enc_z) 
                                                                     != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__enc_z__0)) 
                                                                    << 3U) 
                                                                   | (((::IData)(vlSelfRef.__VprimaryPorts.enc_b) 
                                                                       != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__enc_b__0)) 
                                                                      << 2U)) 
                                                                  | ((((::IData)(vlSelfRef.__VprimaryPorts.enc_a) 
                                                                       != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__enc_a__0)) 
                                                                      << 1U) 
                                                                     | ((::IData)(vlSelfRef.__VprimaryPorts.adc_miso_b) 
                                                                        != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_b__0)))) 
                                                                 << 4U) 
                                                                | (((((::IData)(vlSelfRef.__VprimaryPorts.adc_miso_a) 
                                                                      != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_a__0)) 
                                                                     << 3U) 
                                                                    | (((::IData)(vlSelfRef.__VprimaryPorts.nfault) 
                                                                        != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__nfault__0)) 
                                                                       << 2U)) 
                                                                   | ((((::IData)(vlSelfRef.__VprimaryPorts.hold) 
                                                                        != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__hold__0)) 
                                                                       << 1U) 
                                                                      | ((::IData)(vlSelfRef.__VprimaryPorts.clk) 
                                                                         != (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__clk__0))))))));
        vlSelfRef.__Vtrigprevexpr___TOP__clk__0 = vlSelfRef.__VprimaryPorts.clk;
        vlSelfRef.__Vtrigprevexpr___TOP__hold__0 = vlSelfRef.__VprimaryPorts.hold;
        vlSelfRef.__Vtrigprevexpr___TOP__nfault__0 
            = vlSelfRef.__VprimaryPorts.nfault;
        vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_a__0 
            = vlSelfRef.__VprimaryPorts.adc_miso_a;
        vlSelfRef.__Vtrigprevexpr___TOP__adc_miso_b__0 
            = vlSelfRef.__VprimaryPorts.adc_miso_b;
        vlSelfRef.__Vtrigprevexpr___TOP__enc_a__0 = vlSelfRef.__VprimaryPorts.enc_a;
        vlSelfRef.__Vtrigprevexpr___TOP__enc_b__0 = vlSelfRef.__VprimaryPorts.enc_b;
        vlSelfRef.__Vtrigprevexpr___TOP__enc_z__0 = vlSelfRef.__VprimaryPorts.enc_z;
        vlSelfRef.__Vtrigprevexpr___TOP__trip__0 = vlSelfRef.__VprimaryPorts.trip;
        vlSelfRef.__Vtrigprevexpr___TOP__can_rx__0 
            = vlSelfRef.__VprimaryPorts.can_rx;
    }
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vdual_top___024root___dump_triggers__ico(vlSelfRef.__VicoTriggered, "ico"s);
    }
#endif
    __VicoExecute = Vdual_top___024root___trigger_anySet__ico(vlSelfRef.__VicoTriggered);
    if (__VicoExecute) {
        Vdual_top___024root___eval_body__ico(vlSelf);
    }
    return (__VicoExecute);
}

void Vdual_top___024root___eval_triggers_vec__act(Vdual_top___024root* vlSelf);
#ifdef VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___dump_triggers__act(const ::VlUnpacked<::QData/*63:0*/, 1> &triggers, const ::std::string &tag);
#endif  // VL_DEBUG
void Vdual_top___024root___trigger_orInto__act_vec_vec(::VlUnpacked<::QData/*63:0*/, 1> &out, const ::VlUnpacked<::QData/*63:0*/, 1> &in);

bool Vdual_top___024root___eval_act(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_act\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    Vdual_top___024root___eval_triggers_vec__act(vlSelf);
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vdual_top___024root___dump_triggers__act(vlSelfRef.__VactTriggered, "act"s);
    }
#endif
    Vdual_top___024root___trigger_orInto__act_vec_vec(vlSelfRef.__VnbaTriggered, vlSelfRef.__VactTriggered);
    return (0U);
}

bool Vdual_top___024root___eval_inact(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_inact\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vdual_top___024root___trigger_anySet__act(const ::VlUnpacked<::QData/*63:0*/, 1> &in);
void Vdual_top___024root___eval_body__nba(Vdual_top___024root* vlSelf);
void Vdual_top___024root___trigger_clear__act(::VlUnpacked<::QData/*63:0*/, 1> &out);

bool Vdual_top___024root___eval_nba(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_nba\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = Vdual_top___024root___trigger_anySet__act(vlSelfRef.__VnbaTriggered);
    if (__VnbaExecute) {
        Vdual_top___024root___eval_body__nba(vlSelf);
        Vdual_top___024root___trigger_clear__act(vlSelfRef.__VnbaTriggered);
    }
    return (__VnbaExecute);
}

bool Vdual_top___024root___eval_obs(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_obs\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vdual_top___024root___eval_react(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_react\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

void Vdual_top___024root___eval_postponed(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_postponed\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

bool Vdual_top___024root___trigger_anySet__ico(const ::VlUnpacked<::QData/*63:0*/, 2> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___trigger_anySet__ico\n"); );
    // Locals
    ::IData/*31:0*/ n;
    // Body
    n = 0U;
    do {
        if (in[n]) {
            return (1U);
        }
        n = ((::IData)(1U) + n);
    } while ((2U > n));
    return (0U);
}

extern const ::VlWide<24>/*767:0*/ Vdual_top__ConstPool__CONST_0;

void Vdual_top___024root___ico_comb__TOP__0(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___ico_comb__TOP__0\n"); );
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

void Vdual_top___024root___eval_body__ico(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_body__ico\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((((1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        Vdual_top___024root___ico_comb__TOP__0(vlSelf);
    }
    if ((((2ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__1
            vlSelfRef.dual_top__DOT__hold = vlSelfRef.__VprimaryPorts.hold;
        }
    }
    if ((((0x0000000000000100ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__2
            vlSelfRef.dual_top__DOT__trip = vlSelfRef.__VprimaryPorts.trip;
        }
    }
    if ((((4ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__3
            vlSelfRef.dual_top__DOT__nfault = vlSelfRef.__VprimaryPorts.nfault;
        }
    }
    if ((((0x0000000000000200ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__4
            vlSelfRef.dual_top__DOT__can_rx = vlSelfRef.__VprimaryPorts.can_rx;
        }
    }
    if ((((0x0000000000000080ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__5
            vlSelfRef.dual_top__DOT__enc_z = vlSelfRef.__VprimaryPorts.enc_z;
        }
    }
    if ((((0x0000000000000040ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__6
            vlSelfRef.dual_top__DOT__enc_b = vlSelfRef.__VprimaryPorts.enc_b;
        }
    }
    if ((((0x0000000000000020ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__7
            vlSelfRef.dual_top__DOT__enc_a = vlSelfRef.__VprimaryPorts.enc_a;
        }
    }
    if ((((0x0000000000000010ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__8
            vlSelfRef.dual_top__DOT__adc_miso_b = vlSelfRef.__VprimaryPorts.adc_miso_b;
        }
    }
    if ((((8ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__9
            vlSelfRef.dual_top__DOT__adc_miso_a = vlSelfRef.__VprimaryPorts.adc_miso_a;
        }
    }
    if ((((1ULL & vlSelfRef.__VicoTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__10
            vlSelfRef.dual_top__DOT__clk = vlSelfRef.__VprimaryPorts.clk;
        }
    }
    if ((((0x0000000000000100ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__11
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__trip));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__trip) 
                         >> 1U));
        }
    }
    if ((((4ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__12
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nfault 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__nfault));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nfault 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__nfault) 
                         >> 1U));
        }
    }
    if ((((0x0000000000000200ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__13
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_rx 
                = vlSelfRef.dual_top__DOT__can_rx;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_rx 
                = vlSelfRef.dual_top__DOT__can_rx;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_rx 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_rx;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_rx 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_rx;
        }
    }
    if ((((0x0000000000000080ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__14
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_z 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_z));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_z 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_z) 
                         >> 1U));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__z 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_z;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__z 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_z;
        }
    }
    if ((((0x0000000000000040ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__15
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_b 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_b));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_b 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_b) 
                         >> 1U));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__b 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_b;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__b 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_b;
        }
    }
    if ((((0x0000000000000020ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__16
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_a 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__enc_a));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_a 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__enc_a) 
                         >> 1U));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__a 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc_a;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__a 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc_a;
        }
    }
    if ((((0x0000000000000010ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__17
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_b 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__adc_miso_b));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_b 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__adc_miso_b) 
                         >> 1U));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_b 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_b;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_b 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_b;
        }
    }
    if ((((8ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__18
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_a 
                = (1U & (::IData)(vlSelfRef.dual_top__DOT__adc_miso_a));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_a 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__adc_miso_a) 
                         >> 1U));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_a 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_miso_a;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_a 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_miso_a;
        }
    }
    if ((((1ULL & vlSelfRef.__VicoTriggered[0U])
                | (1ULL & vlSelfRef.__VicoTriggered[1U])) != 0ULL)) {
        {
            // Inlined CFunc: _ico_comb__TOP__19
            vlSelfRef.dual_top__DOT__ident__DOT__clk 
                = vlSelfRef.dual_top__DOT__clk;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk 
                = vlSelfRef.dual_top__DOT__clk;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk 
                = vlSelfRef.dual_top__DOT__clk;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk 
                = vlSelfRef.dual_top__DOT__clk;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk 
                = vlSelfRef.dual_top__DOT__clk;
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
        }
    }
}

void Vdual_top___024root___eval_triggers_vec__act(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_triggers_vec__act\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.__VactTriggered[0U] = (::QData)((::IData)(
                                                        ((((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk) 
                                                               & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__clk__0))) 
                                                              << 6U) 
                                                             | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk) 
                                                                  & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clk__0))) 
                                                                 << 5U) 
                                                                | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__clk__0))) 
                                                                   << 4U))) 
                                                            | (((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk) 
                                                                  & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clk__0))) 
                                                                 << 3U) 
                                                                | (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__mul__DOT__clk__0))) 
                                                                   << 2U)) 
                                                               | ((((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ident__DOT__clk__0))) 
                                                                   << 1U) 
                                                                  | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk) 
                                                                     & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__clk__0)))))) 
                                                           << 0x00000018U) 
                                                          | (((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk) 
                                                                  & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__clk__0))) 
                                                                 << 3U) 
                                                                | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clk__0))) 
                                                                   << 2U)) 
                                                               | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clk__0))) 
                                                                   << 1U) 
                                                                  | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk) 
                                                                     & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__clk__0))))) 
                                                              << 0x00000014U) 
                                                             | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0))) 
                                                                   << 3U) 
                                                                  | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__clk__0))) 
                                                                     << 2U)) 
                                                                 | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0))) 
                                                                     << 1U) 
                                                                    | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk) 
                                                                       & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0))))) 
                                                                << 0x00000010U))) 
                                                         | ((((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk) 
                                                                  & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0))) 
                                                                 << 3U) 
                                                                | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__clk__0))) 
                                                                   << 2U)) 
                                                               | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clk__0))) 
                                                                   << 1U) 
                                                                  | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk) 
                                                                     & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__clk__0))))) 
                                                              << 0x0000000cU) 
                                                             | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__clk__0))) 
                                                                   << 3U) 
                                                                  | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clk__0))) 
                                                                     << 2U)) 
                                                                 | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clk__0))) 
                                                                     << 1U) 
                                                                    | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk) 
                                                                       & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__clk__0))))) 
                                                                << 8U)) 
                                                            | (((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk) 
                                                                    & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__clk__0))) 
                                                                   << 3U) 
                                                                  | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__clk__0))) 
                                                                     << 2U)) 
                                                                 | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk) 
                                                                      & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__clk__0))) 
                                                                     << 1U) 
                                                                    | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk) 
                                                                       & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__clk__0))))) 
                                                                << 4U) 
                                                               | (((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk) 
                                                                     & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__clk__0))) 
                                                                    << 3U) 
                                                                   | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk) 
                                                                       & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__clk__0))) 
                                                                      << 2U)) 
                                                                  | ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk) 
                                                                       & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clk__0))) 
                                                                      << 1U) 
                                                                     | ((::IData)(vlSelfRef.dual_top__DOT__clk) 
                                                                        & (~ (::IData)(vlSelfRef.__Vtrigprevexpr___TOP__dual_top__DOT__clk__0))))))))));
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

bool Vdual_top___024root___trigger_anySet__act(const ::VlUnpacked<::QData/*63:0*/, 1> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___trigger_anySet__act\n"); );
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

void Vdual_top___024root___nba_sequent__TOP__2(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__2\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_29;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_29 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_30;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_30 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_31;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_31 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_32;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_32 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_34;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_34 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next_157;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next_157 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next_158;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next_158 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next_158 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next_157 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__lp 
        = ((2U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__lp) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__logic_present));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_34 
        = (0x0000ffffU & (VL_LTS_III(32, 0x0000003cU, 
                                     VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35)))
                           ? (VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35)) 
                              - (::IData)(0x0000003cU))
                           : (VL_GTS_III(32, 0xffffffc4U, 
                                         VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35)))
                               ? ((::IData)(0x0000003cU) 
                                  + VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_35)))
                               : 0U)));
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next_158 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_34;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_32 
        = (0x0000ffffU & (VL_LTS_III(32, 0x0000003cU, 
                                     VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33)))
                           ? (VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33)) 
                              - (::IData)(0x0000003cU))
                           : (VL_GTS_III(32, 0xffffffc4U, 
                                         VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33)))
                               ? ((::IData)(0x0000003cU) 
                                  + VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__x_33)))
                               : 0U)));
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next_157 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_32;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162 = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ov)
                    ? (0x0000000fU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits)))
                    : 0U);
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__heartbeat) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162 = 0U;
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__alive))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162 
                = (0x0000ffffU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet)));
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__alive 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__seen) 
           & (0x00c8U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet)));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166 
            = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad) 
                & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)))
                ? (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad)))
                : 0U);
        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164 = 0U;
            if ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run_req) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok)) 
                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over))) 
                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link))) 
                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense)))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 1U;
            }
        } else {
            if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramp_end)))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164 
                                = (0x0000ffffU & ((::IData)(1U) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping)));
                        }
                    }
                }
            }
            if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run_req)))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 2U;
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 2U;
                }
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast)))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__at_zero) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramp_end))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0U;
                    }
                }
            } else {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0U;
            }
        }
        if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)) 
              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tripped)) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ov))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0U;
        }
        if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)) 
              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_long)) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159 = 0U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramp_end 
        = (0x07d0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__at_zero 
        = ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref))) 
           & (0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__seen = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
    } else {
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clear_fault) 
             & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over = 0U;
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick) {
            if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link = 1U;
                    }
                }
            }
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            } else if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_cmd;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_cmd;
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_cmd;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_cmd;
                } else {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next;
                }
            }
            if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)) 
                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tripped)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ov))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            }
            if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state)) 
                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_long)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__heartbeat) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__seen = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__quiet_162;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ramping_164;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__link_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__alive) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__lp) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_link 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_link;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_sense 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_sense;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_over 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fault_over;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_next_158;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_next_157;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state_159;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tripped 
        = (2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_long 
        = (2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__id_ref;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_29 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ia;
    dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_29)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_29)));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_30 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ib;
    dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_30)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_30)));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_31 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ic;
    dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_31)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__over__x_31)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ov 
        = (((::IData)(dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over) 
            | (::IData)(dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over)) 
           | (::IData)(dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__hits_165;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__bad_166;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_ref;
}

void Vdual_top___024root___nba_sequent__TOP__3(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__3\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over;
    ::CData/*0:0*/ dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_84;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_84 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_85;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_85 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_86;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_86 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_87;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_87 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_89;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_89 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next_349;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next_349 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next_350;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next_350 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next_350 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next_349 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__lp 
        = ((2U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__lp) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__logic_present));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_89 
        = (0x0000ffffU & (VL_LTS_III(32, 0x0000003cU, 
                                     VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90)))
                           ? (VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90)) 
                              - (::IData)(0x0000003cU))
                           : (VL_GTS_III(32, 0xffffffc4U, 
                                         VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90)))
                               ? ((::IData)(0x0000003cU) 
                                  + VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_90)))
                               : 0U)));
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next_350 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_89;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_87 
        = (0x0000ffffU & (VL_LTS_III(32, 0x0000003cU, 
                                     VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88)))
                           ? (VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88)) 
                              - (::IData)(0x0000003cU))
                           : (VL_GTS_III(32, 0xffffffc4U, 
                                         VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88)))
                               ? ((::IData)(0x0000003cU) 
                                  + VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__x_88)))
                               : 0U)));
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next_349 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__toward0__Vfuncout_87;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354 = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ov)
                    ? (0x0000000fU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits)))
                    : 0U);
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__heartbeat) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354 = 0U;
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__alive))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354 
                = (0x0000ffffU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet)));
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__alive 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__seen) 
           & (0x00c8U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet)));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358 
            = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad) 
                & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)))
                ? (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad)))
                : 0U);
        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356 = 0U;
            if ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run_req) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok)) 
                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over))) 
                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link))) 
                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense)))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 1U;
            }
        } else {
            if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramp_end)))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356 
                                = (0x0000ffffU & ((::IData)(1U) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping)));
                        }
                    }
                }
            }
            if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run_req)))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 2U;
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 2U;
                }
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast)))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__at_zero) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramp_end))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0U;
                    }
                }
            } else {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0U;
            }
        }
        if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)) 
              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tripped)) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ov))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0U;
        }
        if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)) 
              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_long)) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351 = 0U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramp_end 
        = (0x07d0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__at_zero 
        = ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref))) 
           & (0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__seen = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
    } else {
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clear_fault) 
             & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over = 0U;
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick) {
            if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link = 1U;
                    }
                }
            }
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            } else if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_cmd;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_cmd;
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_cmd;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_cmd;
                } else {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next;
                }
            }
            if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)) 
                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tripped)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ov))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            }
            if ((((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state)) 
                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_long)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref = 0U;
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__heartbeat) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__seen = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__quiet_354;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ramping_356;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__link_ok 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__alive) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__lp) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_link 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_link;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_sense 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_sense;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_over 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fault_over;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_next_350;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_next_349;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state_351;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tripped 
        = (2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_long 
        = (2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__id_ref;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_84 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ia;
    dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_84)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_84)));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_85 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ib;
    dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_85)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_85)));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_86 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ic;
    dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over 
        = (VL_LTS_III(16, 0x3e0fU, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_86)) 
           | VL_GTS_III(16, 0xc1f1U, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__over__x_86)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ov 
        = (((::IData)(dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_0__over) 
            | (::IData)(dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_1__over)) 
           | (::IData)(dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT____VlemCall_2__over));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__hits_357;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__bad_358;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id_ref 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_ref;
}

void Vdual_top___024root___nba_sequent__TOP__4(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__4\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528 = 0;
    ::CData/*4:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536 = 0;
    ::CData/*6:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 = 0;
    ::SData/*8:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557 = 0;
    ::IData/*20:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558 = 0;
    ::IData/*20:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh_559;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh_559 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte_564;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte_564 = 0;
    ::CData/*7:0*/ __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_657;
    __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_657 = 0;
    ::CData/*5:0*/ __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_658;
    __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_658 = 0;
    ::CData/*0:0*/ __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_659;
    __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_659 = 0;
    ::CData/*7:0*/ __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_660;
    __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_660 = 0;
    ::CData/*5:0*/ __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_661;
    __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_661 = 0;
    ::CData/*0:0*/ __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_662;
    __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_662 = 0;
    // Body
    __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_659 = 0U;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte_564 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh_559 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh;
    __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_662 = 0U;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_we) {
        __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_657 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_wdata;
        __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_658 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_waddr;
        __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_659 = 1U;
    }
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513 
        = ((2U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_rx));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_we) {
        __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_660 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_wdata;
        __Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_661 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_waddr;
        __Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_662 = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_rdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem
        [vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_raddr];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_rd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem
        [(0x0000003fU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i))];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_was 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
                 >> 1U));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte_564 
                                = ((0x000000feU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte) 
                                                   << 1U)) 
                                   | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b));
                        }
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh_559 
                                = ((0x001ffffeU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh 
                                                   << 1U)) 
                                   | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b));
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))) {
                            if ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))) {
                                if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))) {
                                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558 
                                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__use21)
                                            ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next21
                                            : (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next17 
                                               << 4U));
                                }
                            } else {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558 
                                    = (0x001ffffeU 
                                       & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh 
                                          << 1U));
                            }
                        }
                    }
                }
            }
        }
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)))) {
                                    if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec))) {
                                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557 
                                            = (0x000000ffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec) 
                                                  - (::IData)(1U)));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r) {
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_tx)))) {
            if ((0xffU != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557 
                    = (0x000000ffU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec)));
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) {
                                    if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec))) {
                                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556 
                                            = (0x000001ffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec) 
                                                  - (::IData)(1U)));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r) {
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_tx) {
            if ((1U & ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive) 
                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack_r))) 
                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff))))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556 
                    = (0x000001ffU & ((::IData)(8U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec)));
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_done = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_valid = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__error = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sof = 0U;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 
        = ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) 
               & (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) 
              & (0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) 
             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now))) 
            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b))
            ? 0x0000000eU : ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) 
                               & (5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) 
                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast))
                              ? 0x0000001eU : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd)
                                                ? 0U
                                                : (0x000000ffU 
                                                   & ((::IData)(1U) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq))))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 = 1U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 = 0U;
    }
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) 
         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_was))) {
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp)))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd) 
                     | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
                        >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim)))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 = 0U;
                }
            }
        }
        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx) 
                 & (2U < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq)))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 
                    = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
                        < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__late_lim))
                        ? 3U : (0x000000ffU & (((::IData)(1U) 
                                                + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq)) 
                                               - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sjw))));
            }
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp) 
                    | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd) 
                    | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
                       >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim)))
                    ? 3U : (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sjw))));
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending) 
                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start = 1U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 1U;
                        }
                    }
                }
            }
        }
    }
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start = 1U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 = 3U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 
            = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending) 
               & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff)));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__start) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 1U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__error = 1U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_dlc 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now;
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_id 
                                    = (0x000007ffU 
                                       & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh 
                                          >> 9U));
                            }
                        }
                    }
                }
            }
        }
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_done = 1U;
                                }
                                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)))) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_valid = 1U;
                                }
                            }
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0U;
                            } else {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                                    = (0x0000003fU 
                                       & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                            }
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
                        }
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                        if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 9U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                                = (0x0000003fU & ((::IData)(1U) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                        }
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0bU;
                    }
                }
            } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0cU;
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 1U;
                    }
                } else if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0bU;
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                    if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0U;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                            = (0x0000003fU & ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                    }
                } else {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sof = 1U;
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 
                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending) 
                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff)));
                }
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
                    }
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 9U;
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)) 
                                      & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err))))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 8U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
                        }
                    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext)))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526 = 1U;
                    }
                } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b))))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 7U;
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0U;
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 6U;
                }
            } else {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527 
                    = ((4U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))
                        ? 0U : (7U & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))));
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b;
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529 
                        = (0x0000001fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k)));
                    if ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next17;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next21;
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                             != (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sc) 
                                       >> (3U & ((::IData)(3U) 
                                                 - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k))))))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 = 1U;
                        }
                    } else {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                             != (1U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh 
                                       >> 0x14U)))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 = 1U;
                        }
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k) 
                             == ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__use21)
                                  ? 0x18U : 0x14U))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 5U;
                        }
                    }
                }
            }
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next17;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__next21;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b;
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt 
                    = (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same = 1U;
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
            } else {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__new_same;
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 
                    = (5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__new_same));
                if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                        if (((0x0bU >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
                        }
                    }
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)));
                    if (((((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)) 
                          | ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)))) 
                         | ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0dU;
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
                    }
                    if (((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 1U;
                    }
                    if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len_now))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 4U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 3U;
                        }
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536 
                        = (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i)));
                    if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537 
                            = (0x0000007fU & ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i)));
                        if (((0x0000007fU & ((::IData)(1U) 
                                             + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i))) 
                             == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 4U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
                        }
                    }
                }
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0U;
                }
            } else {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sof = 1U;
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sof) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 2U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same = 1U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc17 = 0x0001685bU;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc21 = 0x00102899U;
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0aU;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
    }
    if (__Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_662) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem[__Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_661] 
            = __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rxmem_660;
    }
    if (__Vdly_Set__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_659) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem[__Vdly_Dim0__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_658] 
            = __Vdly_Val__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txmem_657;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh_559;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__k_529;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crcsh_558;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_we = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__error 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__error;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
           ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__late_lim 
        = (0x000000ffU & ((::IData)(2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast)
                                            ? 3U : 4U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r = 0U;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_we = 1U;
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_waddr 
                                    = (0x0000003fU 
                                       & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i));
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_wdata 
                                    = ((0x000000feU 
                                        & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte) 
                                           << 1U)) 
                                       | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b));
                            }
                        }
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len_now;
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__use21 
                                    = (0x10U < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__len_now));
                            }
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack = 1U;
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_tx 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack_r 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_ack;
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                        }
                    }
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                        if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                        }
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
                if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                         == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                }
            }
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
                     == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    if ((1U & (~ ((0x0bU >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n)) 
                                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx))))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                }
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx 
            = (1U & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                      ? ((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                                >> 2U)) || ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                                                    >> 1U))) 
                                            || ((1U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)) 
                                                || (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive))))
                      : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                          ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                              ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
                                     | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err)))
                              : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)) 
                                           | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb_r)))))
                          : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))
                              ? ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing)) 
                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb_r))
                              : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || (1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending) 
                                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff))))))))));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_req) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_id 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_id;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_dlc 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_dlc;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_brs 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_brs;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending = 1U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending = 0U;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__byte_i_537;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rbyte_564;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_i_536;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sc 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray) 
            << 1U) | (1U & VL_REDXOR_4(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__gray)));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last = 0x00000011U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last = 0x0000000cU;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last = 0x00000023U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last = 0x0000001cU;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513 = 3U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_was = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last = 0x23U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last = 0x1cU;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523 = 0x0dU;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526 = 0U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__ack_ext_526;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__q_527;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last_528;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__stuff_now_535;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__crc_err_532;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sjw 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast)
            ? 3U : 4U);
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__late_lim = 6U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sjw = 4U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__e_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_tx 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__wb;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec) 
                 >> 8U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive 
        = ((0x0080U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec)) 
           | (0x80U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd;
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st))) 
         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_was))) {
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp)))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd) 
                     | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
                        >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r = 1U;
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_was 
            = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
                     >> 1U));
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b 
            = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
                     >> 1U));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast)
            ? 0x0000000eU : 0x0000001fU);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec_557;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec_556;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__after_smp_554;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq_521;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing_522;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__n_525;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__st_523;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busoff 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rec 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tec 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive = 0U;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busoff 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__busoff;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rec 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rec;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tec 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tec;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__passive 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__hdr_tx 
        = (0x00000080U | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_id) 
                           << 0x0000000aU) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_brs) 
                                               << 5U) 
                                              | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__passive) 
                                                  << 4U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__p_dlc)))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bt_last));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bd_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__pending = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__early_lim = 0x1fU;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__bit_was = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b = 1U;
    }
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__fast_524;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__smp 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__sp_last));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_513;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__edge_ 
        = ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs) 
               >> 1U)) & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rs_was));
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__new_same 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b) 
            == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__last))
            ? (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__same)))
            : 1U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__mine_differs 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__txing) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__can_tx) 
              != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__dlc_now 
        = ((0x0000000eU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rh 
                           << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__b));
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
}

void Vdual_top___024root___nba_sequent__TOP__5(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__5\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617 = 0;
    ::CData/*4:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625 = 0;
    ::CData/*6:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 = 0;
    ::SData/*8:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646 = 0;
    ::IData/*20:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647 = 0;
    ::IData/*20:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh_648;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh_648 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte_653;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte_653 = 0;
    ::CData/*7:0*/ __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_663;
    __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_663 = 0;
    ::CData/*5:0*/ __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_664;
    __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_664 = 0;
    ::CData/*0:0*/ __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_665;
    __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_665 = 0;
    ::CData/*7:0*/ __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_666;
    __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_666 = 0;
    ::CData/*5:0*/ __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_667;
    __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_667 = 0;
    ::CData/*0:0*/ __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_668;
    __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_668 = 0;
    // Body
    __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_665 = 0U;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte_653 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh_648 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh;
    __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_668 = 0U;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_we) {
        __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_663 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_wdata;
        __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_664 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_waddr;
        __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_665 = 1U;
    }
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602 
        = ((2U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_rx));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_we) {
        __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_666 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_wdata;
        __Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_667 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_waddr;
        __Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_668 = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_rdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem
        [vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_raddr];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_rd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem
        [(0x0000003fU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i))];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_was 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
                 >> 1U));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte_653 
                                = ((0x000000feU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte) 
                                                   << 1U)) 
                                   | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b));
                        }
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh_648 
                                = ((0x001ffffeU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh 
                                                   << 1U)) 
                                   | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b));
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))) {
                            if ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))) {
                                if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))) {
                                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647 
                                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__use21)
                                            ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next21
                                            : (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next17 
                                               << 4U));
                                }
                            } else {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647 
                                    = (0x001ffffeU 
                                       & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh 
                                          << 1U));
                            }
                        }
                    }
                }
            }
        }
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)))) {
                                    if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec))) {
                                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646 
                                            = (0x000000ffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec) 
                                                  - (::IData)(1U)));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r) {
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_tx)))) {
            if ((0xffU != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646 
                    = (0x000000ffU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec)));
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) {
                                    if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec))) {
                                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645 
                                            = (0x000001ffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec) 
                                                  - (::IData)(1U)));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r) {
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_tx) {
            if ((1U & ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive) 
                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack_r))) 
                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff))))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645 
                    = (0x000001ffU & ((::IData)(8U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec)));
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_done = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_valid = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__error = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sof = 0U;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 
        = ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) 
               & (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) 
              & (0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) 
             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now))) 
            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b))
            ? 0x0000000eU : ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) 
                               & (5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) 
                              & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast))
                              ? 0x0000001eU : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd)
                                                ? 0U
                                                : (0x000000ffU 
                                                   & ((::IData)(1U) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq))))));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 = 1U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 = 0U;
    }
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) 
         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_was))) {
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp)))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd) 
                     | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
                        >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim)))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 = 0U;
                }
            }
        }
        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx) 
                 & (2U < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq)))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 
                    = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
                        < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__late_lim))
                        ? 3U : (0x000000ffU & (((::IData)(1U) 
                                                + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq)) 
                                               - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sjw))));
            }
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp) 
                    | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd) 
                    | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
                       >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim)))
                    ? 3U : (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sjw))));
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending) 
                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start = 1U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 1U;
                        }
                    }
                }
            }
        }
    }
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start = 1U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 = 3U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 
            = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending) 
               & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff)));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__start) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 1U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__error = 1U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_dlc 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now;
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_id 
                                    = (0x000007ffU 
                                       & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh 
                                          >> 9U));
                            }
                        }
                    }
                }
            }
        }
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_done = 1U;
                                }
                                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)))) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_valid = 1U;
                                }
                            }
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0U;
                            } else {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                                    = (0x0000003fU 
                                       & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                            }
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
                        }
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                        if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 9U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                                = (0x0000003fU & ((::IData)(1U) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                        }
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0bU;
                    }
                }
            } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0cU;
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 1U;
                    }
                } else if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0bU;
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                    if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0U;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                            = (0x0000003fU & ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                    }
                } else {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sof = 1U;
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 
                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending) 
                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff)));
                }
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
                    }
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 9U;
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)) 
                                      & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err))))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 8U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
                        }
                    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext)))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615 = 1U;
                    }
                } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b))))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 7U;
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0U;
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 6U;
                }
            } else {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616 
                    = ((4U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))
                        ? 0U : (7U & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))));
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b;
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618 
                        = (0x0000001fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k)));
                    if ((4U > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next17;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next21;
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                             != (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sc) 
                                       >> (3U & ((::IData)(3U) 
                                                 - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k))))))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 = 1U;
                        }
                    } else {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                             != (1U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh 
                                       >> 0x14U)))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 = 1U;
                        }
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k) 
                             == ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__use21)
                                  ? 0x18U : 0x14U))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 5U;
                        }
                    }
                }
            }
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next17;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__next21;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b;
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt 
                    = (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same = 1U;
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
            } else {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__new_same;
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 
                    = (5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__new_same));
                if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                        if (((0x0bU >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
                        }
                    }
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)));
                    if (((((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)) 
                          | ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)))) 
                         | ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0dU;
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
                    }
                    if (((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 1U;
                    }
                    if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len_now))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 4U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 3U;
                        }
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625 
                        = (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i)));
                    if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626 
                            = (0x0000007fU & ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i)));
                        if (((0x0000007fU & ((::IData)(1U) 
                                             + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i))) 
                             == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 4U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
                        }
                    }
                }
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0U;
                }
            } else {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sof = 1U;
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sof) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 2U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same = 1U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc17 = 0x0001685bU;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc21 = 0x00102899U;
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0aU;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
    }
    if (__Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_668) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem[__Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_667] 
            = __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rxmem_666;
    }
    if (__Vdly_Set__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_665) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem[__Vdly_Dim0__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_664] 
            = __Vdly_Val__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txmem_663;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh_648;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__k_618;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crcsh_647;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_we = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__error 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__error;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
           ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_cnt) 
              >> 1U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__late_lim 
        = (0x000000ffU & ((::IData)(2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast)
                                            ? 3U : 4U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r = 0U;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                      >> 3U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now)))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_we = 1U;
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_waddr 
                                    = (0x0000003fU 
                                       & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i));
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_wdata 
                                    = ((0x000000feU 
                                        & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte) 
                                           << 1U)) 
                                       | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b));
                            }
                        }
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                            if ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len_now;
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__use21 
                                    = (0x10U < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__len_now));
                            }
                        }
                    }
                }
            }
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack = 1U;
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_tx 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack_r 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_ack;
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                        }
                    }
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                        if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)) 
                             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                        }
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
                if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                         == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                }
            }
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
                     == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                    if ((1U & (~ ((0x0bU >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n)) 
                                  & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx))))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                    }
                }
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e = 1U;
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx 
            = (1U & ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                      ? ((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                                >> 2U)) || ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                                                    >> 1U))) 
                                            || ((1U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)) 
                                                || (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive))))
                      : ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                          ? ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                              ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
                                     | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err)))
                              : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)) 
                                           | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb_r)))))
                          : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))
                              ? ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing)) 
                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb_r))
                              : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)) 
                                 || (1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending) 
                                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff))))))))));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_req) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_id 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_id;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_dlc 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_dlc;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_brs 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_brs;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending = 1U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r) {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st)))) {
                        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) {
                            if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n))) {
                                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending = 0U;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__byte_i_626;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rbyte_653;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_i_625;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sc 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray) 
            << 1U) | (1U & VL_REDXOR_4(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__gray)));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last = 0x00000011U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last = 0x0000000cU;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last = 0x00000023U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last = 0x0000001cU;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602 = 3U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_was = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last = 0x23U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last = 0x1cU;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612 = 0x0dU;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615 = 0U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__ack_ext_615;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__q_616;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last_617;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__stuff_now_624;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__crc_err_621;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sjw 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast)
            ? 3U : 4U);
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__late_lim = 6U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sjw = 4U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__e_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx = 1U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_tx 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__wb;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff 
        = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec) 
                 >> 8U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive 
        = ((0x0080U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec)) 
           | (0x80U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd;
    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_) 
          & (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st))) 
         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_was))) {
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp)) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp)))))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp) 
                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd) 
                     | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
                        >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r = 1U;
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_was 
            = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
                     >> 1U));
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b 
            = (1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
                     >> 1U));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast)
            ? 0x0000000eU : 0x0000001fU);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec_646;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec_645;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__after_smp_643;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq_610;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing_611;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__n_614;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__st_612;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busoff 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rec 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tec 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive = 0U;
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busoff 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__busoff;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rec 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rec;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tec 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tec;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__passive 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__hdr_tx 
        = (0x00000080U | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_id) 
                           << 0x0000000aU) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_brs) 
                                               << 5U) 
                                              | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__passive) 
                                                  << 4U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__p_dlc)))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bt_last));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bd_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__pending = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__early_lim = 0x1fU;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__bit_was = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp_r = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b = 1U;
    }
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
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__fast_613;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__smp 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tq) 
           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__sp_last));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_602;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__edge_ 
        = ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs) 
               >> 1U)) & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rs_was));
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
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__new_same 
        = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b) 
            == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__last))
            ? (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__same)))
            : 1U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__mine_differs 
        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__txing) 
           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__can_tx) 
              != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__dlc_now 
        = ((0x0000000eU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rh 
                           << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__b));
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
}

void Vdual_top___024root___nba_sequent__TOP__6(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__6\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_39;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_39 = 0;
    ::QData/*37:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_42;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_42 = 0;
    ::QData/*37:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_45;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_45 = 0;
    ::IData/*31:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_47;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_47 = 0;
    ::IData/*31:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 = 0;
    ::CData/*4:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 = 0;
    ::QData/*35:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181 = 0;
    ::QData/*35:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182 = 0ULL;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181 = 0ULL;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__last = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mv = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_inc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__pos_then = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__speed = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__d_term = 0ULL;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term = 0ULL;
    } else {
        if ((((1U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase)) 
              & (3U >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) 
             & (0x15U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k)))) {
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182 
                    = (0x0000000fffffffffULL & VL_EXTENDS_QI(36,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__ma)));
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181 = 0ULL;
            } else {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182 
                    = (0x0000000fffffffffULL & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc 
                                                << 1U));
                if (((0x13U >= (0x0000001fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k) 
                                               - (::IData)(1U)))) 
                     && (1U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mb 
                               >> (0x0000001fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k) 
                                                  - (::IData)(1U))))))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181 
                        = (0x0000000fffffffffULL & 
                           ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k))
                             ? (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc 
                                - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc)
                             : (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc 
                                + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc)));
                }
            }
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 
                = (0x0000001fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k)));
        } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase) 
                             >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 = 0U;
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 = 0U;
            }
        }
        if ((1U & (~ (((1U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase)) 
                       & (3U >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) 
                      & (0x15U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k)))))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase)))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 = 0U;
                        if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175 
                                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__hold)
                                    ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__stuck)
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ
                                             : VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_lim))));
                            __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim;
                            __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40 
                                = (0x0000003fffffffffULL 
                                   & (VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term) 
                                      + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__stuck)
                                          ? VL_EXTENDS_QI(38,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ)
                                          : VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_lim)))));
                            __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_39 
                                = (0x0000ffffU & (VL_GTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40, 
                                                             (0x0000003fffffffffULL 
                                                              & VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41))))
                                                   ? (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41)
                                                   : 
                                                  (VL_LTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40, 
                                                              (0x0000003fffffffffULL 
                                                               & (- 
                                                                  VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41)))))
                                                    ? 
                                                   (- (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_41))
                                                    : (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_40))));
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out 
                                = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_39;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175 = 0U;
                            if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode))) {
                                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim;
                                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43 
                                    = (0x0000003fffffffffULL 
                                       & (VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term) 
                                          - VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__d_term)));
                                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_42 
                                    = (0x0000ffffU 
                                       & (VL_GTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43, 
                                                     (0x0000003fffffffffULL 
                                                      & VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44))))
                                           ? (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44)
                                           : (VL_LTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43, 
                                                         (0x0000003fffffffffULL 
                                                          & (- 
                                                             VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44)))))
                                               ? (- (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__l_44))
                                               : (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__x_43))));
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out 
                                    = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_42;
                            } else {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit;
                            }
                        }
                    }
                }
            } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 
                    = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))
                        ? 4U : 3U);
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 = 2U;
            }
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_inc 
                            = (0x0fffffffU & (::IData)(
                                                       (0x0000000fffffffffULL 
                                                        & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod, 8U))));
                    }
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__d_term 
                            = (0x0000000fffffffffULL 
                               & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod, 4U));
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term 
                            = (0x0000000fffffffffULL 
                               & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod, 4U));
                    }
                }
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__tick) {
            if ((0x13U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171 = 0U;
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180 = 0U;
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177 = 1U;
                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved;
                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_47 
                    = (VL_LTS_III(32, 0x0007ffffU, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48)
                        ? 0x0007ffffU : (VL_GTS_III(32, 0xfff80000U, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48)
                                          ? 0x00080000U
                                          : (0x000fffffU 
                                             & __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_48)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mv 
                    = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_47;
                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err_now;
                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_45 
                    = (VL_LTS_III(32, 0x0007ffffU, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46)
                        ? 0x0007ffffU : (VL_GTS_III(32, 0xfff80000U, __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46)
                                          ? 0x00080000U
                                          : (0x000fffffU 
                                             & __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__x_46)));
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err 
                    = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_45;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__pos_then 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__speed 
                    = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved);
            } else {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171 
                    = (0x000000ffU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n)));
            }
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit;
            }
        }
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172 
            = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position 
               + VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__step)));
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__last 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mc_182;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc_181;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position_172;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__n_171;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ_175;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved 
        = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position 
           - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__pos_then);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QI(37,28, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_inc)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__iq_out;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__prod 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__acc;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__k_180;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase_177;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__position 
        = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QQ(37,36, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__p_term)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mb 
        = ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))
            ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err
            : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))
                ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mv
                : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err));
}

void Vdual_top___024root___nba_sequent__TOP__7(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__7\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_94;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_94 = 0;
    ::QData/*37:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_97;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_97 = 0;
    ::QData/*37:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_100;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_100 = 0;
    ::IData/*31:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_102;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_102 = 0;
    ::IData/*31:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 = 0;
    ::CData/*4:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 = 0;
    ::QData/*35:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373 = 0;
    ::QData/*35:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374 = 0ULL;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373 = 0ULL;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__last = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mv = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_inc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__pos_then = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__speed = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__d_term = 0ULL;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term = 0ULL;
    } else {
        if ((((1U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase)) 
              & (3U >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) 
             & (0x15U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k)))) {
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374 
                    = (0x0000000fffffffffULL & VL_EXTENDS_QI(36,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__ma)));
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373 = 0ULL;
            } else {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374 
                    = (0x0000000fffffffffULL & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc 
                                                << 1U));
                if (((0x13U >= (0x0000001fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k) 
                                               - (::IData)(1U)))) 
                     && (1U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mb 
                               >> (0x0000001fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k) 
                                                  - (::IData)(1U))))))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373 
                        = (0x0000000fffffffffULL & 
                           ((0x14U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k))
                             ? (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc 
                                - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc)
                             : (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc 
                                + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc)));
                }
            }
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 
                = (0x0000001fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k)));
        } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase) 
                             >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 = 0U;
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 = 0U;
            }
        }
        if ((1U & (~ (((1U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase)) 
                       & (3U >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) 
                      & (0x15U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k)))))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase)))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 = 0U;
                        if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367 
                                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__hold)
                                    ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__stuck)
                                             ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ
                                             : VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_lim))));
                            __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim;
                            __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95 
                                = (0x0000003fffffffffULL 
                                   & (VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term) 
                                      + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__stuck)
                                          ? VL_EXTENDS_QI(38,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ)
                                          : VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_lim)))));
                            __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_94 
                                = (0x0000ffffU & (VL_GTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95, 
                                                             (0x0000003fffffffffULL 
                                                              & VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96))))
                                                   ? (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96)
                                                   : 
                                                  (VL_LTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95, 
                                                              (0x0000003fffffffffULL 
                                                               & (- 
                                                                  VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96)))))
                                                    ? 
                                                   (- (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_96))
                                                    : (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_95))));
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out 
                                = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_94;
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367 = 0U;
                            if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode))) {
                                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim;
                                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98 
                                    = (0x0000003fffffffffULL 
                                       & (VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term) 
                                          - VL_EXTENDS_QQ(38,36, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__d_term)));
                                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_97 
                                    = (0x0000ffffU 
                                       & (VL_GTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98, 
                                                     (0x0000003fffffffffULL 
                                                      & VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99))))
                                           ? (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99)
                                           : (VL_LTS_IQQ(38, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98, 
                                                         (0x0000003fffffffffULL 
                                                          & (- 
                                                             VL_EXTENDS_QI(38,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99)))))
                                               ? (- (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__l_99))
                                               : (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__x_98))));
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out 
                                    = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__clamp__Vfuncout_97;
                            } else {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit;
                            }
                        }
                    }
                }
            } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 
                    = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))
                        ? 4U : 3U);
            } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 = 2U;
            }
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase) 
                          >> 2U)))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_inc 
                            = (0x0fffffffU & (::IData)(
                                                       (0x0000000fffffffffULL 
                                                        & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod, 8U))));
                    }
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__d_term 
                            = (0x0000000fffffffffULL 
                               & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod, 4U));
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term 
                            = (0x0000000fffffffffULL 
                               & VL_SHIFTRS_QQI(36,36,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod, 4U));
                    }
                }
            }
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__tick) {
            if ((0x13U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363 = 0U;
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372 = 0U;
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369 = 1U;
                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved;
                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_102 
                    = (VL_LTS_III(32, 0x0007ffffU, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103)
                        ? 0x0007ffffU : (VL_GTS_III(32, 0xfff80000U, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103)
                                          ? 0x00080000U
                                          : (0x000fffffU 
                                             & __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_103)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mv 
                    = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_102;
                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err_now;
                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_100 
                    = (VL_LTS_III(32, 0x0007ffffU, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101)
                        ? 0x0007ffffU : (VL_GTS_III(32, 0xfff80000U, __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101)
                                          ? 0x00080000U
                                          : (0x000fffffU 
                                             & __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__x_101)));
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err 
                    = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sat20__Vfuncout_100;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__pos_then 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__speed 
                    = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved);
            } else {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363 
                    = (0x000000ffU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n)));
            }
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit;
            }
        }
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364 
            = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position 
               + VL_EXTENDS_II(32,14, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__step)));
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__last 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mc_374;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc_373;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position_364;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__n_363;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ_367;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved 
        = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position 
           - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__pos_then);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QI(37,28, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_inc)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__iq_out;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__position;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__prod 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__acc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__k_372;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase_369;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__position 
        = (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__speed 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now 
        = (0x0000001fffffffffULL & (VL_EXTENDS_QI(37,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__integ) 
                                    + VL_EXTENDS_QQ(37,36, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__p_term)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mb 
        = ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))
            ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err
            : ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))
                ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mv
                : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err));
}

void Vdual_top___024root___nba_sequent__TOP__10(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__10\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d_18;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d_18 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d_18 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d_18 
        = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vdid = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vqiq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_then = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_c = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_a = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_b = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24 = 1U;
        } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24 
                = ((0x3aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag))
                    ? 0U : (0x000000ffU & ((::IData)(1U) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag))));
        }
        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sum_off)
                    ? (0x000000ffU & ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run))
                                       ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run)
                                       : ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run))))
                    : 0U);
        }
        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 
                = (0x0000000fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse) 
                                  - (::IData)(1U)));
        }
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted)))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45 = 1U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 = 8U;
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_then 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic_read;
        } else if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 
                = (0x0000000fU & ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                           ? ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                           : 0U))));
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 
                = (0x0000000fU & ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       ? ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                       : 7U) : ((1U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                                                 ? 6U
                                                 : 5U)));
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 
                = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))
                    ? 4U : (0x0000000fU & ((::IData)(1U) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))));
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31 
                = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep)));
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) 
                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake)))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48 
                    = (0x0000003fU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking)));
                if ((0x17U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47 = 1U;
                }
            }
        } else {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47 = 0U;
        }
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep) 
                          >> 3U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep) 
                              >> 2U)))) {
                    if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                        if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff 
                                = (VL_LTS_IQQ(34, 0x0000000000007fffULL, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w)
                                    ? 0x00007fffU : 
                                   (VL_GTS_IQQ(34, 0x00000003ffff8000ULL, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w)
                                     ? 0x00008000U : 
                                    (0x0000ffffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w))));
                        }
                    }
                }
                if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                    if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p);
                        }
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep) 
                                  >> 1U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vdid 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p);
                        }
                        if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vqiq 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p);
                        }
                    }
                }
            }
            if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep) 
                              >> 2U)))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep) 
                                  >> 1U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt 
                                = (0x0000ffffU & (::IData)(
                                                           (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p 
                                                            >> 0x0fU)));
                        }
                    }
                }
            }
        }
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped = 1U;
        }
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault) 
             & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state)))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46 = 8U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped = 0U;
        }
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run)) 
                      | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake)))))) {
            if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count) 
                     == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount))) {
                    if ((0x27U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_c 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2)) 
                                              >> 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_a 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0)) 
                                              >> 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_b 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1)) 
                                              >> 1U));
                    }
                }
            }
        }
        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run)) 
                   | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake))))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count;
        } else if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed)) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count) 
                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount))) {
                if ((0x27U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn)));
                    if ((8U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2)));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0)));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1)));
                    }
                }
            }
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count) 
                 != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zcount))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 = 1U;
            } else if ((0x27U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52 = 1U;
            }
        }
    }
    if ((1U & ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst) 
                 | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run))) 
                | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake))) 
               | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed))))) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39 = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39 
            = (0x0000ffffU & (VL_LTS_III(17, 0x00000635U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__gap)
                               ? ((::IData)(0x0635U) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced))
                               : (VL_GTS_III(17, 0x0001f9cbU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__gap)
                                   ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced) 
                                      - (::IData)(0x0635U))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked))));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sense_bad 
        = (0x10U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turned 
        = (0x0007ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rel) 
                          * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pairs)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic 
        = (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum)
            ? 0x00007fffU : (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__go 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf1;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample_late) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_s 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle;
    }
    if ((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst) 
               | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run))))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut = 0x8000U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut 
            = (VL_LTS_III(18, 0x00008000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n)
                ? 0x00008000U : (VL_GTS_III(18, 0U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n)
                                  ? 0U : (0x0000ffffU 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n)));
    }
    if ((1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst) 
                | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run))) 
               | (0U == (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux) 
                                        >> 8U)))))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw 
            = (VL_LTS_III(18, 0U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n)
                ? 0U : (0x0000ffffU & (VL_LTS_III(18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n, 
                                                  (0x0003ffffU 
                                                   & (- 
                                                      VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_max)))))
                                        ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_max))
                                        : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n)));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn 
            = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle) 
                              - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_then)));
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_then 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__done_d_18;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__booted_45;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse_46;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced_39;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__waking_48;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__off_run_25;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mstep_31;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_c_56;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_a_54;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zsum_b_55;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zn_53;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed_52;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sum_off 
        = (VL_LTS_III(18, 0x000003e1U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__left_over) 
           | VL_GTS_III(18, 0x0003fc1fU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__left_over));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip_reset 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pulse));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__sense_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sense_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nfault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample_late 
        = (0x3aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut16 
        = (0x0000ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cut 
                          >> 0x0000000fU));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__p_loop 
        = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vdid 
           + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vqiq);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fast 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__brake 
        = (VL_LTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn))
            ? 0xf83eU : (0x07c2U & (- (::IData)(VL_GTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn))))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lag_24;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__fast 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fast;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake_47;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_step 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_then))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle 
        = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_force)
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_angle)
                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__dir)
                               ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__electrical))
                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__electrical))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_back 
        = (0x01ffffffU & VL_MULS_III(25, (::IData)(0x0000001bU), 
                                     (0x01ffffffU & 
                                      VL_EXTENDS_II(25,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_step))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__electrical 
        = (0x0000fff8U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turned 
                          << 3U));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__angle;
}

void Vdual_top___024root___nba_sequent__TOP__11(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__11\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d_210;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d_210 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237 = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247 = 0;
    ::IData/*16:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d_210 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d_210 
        = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d) 
                  << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vdid = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vqiq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_then = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_c = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_a = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_b = 0x8000U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216 = 1U;
        } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216 
                = ((0x3aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag))
                    ? 0U : (0x000000ffU & ((::IData)(1U) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag))));
        }
        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sum_off)
                    ? (0x000000ffU & ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run))
                                       ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run)
                                       : ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run))))
                    : 0U);
        }
        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 
                = (0x0000000fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse) 
                                  - (::IData)(1U)));
        }
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted)))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237 = 1U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 = 8U;
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 = 1U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_then 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic_read;
        } else if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 
                = (0x0000000fU & ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                           ? ((::IData)(1U) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                           : 0U))));
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 
                = (0x0000000fU & ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                   ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       ? ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                       : 7U) : ((1U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                                                 ? 6U
                                                 : 5U)));
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 
                = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))
                    ? 4U : (0x0000000fU & ((::IData)(1U) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))));
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223 
                = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep)));
        }
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) 
                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake)))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240 
                    = (0x0000003fU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking)));
                if ((0x17U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239 = 1U;
                }
            }
        } else {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239 = 0U;
        }
        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep) 
                          >> 3U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep) 
                              >> 2U)))) {
                    if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                        if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff 
                                = (VL_LTS_IQQ(34, 0x0000000000007fffULL, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w)
                                    ? 0x00007fffU : 
                                   (VL_GTS_IQQ(34, 0x00000003ffff8000ULL, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w)
                                     ? 0x00008000U : 
                                    (0x0000ffffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w))));
                        }
                    }
                }
                if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                    if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p);
                        }
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep) 
                                  >> 1U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vdid 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p);
                        }
                        if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vqiq 
                                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p);
                        }
                    }
                }
            }
            if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep) 
                              >> 2U)))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep) 
                                  >> 1U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt 
                                = (0x0000ffffU & (::IData)(
                                                           (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p 
                                                            >> 0x0fU)));
                        }
                    }
                }
            }
        }
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2) 
             & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped = 1U;
        }
        if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault) 
             & (0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state)))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238 = 8U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped = 0U;
        }
        if ((1U & (~ ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run)) 
                      | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake)))))) {
            if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed)) 
                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done))) {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count) 
                     == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount))) {
                    if ((0x27U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_c 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2)) 
                                              >> 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_a 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0)) 
                                              >> 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_b 
                            = (0x0000ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1)) 
                                              >> 1U));
                    }
                }
            }
        }
        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run)) 
                   | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake))))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247 = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count;
        } else if (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed)) 
                    & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done))) {
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count) 
                 == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount))) {
                if ((0x27U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245 
                        = (0x0000003fU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn)));
                    if ((8U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2)));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0)));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247 
                            = (0x0001ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1)));
                    }
                }
            }
            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count) 
                 != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zcount))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 = 1U;
            } else if ((0x27U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244 = 1U;
            }
        }
    }
    if ((1U & ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst) 
                 | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run))) 
                | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake))) 
               | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed))))) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231 = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231 
            = (0x0000ffffU & (VL_LTS_III(17, 0x00000635U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__gap)
                               ? ((::IData)(0x0635U) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced))
                               : (VL_GTS_III(17, 0x0001f9cbU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__gap)
                                   ? ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced) 
                                      - (::IData)(0x0635U))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked))));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sense_bad 
        = (0x10U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turned 
        = (0x0007ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rel) 
                          * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pairs)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic 
        = (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum)
            ? 0x00007fffU : (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum)
                              ? 0x00008000U : (0x0000ffffU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__go 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf1;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample_late) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_s 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle;
    }
    if ((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst) 
               | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run))))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut = 0x8000U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut 
            = (VL_LTS_III(18, 0x00008000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n)
                ? 0x00008000U : (VL_GTS_III(18, 0U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n)
                                  ? 0U : (0x0000ffffU 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n)));
    }
    if ((1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst) 
                | (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run))) 
               | (0U == (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux) 
                                        >> 8U)))))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw = 0U;
    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw 
            = (VL_LTS_III(18, 0U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n)
                ? 0U : (0x0000ffffU & (VL_LTS_III(18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n, 
                                                  (0x0003ffffU 
                                                   & (- 
                                                      VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_max)))))
                                        ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_max))
                                        : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n)));
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn 
            = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle) 
                              - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_then)));
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_then 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__done_d_210;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__booted_237;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse_238;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced_231;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__waking_240;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__off_run_217;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mstep_223;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_c_248;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_a_246;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zsum_b_247;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zn_245;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed_244;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sum_off 
        = (VL_LTS_III(18, 0x000003e1U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__left_over) 
           | VL_GTS_III(18, 0x0003fc1fU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__left_over));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip_reset 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pulse));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__sense_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sense_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ic 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nfault;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample_late 
        = (0x3aU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut16 
        = (0x0000ffffU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cut 
                          >> 0x0000000fU));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__p_loop 
        = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vdid 
           + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vqiq);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fast 
        = (0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__brake 
        = (VL_LTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn))
            ? 0xf83eU : (0x07c2U & (- (::IData)(VL_GTS_III(16, 0U, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lag_216;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__fast 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fast;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake_239;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_step 
        = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last)) 
                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_then))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle 
        = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_force)
                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_angle)
                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__dir)
                               ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__electrical))
                               : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__electrical))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_back 
        = (0x01ffffffU & VL_MULS_III(25, (::IData)(0x0000001bU), 
                                     (0x01ffffffU & 
                                      VL_EXTENDS_II(25,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_step))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__electrical 
        = (0x0000fff8U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turned 
                          << 3U));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__angle 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__angle;
}

void Vdual_top___024root___nba_sequent__TOP__18(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__18\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::QData/*47:0*/ __Vdly__dual_top__DOT__ident__DOT__num_402;
    __Vdly__dual_top__DOT__ident__DOT__num_402 = 0;
    ::QData/*47:0*/ __Vdly__dual_top__DOT__ident__DOT__quo_404;
    __Vdly__dual_top__DOT__ident__DOT__quo_404 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ident__DOT__bit_n_405;
    __Vdly__dual_top__DOT__ident__DOT__bit_n_405 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__div_busy_406;
    __Vdly__dual_top__DOT__ident__DOT__div_busy_406 = 0;
    ::CData/*6:0*/ __Vdly__dual_top__DOT__ident__DOT__slot_407;
    __Vdly__dual_top__DOT__ident__DOT__slot_407 = 0;
    ::IData/*21:0*/ __Vdly__dual_top__DOT__ident__DOT__acc_417;
    __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ident__DOT__blk_418;
    __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ident__DOT__blocks_421;
    __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__settled_423;
    __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0;
    ::CData/*4:0*/ __Vdly__dual_top__DOT__ident__DOT__st_424;
    __Vdly__dual_top__DOT__ident__DOT__st_424 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__active_425;
    __Vdly__dual_top__DOT__ident__DOT__active_425 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__angle_f_428;
    __Vdly__dual_top__DOT__ident__DOT__angle_f_428 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__vd_set_429;
    __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__waiting_445;
    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ident__DOT__rep_446;
    __Vdly__dual_top__DOT__ident__DOT__rep_446 = 0;
    ::QData/*43:0*/ __Vdly__dual_top__DOT__ident__DOT__area_acc_449;
    __Vdly__dual_top__DOT__ident__DOT__area_acc_449 = 0;
    ::IData/*19:0*/ __Vdly__dual_top__DOT__ident__DOT__di_acc_450;
    __Vdly__dual_top__DOT__ident__DOT__di_acc_450 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__n_457;
    __Vdly__dual_top__DOT__ident__DOT__n_457 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__late_458;
    __Vdly__dual_top__DOT__ident__DOT__late_458 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__n_stop_459;
    __Vdly__dual_top__DOT__ident__DOT__n_stop_459 = 0;
    ::QData/*47:0*/ __Vdly__dual_top__DOT__ident__DOT__ki_w_461;
    __Vdly__dual_top__DOT__ident__DOT__ki_w_461 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ident__DOT__gstep_462;
    __Vdly__dual_top__DOT__ident__DOT__gstep_462 = 0;
    ::QData/*47:0*/ __Vdly__dual_top__DOT__ident__DOT__kp_w_464;
    __Vdly__dual_top__DOT__ident__DOT__kp_w_464 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ident__DOT__slower_465;
    __Vdly__dual_top__DOT__ident__DOT__slower_465 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__wait_n_466;
    __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = 0;
    ::SData/*15:0*/ __Vdly__dual_top__DOT__ident__DOT__vq_f_468;
    __Vdly__dual_top__DOT__ident__DOT__vq_f_468 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__got_a_469;
    __Vdly__dual_top__DOT__ident__DOT__got_a_469 = 0;
    // Body
    __Vdly__dual_top__DOT__ident__DOT__slot_407 = vlSelfRef.dual_top__DOT__ident__DOT__slot;
    __Vdly__dual_top__DOT__ident__DOT__area_acc_449 
        = vlSelfRef.dual_top__DOT__ident__DOT__area_acc;
    __Vdly__dual_top__DOT__ident__DOT__rep_446 = vlSelfRef.dual_top__DOT__ident__DOT__rep;
    __Vdly__dual_top__DOT__ident__DOT__di_acc_450 = vlSelfRef.dual_top__DOT__ident__DOT__di_acc;
    __Vdly__dual_top__DOT__ident__DOT__slower_465 = vlSelfRef.dual_top__DOT__ident__DOT__slower;
    __Vdly__dual_top__DOT__ident__DOT__kp_w_464 = vlSelfRef.dual_top__DOT__ident__DOT__kp_w;
    __Vdly__dual_top__DOT__ident__DOT__angle_f_428 
        = vlSelfRef.dual_top__DOT__ident__DOT__angle_f;
    __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = vlSelfRef.dual_top__DOT__ident__DOT__wait_n;
    __Vdly__dual_top__DOT__ident__DOT__late_458 = vlSelfRef.dual_top__DOT__ident__DOT__late;
    __Vdly__dual_top__DOT__ident__DOT__n_stop_459 = vlSelfRef.dual_top__DOT__ident__DOT__n_stop;
    __Vdly__dual_top__DOT__ident__DOT__n_457 = vlSelfRef.dual_top__DOT__ident__DOT__n;
    __Vdly__dual_top__DOT__ident__DOT__active_425 = vlSelfRef.dual_top__DOT__ident__DOT__active;
    __Vdly__dual_top__DOT__ident__DOT__vq_f_468 = vlSelfRef.dual_top__DOT__ident__DOT__vq_f;
    __Vdly__dual_top__DOT__ident__DOT__got_a_469 = vlSelfRef.dual_top__DOT__ident__DOT__got_a;
    __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
    __Vdly__dual_top__DOT__ident__DOT__bit_n_405 = vlSelfRef.dual_top__DOT__ident__DOT__bit_n;
    __Vdly__dual_top__DOT__ident__DOT__div_busy_406 
        = vlSelfRef.dual_top__DOT__ident__DOT__div_busy;
    __Vdly__dual_top__DOT__ident__DOT__gstep_462 = vlSelfRef.dual_top__DOT__ident__DOT__gstep;
    __Vdly__dual_top__DOT__ident__DOT__ki_w_461 = vlSelfRef.dual_top__DOT__ident__DOT__ki_w;
    __Vdly__dual_top__DOT__ident__DOT__blk_418 = vlSelfRef.dual_top__DOT__ident__DOT__blk;
    __Vdly__dual_top__DOT__ident__DOT__acc_417 = vlSelfRef.dual_top__DOT__ident__DOT__acc;
    __Vdly__dual_top__DOT__ident__DOT__blocks_421 = vlSelfRef.dual_top__DOT__ident__DOT__blocks;
    __Vdly__dual_top__DOT__ident__DOT__settled_423 
        = vlSelfRef.dual_top__DOT__ident__DOT__settled;
    __Vdly__dual_top__DOT__ident__DOT__waiting_445 
        = vlSelfRef.dual_top__DOT__ident__DOT__waiting;
    __Vdly__dual_top__DOT__ident__DOT__st_424 = vlSelfRef.dual_top__DOT__ident__DOT__st;
    __Vdly__dual_top__DOT__ident__DOT__num_402 = vlSelfRef.dual_top__DOT__ident__DOT__num;
    __Vdly__dual_top__DOT__ident__DOT__quo_404 = vlSelfRef.dual_top__DOT__ident__DOT__quo;
    if (vlSelfRef.dual_top__DOT__ident__DOT__div_go) {
        __Vdly__dual_top__DOT__ident__DOT__bit_n_405 = 0x30U;
        __Vdly__dual_top__DOT__ident__DOT__div_busy_406 = 1U;
        __Vdly__dual_top__DOT__ident__DOT__num_402 
            = vlSelfRef.dual_top__DOT__ident__DOT__num_in;
        __Vdly__dual_top__DOT__ident__DOT__quo_404 = 0ULL;
        vlSelfRef.dual_top__DOT__ident__DOT__rem = 0ULL;
    } else if (vlSelfRef.dual_top__DOT__ident__DOT__div_busy) {
        __Vdly__dual_top__DOT__ident__DOT__bit_n_405 
            = (0x0000003fU & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__bit_n) 
                              - (::IData)(1U)));
        if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__bit_n))) {
            __Vdly__dual_top__DOT__ident__DOT__div_busy_406 = 0U;
        }
        __Vdly__dual_top__DOT__ident__DOT__num_402 
            = (0x0000fffffffffffeULL & (vlSelfRef.dual_top__DOT__ident__DOT__num 
                                        << 1U));
        if ((vlSelfRef.dual_top__DOT__ident__DOT__rem_next 
             >= (::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__den)))) {
            __Vdly__dual_top__DOT__ident__DOT__quo_404 
                = (1ULL | (0x0000fffffffffffeULL & 
                           (vlSelfRef.dual_top__DOT__ident__DOT__quo 
                            << 1U)));
            vlSelfRef.dual_top__DOT__ident__DOT__rem 
                = (0x0001ffffffffffffULL & (vlSelfRef.dual_top__DOT__ident__DOT__rem_next 
                                            - (::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__den))));
        } else {
            __Vdly__dual_top__DOT__ident__DOT__quo_404 
                = (0x0000fffffffffffeULL & (vlSelfRef.dual_top__DOT__ident__DOT__quo 
                                            << 1U));
            vlSelfRef.dual_top__DOT__ident__DOT__rem 
                = (0x0001ffffffffffffULL & vlSelfRef.dual_top__DOT__ident__DOT__rem_next);
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__fresh) {
        __Vdly__dual_top__DOT__ident__DOT__settled_423 
            = (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__calm));
        if (((((2U <= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blocks)) 
               & VL_LTES_III(17, vlSelfRef.dual_top__DOT__ident__DOT__drift, 
                             (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tol))))) 
              & VL_GTES_III(17, vlSelfRef.dual_top__DOT__ident__DOT__drift, 
                            (0x0001ffffU & (- VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tol)))))) 
             & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__still))) {
            if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__calm))) {
                vlSelfRef.dual_top__DOT__ident__DOT__calm 
                    = (3U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__calm)));
            }
        } else {
            vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__load_m = 0U;
    vlSelfRef.dual_top__DOT__ident__DOT__load = 0U;
    vlSelfRef.dual_top__DOT__ident__DOT__load_f = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                            __Vdly__dual_top__DOT__ident__DOT__area_acc_449 = 0ULL;
                            __Vdly__dual_top__DOT__ident__DOT__rep_446 = 0U;
                            __Vdly__dual_top__DOT__ident__DOT__di_acc_450 = 0U;
                        }
                    }
                }
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x11U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                                if (
                                                    (1U 
                                                     & (~ 
                                                        ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__late) 
                                                         & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n) 
                                                            >= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n_stop)))))) {
                                                    if (
                                                        ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__late)) 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__settled))) {
                                                        __Vdly__dual_top__DOT__ident__DOT__late_458 = 1U;
                                                        __Vdly__dual_top__DOT__ident__DOT__n_stop_459 
                                                            = 
                                                            (0x0000fffeU 
                                                             & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n) 
                                                                << 1U));
                                                    }
                                                    __Vdly__dual_top__DOT__ident__DOT__n_457 
                                                        = 
                                                        (0x0000ffffU 
                                                         & ((::IData)(1U) 
                                                            + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n)));
                                                    vlSelfRef.dual_top__DOT__ident__DOT__sum 
                                                        = 
                                                        (0x000000ffffffffffULL 
                                                         & (vlSelfRef.dual_top__DOT__ident__DOT__sum 
                                                            + 
                                                            VL_EXTENDS_QI(40,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id))));
                                                }
                                            } else if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                                __Vdly__dual_top__DOT__ident__DOT__late_458 = 0U;
                                                __Vdly__dual_top__DOT__ident__DOT__n_457 = 0U;
                                                vlSelfRef.dual_top__DOT__ident__DOT__sum = 0ULL;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    __Vdly__dual_top__DOT__ident__DOT__area_acc_449 
                        = (0x00000fffffffffffULL & 
                           (vlSelfRef.dual_top__DOT__ident__DOT__area_acc 
                            + VL_EXTENDS_QQ(44,40, vlSelfRef.dual_top__DOT__ident__DOT__area)));
                    __Vdly__dual_top__DOT__ident__DOT__rep_446 
                        = (7U & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rep)));
                    __Vdly__dual_top__DOT__ident__DOT__di_acc_450 
                        = (0x000fffffU & (vlSelfRef.dual_top__DOT__ident__DOT__di_acc 
                                          + VL_EXTENDS_II(20,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__di))));
                }
            }
            if ((1U & (~ ((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                           | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                       | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                    if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                        if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                            if ((5U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                                __Vdly__dual_top__DOT__ident__DOT__slower_465 = 0U;
                                                __Vdly__dual_top__DOT__ident__DOT__kp_w_464 
                                                    = 
                                                    (0x0000ffffffffffffULL 
                                                     & VL_SHIFTRS_QQI(48,48,32, 
                                                                      (0x0000ffffffffffffULL 
                                                                       & VL_EXTENDS_QQ(48,42, vlSelfRef.dual_top__DOT__ident__DOT__mu)), 8U));
                                            }
                                        }
                                    }
                                } else if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if (((0x0000000000007fffULL 
                                          < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                         | (0x0000000000007fffULL 
                                            < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))) {
                                        __Vdly__dual_top__DOT__ident__DOT__slower_465 
                                            = (7U & 
                                               ((::IData)(1U) 
                                                + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slower)));
                                        __Vdly__dual_top__DOT__ident__DOT__kp_w_464 
                                            = (vlSelfRef.dual_top__DOT__ident__DOT__kp_w 
                                               >> 1U);
                                    }
                                }
                                if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((1U & (~ 
                                                   ((0x0000000000007fffULL 
                                                     < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                                    | (0x0000000000007fffULL 
                                                       < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                            __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = 0U;
                                        }
                                    } else if ((9U 
                                                == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            __Vdly__dual_top__DOT__ident__DOT__wait_n_466 
                                                = (0x0000ffffU 
                                                   & ((::IData)(1U) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n)));
                                            if ((0x0190U 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = 0U;
                                            }
                                        }
                                    } else if ((0x0aU 
                                                == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            __Vdly__dual_top__DOT__ident__DOT__wait_n_466 
                                                = (0x0000ffffU 
                                                   & ((::IData)(1U) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n)));
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = 0U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__gstep_462 = 0U;
                                    __Vdly__dual_top__DOT__ident__DOT__ki_w_461 
                                        = vlSelfRef.dual_top__DOT__ident__DOT__quo;
                                }
                            }
                        } else if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                __Vdly__dual_top__DOT__ident__DOT__gstep_462 
                                    = (7U & ((::IData)(1U) 
                                             + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep)));
                                if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                    if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                        __Vdly__dual_top__DOT__ident__DOT__ki_w_461 
                                            = (0x0000ffffffffffffULL 
                                               & VL_SHIFTRS_QQI(48,48,32, 
                                                                (0x0000ffffffffffffULL 
                                                                 & VL_EXTENDS_QQ(48,42, vlSelfRef.dual_top__DOT__ident__DOT__mu)), 8U));
                                    }
                                }
                            } else if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if (((0x0000000000007fffULL 
                                      < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                     | (0x0000000000007fffULL 
                                        < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))) {
                                    __Vdly__dual_top__DOT__ident__DOT__ki_w_461 
                                        = (vlSelfRef.dual_top__DOT__ident__DOT__ki_w 
                                           >> 1U);
                                }
                            }
                        }
                    }
                } else if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        __Vdly__dual_top__DOT__ident__DOT__wait_n_466 = 0U;
                    } else if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            __Vdly__dual_top__DOT__ident__DOT__wait_n_466 
                                = (0x0000ffffU & ((::IData)(1U) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n)));
                        }
                    }
                }
                if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                    | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                   | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                  | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                 | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                    if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            __Vdly__dual_top__DOT__ident__DOT__vq_f_468 
                                = vlSelfRef.dual_top__DOT__ident__DOT__vb;
                            __Vdly__dual_top__DOT__ident__DOT__got_a_469 = 0U;
                        } else if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                __Vdly__dual_top__DOT__ident__DOT__vq_f_468 
                                    = (0x0000ffffU 
                                       & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f) 
                                          + VL_SHIFTRS_III(16,16,32, 
                                                           (0x0000ffffU 
                                                            & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq) 
                                                               - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f))), 6U)));
                                if (((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a))) 
                                      & (0x0190U <= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) 
                                     & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                                   (0x0000ffffU 
                                                    & ((::IData)(0x0666U) 
                                                       + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb)))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__got_a_469 = 1U;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        __Vdly__dual_top__DOT__ident__DOT__slot_407 
            = (0x0000007fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)));
        __Vdly__dual_top__DOT__ident__DOT__blk_418 
            = ((0x1fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))
                ? 0U : (0x0000003fU & ((::IData)(1U) 
                                       + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))));
    }
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                                __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                            }
                        }
                    } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                    + 
                                                    VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                    if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                        - 
                                                        VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                        __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                                    }
                                }
                            }
                        }
                    } else if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                 (0x0000ffffU 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                     - 
                                                     VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                     | VL_GTES_III(32, 4U, 
                                                   VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                                }
                            }
                        }
                    } else if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                            }
                        }
                    } else if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rep))) {
                        __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                    }
                } else if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__blk_418 = 0U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        __Vdly__dual_top__DOT__ident__DOT__acc_417 
            = ((0x1fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))
                ? 0U : (0x003fffffU & (vlSelfRef.dual_top__DOT__ident__DOT__acc 
                                       + VL_EXTENDS_II(22,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id)))));
    }
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                                __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                            }
                        }
                    } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                    + 
                                                    VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                    if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                        - 
                                                        VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                        __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                                    }
                                }
                            }
                        }
                    } else if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                 (0x0000ffffU 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                     - 
                                                     VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                     | VL_GTES_III(32, 4U, 
                                                   VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                                }
                            }
                        }
                    } else if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                            }
                        }
                    } else if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rep))) {
                        __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                    }
                } else if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__acc_417 = 0U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        if ((0x1fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))) {
            if ((0xffU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blocks))) {
                __Vdly__dual_top__DOT__ident__DOT__blocks_421 
                    = (0x000000ffU & ((::IData)(1U) 
                                      + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blocks)));
            }
        }
    }
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                                __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                            }
                        }
                    } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                    + 
                                                    VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                    if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                        - 
                                                        VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                        __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                        __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                        vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                                    }
                                }
                            }
                        }
                    } else if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                 (0x0000ffffU 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                     - 
                                                     VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                     | VL_GTES_III(32, 4U, 
                                                   VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                    __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                    vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                                }
                            }
                        }
                    } else if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                            }
                        }
                    } else if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                    __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                    vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                                }
                            }
                        }
                    }
                    if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x11U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((1U 
                                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                                if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                                    vlSelfRef.dual_top__DOT__ident__DOT__i1 
                                                        = vlSelfRef.dual_top__DOT__ident__DOT__avg;
                                                }
                                            }
                                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                                if (
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__late) 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n) 
                                                        >= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n_stop)))) {
                                                    vlSelfRef.dual_top__DOT__ident__DOT__i2 
                                                        = vlSelfRef.dual_top__DOT__ident__DOT__avg;
                                                }
                                            }
                                        }
                                    }
                                }
                                if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                        if ((1U & (~ 
                                                   (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)) 
                                                    | VL_GTS_III(16, 0x0040U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test)))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__num_in 
                                                = ((::QData)((::IData)(
                                                                       (0x0000ffffU 
                                                                        & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb) 
                                                                           - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va))))) 
                                                   << 9U);
                                            vlSelfRef.dual_top__DOT__ident__DOT__den 
                                                = (0x00003fffU 
                                                   & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                      >> 2U));
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                            vlSelfRef.dual_top__DOT__ident__DOT__sh_acc = 0U;
                            vlSelfRef.dual_top__DOT__ident__DOT__sh_q = 0U;
                        }
                    }
                } else if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                    if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                               & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__sh_q 
                                            = ((0x0000000000000fffULL 
                                                < vlSelfRef.dual_top__DOT__ident__DOT__quo)
                                                ? 0x00000fffU
                                                : (0x00ffffffU 
                                                   & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__quo)));
                                    }
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rep))) {
                        __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                        __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__sh_acc 
                            = vlSelfRef.dual_top__DOT__ident__DOT__sh_next;
                    }
                } else if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__blocks_421 = 0U;
                                                __Vdly__dual_top__DOT__ident__DOT__settled_423 = 0U;
                                                vlSelfRef.dual_top__DOT__ident__DOT__calm = 0U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            if ((1U & (~ (VL_GTES_III(32, 0U, 
                                                      VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ident__DOT__di_acc)) 
                                          | VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)))))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__num_in 
                                    = ((::QData)((::IData)(
                                                           (0x0000ffffU 
                                                            & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb) 
                                                               - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va))))) 
                                       << 0x0000000fU);
                                vlSelfRef.dual_top__DOT__ident__DOT__den 
                                    = vlSelfRef.dual_top__DOT__ident__DOT__di_acc;
                            }
                        }
                    } else if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__num_in 
                                = ((1U & (::IData)(
                                                   (vlSelfRef.dual_top__DOT__ident__DOT__area_acc 
                                                    >> 0x2bU)))
                                    ? 0ULL : (vlSelfRef.dual_top__DOT__ident__DOT__area_acc 
                                              << 4U));
                            vlSelfRef.dual_top__DOT__ident__DOT__den 
                                = vlSelfRef.dual_top__DOT__ident__DOT__di_acc;
                        }
                    }
                }
            } else if ((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                    if ((0x00000333U <= vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) {
                        vlSelfRef.dual_top__DOT__ident__DOT__num_in 
                            = (0x0000ffffffffffffULL 
                               & (0x000000000000c000ULL 
                                  + ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) 
                                     >> 1U)));
                        vlSelfRef.dual_top__DOT__ident__DOT__den 
                            = vlSelfRef.dual_top__DOT__ident__DOT__moved_abs;
                    }
                }
            } else if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            if ((0U != VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__num_in 
                                    = ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_dvq)) 
                                       << 0x0000000cU);
                                vlSelfRef.dual_top__DOT__ident__DOT__den 
                                    = ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__ds_size) 
                                       * (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__pairs));
                            }
                        }
                    }
                }
            }
            if ((1U & (~ ((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                    | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                   | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                  | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                 | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                    if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__load_m = 1U;
                        }
                        if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                        if ((1U & (
                                                   (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__load_f = 1U;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                           | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                       | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                    if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__kpt 
                                            = (0x0000ffffffffffffULL 
                                               & VL_EXTENDS_QQ(48,42, vlSelfRef.dual_top__DOT__ident__DOT__mu));
                                    }
                                }
                                if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((1U & (~ 
                                                   ((0x0000000000007fffULL 
                                                     < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                                    | (0x0000000000007fffULL 
                                                       < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__load = 1U;
                                        }
                                    }
                                    if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                                if (
                                                    (0x0190U 
                                                     == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                    vlSelfRef.dual_top__DOT__ident__DOT__p0 
                                                        = vlSelfRef.dual_top__DOT__ident__DOT__position;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__rst) {
        __Vdly__dual_top__DOT__ident__DOT__angle_f_428 = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__angle_f 
            = __Vdly__dual_top__DOT__ident__DOT__angle_f_428;
        vlSelfRef.dual_top__DOT__ident__DOT__bit_n 
            = __Vdly__dual_top__DOT__ident__DOT__bit_n_405;
        vlSelfRef.dual_top__DOT__ident__DOT__blocks 
            = __Vdly__dual_top__DOT__ident__DOT__blocks_421;
        vlSelfRef.dual_top__DOT__ident__DOT__num = __Vdly__dual_top__DOT__ident__DOT__num_402;
        __Vdly__dual_top__DOT__ident__DOT__active_425 = 0U;
        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__gstep 
            = __Vdly__dual_top__DOT__ident__DOT__gstep_462;
        vlSelfRef.dual_top__DOT__ident__DOT__rep = __Vdly__dual_top__DOT__ident__DOT__rep_446;
        vlSelfRef.dual_top__DOT__ident__DOT__steer = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__kp = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__ki = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__offset = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__dir = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__r_moved = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__settled 
            = __Vdly__dual_top__DOT__ident__DOT__settled_423;
        vlSelfRef.dual_top__DOT__ident__DOT__late = __Vdly__dual_top__DOT__ident__DOT__late_458;
        vlSelfRef.dual_top__DOT__ident__DOT__n_stop 
            = __Vdly__dual_top__DOT__ident__DOT__n_stop_459;
        vlSelfRef.dual_top__DOT__ident__DOT__n = __Vdly__dual_top__DOT__ident__DOT__n_457;
        vlSelfRef.dual_top__DOT__ident__DOT__open = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__iq_ref = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__kff = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__r_di = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__r_tau = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__flags = 0U;
    } else {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                            __Vdly__dual_top__DOT__ident__DOT__angle_f_428 = 0U;
                            vlSelfRef.dual_top__DOT__ident__DOT__r_moved = 0U;
                            vlSelfRef.dual_top__DOT__ident__DOT__r_di = 0U;
                            vlSelfRef.dual_top__DOT__ident__DOT__r_tau = 0U;
                        }
                    }
                }
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                    if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                        + 
                                                        VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                        if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                        (0x0000ffffU 
                                                         & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                            - 
                                                            VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                            __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                        }
                                    }
                                } else if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                                }
                            }
                        } else if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                    if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                     (0x0000ffffU 
                                                      & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                         - 
                                                         VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                         | VL_GTES_III(32, 4U, 
                                                       VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                                        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                    }
                                } else if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                                }
                            }
                        } else if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                }
                            } else if ((1U & (~ (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)) 
                                                 | VL_GTS_III(16, 0x0040U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test)))))) {
                                __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                            }
                        } else if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                    if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__late) 
                                         & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n) 
                                            >= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n_stop)))) {
                                        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                    }
                                } else if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((0x0aU 
                                             == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                                __Vdly__dual_top__DOT__ident__DOT__angle_f_428 
                                                    = 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__angle_f) 
                                                        + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__step)));
                                            }
                                        }
                                        if ((0x0aU 
                                             != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                            if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tick) 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__settled))) {
                                                vlSelfRef.dual_top__DOT__ident__DOT__r_moved 
                                                    = vlSelfRef.dual_top__DOT__ident__DOT__moved;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__r_tau 
                                        = ((0x000000000000ffffULL 
                                            < vlSelfRef.dual_top__DOT__ident__DOT__quo)
                                            ? 0x0000ffffU
                                            : ((0x0000000000000020ULL 
                                                > vlSelfRef.dual_top__DOT__ident__DOT__quo)
                                                ? 0x00000010U
                                                : (0x0000ffffU 
                                                   & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__quo) 
                                                      - (::IData)(0x0010U)))));
                                }
                            }
                        }
                    }
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                vlSelfRef.dual_top__DOT__ident__DOT__r_di 
                                    = (0x0000ffffU 
                                       & (vlSelfRef.dual_top__DOT__ident__DOT__di_acc 
                                          >> 3U));
                            }
                        } else if ((1U & (~ (VL_GTES_III(32, 0U, 
                                                         VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ident__DOT__di_acc)) 
                                             | VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)))))) {
                            __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                        }
                    } else if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                            }
                        } else {
                            __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                        }
                    } else if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x0aU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tick) 
                                         & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__settled))) {
                                        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                                    }
                                }
                            }
                        }
                    }
                }
            } else if ((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                    if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                               & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                    }
                } else if ((0x00000333U <= vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) {
                    __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                }
            } else if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                        if ((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                              & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                             & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                           (0x0000ffffU 
                                            & ((::IData)(0x0ccdU) 
                                               + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))) {
                            __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                        }
                    }
                } else if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                            __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 0U;
                        }
                    } else if ((0U != VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))) {
                        __Vdly__dual_top__DOT__ident__DOT__waiting_445 = 1U;
                    }
                }
            }
            if ((1U & (~ ((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                           | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                       | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                    if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((1U & (~ 
                                                   ((0x0000000000007fffULL 
                                                     < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                                    | (0x0000000000007fffULL 
                                                       < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__kp 
                                                = (
                                                   (0ULL 
                                                    == vlSelfRef.dual_top__DOT__ident__DOT__kp_w)
                                                    ? 1U
                                                    : 
                                                   (0x0000ffffU 
                                                    & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__kp_w)));
                                            vlSelfRef.dual_top__DOT__ident__DOT__ki 
                                                = (
                                                   (0ULL 
                                                    == vlSelfRef.dual_top__DOT__ident__DOT__ki_w)
                                                    ? 1U
                                                    : 
                                                   (0x0000ffffU 
                                                    & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__ki_w)));
                                        }
                                    }
                                    if ((8U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                            if ((0x0aU 
                                                 != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                                if (
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tick) 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__settled))) {
                                                    vlSelfRef.dual_top__DOT__ident__DOT__offset 
                                                        = vlSelfRef.dual_top__DOT__ident__DOT__count;
                                                    vlSelfRef.dual_top__DOT__ident__DOT__dir 
                                                        = 
                                                        (vlSelfRef.dual_top__DOT__ident__DOT__moved 
                                                         >> 0x1fU);
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                    | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                   | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                  | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                 | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                    if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                        if ((1U & (
                                                   (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__kff 
                                                = (
                                                   (0x0000000000007fffULL 
                                                    < vlSelfRef.dual_top__DOT__ident__DOT__quo)
                                                    ? 0x00007fffU
                                                    : 
                                                   (0x0000ffffU 
                                                    & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__quo)));
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ident__DOT__angle_f 
            = __Vdly__dual_top__DOT__ident__DOT__angle_f_428;
        vlSelfRef.dual_top__DOT__ident__DOT__bit_n 
            = __Vdly__dual_top__DOT__ident__DOT__bit_n_405;
        vlSelfRef.dual_top__DOT__ident__DOT__blocks 
            = __Vdly__dual_top__DOT__ident__DOT__blocks_421;
        vlSelfRef.dual_top__DOT__ident__DOT__num = __Vdly__dual_top__DOT__ident__DOT__num_402;
        if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
             & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))) {
            __Vdly__dual_top__DOT__ident__DOT__active_425 = 0U;
            __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
            __Vdly__dual_top__DOT__ident__DOT__st_424 = 0U;
            vlSelfRef.dual_top__DOT__ident__DOT__steer = 0U;
            vlSelfRef.dual_top__DOT__ident__DOT__open = 0U;
            vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
            vlSelfRef.dual_top__DOT__ident__DOT__iq_ref = 0U;
            vlSelfRef.dual_top__DOT__ident__DOT__flags 
                = (0x00000010U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
        } else if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                          | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                       | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                        __Vdly__dual_top__DOT__ident__DOT__active_425 = 1U;
                        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 1U;
                        vlSelfRef.dual_top__DOT__ident__DOT__steer = 1U;
                        vlSelfRef.dual_top__DOT__ident__DOT__open = 1U;
                        vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__iq_ref = 0U;
                    }
                }
                if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))) {
                    vlSelfRef.dual_top__DOT__ident__DOT__flags = 0x10U;
                } else if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                    vlSelfRef.dual_top__DOT__ident__DOT__flags = 0U;
                }
            } else if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                    if (VL_LTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                        if (VL_GTES_III(16, 0x4000U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))) {
                            __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                = (0x0000ffffU & ((::IData)(4U) 
                                                  + 
                                                  VL_EXTENDS_II(16,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))));
                        }
                        if (VL_LTS_III(16, 0x4000U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                = (2U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                        }
                    }
                    if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 2U;
                    } else if (VL_LTS_III(16, 0x4000U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                    }
                }
            } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if (VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                       (0x0000ffffU 
                                        & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                           + VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                            __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                = (0x0000ffffU & (VL_EXTENDS_II(16,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set)) 
                                                  - (::IData)(4U)));
                        } else if (VL_LTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                              (0x0000ffffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                  - 
                                                  VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                            __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                = (0x0000ffffU & ((::IData)(4U) 
                                                  + 
                                                  VL_EXTENDS_II(16,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))));
                        }
                        if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                        (0x0000ffffU 
                                         & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                            + VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                            if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                            (0x0000ffffU 
                                             & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                - VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 3U;
                            }
                        }
                    }
                }
            } else if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if ((1U & (~ (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                  (0x0000ffffU 
                                                   & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                      - 
                                                      VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                      | VL_GTES_III(32, 4U, 
                                                    VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))))) {
                            __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                = (0x0000ffffU & (VL_EXTENDS_II(16,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set)) 
                                                  - (::IData)(4U)));
                        }
                        if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                         (0x0000ffffU 
                                          & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                             - VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                             | VL_GTES_III(32, 4U, 
                                           VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x11U;
                        }
                    }
                }
            } else {
                if ((0x11U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__settled) {
                                    __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                        = (0x0000ffffU 
                                           & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb) 
                                              + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__sh)));
                                }
                            }
                        }
                    }
                }
                if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 4U;
                        }
                    } else if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)) 
                                | VL_GTS_III(16, 0x0040U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test)))) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 4U;
                    }
                } else if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__late) 
                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n) 
                                    >= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__n_stop)))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x13U;
                            }
                        }
                    }
                } else {
                    __Vdly__dual_top__DOT__ident__DOT__st_424 
                        = ((0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))
                            ? 0x14U : 0x12U);
                }
            }
        } else {
            if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x10U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    __Vdly__dual_top__DOT__ident__DOT__active_425 = 0U;
                                }
                            }
                        }
                    }
                    if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        vlSelfRef.dual_top__DOT__ident__DOT__steer = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__iq_ref 
                            = vlSelfRef.dual_top__DOT__ident__DOT__i_test;
                    } else {
                        if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x10U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__steer = 0U;
                                }
                            }
                        }
                        if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if ((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                      & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                                     & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                                   (0x0000ffffU 
                                                    & ((::IData)(0x0ccdU) 
                                                       + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__iq_ref = 0U;
                                }
                            }
                        } else if ((0x10U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__iq_ref = 0U;
                            }
                        }
                    }
                }
            }
            if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rep))) {
                        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                            = (0x0000ffffU & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb));
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 5U;
                    } else {
                        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                            = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va) 
                                              + (vlSelfRef.dual_top__DOT__ident__DOT__sh_next 
                                                 >> 8U)));
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 4U;
                    }
                } else {
                    if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((1U & (~ ((0x0000000000007fffULL 
                                                   < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                                  | (0x0000000000007fffULL 
                                                     < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
                                    }
                                } else if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                __Vdly__dual_top__DOT__ident__DOT__vd_set_429 
                                                    = vlSelfRef.dual_top__DOT__ident__DOT__vb;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 6U;
                            }
                        } else if ((VL_GTES_III(32, 0U, 
                                                VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ident__DOT__di_acc)) 
                                    | VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                        }
                    } else if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 7U;
                            }
                        }
                    } else if ((7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                            if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__gstep))) {
                                    __Vdly__dual_top__DOT__ident__DOT__st_424 = 8U;
                                }
                            }
                        }
                    } else if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ ((0x0000000000007fffULL 
                                       < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                      | (0x0000000000007fffULL 
                                         < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 9U;
                        }
                    } else if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((0x0190U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0aU;
                            }
                        }
                    } else if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((0x13efU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0bU;
                            }
                        }
                    } else if (((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__tick) 
                                & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__settled))) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0cU;
                    }
                }
                if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((1U & (~ ((0x0000000000007fffULL 
                                                   < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                                  | (0x0000000000007fffULL 
                                                     < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__open = 0U;
                                        vlSelfRef.dual_top__DOT__ident__DOT__id_ref 
                                            = vlSelfRef.dual_top__DOT__ident__DOT__i_test;
                                    }
                                } else if ((9U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                            if ((0x13efU 
                                                 == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                                vlSelfRef.dual_top__DOT__ident__DOT__open = 1U;
                                                vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            if ((VL_GTES_III(32, 0U, 
                                             VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ident__DOT__di_acc)) 
                                 | VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                    = (2U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                            }
                        }
                    } else if ((6U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((7U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((1U & (~ ((0x0000000000007fffULL 
                                               < vlSelfRef.dual_top__DOT__ident__DOT__kp_w) 
                                              | (0x0000000000007fffULL 
                                                 < vlSelfRef.dual_top__DOT__ident__DOT__ki_w))))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                        = ((0x1fU & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags)) 
                                           | ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slower) 
                                              << 5U));
                                }
                            }
                        }
                    }
                }
            } else {
                if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__open = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
                    } else if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x10U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                __Vdly__dual_top__DOT__ident__DOT__vd_set_429 = 0U;
                                vlSelfRef.dual_top__DOT__ident__DOT__open = 0U;
                                vlSelfRef.dual_top__DOT__ident__DOT__id_ref = 0U;
                            }
                        }
                    }
                }
                if ((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0dU;
                        }
                    } else if ((0x00000333U > vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                    }
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                        if ((0x00000333U > vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) {
                            vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                = (4U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                        }
                    }
                } else {
                    if ((0x0dU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0eU;
                    } else if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                  & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                                 & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                               (0x0000ffffU 
                                                & ((::IData)(0x0ccdU) 
                                                   + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x10U;
                            } else if ((0x2ee0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                            }
                        }
                    } else if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                            }
                        } else if ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))) {
                            __Vdly__dual_top__DOT__ident__DOT__st_424 = 0x0fU;
                        }
                    } else {
                        __Vdly__dual_top__DOT__ident__DOT__st_424 = 0U;
                    }
                    if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if ((1U & (~ (((0U 
                                                == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                               & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                                              & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                                            (0x0000ffffU 
                                                             & ((::IData)(0x0ccdU) 
                                                                + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))))) {
                                    if ((0x2ee0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                            = (8U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                                    }
                                }
                            }
                        } else if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                if ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                        = (8U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                                }
                            }
                        } else if ((0x0fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__flags 
                                = (1U | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__flags));
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ident__DOT__gstep 
            = __Vdly__dual_top__DOT__ident__DOT__gstep_462;
        vlSelfRef.dual_top__DOT__ident__DOT__rep = __Vdly__dual_top__DOT__ident__DOT__rep_446;
        vlSelfRef.dual_top__DOT__ident__DOT__settled 
            = __Vdly__dual_top__DOT__ident__DOT__settled_423;
        vlSelfRef.dual_top__DOT__ident__DOT__late = __Vdly__dual_top__DOT__ident__DOT__late_458;
        vlSelfRef.dual_top__DOT__ident__DOT__n_stop 
            = __Vdly__dual_top__DOT__ident__DOT__n_stop_459;
        vlSelfRef.dual_top__DOT__ident__DOT__n = __Vdly__dual_top__DOT__ident__DOT__n_457;
    }
    vlSelfRef.dual_top__DOT__ident__DOT__slower = __Vdly__dual_top__DOT__ident__DOT__slower_465;
    vlSelfRef.dual_top__DOT__ident__DOT__kp_w = __Vdly__dual_top__DOT__ident__DOT__kp_w_464;
    vlSelfRef.dual_top__DOT__ident__DOT__ki_w = __Vdly__dual_top__DOT__ident__DOT__ki_w_461;
    vlSelfRef.dual_top__DOT__s_angle = vlSelfRef.dual_top__DOT__ident__DOT__angle_f;
    vlSelfRef.dual_top__DOT__ident__DOT__fresh = 0U;
    vlSelfRef.dual_top__DOT__s_load_m = vlSelfRef.dual_top__DOT__ident__DOT__load_m;
    vlSelfRef.dual_top__DOT__s_steer = vlSelfRef.dual_top__DOT__ident__DOT__steer;
    vlSelfRef.dual_top__DOT__ident__DOT__sh = (0x0000ffffU 
                                               & (vlSelfRef.dual_top__DOT__ident__DOT__sh_acc 
                                                  >> 8U));
    vlSelfRef.dual_top__DOT__s_kp = vlSelfRef.dual_top__DOT__ident__DOT__kp;
    vlSelfRef.dual_top__DOT__s_ki = vlSelfRef.dual_top__DOT__ident__DOT__ki;
    vlSelfRef.dual_top__DOT__s_load = vlSelfRef.dual_top__DOT__ident__DOT__load;
    vlSelfRef.dual_top__DOT__s_offset = vlSelfRef.dual_top__DOT__ident__DOT__offset;
    vlSelfRef.dual_top__DOT__s_dir = vlSelfRef.dual_top__DOT__ident__DOT__dir;
    vlSelfRef.dual_top__DOT__s_open = vlSelfRef.dual_top__DOT__ident__DOT__open;
    vlSelfRef.dual_top__DOT__s_id = vlSelfRef.dual_top__DOT__ident__DOT__id_ref;
    vlSelfRef.dual_top__DOT__ident__DOT__di = (0x0000ffffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2) 
                                                  - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i1)));
    vlSelfRef.dual_top__DOT__s_iq = vlSelfRef.dual_top__DOT__ident__DOT__iq_ref;
    vlSelfRef.dual_top__DOT__s_load_f = vlSelfRef.dual_top__DOT__ident__DOT__load_f;
    vlSelfRef.dual_top__DOT__s_kff = vlSelfRef.dual_top__DOT__ident__DOT__kff;
    vlSelfRef.dual_top__DOT__ident__DOT__sh_next = 
        (0x00ffffffU & (vlSelfRef.dual_top__DOT__ident__DOT__sh_acc 
                        + vlSelfRef.dual_top__DOT__ident__DOT__sh_q));
    vlSelfRef.dual_top__DOT__ident__DOT__rem_next = 
        ((0x0001fffffffffffeULL & (vlSelfRef.dual_top__DOT__ident__DOT__rem 
                                   << 1U)) | (::QData)((::IData)(
                                                                 (1U 
                                                                  & (::IData)(
                                                                              (vlSelfRef.dual_top__DOT__ident__DOT__num 
                                                                               >> 0x0000002fU))))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_angle 
        = vlSelfRef.dual_top__DOT__s_angle;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_angle 
        = vlSelfRef.dual_top__DOT__s_angle;
    vlSelfRef.dual_top__DOT__ident__DOT__area_acc = __Vdly__dual_top__DOT__ident__DOT__area_acc_449;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__s_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kp 
        = vlSelfRef.dual_top__DOT__s_kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__s_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ki 
        = vlSelfRef.dual_top__DOT__s_ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__s_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_offset 
        = vlSelfRef.dual_top__DOT__s_offset;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__s_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dir 
        = vlSelfRef.dual_top__DOT__s_dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_id 
        = vlSelfRef.dual_top__DOT__s_id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_id 
        = vlSelfRef.dual_top__DOT__s_id;
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        if ((0x1fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))) {
            vlSelfRef.dual_top__DOT__ident__DOT__prev 
                = vlSelfRef.dual_top__DOT__ident__DOT__avg;
            vlSelfRef.dual_top__DOT__ident__DOT__fresh = 1U;
            vlSelfRef.dual_top__DOT__ident__DOT__still 
                = ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__where) 
                   == (0x0000ffffU & vlSelfRef.dual_top__DOT__ident__DOT__position));
            vlSelfRef.dual_top__DOT__ident__DOT__avg 
                = (0x0000ffffU & VL_SHIFTRS_III(22,22,32, 
                                                (0x003fffffU 
                                                 & (vlSelfRef.dual_top__DOT__ident__DOT__acc 
                                                    + 
                                                    VL_EXTENDS_II(22,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id)))), 5U));
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__acc = __Vdly__dual_top__DOT__ident__DOT__acc_417;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq 
        = vlSelfRef.dual_top__DOT__s_iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq 
        = vlSelfRef.dual_top__DOT__s_iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__s_kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kff 
        = vlSelfRef.dual_top__DOT__s_kff;
    vlSelfRef.dual_top__DOT__ident__DOT__drift = (0x0001ffffU 
                                                  & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__avg)) 
                                                     - 
                                                     VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__prev))));
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        if ((0x1fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__blk))) {
            vlSelfRef.dual_top__DOT__ident__DOT__where 
                = (0x0000ffffU & vlSelfRef.dual_top__DOT__ident__DOT__position);
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__blk = __Vdly__dual_top__DOT__ident__DOT__blk_418;
    if (vlSelfRef.dual_top__DOT__ident__DOT__rst) {
        vlSelfRef.dual_top__DOT__ident__DOT__r_dv = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__r_dvq = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__pairs = 7U;
    } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
        if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                   | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
               | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
              | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
             | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                        vlSelfRef.dual_top__DOT__ident__DOT__r_dv = 0U;
                        vlSelfRef.dual_top__DOT__ident__DOT__r_dvq = 0U;
                    }
                }
            }
        } else {
            if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                            if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                       & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__r_dv 
                                    = (0x0000ffffU 
                                       & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb) 
                                          - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)));
                            }
                        }
                    }
                }
            }
            if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                if ((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                      & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                                     & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                                   (0x0000ffffU 
                                                    & ((::IData)(0x0ccdU) 
                                                       + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))) {
                                    vlSelfRef.dual_top__DOT__ident__DOT__r_dvq 
                                        = (0x0000ffffU 
                                           & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f) 
                                              - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)));
                                }
                            }
                        }
                    }
                }
            }
        }
        if ((1U & (~ ((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                            | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                       | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
            if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if ((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                        if ((1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_go)) 
                                   & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__div_busy))))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__pairs 
                                = ((0x000000000000003fULL 
                                    < vlSelfRef.dual_top__DOT__ident__DOT__quo)
                                    ? 0x0000003fU : 
                                   (0x0000003fU & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__quo)));
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__quo = __Vdly__dual_top__DOT__ident__DOT__quo_404;
    vlSelfRef.dual_top__DOT__ident__DOT__div_busy = __Vdly__dual_top__DOT__ident__DOT__div_busy_406;
    vlSelfRef.dual_top__DOT__s_pairs = vlSelfRef.dual_top__DOT__ident__DOT__pairs;
    vlSelfRef.dual_top__DOT__ident__DOT__div_go = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((3U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if ((0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                                        if ((1U & (~ 
                                                   (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)) 
                                                    | VL_GTS_III(16, 0x0040U, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test)))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__div_go = 1U;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            } else if (((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                              | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                         | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                        | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0x12U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            if ((1U & (~ (VL_GTES_III(32, 0U, 
                                                      VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ident__DOT__di_acc)) 
                                          | VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__va)))))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__div_go = 1U;
                            }
                        }
                    } else if ((6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            vlSelfRef.dual_top__DOT__ident__DOT__div_go = 1U;
                        }
                    }
                }
            } else if ((0x0cU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                    if ((0x00000333U <= vlSelfRef.dual_top__DOT__ident__DOT__moved_abs)) {
                        vlSelfRef.dual_top__DOT__ident__DOT__div_go = 1U;
                    }
                }
            } else if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((0x0eU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x10U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__waiting)))) {
                            if ((0U != VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__div_go = 1U;
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__rst) {
        vlSelfRef.dual_top__DOT__ident__DOT__r_ds = 0U;
    } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
        if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                   | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
               | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
              | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
             | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
            if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__start) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
                    if (vlSelfRef.dual_top__DOT__ident__DOT__start) {
                        vlSelfRef.dual_top__DOT__ident__DOT__r_ds = 0U;
                    }
                }
            }
        } else if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                   | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                  | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                 | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
            if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if ((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                  & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a)) 
                                 & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                               (0x0000ffffU 
                                                & ((::IData)(0x0ccdU) 
                                                   + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vqa)))))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__r_ds 
                                    = (0x0000ffffU 
                                       & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__travel) 
                                          - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__sa)));
                            }
                        }
                    }
                }
            }
        }
    }
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__active) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__enabled)))))) {
            if ((1U & (~ ((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                             | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                            | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                           | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                          | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                if ((1U & (~ ((((((((0x12U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                                    | (5U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                   | (6U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                  | (7U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                 | (8U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                                | (9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                               | (0x0aU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                              | (0x0bU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))))) {
                    if ((0x0cU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((0x0dU != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((0x0eU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                    if (((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot)) 
                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__got_a))) 
                                          & (0x0190U 
                                             <= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n))) 
                                         & VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vq_f), 
                                                       (0x0000ffffU 
                                                        & ((::IData)(0x0666U) 
                                                           + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vb)))))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__vqa 
                                            = vlSelfRef.dual_top__DOT__ident__DOT__vq_f;
                                        vlSelfRef.dual_top__DOT__ident__DOT__sa 
                                            = vlSelfRef.dual_top__DOT__ident__DOT__travel;
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if (((((((((0U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)) 
                       | (1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                      | (2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                     | (3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                    | (0x11U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                   | (4U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                  | (0x13U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) 
                 | (0x14U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st)))) {
                if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                    if ((1U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                            if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                                if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                                    if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                        if ((VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                         (0x0000ffffU 
                                                          & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                             - 
                                                             VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 2U)))) 
                                             | VL_GTES_III(32, 4U, 
                                                           VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__vd_set))))) {
                                            vlSelfRef.dual_top__DOT__ident__DOT__va 
                                                = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test))) {
                                vlSelfRef.dual_top__DOT__ident__DOT__vb 
                                    = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
                            }
                        }
                    } else if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__st))) {
                        if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
                            if (vlSelfRef.dual_top__DOT__ident__DOT__waiting) {
                                if (VL_LTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                    + 
                                                    VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                    if (VL_GTES_III(16, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__id), 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test) 
                                                        - 
                                                        VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 5U))))) {
                                        vlSelfRef.dual_top__DOT__ident__DOT__vb 
                                            = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ident__DOT__tick) {
        if ((0x7fU == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__slot))) {
            vlSelfRef.dual_top__DOT__ident__DOT__travel 
                = (0x0000ffffU & (vlSelfRef.dual_top__DOT__ident__DOT__position 
                                  - (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__old)));
            vlSelfRef.dual_top__DOT__ident__DOT__old 
                = (0x0000ffffU & vlSelfRef.dual_top__DOT__ident__DOT__position);
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__s_pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_pairs 
        = vlSelfRef.dual_top__DOT__s_pairs;
    vlSelfRef.dual_top__DOT__ident__DOT__di_acc = __Vdly__dual_top__DOT__ident__DOT__di_acc_450;
    vlSelfRef.dual_top__DOT__ident__DOT__ds_size = 
        (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds))
                         ? ((::IData)(1U) + (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)))
                         : (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__r_ds)));
    vlSelfRef.dual_top__DOT__ident__DOT__got_a = __Vdly__dual_top__DOT__ident__DOT__got_a_469;
    vlSelfRef.dual_top__DOT__ident__DOT__vq_f = __Vdly__dual_top__DOT__ident__DOT__vq_f_468;
    vlSelfRef.dual_top__DOT__ident__DOT__wait_n = __Vdly__dual_top__DOT__ident__DOT__wait_n_466;
    vlSelfRef.dual_top__DOT__ident__DOT__back = (0x0000ffffU 
                                                 & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__wait_n) 
                                                    - (::IData)(0x0bf0U)));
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
    vlSelfRef.dual_top__DOT__ident__DOT__vd_set = __Vdly__dual_top__DOT__ident__DOT__vd_set_429;
    vlSelfRef.dual_top__DOT__ident__DOT__waiting = __Vdly__dual_top__DOT__ident__DOT__waiting_445;
    vlSelfRef.dual_top__DOT__ident__DOT__st = __Vdly__dual_top__DOT__ident__DOT__st_424;
    vlSelfRef.dual_top__DOT__ident__DOT__active = __Vdly__dual_top__DOT__ident__DOT__active_425;
    vlSelfRef.dual_top__DOT__s_vd = vlSelfRef.dual_top__DOT__ident__DOT__vd_set;
    vlSelfRef.dual_top__DOT__ident__DOT__mu_b = ((0x00010000U 
                                                  & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2) 
                                                     << 1U)) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i2));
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
    vlSelfRef.dual_top__DOT__ident__DOT__slot = __Vdly__dual_top__DOT__ident__DOT__slot_407;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vd 
        = vlSelfRef.dual_top__DOT__s_vd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vd 
        = vlSelfRef.dual_top__DOT__s_vd;
}
