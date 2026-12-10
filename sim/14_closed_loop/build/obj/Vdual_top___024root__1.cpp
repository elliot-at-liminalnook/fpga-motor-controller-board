// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vdual_top.h for the primary calling header

#include "Vdual_top__pch.h"

void Vdual_top___024root___nba_sequent__TOP__19(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__19\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::IData/*23:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_49;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_49 = 0;
    ::CData/*2:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50 = 0;
    ::CData/*1:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_51;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_51 = 0;
    ::IData/*23:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_52;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_52 = 0;
    ::CData/*1:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_54;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_54 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0;
    ::IData/*23:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 = 0;
    ::SData/*11:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208 = 0;
    ::SData/*11:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__done = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state) 
                      >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__done 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready;
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 2U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__da = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__db = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__dc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__vbus = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__skip = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready = 0U;
    } else {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state) 
                      >> 2U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state) 
                          >> 1U)))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208 
                            = ((0x00000ffeU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha) 
                                               << 1U)) 
                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_a));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209 
                            = ((0x00000ffeU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb) 
                                               << 1U)) 
                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__miso_b));
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk = 1U;
                    }
                    if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 
                            = (0x0000003fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits) 
                                              - (::IData)(1U)));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 
                            = (0x00fffffeU & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out 
                                              << 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk = 0U;
                    }
                } else if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                    if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 = 0x18U;
                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_51 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt;
                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init;
                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_49 
                            = ((4U & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50))
                                ? 0x00081002U : ((2U 
                                                  & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50))
                                                  ? 
                                                 ((1U 
                                                   & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50))
                                                   ? 
                                                  (0x00080b00U 
                                                   | ((::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_51) 
                                                      << 5U))
                                                   : 0x00080960U)
                                                  : 
                                                 ((1U 
                                                   & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__k_50))
                                                   ? 0x00080760U
                                                   : 0x00080560U)));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 
                            = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_49;
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 = 0x18U;
                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_54 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt;
                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_52 
                            = (0x00080b00U | ((::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__f_54) 
                                              << 5U));
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 
                            = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_52;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197 = 0x0cU;
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199 
                            = ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))
                                ? 0x00880000U : 0x00800000U);
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state)))) {
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                            if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt;
                            }
                        } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt;
                        }
                    }
                }
            }
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__da 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha;
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__db 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb;
                        }
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__skip)))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__dc 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha;
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__vbus 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb;
                            }
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready = 1U;
                        }
                    }
                    if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192 
                                = (7U & ((::IData)(1U) 
                                         + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init)));
                            if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 1U;
                            }
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 1U;
                        }
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                        if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite = 0U;
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__skip = 1U;
                        }
                    } else {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 1U;
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                        }
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__skip = 0U;
                        }
                    }
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi = 0U;
                } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sample) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt) 
                         != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 2U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite = 1U;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 0U;
                    }
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                }
            } else {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 
                        = (0x000000ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div)));
                    if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi 
                            = (1U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out 
                                     >> 0x16U));
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 
                        = (0x000000ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div)));
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi 
                            = ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init)) 
                               && (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite))));
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state)))) {
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init))) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 2U;
                        } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__rewrite) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193 = 2U;
                        }
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n = 0U;
                    }
                }
            }
        }
        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 0U;
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
            if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 
                    = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))
                        ? 0U : ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase))
                                 ? 0U : 2U));
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sample) {
                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 0U;
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state))) {
            if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
                if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits))) {
                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 3U;
                }
            }
        } else if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191 = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__bits_197;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__out_199;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__div_198;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sha_208;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__shb_209;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_sclk 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sclk;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_cs_n 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__cs_n;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__da;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__db;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_mosi 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__mosi;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__dc;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__filt_set_194;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__init_192;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__phase_193;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__state_191;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_tick;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__ready;
}

void Vdual_top___024root___nba_sequent__TOP__20(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__20\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::IData/*23:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_104;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_104 = 0;
    ::CData/*2:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105 = 0;
    ::CData/*1:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_106;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_106 = 0;
    ::IData/*23:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_107;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_107 = 0;
    ::CData/*1:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_109;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_109 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 0;
    ::CData/*2:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 0;
    ::CData/*1:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386 = 0;
    ::CData/*5:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0;
    ::IData/*23:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 = 0;
    ::SData/*11:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400 = 0;
    ::SData/*11:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__done = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state) 
                      >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__done 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready;
                        }
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 2U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__da = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__db = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__dc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__vbus = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__skip = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready = 0U;
    } else {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state) 
                      >> 2U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state) 
                          >> 1U)))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400 
                            = ((0x00000ffeU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha) 
                                               << 1U)) 
                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_a));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401 
                            = ((0x00000ffeU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb) 
                                               << 1U)) 
                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__miso_b));
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk = 1U;
                    }
                    if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 
                            = (0x0000003fU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits) 
                                              - (::IData)(1U)));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 
                            = (0x00fffffeU & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out 
                                              << 1U));
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk = 0U;
                    }
                } else if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                    if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 = 0x18U;
                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_106 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt;
                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init;
                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_104 
                            = ((4U & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105))
                                ? 0x00081002U : ((2U 
                                                  & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105))
                                                  ? 
                                                 ((1U 
                                                   & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105))
                                                   ? 
                                                  (0x00080b00U 
                                                   | ((::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_106) 
                                                      << 5U))
                                                   : 0x00080960U)
                                                  : 
                                                 ((1U 
                                                   & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__k_105))
                                                   ? 0x00080760U
                                                   : 0x00080560U)));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 
                            = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_104;
                    } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 = 0x18U;
                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_109 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt;
                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_107 
                            = (0x00080b00U | ((::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__f_109) 
                                              << 5U));
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 
                            = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__setup__Vfuncout_107;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389 = 0x0cU;
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391 
                            = ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))
                                ? 0x00880000U : 0x00800000U);
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state)))) {
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                            if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt;
                            }
                        } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt;
                        }
                    }
                }
            }
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                    if ((2U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__da 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha;
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__db 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb;
                        }
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__skip)))) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__dc 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha;
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__vbus 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb;
                            }
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready = 1U;
                        }
                    }
                    if ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384 
                                = (7U & ((::IData)(1U) 
                                         + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init)));
                            if ((4U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 1U;
                            }
                        } else {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 1U;
                        }
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                        if ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite = 0U;
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__skip = 1U;
                        }
                    } else {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 1U;
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                        }
                        if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__skip = 0U;
                        }
                    }
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi = 0U;
                } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sample) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt) 
                         != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 2U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite = 1U;
                    } else {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 0U;
                    }
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = 1U;
                }
            } else {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 
                        = (0x000000ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div)));
                    if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi 
                            = (1U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out 
                                     >> 0x16U));
                    }
                } else {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 
                        = (0x000000ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div)));
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390 = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi 
                            = ((5U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init)) 
                               && (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite))));
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state)))) {
                    if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                        if ((5U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init))) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 2U;
                        } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__rewrite) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385 = 2U;
                        }
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n = 0U;
                    }
                }
            }
        }
        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 0U;
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
            if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 
                    = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))
                        ? 0U : ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase))
                                 ? 0U : 2U));
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sample) {
                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 0U;
            }
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state))) {
            if ((3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
                if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits))) {
                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 3U;
                }
            }
        } else if ((0x15U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383 = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__bits_389;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__out_391;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__div_390;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sha_400;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__shb_401;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_sclk 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sclk;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_cs_n 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__cs_n;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__da;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__db;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_mosi 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__mosi;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__dc;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__filt_set_386;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_done;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__init_384;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__phase_385;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__state_383;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tick 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_tick;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__vbus 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__vbus;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__ready;
}

extern const ::VlWide<24>/*767:0*/ Vdual_top__ConstPool__CONST_0;

void Vdual_top___024root___nba_sequent__TOP__21(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__21\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__bad = 0U;
    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked)))) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146 
            = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step)));
        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147 = 1U;
        }
        if (((2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step)) 
             & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p 
                != (0x00001fffffffffffULL & (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[1U])) 
                                              << 0x00000020U) 
                                             | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[0U]))))))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__bad = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__last 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r 
            = (0x07ffffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a);
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r 
            = (0x0003ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b);
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r 
            = (0x07ffffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[2U] 
                               << 1U) | (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[1U] 
                                         >> 0x0000001fU)));
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r 
            = (0x0003ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[1U] 
                               << 0x00000013U) | (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[1U] 
                                                  >> 0x0000000dU)));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step_146;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked_147;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a_r))));
    __VExpandSel_WordIdx_1 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_1];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_1)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_1)]);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__prod;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__checked;
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_pw 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p 
        = (0x00000003ffffffffULL & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_pw);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff_w 
        = (0x00000003ffffffffULL & VL_SHIFTRS_QQI(34,34,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_p, 8U));
}

void Vdual_top___024root___nba_sequent__TOP__22(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__22\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__bad = 0U;
    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked)))) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338 
            = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step)));
        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339 = 1U;
        }
        if (((2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step)) 
             & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p 
                != (0x00001fffffffffffULL & (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[1U])) 
                                              << 0x00000020U) 
                                             | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[0U]))))))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__bad = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__last 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r 
            = (0x07ffffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a);
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r 
            = (0x0003ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b);
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r 
            = (0x07ffffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[2U] 
                               << 1U) | (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[1U] 
                                         >> 0x0000001fU)));
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r 
            = (0x0003ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[1U] 
                               << 0x00000013U) | (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[1U] 
                                                  >> 0x0000000dU)));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step_338;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked_339;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a_r))));
    __VExpandSel_WordIdx_1 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_1];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_1)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_1)]);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__prod;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__checked;
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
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
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_pw 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__p;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p 
        = (0x00000003ffffffffULL & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_pw);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff_w 
        = (0x00000003ffffffffULL & VL_SHIFTRS_QQI(34,34,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_p, 8U));
}

void Vdual_top___024root___nba_sequent__TOP__23(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__23\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = 0U;
    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked)))) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139 
            = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step)));
        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140 = 1U;
        }
        if (((2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step)) 
             & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
                != (0x00001fffffffffffULL & (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U])) 
                                              << 0x00000020U) 
                                             | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U]))))))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__last 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r 
            = (0x07ffffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a);
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r 
            = (0x0003ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b);
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r 
            = (0x07ffffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[2U] 
                               << 1U) | (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                                         >> 0x0000001fU)));
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r 
            = (0x0003ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                               << 0x00000013U) | (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                                                  >> 0x0000000dU)));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_139;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_140;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r))));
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul_checked;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpw 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__p;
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
}

void Vdual_top___024root___nba_sequent__TOP__24(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__24\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = 0U;
    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked)))) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331 
            = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step)));
        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332 = 1U;
        }
        if (((2U <= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step)) 
             & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
                != (0x00001fffffffffffULL & (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U])) 
                                              << 0x00000020U) 
                                             | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U]))))))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__last 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r 
            = (0x07ffffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a);
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r 
            = (0x0003ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b);
    } else {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r 
            = (0x07ffffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[2U] 
                               << 1U) | (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                                         >> 0x0000001fU)));
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r 
            = (0x0003ffffU & ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                               << 0x00000013U) | (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
                                                  >> 0x0000000dU)));
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step_331;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked_332;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a_r))));
    __VExpandSel_WordIdx_1 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_1];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_1)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_1)]);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__prod;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__checked;
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_bad 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_checked 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul_checked;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpw 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__p;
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
}

void Vdual_top___024root___nba_sequent__TOP__25(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__25\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::SData/*8:0*/ __Vdly__dual_top__DOT__por_0;
    __Vdly__dual_top__DOT__por_0 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__wdt_kick_16;
    __Vdly__dual_top__DOT__wdt_kick_16 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__turn_17;
    __Vdly__dual_top__DOT__turn_17 = 0;
    // Body
    __Vdly__dual_top__DOT__turn_17 = vlSelfRef.dual_top__DOT__turn;
    __Vdly__dual_top__DOT__wdt_kick_16 = vlSelfRef.dual_top__DOT__wdt_kick;
    __Vdly__dual_top__DOT__por_0 = vlSelfRef.dual_top__DOT__por;
    if (vlSelfRef.dual_top__DOT__rst) {
        __Vdly__dual_top__DOT__turn_17 = 0U;
        __Vdly__dual_top__DOT__wdt_kick_16 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dv = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_di = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dvq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ds = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tau = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_moved = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dv = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_di = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dvq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ds = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tau = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_moved = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags = 0U;
        vlSelfRef.dual_top__DOT__sel = 0U;
    } else {
        if ((1U & ((::IData)(vlSelfRef.dual_top__DOT__done) 
                   >> (::IData)(vlSelfRef.dual_top__DOT__turn)))) {
            __Vdly__dual_top__DOT__turn_17 = (1U & 
                                              (~ (::IData)(vlSelfRef.dual_top__DOT__turn)));
            __Vdly__dual_top__DOT__wdt_kick_16 = (1U 
                                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__wdt_kick)));
        }
        if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start) 
                       & (::IData)(vlSelfRef.dual_top__DOT__s_active)) 
                      & (::IData)(vlSelfRef.dual_top__DOT__sel))))) {
            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__sel)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dv 
                    = vlSelfRef.dual_top__DOT__s_dv;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_di 
                    = vlSelfRef.dual_top__DOT__s_di;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dvq 
                    = vlSelfRef.dual_top__DOT__s_dvq;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ds 
                    = vlSelfRef.dual_top__DOT__s_ds;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tau 
                    = vlSelfRef.dual_top__DOT__s_tau;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_moved 
                    = vlSelfRef.dual_top__DOT__s_moved;
            }
        }
        if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start) 
              & (::IData)(vlSelfRef.dual_top__DOT__s_active)) 
             & (::IData)(vlSelfRef.dual_top__DOT__sel))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags = 0x10U;
        } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__sel)))) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags 
                = vlSelfRef.dual_top__DOT__s_flags;
        }
        if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start) 
                       & (::IData)(vlSelfRef.dual_top__DOT__s_active)) 
                      & (~ (::IData)(vlSelfRef.dual_top__DOT__sel)))))) {
            if (vlSelfRef.dual_top__DOT__sel) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dv 
                    = vlSelfRef.dual_top__DOT__s_dv;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_di 
                    = vlSelfRef.dual_top__DOT__s_di;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dvq 
                    = vlSelfRef.dual_top__DOT__s_dvq;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ds 
                    = vlSelfRef.dual_top__DOT__s_ds;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tau 
                    = vlSelfRef.dual_top__DOT__s_tau;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_moved 
                    = vlSelfRef.dual_top__DOT__s_moved;
            }
        }
        if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start) 
              & (::IData)(vlSelfRef.dual_top__DOT__s_active)) 
             & (~ (::IData)(vlSelfRef.dual_top__DOT__sel)))) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags = 0x10U;
        } else if (vlSelfRef.dual_top__DOT__sel) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags 
                = vlSelfRef.dual_top__DOT__s_flags;
        }
        if (((~ (::IData)(vlSelfRef.dual_top__DOT__s_active)) 
             & (0U != (::IData)(vlSelfRef.dual_top__DOT__start_v)))) {
            vlSelfRef.dual_top__DOT__sel = vlSelfRef.dual_top__DOT__pick;
        }
    }
    if (vlSelfRef.dual_top__DOT__hold) {
        __Vdly__dual_top__DOT__por_0 = 0U;
    } else if (vlSelfRef.dual_top__DOT__rst) {
        __Vdly__dual_top__DOT__por_0 = (0x000001ffU 
                                        & ((::IData)(1U) 
                                           + (::IData)(vlSelfRef.dual_top__DOT__por)));
    }
    vlSelfRef.dual_top__DOT__turn = __Vdly__dual_top__DOT__turn_17;
    vlSelfRef.dual_top__DOT__wdt_kick = __Vdly__dual_top__DOT__wdt_kick_16;
    vlSelfRef.dual_top__DOT__por = __Vdly__dual_top__DOT__por_0;
    vlSelfRef.__VprimaryPorts.wdt_kick = vlSelfRef.dual_top__DOT__wdt_kick;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dv 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dv;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_di 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_di;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dvq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dvq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ds 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ds;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_tau 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tau;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_moved 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_moved;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_flags 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_flags;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dv 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dv;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_di 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_di;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dvq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dvq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ds 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ds;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_tau 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tau;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_moved 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_moved;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_flags 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_flags;
    vlSelfRef.dual_top__DOT__rst = (1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__por) 
                                             >> 8U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst 
        = vlSelfRef.dual_top__DOT__rst;
    vlSelfRef.dual_top__DOT__ident__DOT__rst = vlSelfRef.dual_top__DOT__rst;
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst;
}

void Vdual_top___024root___nba_sequent__TOP__26(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__26\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*0:0*/ dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
    dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok = 0;
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475;
    __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476;
    __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476 = 0;
    ::IData/*31:0*/ __VExpandSel_WordIdx_1;
    ::IData/*31:0*/ __VExpandSel_WordIdx_2;
    // Body
    __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step;
    __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked;
    if (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__rst) {
        __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475 = 0U;
        __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476 = 0U;
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__bad = 0U;
    } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked)))) {
        __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475 
            = (0x0000000fU & ((::IData)(1U) + (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step)));
        if ((9U == (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step))) {
            __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476 = 1U;
        }
        if (((2U <= (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step)) 
             & (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__p 
                != (0x00001fffffffffffULL & (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[1U])) 
                                              << 0x00000020U) 
                                             | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[0U]))))))) {
            vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__bad = 1U;
        }
    }
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__last 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right;
    if (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked) {
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r 
            = (0x07ffffffU & vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a);
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r 
            = (0x0003ffffU & vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b);
    } else {
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r 
            = (0x07ffffffU & ((vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[2U] 
                               << 1U) | (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[1U] 
                                         >> 0x0000001fU)));
        vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r 
            = (0x0003ffffU & ((vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[1U] 
                               << 0x00000013U) | (vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[1U] 
                                                  >> 0x0000000dU)));
    }
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step 
        = __Vdly__dual_top__DOT__ident__DOT__mul__DOT__step_475;
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked 
        = __Vdly__dual_top__DOT__ident__DOT__mul__DOT__checked_476;
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__right 
        = (0x00001fffffffffffULL & VL_MULS_QQQ(45, 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,27, vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r)), 
                                               (0x00001fffffffffffULL 
                                                & VL_EXTENDS_QI(45,18, vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r))));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__plain 
        = (0x00001fffffffffffULL & ((::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b_r)) 
                                    * (::QData)((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a_r))));
    __VExpandSel_WordIdx_1 = (((::IData)(0x00000060U) 
                               * (7U & (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step))) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_1];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_1)];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__put[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_1)]);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__was 
        = (7U & ((::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__step) 
                 - (::IData)(2U)));
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__p 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__prod;
    vlSelfRef.dual_top__DOT__ident__DOT__mul_bad = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__bad;
    vlSelfRef.dual_top__DOT__ident__DOT__mul_checked 
        = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__checked;
    __VExpandSel_WordIdx_2 = (((::IData)(0x00000060U) 
                               * (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__was)) 
                              >> 5U);
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[0U] 
        = Vdual_top__ConstPool__CONST_0[__VExpandSel_WordIdx_2];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[1U] 
        = Vdual_top__ConstPool__CONST_0[((::IData)(1U) 
                                         + __VExpandSel_WordIdx_2)];
    vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__due[2U] 
        = (0x03ffffffU & Vdual_top__ConstPool__CONST_0
           [((::IData)(2U) + __VExpandSel_WordIdx_2)]);
    vlSelfRef.dual_top__DOT__s_mul_bad = vlSelfRef.dual_top__DOT__ident__DOT__mul_bad;
    vlSelfRef.dual_top__DOT__s_mul_checked = vlSelfRef.dual_top__DOT__ident__DOT__mul_checked;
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
    vlSelfRef.dual_top__DOT__ident__DOT__mu_w = vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__p;
    dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok 
        = ((~ (::IData)(vlSelfRef.dual_top__DOT__s_mul_bad)) 
           & (::IData)(vlSelfRef.dual_top__DOT__s_mul_checked));
    vlSelfRef.dual_top__DOT__ident__DOT__mu = (0x000003ffffffffffULL 
                                               & vlSelfRef.dual_top__DOT__ident__DOT__mu_w);
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_mul_ok 
        = dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_mul_ok 
        = dual_top__DOT____Vcellinp__ch__BRA__0__KET____DOT__core__ident_mul_ok;
}

void Vdual_top___024root___nba_sequent__TOP__27(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__27\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_9;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_9 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_11;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_11 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_13;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_13 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_15;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_15 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_17;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_17 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_19;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_19 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20 = 0;
    ::CData/*0:0*/ __Vdfg_Regularize_4151;
    __Vdfg_Regularize_4151 = 0;
    ::VlWide<3>/*65:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92;
    VL_ZERO_W(66, __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92);
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[0U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U];
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[1U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U];
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[2U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__done = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst)))) {
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000001eU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000001fU)))) {
                                        if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U]))) {
                                            if ((2U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__done = 1U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((::IData)((0U != (0x00279880U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 7U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000000bU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000000cU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000000fU)))) {
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                    >> 0x00000010U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                     >> 0x00000011U)))) {
                                                if (
                                                    (1U 
                                                     & (~ 
                                                        (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                         >> 0x00000012U)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off 
                                                        = 
                                                        (0x0000ffffU 
                                                         & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sum 
                                                            >> 1U));
                                                }
                                                if (
                                                    (0x00040000U 
                                                     & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mn 
                                                        = 
                                                        ((1U 
                                                          & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab)) 
                                                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gac))))
                                                          ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va)
                                                          : 
                                                         (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab) 
                                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gbc)))
                                                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb)
                                                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc)));
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mx 
                                                        = 
                                                        (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab) 
                                                          & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gac))
                                                          ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va)
                                                          : 
                                                         (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab)) 
                                                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gbc))
                                                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb)
                                                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc)));
                                                }
                                            }
                                            if ((0x00020000U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gbc 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc));
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gab 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb));
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__gac 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc));
                                            }
                                        }
                                        if ((0x00010000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                        }
                                    }
                                    if ((0x00008000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__valpha;
                                    }
                                }
                                if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ne 
                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                                }
                            }
                            if ((0x00000800U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__e 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                            }
                        }
                        if ((0x00000080U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vbeta 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                        }
                    }
                }
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pd 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p12;
                    }
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pqw 
                                    = (0x0001ffffU 
                                       & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p12)) 
                                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ff))));
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000001aU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000001dU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x0000001eU)))) {
                                        if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__a 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                                        }
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                    >> 1U)))) {
                                            if ((8U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__c 
                                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                     >> 3U)))) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__valpha 
                                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if ((::IData)((0U != (0x0099a300U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x0000000dU)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 8U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 9U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000000fU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x00000010U)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x00000013U)))) {
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                    >> 0x00000014U)))) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                                = (0x00000001ffffffffULL 
                                                   & (VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d) 
                                                      + 
                                                      VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr)));
                                        }
                                        if ((0x00100000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                        }
                                    }
                                    if ((0x00080000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                    }
                                }
                            }
                        }
                        if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t3 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                        }
                    }
                    if ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                    }
                }
                if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q;
                }
            } else if ((1U & (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000018U)))) {
                    if ((0x02000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                            = (0x00000001ffffffffULL 
                               & (VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q) 
                                  + VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr)));
                    }
                }
            }
        }
        if ((::IData)((0U != (0x00001c8fU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
            if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U]))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 1U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 2U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 3U)))) {
                            if ((0x00000080U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t1 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15;
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 7U)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000000aU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x0000000bU)))) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q;
                                    }
                                }
                            }
                        }
                        if ((8U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q;
                        }
                    }
                    if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q;
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d 
            = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94 = 0U;
    } else {
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103 
                                = (0x00007fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa) 
                                                  + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr));
                        }
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104 
                                    = (0x00007fffU 
                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb) 
                                          + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr));
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105 
                                        = (0x00007fffU 
                                           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc) 
                                              + vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr));
                                }
                            }
                        }
                    }
                }
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93 
                            = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__hold) 
                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open))
                                ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_d)
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d
                                         : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iclamp));
                    }
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94 
                                    = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__hold) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open))
                                        ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_q)
                                                 ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iclamp));
                            }
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d 
            = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d_93;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q_94;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__done;
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12 
        = (0x000fffffU & VL_SHIFTRS_III(20,32,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp, 0x0000000cU));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_11 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_12)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p12 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_11;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iclamp 
        = (((0U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                    >> 0x0000001eU)))) 
            | (7U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                      >> 0x0000001eU)))))
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum)
            : ((1U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__isum 
                                >> 0x00000020U))) ? 0xc0000000U
                : 0x3fffffffU));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10 
        = (0x000fffffU & VL_SHIFTRS_III(20,32,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp, 0x0000000fU));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_9 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_10)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_9;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_q 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom
        [vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr];
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[0U] = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[1U] = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[2U] = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_a = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_b = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_c = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ca = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cb = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__start) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[0U] = 1U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[1U] = 0U;
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[2U] = 0U;
        } else {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[0U] 
                = (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                   << 1U);
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[1U] 
                = ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU) | (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                       << 1U));
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[2U] 
                = ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                    >> 0x0000001fU) | (2U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U] 
                                             << 1U)));
        }
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((::IData)((0U != (0x0099a300U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x0000000dU)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 8U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 9U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000000fU)))) {
                                if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq 
                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                                }
                            }
                            if ((0x00008000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000001aU)))) {
                                if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd 
                                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open)
                                            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd_set)
                                            : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16));
                                }
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000001dU)))) {
                                    if ((0x40000000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq 
                                            = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open)
                                                ? 0U
                                                : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16));
                                    }
                                }
                            }
                        }
                    }
                }
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000001eU)))) {
                                    if ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                         >> 0x0000001fU)) {
                                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16 
                                            = (0x0000ffffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ca)));
                                        __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_15 
                                            = (VL_GTS_III(32, 0U, 
                                                          VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16)))
                                                ? 0U
                                                : (
                                                   VL_LTS_III(32, 0x00000384U, 
                                                              VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16)))
                                                    ? 0x00000384U
                                                    : 
                                                   (0x000007ffU 
                                                    & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_16))));
                                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_a 
                                            = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_15;
                                    }
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000001fU)))) {
                                        if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                            __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18 
                                                = (0x0000ffffU 
                                                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cb)));
                                            __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_17 
                                                = (
                                                   VL_GTS_III(32, 0U, 
                                                              VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18)))
                                                    ? 0U
                                                    : 
                                                   (VL_LTS_III(32, 0x00000384U, 
                                                               VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18)))
                                                     ? 0x00000384U
                                                     : 
                                                    (0x000007ffU 
                                                     & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_18))));
                                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_b 
                                                = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_17;
                                        }
                                        if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U]))) {
                                            if ((2U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20 
                                                    = 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16) 
                                                        + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cc)));
                                                __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_19 
                                                    = 
                                                    (VL_GTS_III(32, 0U, 
                                                                VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20)))
                                                      ? 0U
                                                      : 
                                                     (VL_LTS_III(32, 0x00000384U, 
                                                                 VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20)))
                                                       ? 0x00000384U
                                                       : 
                                                      (0x000007ffU 
                                                       & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__x_20))));
                                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_c 
                                                    = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_19;
                                            }
                                        }
                                    }
                                }
                                if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cc 
                                        = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc) 
                                                  + 
                                                  (0x00007fffU 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                                 >> 0x0000000fU));
                                }
                            }
                            if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cb 
                                    = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb) 
                                              + (0x00007fffU 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                             >> 0x0000000fU));
                            }
                        }
                        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ca 
                                = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa) 
                                          + (0x00007fffU 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                         >> 0x0000000fU));
                        }
                    }
                }
            }
        }
        if ((::IData)((0U != (0x00001c8fU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
            if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr 
                    = (0x000003ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle) 
                                      >> 6U));
            } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr 
                    = (0x000003ffU & ((::IData)(0x0100U) 
                                      + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle) 
                                         >> 6U)));
            } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                 >> 2U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 3U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 7U)))) {
                        if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr 
                                = (0x000003ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle_out) 
                                                  >> 6U));
                        } else if ((0x00000800U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rom_addr 
                                = (0x000003ffU & ((::IData)(0x0100U) 
                                                  + 
                                                  ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle_out) 
                                                   >> 6U)));
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_d 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__stuck_q 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vd)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vq)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fa_103;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fb_104;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__fc_105;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vq;
    __Vdfg_Regularize_4151 = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avd) 
                              > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__avq));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpr 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp;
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vmag 
        = (0x0001ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vbig) 
                          + (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall) 
                              >> 2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vsmall) 
                                        >> 3U))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[0U];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[1U];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[2U] 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh_92[2U];
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha 
        = (0x0000ffffU & VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__valpha), 1U));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14 
        = (0x000fffffU & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sum));
    __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_13 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__x_14)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16 
        = __Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_13;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sum 
        = (0x0003ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub)
                           ? (VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa) 
                              - VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb))
                           : (VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa) 
                              + VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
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
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                    }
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
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        }
    }
}

void Vdual_top___024root___nba_sequent__TOP__28(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__28\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_64;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_64 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_66;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_66 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_68;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_68 = 0;
    ::IData/*19:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_70;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_70 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_72;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_72 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73 = 0;
    ::SData/*10:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_74;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_74 = 0;
    ::SData/*15:0*/ __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75 = 0;
    ::CData/*0:0*/ __Vdfg_Regularize_4160;
    __Vdfg_Regularize_4160 = 0;
    ::VlWide<3>/*65:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284;
    VL_ZERO_W(66, __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284);
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285 = 0;
    ::IData/*31:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296 = 0;
    ::SData/*14:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[0U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U];
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[1U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U];
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[2U] 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__done = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst)))) {
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000001eU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000001fU)))) {
                                        if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U]))) {
                                            if ((2U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__done = 1U;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((::IData)((0U != (0x00279880U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 7U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000000bU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000000cU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000000fU)))) {
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                    >> 0x00000010U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                     >> 0x00000011U)))) {
                                                if (
                                                    (1U 
                                                     & (~ 
                                                        (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                         >> 0x00000012U)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off 
                                                        = 
                                                        (0x0000ffffU 
                                                         & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sum 
                                                            >> 1U));
                                                }
                                                if (
                                                    (0x00040000U 
                                                     & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mn 
                                                        = 
                                                        ((1U 
                                                          & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab)) 
                                                             & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gac))))
                                                          ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va)
                                                          : 
                                                         (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab) 
                                                           & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gbc)))
                                                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb)
                                                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc)));
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mx 
                                                        = 
                                                        (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab) 
                                                          & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gac))
                                                          ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va)
                                                          : 
                                                         (((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab)) 
                                                           & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gbc))
                                                           ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb)
                                                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc)));
                                                }
                                            }
                                            if ((0x00020000U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gbc 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc));
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gab 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb));
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__gac 
                                                    = 
                                                    VL_GTS_III(16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va), (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc));
                                            }
                                        }
                                        if ((0x00010000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                        }
                                    }
                                    if ((0x00008000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__valpha;
                                    }
                                }
                                if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ne 
                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                                }
                            }
                            if ((0x00000800U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__e 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                            }
                        }
                        if ((0x00000080U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vbeta 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                        }
                    }
                }
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pd 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p12;
                    }
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pqw 
                                    = (0x0001ffffU 
                                       & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p12)) 
                                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ff))));
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000001aU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000001dU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x0000001eU)))) {
                                        if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__a 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                                        }
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                    >> 1U)))) {
                                            if ((8U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__c 
                                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                     >> 3U)))) {
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__valpha 
                                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if ((::IData)((0U != (0x0099a300U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x0000000dU)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 8U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 9U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000000fU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x00000010U)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x00000013U)))) {
                                        if ((1U & (~ 
                                                   (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                    >> 0x00000014U)))) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                                = (0x00000001ffffffffULL 
                                                   & (VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d) 
                                                      + 
                                                      VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr)));
                                        }
                                        if ((0x00100000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq 
                                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                        }
                                    }
                                    if ((0x00080000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                    }
                                }
                            }
                        }
                        if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t3 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                        }
                    }
                    if ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                    }
                }
                if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q;
                }
            } else if ((1U & (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000018U)))) {
                    if ((0x02000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                            = (0x00000001ffffffffULL 
                               & (VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q) 
                                  + VL_EXTENDS_QI(33,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr)));
                    }
                }
            }
        }
        if ((::IData)((0U != (0x00001c8fU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
            if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U]))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 1U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 2U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 3U)))) {
                            if ((0x00000080U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t1 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15;
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 7U)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000000aU)))) {
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                                  >> 0x0000000bU)))) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2 
                                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q;
                                    }
                                }
                            }
                        }
                        if ((8U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q;
                        }
                    }
                    if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q;
                    }
                }
            }
        }
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d 
            = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286 = 0U;
    } else {
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295 
                                = (0x00007fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa) 
                                                  + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr));
                        }
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296 
                                    = (0x00007fffU 
                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb) 
                                          + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr));
                            }
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297 
                                        = (0x00007fffU 
                                           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc) 
                                              + vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr));
                                }
                            }
                        }
                    }
                }
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285 
                            = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__hold) 
                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open))
                                ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_d)
                                         ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d
                                         : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iclamp));
                    }
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((0x04000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286 
                                    = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__hold) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open))
                                        ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_q)
                                                 ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q
                                                 : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iclamp));
                            }
                        }
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d 
            = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d_285;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q_286;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_done 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__done;
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67 
        = (0x000fffffU & VL_SHIFTRS_III(20,32,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp, 0x0000000cU));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_66 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_67)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p12 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_66;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iclamp 
        = (((0U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                    >> 0x0000001eU)))) 
            | (7U == (7U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                      >> 0x0000001eU)))))
            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum)
            : ((1U & (::IData)((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__isum 
                                >> 0x00000020U))) ? 0xc0000000U
                : 0x3fffffffU));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65 
        = (0x000fffffU & VL_SHIFTRS_III(20,32,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp, 0x0000000fU));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_64 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_65)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_64;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_q 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom
        [vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr];
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[0U] = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[1U] = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[2U] = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_a = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_b = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_c = 0x01c2U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ca = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cb = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cc = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr = 0U;
    } else {
        if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__start) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[0U] = 1U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[1U] = 0U;
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[2U] = 0U;
        } else {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[0U] 
                = (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                   << 1U);
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[1U] 
                = ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU) | (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                       << 1U));
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[2U] 
                = ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                    >> 0x0000001fU) | (2U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U] 
                                             << 1U)));
        }
        if ((1U & (~ (::IData)((0U != (0x00001c8fU 
                                       & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
            if ((::IData)((0U != (0x0099a300U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x0000000dU)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 8U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 9U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000000fU)))) {
                                if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq 
                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                                }
                            }
                            if ((0x00008000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
            if ((1U & (~ (::IData)((0U != (0x0099a300U 
                                           & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))))) {
                if ((1U & (::IData)(((0U != (0x67000000U 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                     | (0U != (0x0000002aU 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000018U)))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                      >> 0x00000019U)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                          >> 0x0000001aU)))) {
                                if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd 
                                        = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open)
                                            ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd_set)
                                            : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16));
                                }
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                              >> 0x0000001dU)))) {
                                    if ((0x40000000U 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq 
                                            = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open)
                                                ? 0U
                                                : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16));
                                    }
                                }
                            }
                        }
                    }
                }
                if ((1U & (~ (::IData)(((0U != (0x67000000U 
                                                & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                        | (0U != (0x0000002aU 
                                                  & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U]))))))) {
                    if ((1U & (~ (::IData)((0U != (0x00279880U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
                        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                      >> 0x0000001cU)))) {
                            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                          >> 0x0000001dU)))) {
                                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                              >> 0x0000001eU)))) {
                                    if ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                         >> 0x0000001fU)) {
                                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71 
                                            = (0x0000ffffU 
                                               & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16) 
                                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ca)));
                                        __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_70 
                                            = (VL_GTS_III(32, 0U, 
                                                          VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71)))
                                                ? 0U
                                                : (
                                                   VL_LTS_III(32, 0x00000384U, 
                                                              VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71)))
                                                    ? 0x00000384U
                                                    : 
                                                   (0x000007ffU 
                                                    & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_71))));
                                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_a 
                                            = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_70;
                                    }
                                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                                                  >> 0x0000001fU)))) {
                                        if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                            __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73 
                                                = (0x0000ffffU 
                                                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16) 
                                                      + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cb)));
                                            __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_72 
                                                = (
                                                   VL_GTS_III(32, 0U, 
                                                              VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73)))
                                                    ? 0U
                                                    : 
                                                   (VL_LTS_III(32, 0x00000384U, 
                                                               VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73)))
                                                     ? 0x00000384U
                                                     : 
                                                    (0x000007ffU 
                                                     & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_73))));
                                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_b 
                                                = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_72;
                                        }
                                        if ((1U & (~ vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U]))) {
                                            if ((2U 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U])) {
                                                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75 
                                                    = 
                                                    (0x0000ffffU 
                                                     & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16) 
                                                        + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cc)));
                                                __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_74 
                                                    = 
                                                    (VL_GTS_III(32, 0U, 
                                                                VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75)))
                                                      ? 0U
                                                      : 
                                                     (VL_LTS_III(32, 0x00000384U, 
                                                                 VL_EXTENDS_II(32,16, (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75)))
                                                       ? 0x00000384U
                                                       : 
                                                      (0x000007ffU 
                                                       & (::IData)(__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__x_75))));
                                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_c 
                                                    = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__lim__Vfuncout_74;
                                            }
                                        }
                                    }
                                }
                                if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cc 
                                        = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc) 
                                                  + 
                                                  (0x00007fffU 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                                 >> 0x0000000fU));
                                }
                            }
                            if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cb 
                                    = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb) 
                                              + (0x00007fffU 
                                                 & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                             >> 0x0000000fU));
                            }
                        }
                        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ca 
                                = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa) 
                                          + (0x00007fffU 
                                             & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr)) 
                                         >> 0x0000000fU));
                        }
                    }
                }
            }
        }
        if ((::IData)((0U != (0x00001c8fU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
            if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr 
                    = (0x000003ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle) 
                                      >> 6U));
            } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr 
                    = (0x000003ffU & ((::IData)(0x0100U) 
                                      + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle) 
                                         >> 6U)));
            } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                 >> 2U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 3U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 7U)))) {
                        if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr 
                                = (0x000003ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle_out) 
                                                  >> 6U));
                        } else if ((0x00000800U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rom_addr 
                                = (0x000003ffU & ((::IData)(0x0100U) 
                                                  + 
                                                  ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle_out) 
                                                   >> 6U)));
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_d 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__stuck_q 
        = ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq) 
             >> 0x0000000fU) & (0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq))) 
           | ((~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq) 
                  >> 0x0000000fU)) & (0x7fffU == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vd)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq 
        = (0x0000ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq))
                           ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq))
                           : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vq)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_a 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_a;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fa_295;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_b 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_b;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fb_296;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_c 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cmp_c;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__fc_297;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_vq 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vq;
    __Vdfg_Regularize_4160 = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avd) 
                              > (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__avq));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpr 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp;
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
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vmag 
        = (0x0001ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vbig) 
                          + (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall) 
                              >> 2U) + ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vsmall) 
                                        >> 3U))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[0U];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[1U];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[2U] 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh_284[2U];
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha 
        = (0x0000ffffU & VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__valpha), 1U));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69 
        = (0x000fffffU & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sum));
    __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_68 
        = (0x0000ffffU & (((0U == (0x0000001fU & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69 
                                                  >> 0x0fU))) 
                           | (0x1fU == (0x0000001fU 
                                        & (__Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69 
                                           >> 0x0fU))))
                           ? __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69
                           : ((0x00080000U & __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__x_69)
                               ? 0x8000U : 0x7fffU)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16 
        = __Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sat16__Vfuncout_68;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sum 
        = (0x0003ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub)
                           ? (VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa) 
                              - VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb))
                           : (VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa) 
                              + VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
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
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                    }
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
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 1U;
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xsub_n = 0U;
        }
    }
}

void Vdual_top___024root___nba_sequent__TOP__29(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__29\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr_510;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr_510 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr_510 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_req = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault = 0U;
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_m) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dir;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_offset;
    }
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_f) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kff;
    }
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kp;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ki;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                      >> 3U)))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                      >> 7U)))) {
                            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr_510 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr;
                            }
                        }
                        if ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                          >> 5U)))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat = 1U;
                                                }
                                            }
                                        }
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault 
                                                        = 
                                                        (1U 
                                                         & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value) 
                                                            >> 1U));
                                                }
                                            }
                                        }
                                    }
                                }
                                if ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value));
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
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_req = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we = 1U;
                }
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__held 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rd;
                    }
                } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr = 2U;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata 
                        = (0x000000ffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__held));
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we = 1U;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr = 1U;
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata 
                        = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__held) 
                                          >> 8U));
                } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                     >> 7U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we = 1U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                  >> 7U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__held 
                                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rd;
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_req;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__hi = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_raddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__run_req 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs = 7U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g1 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g2 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_test 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__batt_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regen_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__target 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__aux 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_we 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_waddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max = 0x364eU;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd = 0U;
    } else {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 
                = ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                    ? 0U : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                             ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                                 ? 0U : 7U) : ((1U 
                                                & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                                                ? 0U
                                                : 9U)));
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 
                = ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                        ? 8U : ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))
                                 ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)
                                          ? 0U : 7U)))
                    : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                        ? 6U : 5U));
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 
                = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))
                    ? 4U : 3U);
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 = 2U;
        } else if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid) 
                     & (0x0110U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id))) 
                    & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc)))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 = 1U;
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q) 
                    & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)))) {
            __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491 = 0x0aU;
        }
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                      >> 3U)))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                      >> 7U)))) {
                            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506 = 1U;
                            }
                        }
                        if ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                          >> 5U)))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value));
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                    if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                                if ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs 
                                                        = 
                                                        (0x0000003fU 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value));
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset 
                                                        = 
                                                        (0x00001fffU 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value));
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value));
                                                }
                                            }
                                        }
                                    }
                                    if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                            if ((0x00000020U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__hi 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr = 2U;
                    }
                }
            } else {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid) 
                                       & (0x0110U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id))) 
                                      & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)))) {
                                __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506 = 0U;
                            }
                        }
                    }
                }
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr = 1U;
                    }
                } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid) 
                          & (0x0110U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id))) 
                         & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr = 0U;
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_raddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_raddr;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__heartbeat;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__clear_fault;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__run_req 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__run_req;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__dir;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g1 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g1;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g2 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__g2;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_test 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_test;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__batt_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__batt_max;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regen_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__regen_max;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__offset;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__target 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__target;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kff;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__iq_cmd;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__aux 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__aux;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__kp;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ki;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_start;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_we 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_we;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_waddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_waddr;
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__i_max;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_wdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_wdata;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__run_req;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__offset;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_cmd;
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
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ki;
    vlSelfRef.__Vdfg_Regularize_4152 = (((- (::IData)(
                                                      (1U 
                                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target) 
                                                          >> 0x0000000fU)))) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__target));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim 
        = ((0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))
            ? 0x00007fffU : (0x0000ffffU & (VL_GTS_III(32, 0U, 
                                                       VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit)))
                                             ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__limit))));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_max 
        = ((0x00007fffU < vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w)
            ? 0x00007fffU : (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_w));
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr = 0U;
    } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                         >> 3U)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                      >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata;
                }
            } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step)))) {
                if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid) 
                               & (0x0110U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id))) 
                              & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__addr 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr;
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_addr_510;
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__q_506;
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy = 0U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy = 0U;
    } else if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                      >> 2U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step) 
                          >> 1U)))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__busy = 1U;
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__step_491;
}

void Vdual_top___024root___nba_sequent__TOP__30(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_sequent__TOP__30\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    ::CData/*3:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 = 0;
    ::CData/*0:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595 = 0;
    ::CData/*7:0*/ __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr_599;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr_599 = 0;
    // Body
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr_599 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step;
    __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_req = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault = 0U;
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_m) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dir;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_offset;
    }
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_f) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kff;
    }
    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load) 
         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst)))) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kp;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ki;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start = 0U;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we = 0U;
    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                      >> 3U)))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                      >> 7U)))) {
                            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr_599 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr;
                            }
                        }
                        if ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                          >> 5U)))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat = 1U;
                                                }
                                            }
                                        }
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault 
                                                        = 
                                                        (1U 
                                                         & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value) 
                                                            >> 1U));
                                                }
                                            }
                                        }
                                    }
                                }
                                if ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value));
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
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                          >> 2U)))) {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_req = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we = 1U;
                }
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__held 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rd;
                    }
                } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr = 2U;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata 
                        = (0x000000ffU & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__held));
                }
            }
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we = 1U;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr = 1U;
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata 
                        = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__held) 
                                          >> 8U));
                } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                     >> 7U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we = 1U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr = 0U;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                  >> 7U)))) {
                        if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)))) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__held 
                                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rd;
                        }
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_req;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst) {
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 = 0U;
        __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__hi = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_raddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__run_req 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs = 7U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g1 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2 = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g2 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_test 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__batt_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regen_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__target 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__aux 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki = 0U;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_we 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_waddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max = 0x364eU;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd = 0U;
    } else {
        if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 
                = ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                    ? 0U : ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                             ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                                 ? 0U : 7U) : ((1U 
                                                & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                                                ? 0U
                                                : 9U)));
        } else if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 
                = ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                    ? ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                        ? 8U : ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))
                                 ? 0U : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)
                                          ? 0U : 7U)))
                    : ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                        ? 6U : 5U));
        } else if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 
                = ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))
                    ? 4U : 3U);
        } else if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 = 2U;
        } else if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid) 
                     & (0x0100U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id))) 
                    & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc)))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 = 1U;
        } else if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q) 
                    & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)))) {
            __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580 = 0x0aU;
        }
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                      >> 3U)))) {
            if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                      >> 7U)))) {
                            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595 = 1U;
                            }
                        }
                        if ((0x00000080U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                          >> 5U)))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value));
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                    if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                                if ((0x00000010U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs 
                                                        = 
                                                        (0x0000003fU 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value));
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset 
                                                        = 
                                                        (0x00001fffU 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value));
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir 
                                                        = 
                                                        (1U 
                                                         & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value));
                                                }
                                            }
                                        }
                                    }
                                    if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                        if ((4U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                            if ((2U 
                                                 & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                            if ((0x00000020U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr))) {
                                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                              >> 4U)))) {
                                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                  >> 3U)))) {
                                        if ((1U & (~ 
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                    >> 2U)))) {
                                            if ((1U 
                                                 & (~ 
                                                    ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr) 
                                                     >> 1U)))) {
                                                if (
                                                    (1U 
                                                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr)))) {
                                                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max 
                                                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__hi 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr = 2U;
                    }
                }
            } else {
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                              >> 1U)))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid) 
                                       & (0x0100U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id))) 
                                      & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)))) {
                                __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595 = 0U;
                            }
                        }
                    }
                }
                if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr = 1U;
                    }
                } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                    if ((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid) 
                          & (0x0100U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id))) 
                         & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr = 0U;
                    }
                }
            }
        }
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_raddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_raddr;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__heartbeat;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__clear_fault;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__run_req 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__run_req;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__pairs 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__pairs;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__dir 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__dir;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g1 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g1;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g2 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__g2;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_test 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_test;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__batt_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__batt_max;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regen_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__regen_max;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__offset 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__offset;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__target 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__target;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kff 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kff;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__iq_cmd;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__aux 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__aux;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kp 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__kp;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ki 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ki;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_start;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_we 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_we;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_waddr 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_waddr;
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_max 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__i_max;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_wdata 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_wdata;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run_req 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__run_req;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pairs 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__pairs;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__dir 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__dir;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__batt_max;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regen_max;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__offset 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__offset;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kff 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kff;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__iq_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aux 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__aux;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ki;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_max;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_cmd 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id_cmd;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__heartbeat 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__heartbeat;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__clear_fault 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__clear_fault;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g1 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g1;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g2 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__g2;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__target;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_cmd;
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
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__kp;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki 
        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ki;
    vlSelfRef.__Vdfg_Regularize_4161 = (((- (::IData)(
                                                      (1U 
                                                       & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target) 
                                                          >> 0x0000000fU)))) 
                                         << 0x00000010U) 
                                        | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__target));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim 
        = ((0x8000U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))
            ? 0x00007fffU : (0x0000ffffU & (VL_GTS_III(32, 0U, 
                                                       VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit)))
                                             ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))
                                             : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__limit))));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_max 
        = ((0x00007fffU < vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w)
            ? 0x00007fffU : (0x0000ffffU & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_w));
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr = 0U;
    } else if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                         >> 3U)))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                      >> 2U)))) {
            if ((2U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata;
                }
            } else if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step)))) {
                if ((1U & (~ (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid) 
                               & (0x0100U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id))) 
                              & (3U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__addr 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr;
                    }
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_addr_599;
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__q_595;
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_done) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy = 0U;
    }
    if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy = 0U;
    } else if ((8U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                      >> 2U)))) {
            if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step) 
                          >> 1U)))) {
                if ((1U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step))) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__busy = 1U;
                }
            }
        }
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step 
        = __Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__step_580;
}

void Vdual_top___024root___nba_comb__TOP__24(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__24\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fw_n 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw)) 
                          + VL_SHIFTRS_III(18,18,32, 
                                           (0x0003ffffU 
                                            & ((::IData)(0x0000799aU) 
                                               - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__vmag)), 5U)));
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ic)));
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
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & ((0x00001000U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                                   ? 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15))
                                                   : 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t3))));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__iq)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                            = (0x0001ffffU & ((0x04000000U 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                               ? (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_d 
                                                  >> 0x0fU)
                                               : (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__integ_q 
                                                  >> 0x0fU)));
                    }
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
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__half_alpha)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mn)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__off)));
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15)));
        }
    }
}

void Vdual_top___024root___nba_comb__TOP__28(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__28\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fw_n 
        = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw)) 
                          + VL_SHIFTRS_III(18,18,32, 
                                           (0x0003ffffU 
                                            & ((::IData)(0x0000799aU) 
                                               - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__vmag)), 5U)));
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ic)));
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
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & ((0x00001000U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                                   ? 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15))
                                                   : 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t3))));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__iq)));
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                             >> 0x00000014U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000015U)))) {
                if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                              >> 0x00000016U)))) {
                    if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                                  >> 0x00000017U)))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                            = (0x0001ffffU & ((0x04000000U 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                               ? (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_d 
                                                  >> 0x0fU)
                                               : (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__integ_q 
                                                  >> 0x0fU)));
                    }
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
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__half_alpha)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mn)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__off)));
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xb_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15)));
        }
    }
}

void Vdual_top___024root___nba_comb__TOP__32(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__32\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0x49e7U;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ki;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__kp;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__sin2;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__cos2;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])
                        ? 0x6edaU : 0x9126U);
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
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
                            }
                        }
                    }
                }
            }
        }
    } else if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__b 
        = ((0x00030000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mb_n));
}

void Vdual_top___024root___nba_comb__TOP__38(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__38\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0x49e7U;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ki;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__kp;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__sin2;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__cos2;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n 
                    = ((0x00000100U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])
                        ? 0x6edaU : 0x9126U);
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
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
                            }
                        }
                    }
                }
            }
        }
    } else if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n = 0x0207U;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__b 
        = ((0x00030000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mb_n));
}

void Vdual_top___024root___nba_comb__TOP__49(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__49\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ibeta;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__errq;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vbeta;
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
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
                                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
        }
    } else if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n 
            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__s16;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__a 
        = ((0x07ff0000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ma_n));
}

void Vdual_top___024root___nba_comb__TOP__50(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__50\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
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
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & ((0x00001000U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                                   ? 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__t1))
                                                   : 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__p15))));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__id_ref)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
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
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                            = (0x0001ffffU & ((0x04000000U 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                               ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pd))
                                               : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__pqw));
                    }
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
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__a)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__c)));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__e)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ne)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mx)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__va)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vb)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vc)));
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        }
    }
}

void Vdual_top___024root___nba_comb__TOP__51(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__51\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 2U)))) {
            if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000020U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
            } else if ((0x00000040U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia;
            } else if ((0x00000200U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta;
            } else if ((0x00000400U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ibeta;
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                      >> 0x00000010U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                          >> 0x00000011U)))) {
                if ((0x00100000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00200000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errd;
                } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq;
                } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
                    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                        = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__errq;
                }
            }
        }
    } else if ((1U & (::IData)(((0U != (0xc0000000U 
                                        & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) 
                                | (0U != (0x00000317U 
                                          & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))))) {
        if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U] 
                    >> 0x0000001fU)) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd;
        } else if ((2U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vq;
        } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                             >> 2U)))) {
            if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                          >> 4U)))) {
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vbeta;
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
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
                                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
                                    = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
                            }
                        }
                    }
                }
            }
        }
    } else if ((0x08000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n 
            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__s16;
    }
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__a 
        = ((0x07ff0000U & ((- (::IData)((1U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n) 
                                               >> 0x0000000fU)))) 
                           << 0x00000010U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ma_n));
}

void Vdual_top___024root___nba_comb__TOP__52(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__52\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0U;
    if ((::IData)((0U != (0x00003674U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((4U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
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
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & ((0x00001000U 
                                                   & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                                   ? 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__t1))
                                                   : 
                                                  VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__p15))));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x0cf30000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])))) {
        if ((0x00010000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__id_ref)));
        } else if ((0x00020000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])) {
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
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                            = (0x0001ffffU & ((0x04000000U 
                                               & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[0U])
                                               ? VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pd))
                                               : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__pqw));
                    }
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
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__a)));
                        } else if ((0x00000010U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
                            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__c)));
                        }
                    }
                }
            }
        }
    } else if ((::IData)((0U != (0x07c83000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])))) {
        if ((0x00001000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__e)));
        } else if ((0x00002000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ne)));
        } else if ((0x00080000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mx)));
        } else if ((0x00400000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__va)));
        } else if ((0x00800000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vb)));
        } else if ((0x01000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n 
                = (0x0001ffffU & VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vc)));
        }
    } else if ((1U & (~ (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U] 
                         >> 0x0000001bU)))) {
        if ((0x10000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        } else if ((0x20000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        } else if ((0x40000000U & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__oh[1U])) {
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__xa_n = 0x000001c2U;
        }
    }
}

void Vdual_top___024root___nba_comb__TOP__69(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__69\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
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
}

void Vdual_top___024root___nba_comb__TOP__70(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___nba_comb__TOP__70\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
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
}

void Vdual_top___024root___nba_sequent__TOP__2(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__3(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__4(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__5(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__6(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__7(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__10(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__11(Vdual_top___024root* vlSelf);
void Vdual_top___024root___nba_sequent__TOP__18(Vdual_top___024root* vlSelf);

void Vdual_top___024root___eval_body__nba(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_body__nba\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((((0x0000000000000800ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__0
            ::CData/*2:0*/ __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz_188;
            __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz_188 = 0;
            ::SData/*12:0*/ __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189;
            __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189 = 0;
            __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz_188 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz;
            __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count;
            __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz_188 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__z));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__a));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__b));
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189 = 0U;
            } else if ((::IData)((2U == (6U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz))))) {
                __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189 = 0U;
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__step) {
                __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189 
                    = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__fwd)
                                       ? ((0x1fffU 
                                           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count))
                                           ? 0U : ((::IData)(1U) 
                                                   + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count)))
                                       : ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count))
                                           ? 0x00001fffU
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count) 
                                              - (::IData)(1U)))));
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz 
                = __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sz_188;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count 
                = __Vinline_0__nba_sequent__TOP__0___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count_189;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__step 
                = (1U & VL_REDXOR_32((3U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa) 
                                             ^ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb)) 
                                            >> 1U))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__fwd 
                = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sa) 
                          >> 1U) ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__sb) 
                                    >> 2U)));
        }
    }
    if ((((0x0000000000800000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__1
            ::CData/*2:0*/ __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz_380;
            __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz_380 = 0;
            ::SData/*12:0*/ __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381;
            __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381 = 0;
            __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz_380 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz;
            __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count;
            __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz_380 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__z));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__a));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb 
                = ((6U & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb) 
                          << 1U)) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__b));
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381 = 0U;
            } else if ((::IData)((2U == (6U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz))))) {
                __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381 = 0U;
            } else if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__step) {
                __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381 
                    = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__fwd)
                                       ? ((0x1fffU 
                                           == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count))
                                           ? 0U : ((::IData)(1U) 
                                                   + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count)))
                                       : ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count))
                                           ? 0x00001fffU
                                           : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count) 
                                              - (::IData)(1U)))));
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz 
                = __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sz_380;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count 
                = __Vinline_0__nba_sequent__TOP__1___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count_381;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__step 
                = (1U & VL_REDXOR_32((3U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa) 
                                             ^ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb)) 
                                            >> 1U))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__fwd 
                = (1U & (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sa) 
                          >> 1U) ^ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__sb) 
                                    >> 2U)));
        }
    }
    if ((((0x0000000000000200ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__2(vlSelf);
    }
    if ((((0x0000000000200000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__3(vlSelf);
    }
    if ((((0x0000000010000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__4(vlSelf);
    }
    if ((((0x0000000040000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__5(vlSelf);
    }
    if ((((0x0000000000000400ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__6(vlSelf);
    }
    if ((((0x0000000000400000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__7(vlSelf);
    }
    if ((((4ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__8
            ::SData/*10:0*/ __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62;
            __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63;
            __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63 = 0;
            __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt;
            __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__sample = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__valley = 0U;
            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst)))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up) {
                    if ((0x0383U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__sample = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up)))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__valley = 1U;
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ha 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ca)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__la 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ca)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hb 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cb)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lb 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cb)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hc 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cc)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lc 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cc)));
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62 = 0U;
                __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63 = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ca = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cb = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cc = 0U;
            } else {
                if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up) {
                    __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62 
                        = (0x000007ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt)));
                    if ((0x0383U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63 = 0U;
                    }
                } else {
                    __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62 
                        = (0x000007ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt) 
                                          - (::IData)(1U)));
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63 = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up)))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ca 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_a;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cb 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_b;
                        vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cc 
                            = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cmp_c;
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__valley 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__valley;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up 
                = __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__up_63;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt 
                = __Vinline_0__nba_sequent__TOP__8___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__cnt_62;
        }
    }
    if ((((0x0000000000004000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__9
            ::SData/*10:0*/ __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254;
            __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255;
            __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255 = 0;
            __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt;
            __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__sample = 0U;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__valley = 0U;
            if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst)))) {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up) {
                    if ((0x0383U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__sample = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up)))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__valley = 1U;
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ha 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ca)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__la 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ca)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hb 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cb)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lb 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cb)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hc 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      < (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cc)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lc 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                      >= (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cc)));
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254 = 0U;
                __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255 = 1U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ca = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cb = 0U;
                vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cc = 0U;
            } else {
                if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up) {
                    __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254 
                        = (0x000007ffU & ((::IData)(1U) 
                                          + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt)));
                    if ((0x0383U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255 = 0U;
                    }
                } else {
                    __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254 
                        = (0x000007ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt) 
                                          - (::IData)(1U)));
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255 = 1U;
                    }
                }
                if ((1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up)))) {
                    if ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt))) {
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ca 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_a;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cb 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_b;
                        vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cc 
                            = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cmp_c;
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__valley 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__valley;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up 
                = __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__up_255;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt 
                = __Vinline_0__nba_sequent__TOP__9___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__cnt_254;
        }
    }
    if ((((2ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__10(vlSelf);
    }
    if ((((0x0000000000002000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__11(vlSelf);
    }
    if ((((8ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__12
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 = 0;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h;
            __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73 = 0U;
                __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t 
                = __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_75;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h 
                = __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_73;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l 
                = __Vinline_0__nba_sequent__TOP__12___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_74;
        }
    }
    if ((((0x0000000000000010ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__13
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 = 0;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h;
            __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76 = 0U;
                __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t 
                = __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_78;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h 
                = __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_76;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l 
                = __Vinline_0__nba_sequent__TOP__13___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_77;
        }
    }
    if ((((0x0000000000000020ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__14
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 = 0;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h;
            __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79 = 0U;
                __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t 
                = __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_81;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h 
                = __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_79;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l 
                = __Vinline_0__nba_sequent__TOP__14___Vdly__dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_80;
        }
    }
    if ((((0x0000000000008000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__15
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 = 0;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h;
            __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265 = 0U;
                __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t 
                = __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__t_267;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h 
                = __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h_265;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l 
                = __Vinline_0__nba_sequent__TOP__15___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l_266;
        }
    }
    if ((((0x0000000000010000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__16
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 = 0;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h;
            __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268 = 0U;
                __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t 
                = __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__t_270;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h 
                = __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h_268;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l 
                = __Vinline_0__nba_sequent__TOP__16___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l_269;
        }
    }
    if ((((0x0000000000020000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_sequent__TOP__17
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271 = 0;
            ::CData/*0:0*/ __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272 = 0;
            ::CData/*7:0*/ __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 = 0;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h;
            __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l;
            if (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__rst) {
                __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 = 0x0fU;
                __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271 = 0U;
                __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272 = 0U;
            } else {
                if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h) 
                     & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h)))) {
                    __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 = 0x0fU;
                    __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271 = 0U;
                } else {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 = 0x0fU;
                    } else if ((0U != (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                        __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273 
                            = (0x000000ffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t) 
                                              - (::IData)(1U)));
                    }
                    if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                                  & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))))) {
                        if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)))) {
                                __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271 = 1U;
                            }
                        }
                    }
                }
                if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h) 
                              & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h)))))) {
                    if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l) 
                         & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l)))) {
                        __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272 = 0U;
                    } else if ((0U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t))) {
                        if ((1U & (~ ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h) 
                                      & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)))))) {
                            if (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l) 
                                 & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)))) {
                                __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272 = 1U;
                            }
                        }
                    }
                }
            }
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t 
                = __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__t_273;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h 
                = __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h_271;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l 
                = __Vinline_0__nba_sequent__TOP__17___Vdly__dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l_272;
        }
    }
    if ((((0x0000000002000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__18(vlSelf);
    }
    if ((((0x0000000000001000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__19(vlSelf);
    }
    if ((((0x0000000001000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__20(vlSelf);
    }
    if ((((0x0000000000000100ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__21(vlSelf);
    }
    if ((((0x0000000000100000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__22(vlSelf);
    }
    if ((((0x0000000000000080ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__23(vlSelf);
    }
    if ((((0x0000000000080000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__24(vlSelf);
    }
    if ((((1ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__25(vlSelf);
    }
    if ((((0x0000000004000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__26(vlSelf);
    }
    if ((((0x0000000000000040ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__27(vlSelf);
    }
    if ((((0x0000000000040000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__28(vlSelf);
    }
    if ((((0x0000000008000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__29(vlSelf);
    }
    if ((((0x0000000020000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_sequent__TOP__30(vlSelf);
    }
    if ((((0x0000000050000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__0
            vlSelfRef.dual_top__DOT__tx = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can_tx) 
                                            << 1U) 
                                           | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can_tx));
            vlSelfRef.dual_top__DOT__can_tx = (3U == (::IData)(vlSelfRef.dual_top__DOT__tx));
            vlSelfRef.__VprimaryPorts.can_tx = vlSelfRef.dual_top__DOT__can_tx;
        }
    }
    if ((((0x0000000000400400ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__1
            vlSelfRef.dual_top__DOT__pos_v = (((::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__position)) 
                                               << 0x00000020U) 
                                              | (::QData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__position)));
            vlSelfRef.dual_top__DOT__speed_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__speed) 
                                                 << 0x00000010U) 
                                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__speed));
        }
    }
    if ((((4ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__2
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__sample;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hc;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lc;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__hb;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__lb;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__ha;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__la;
        }
    }
    if ((((0x0000000000000200ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__3
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__state;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__stopping 
                = (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fpga_en 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run;
        }
    }
    if ((((0x0000000000000800ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__4
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__enc__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_count 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_count 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_count;
        }
    }
    if ((((0x0000000000004000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__5
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__sample;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hc;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lc;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__hb;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__lb;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_h 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__ha;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__want_l 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__la;
        }
    }
    if ((((0x0000000000200000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__6
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__state;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__stopping 
                = (2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fpga_en 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run;
        }
    }
    if ((((0x0000000000002002ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__7
            vlSelfRef.dual_top__DOT__trip_reset = (
                                                   ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__trip_reset) 
                                                    << 1U) 
                                                   | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__trip_reset));
            vlSelfRef.__VprimaryPorts.trip_reset = vlSelfRef.dual_top__DOT__trip_reset;
        }
    }
    if ((((0x0000000000800000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__8
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__enc__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_count 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_count 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_count;
        }
    }
    if ((((0x0000000000000038ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__9
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inh 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                    << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                               << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inl 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                    << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                               << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inh 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inh;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inl 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__inl;
        }
    }
    if ((((0x0000000000038000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__10
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inh 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__h) 
                    << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__h) 
                               << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__h)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inl 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__dc__DOT__l) 
                    << 2U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__db__DOT__l) 
                               << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__da__DOT__l)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inh 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inh;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inl 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__inl;
        }
    }
    if ((((0x0000000000001002ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__11
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8 = 0;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_a;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d0;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_1) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_2)));
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia 
                = __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_0;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_b;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d1;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_4) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_5)));
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib 
                = __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_3;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zero_c;
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__d2;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__code_7) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__zero_8)));
            __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ic_read 
                = __Vinline_0__nba_comb__TOP__11___Vfunc_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__centred__Vfuncout_6;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ia 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ia 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nsum 
                = (0x0001ffffU & (- (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia)) 
                                     + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib)))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ib 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__left_over 
                = (0x0003ffffU & (((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ia))) 
                                   + ((0x01ffffffU 
                                       & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib))) 
                                      + (0x01ffffffU 
                                         & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_last))))) 
                                  - (0x01ffffffU & 
                                     VL_SHIFTRS_III(25,25,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__c_back, 8U))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__ib 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ib;
        }
    }
    if ((((2ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__12
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc__DOT__sample 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__sample_late;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__start 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__go;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__ff 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ff;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle_s;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__angle_out 
                = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__angle) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__turn)));
        }
    }
    if ((((0x0000000001001000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__13
            vlSelfRef.dual_top__DOT__adc_sclk = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_sclk) 
                                                  << 1U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_sclk));
            vlSelfRef.dual_top__DOT__adc_cs_n = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_cs_n) 
                                                  << 1U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_cs_n));
            vlSelfRef.dual_top__DOT__adc_mosi = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_mosi) 
                                                  << 1U) 
                                                 | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_mosi));
            vlSelfRef.dual_top__DOT__tick_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_tick) 
                                                << 1U) 
                                               | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_tick));
            vlSelfRef.__VprimaryPorts.adc_sclk = vlSelfRef.dual_top__DOT__adc_sclk;
            vlSelfRef.__VprimaryPorts.adc_cs_n = vlSelfRef.dual_top__DOT__adc_cs_n;
            vlSelfRef.__VprimaryPorts.adc_mosi = vlSelfRef.dual_top__DOT__adc_mosi;
        }
    }
    if ((((0x0000000001002000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__14
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61 = 0;
            ::SData/*11:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62 = 0;
            ::SData/*15:0*/ __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63 = 0;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_a;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d0;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_56) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_57)));
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia 
                = __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_55;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_b;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d1;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_59) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_60)));
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib 
                = __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_58;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zero_c;
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__d2;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x 
                = (0x0003ffffU & (((::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__code_62) 
                                   << 4U) - (::IData)(__Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__zero_63)));
            __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61 
                = (VL_LTS_III(18, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                    ? 0x00007fffU : (VL_GTS_III(18, 0x00038000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)
                                      ? 0x00008000U
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vstatic__x)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ic_read 
                = __Vinline_0__nba_comb__TOP__14___Vfunc_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__centred__Vfuncout_61;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ia 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ia 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nsum 
                = (0x0001ffffU & (- (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia)) 
                                     + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib)))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ib 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__left_over 
                = (0x0003ffffU & (((0x01ffffffU & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ia))) 
                                   + ((0x01ffffffU 
                                       & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib))) 
                                      + (0x01ffffffU 
                                         & VL_EXTENDS_II(25,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_last))))) 
                                  - (0x01ffffffU & 
                                     VL_SHIFTRS_III(25,25,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__c_back, 8U))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__ib 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ib;
        }
    }
    if ((((0x0000000000002000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__15
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc__DOT__sample 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__sample_late;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__start 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__go;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__ff 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ff;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle_s;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__angle_out 
                = (0x0000ffffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__angle) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__turn)));
        }
    }
    if ((((0x0000000002000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__16
            vlSelfRef.dual_top__DOT__s_dv = vlSelfRef.dual_top__DOT__ident__DOT__r_dv;
            vlSelfRef.dual_top__DOT__s_di = vlSelfRef.dual_top__DOT__ident__DOT__r_di;
            vlSelfRef.dual_top__DOT__s_dvq = vlSelfRef.dual_top__DOT__ident__DOT__r_dvq;
            vlSelfRef.dual_top__DOT__s_ds = vlSelfRef.dual_top__DOT__ident__DOT__r_ds;
            vlSelfRef.dual_top__DOT__s_tau = vlSelfRef.dual_top__DOT__ident__DOT__r_tau;
            vlSelfRef.dual_top__DOT__s_moved = vlSelfRef.dual_top__DOT__ident__DOT__r_moved;
            vlSelfRef.dual_top__DOT__s_flags = vlSelfRef.dual_top__DOT__ident__DOT__flags;
            vlSelfRef.dual_top__DOT__s_active = vlSelfRef.dual_top__DOT__ident__DOT__active;
            vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__a 
                = ((0x06000000U & ((- (::IData)((1U 
                                                 & (vlSelfRef.dual_top__DOT__ident__DOT__mu_a 
                                                    >> 0x00000018U)))) 
                                   << 0x00000019U)) 
                   | vlSelfRef.dual_top__DOT__ident__DOT__mu_a);
            vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__b 
                = ((0x00020000U & (vlSelfRef.dual_top__DOT__ident__DOT__mu_b 
                                   << 1U)) | vlSelfRef.dual_top__DOT__ident__DOT__mu_b);
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_pairs 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_pairs;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_dir 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_dir;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_offset 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_offset;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kff 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kff;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_kp 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_kp;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_ki 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_ki;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_pairs 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_pairs;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_dir 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_dir;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_offset 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_offset;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kff 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kff;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_kp 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_kp;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_ki 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_ki;
        }
    }
    if ((((0x0000000002000001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__17
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_m 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load_m));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_f 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load_f));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load 
                = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_m 
                = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load_m));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_f 
                = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_load_f));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_open 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_open));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_open 
                = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_open));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_force 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_steer));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_force 
                = ((::IData)(vlSelfRef.dual_top__DOT__sel) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_steer));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active 
                = ((~ (::IData)(vlSelfRef.dual_top__DOT__sel)) 
                   & (::IData)(vlSelfRef.dual_top__DOT__s_active));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active 
                = ((::IData)(vlSelfRef.dual_top__DOT__s_active) 
                   & (::IData)(vlSelfRef.dual_top__DOT__sel));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_m 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_m;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__ident_load_f 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_load_f;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_m 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_m;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__ident_load_f 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_load_f;
        }
    }
    if ((((1ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__18
            vlSelfRef.dual_top__DOT__ident__DOT__mul__DOT__rst 
                = vlSelfRef.dual_top__DOT__ident__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst 
                = vlSelfRef.dual_top__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst 
                = vlSelfRef.dual_top__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mul__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rst;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rst 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rst;
        }
    }
    if ((((0x0000000006000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__19
            vlSelfRef.dual_top__DOT__ident__DOT__area 
                = (0x000000ffffffffffULL & (vlSelfRef.dual_top__DOT__ident__DOT__mu 
                                            - (0x000003ffffffffffULL 
                                               & VL_EXTENDS_QQ(42,40, vlSelfRef.dual_top__DOT__ident__DOT__sum))));
        }
    }
    if ((((0x0000000004180000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__20
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_checked) 
                   & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_bad)) 
                      & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_checked) 
                         & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_bad)) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_mul_ok)))));
        }
    }
    if ((((0x0000000004000180ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__21
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_checked) 
                   & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_bad)) 
                      & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_checked) 
                         & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_bad)) 
                            & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_mul_ok)))));
        }
    }
    if ((((0x0000000002000002ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__22
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__vd_set 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_vd) 
                   & (- (::IData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed))));
        }
    }
    if ((((0x0000000000000080ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__23
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mp 
                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__mpw);
        }
    }
    if ((((0x0000000000000042ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__24(vlSelf);
    }
    if ((((0x0000000002002000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__25
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__vd_set 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_vd) 
                   & (- (::IData)((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed))));
        }
    }
    if ((((0x0000000000040040ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__26
            vlSelfRef.dual_top__DOT__done = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc_done) 
                                              << 1U) 
                                             | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc_done));
            vlSelfRef.dual_top__DOT__id_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__id) 
                                              << 0x00000010U) 
                                             | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__id));
            vlSelfRef.dual_top__DOT__vq_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_vq) 
                                              << 0x00000010U) 
                                             | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_vq));
        }
    }
    if ((((0x0000000000080000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__27
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mp 
                = (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__mpw);
        }
    }
    if ((((0x0000000000042000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__28(vlSelf);
    }
    if ((((0x0000000008000002ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__29
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room 
                = (0x0001ffffU & (VL_LTES_III(32, 0U, 
                                              VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt)))
                                   ? ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max)))
                                       ? 0x00007fffU
                                       : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__batt_max)) 
                                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt))))
                                   : ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max)))
                                       ? 0x00007fffU
                                       : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_batt)) 
                                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__regen_max))))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum 
                = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_cmd)) 
                                  + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_fw))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut_n 
                = (0x0003ffffU & (VL_SHIFTRS_III(18,18,32, 
                                                 (0x0003ffffU 
                                                  & VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room)), 3U) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__cut)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total 
                = (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)
                    ? 0x00008000U : (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)
                                      ? 0x00007fffU
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_sum)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid 
                = (0x0003ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total))
                                   ? (- ((0x00030000U 
                                          & ((- (::IData)(
                                                          (1U 
                                                           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total) 
                                                              >> 0x0000000fU)))) 
                                             << 0x00000010U)) 
                                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total)))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__id_total)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1 
                = (0x0003ffffU & ((VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max)) 
                                   - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid, 2U)) 
                                  - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid, 3U)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i 
                = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__i_max)) 
                                  - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim2 
                = (0x000fffffU & ((VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i) 
                                   << 1U) + (VL_SHIFTRS_III(20,20,32, 
                                                            (0x000fffffU 
                                                             & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i)), 1U) 
                                             + VL_SHIFTRS_III(20,20,32, 
                                                              (0x000fffffU 
                                                               & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i)), 3U))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_lim 
                = (0x0000ffffU & ((VL_GTES_III(18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__aid)
                                    ? vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim1
                                    : vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__lim2) 
                                  & (- (::IData)(VL_LTS_III(32, 0U, 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__room_i))))));
        }
    }
    if ((((0x0000000008000042ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__30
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
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__b 
                = ((0x00020000U & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b 
                                   << 1U)) | vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_b);
        }
    }
    if ((((0x0000000008000400ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__31
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__ma 
                = ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__phase))
                    ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g1)
                    : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__g2));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err_now 
                = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__mode))
                    ? (vlSelfRef.__Vdfg_Regularize_4152 
                       - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__position)
                    : (vlSelfRef.__Vdfg_Regularize_4152 
                       - vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__moved));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_lim 
                = (0x0000ffffU & (VL_GTS_IQQ(38, (0x0000003fffffffffULL 
                                                  & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next)), 
                                             (0x0000003fffffffffULL 
                                              & VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))))
                                   ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)
                                   : (VL_LTS_IQQ(38, 
                                                 (0x0000003fffffffffULL 
                                                  & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next)), 
                                                 (0x0000003fffffffffULL 
                                                  & (- 
                                                     VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)))))
                                       ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))
                                       : (::IData)(
                                                   (0x0000003fffffffffULL 
                                                    & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__i_next))))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__stuck 
                = ((VL_GTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now, 
                               (0x0000001fffffffffULL 
                                & VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim)))) 
                    & VL_LTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err))) 
                   | (VL_LTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__sum_now, 
                                 (0x0000001fffffffffULL 
                                  & (- VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__lim))))) 
                      & VL_GTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__err))));
        }
    }
    if ((((0x0000000008000040ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__32(vlSelf);
    }
    if ((((0x0000000010000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__33
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_valid 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_valid;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_id 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_id;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_dlc 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_dlc;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__rx_rdata;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__tx_done 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__can__DOT__tx_done;
        }
    }
    if ((((0x0000000028000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__34
            vlSelfRef.dual_top__DOT__itest_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__i_test) 
                                                 << 0x00000010U) 
                                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__i_test));
            vlSelfRef.dual_top__DOT__start_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_start) 
                                                 << 1U) 
                                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_start));
        }
    }
    if ((((0x0000000020002000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__35
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room 
                = (0x0001ffffU & (VL_LTES_III(32, 0U, 
                                              VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt)))
                                   ? ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max)))
                                       ? 0x00007fffU
                                       : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__batt_max)) 
                                          - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt))))
                                   : ((0U == VL_EXTENDS_II(32,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max)))
                                       ? 0x00007fffU
                                       : (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_batt)) 
                                          + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__regen_max))))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum 
                = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_cmd)) 
                                  + VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_fw))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut_n 
                = (0x0003ffffU & (VL_SHIFTRS_III(18,18,32, 
                                                 (0x0003ffffU 
                                                  & VL_EXTENDS_II(18,17, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room)), 3U) 
                                  + (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__cut)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total 
                = (VL_GTS_III(17, 0x00018000U, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)
                    ? 0x00008000U : (VL_LTS_III(17, 0x00007fffU, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)
                                      ? 0x00007fffU
                                      : (0x0000ffffU 
                                         & vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_sum)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid 
                = (0x0003ffffU & ((0x00008000U & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total))
                                   ? (- ((0x00030000U 
                                          & ((- (::IData)(
                                                          (1U 
                                                           & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total) 
                                                              >> 0x0000000fU)))) 
                                             << 0x00000010U)) 
                                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total)))
                                   : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__id_total)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1 
                = (0x0003ffffU & ((VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max)) 
                                   - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid, 2U)) 
                                  - VL_SHIFTRS_III(18,18,32, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid, 3U)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i 
                = (0x0003ffffU & (VL_EXTENDS_II(18,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__i_max)) 
                                  - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim2 
                = (0x000fffffU & ((VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i) 
                                   << 1U) + (VL_SHIFTRS_III(20,20,32, 
                                                            (0x000fffffU 
                                                             & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i)), 1U) 
                                             + VL_SHIFTRS_III(20,20,32, 
                                                              (0x000fffffU 
                                                               & VL_EXTENDS_II(20,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i)), 3U))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_lim 
                = (0x0000ffffU & ((VL_GTES_III(18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__aid)
                                    ? vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim1
                                    : vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__lim2) 
                                  & (- (::IData)(VL_LTS_III(32, 0U, 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__room_i))))));
        }
    }
    if ((((0x0000000020042000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__36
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
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__b 
                = ((0x00020000U & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b 
                                   << 1U)) | vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_b);
        }
    }
    if ((((0x0000000020400000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__37
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__ma 
                = ((1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__phase))
                    ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g1)
                    : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__g2));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err_now 
                = ((2U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__mode))
                    ? (vlSelfRef.__Vdfg_Regularize_4161 
                       - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__position)
                    : (vlSelfRef.__Vdfg_Regularize_4161 
                       - vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__moved));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_lim 
                = (0x0000ffffU & (VL_GTS_IQQ(38, (0x0000003fffffffffULL 
                                                  & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next)), 
                                             (0x0000003fffffffffULL 
                                              & VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))))
                                   ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)
                                   : (VL_LTS_IQQ(38, 
                                                 (0x0000003fffffffffULL 
                                                  & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next)), 
                                                 (0x0000003fffffffffULL 
                                                  & (- 
                                                     VL_EXTENDS_QI(38,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)))))
                                       ? (- (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))
                                       : (::IData)(
                                                   (0x0000003fffffffffULL 
                                                    & VL_EXTENDS_QQ(38,37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__i_next))))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__stuck 
                = ((VL_GTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now, 
                               (0x0000001fffffffffULL 
                                & VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim)))) 
                    & VL_LTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err))) 
                   | (VL_LTS_IQQ(37, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__sum_now, 
                                 (0x0000001fffffffffULL 
                                  & (- VL_EXTENDS_QI(37,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__lim))))) 
                      & VL_GTS_III(32, 0U, VL_EXTENDS_II(32,20, vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__err))));
        }
    }
    if ((((0x0000000020040000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__38(vlSelf);
    }
    if ((((0x0000000040000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__39
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_valid 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_valid;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_id 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_id;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_dlc 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_dlc;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__rx_rdata;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__tx_done 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__can__DOT__tx_done;
        }
    }
    if ((((0x0000000000000202ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__40
            ::CData/*0:0*/ __Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run;
            __Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run = 0;
            __Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run) 
                   & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__pwm__DOT__run 
                = __Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__hold 
                = (1U & ((~ (::IData)(__Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run)) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed) 
                   & (::IData)(__Vinline_0__nba_comb__TOP__40_dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT____Vcellinp__pwm__run));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__hold 
                = (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_enabled 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__going) 
                   & (1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state)));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_enabled 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_enabled;
        }
    }
    if ((((0x0000000008000800ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__41
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__rel 
                = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__count) 
                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__offset)));
        }
    }
    if ((((0x0000000000000c00ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__42
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__raw 
                = (0x00003fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__count) 
                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__move__DOT__last)));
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
        }
    }
    if ((((0x0000000000202000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__43
            ::CData/*0:0*/ __Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run;
            __Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run = 0;
            __Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run) 
                   & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__pwm__DOT__run 
                = __Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__hold 
                = (1U & ((~ (::IData)(__Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run)) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed) 
                   & (::IData)(__Vinline_0__nba_comb__TOP__43_dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT____Vcellinp__pwm__run));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__hold 
                = (1U & (~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_enabled 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__going) 
                   & (1U == (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state)));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_enabled 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_enabled;
        }
    }
    if ((((0x0000000000200200ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__44
            vlSelfRef.dual_top__DOT__fpga_en = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fpga_en) 
                                                 << 1U) 
                                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fpga_en));
            vlSelfRef.__VprimaryPorts.fpga_en = vlSelfRef.dual_top__DOT__fpga_en;
        }
    }
    if ((((0x0000000020800000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__45
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__rel 
                = (0x00001fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__count) 
                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__offset)));
        }
    }
    if ((((0x0000000000c00000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__46
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__raw 
                = (0x00003fffU & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__count) 
                                  - (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__move__DOT__last)));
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
        }
    }
    if ((((0x0000000000800800ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__47
            vlSelfRef.dual_top__DOT__count_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_count) 
                                                 << 0x0000000dU) 
                                                | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_count));
        }
    }
    if ((((0x0000000000038038ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__48
            vlSelfRef.dual_top__DOT__inh = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inh) 
                                             << 3U) 
                                            | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inh));
            vlSelfRef.dual_top__DOT__inl = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__inl) 
                                             << 3U) 
                                            | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__inl));
            vlSelfRef.__VprimaryPorts.inh = vlSelfRef.dual_top__DOT__inh;
            vlSelfRef.__VprimaryPorts.inl = vlSelfRef.dual_top__DOT__inl;
        }
    }
    if ((((0x0000000000001042ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__49(vlSelf);
    }
    if ((((0x0000000000001242ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__50(vlSelf);
    }
    if ((((0x0000000001042000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__51(vlSelf);
    }
    if ((((0x0000000001242000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__52(vlSelf);
    }
    if ((((0x0000000002002001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__53
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__foc__DOT__open 
                = (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__zeroed)) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_open)));
        }
    }
    if ((((0x0000000002000003ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__54
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__foc__DOT__open 
                = (1U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__zeroed)) 
                         | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_open)));
        }
    }
    if ((((0x0000000002602001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__55
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want_raw 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_active)
                    ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__ident_iq)
                    : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__stopping)
                        ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__brake)
                        : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_want)));
        }
    }
    if ((((0x0000000002000603ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__56
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want_raw 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_active)
                    ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__ident_iq)
                    : ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__stopping)
                        ? (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__brake)
                        : (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_want)));
        }
    }
    if ((((0x0000000025182000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__57
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__safe__DOT__run_req 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready) 
                      & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run_req) 
                         & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__t2)) 
                            & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped)) 
                               & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok))))));
        }
    }
    if ((((0x0000000005382000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__58
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__status 
                = ((((4U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul_ok)) 
                            << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__awake) 
                                        << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__adc_ready))) 
                    << 8U) | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__tripped) 
                                  << 3U) | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_sense) 
                                            << 2U)) 
                                | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__nf2) 
                                    << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_link))) 
                               << 4U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__fault_over) 
                                          << 3U) | 
                                         (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__run) 
                                           << 2U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__state)))));
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__status 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__status;
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__status 
                = vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__status;
        }
    }
    if ((((0x000000000c001182ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__59
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__safe__DOT__run_req 
                = ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2) 
                   & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready) 
                      & ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run_req) 
                         & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__t2)) 
                            & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped)) 
                               & (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok))))));
        }
    }
    if ((((0x0000000004001382ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__60
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__status 
                = ((((4U & ((~ (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul_ok)) 
                            << 2U)) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__awake) 
                                        << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__adc_ready))) 
                    << 8U) | ((((((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__tripped) 
                                  << 3U) | ((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_sense) 
                                            << 2U)) 
                                | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__nf2) 
                                    << 1U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_link))) 
                               << 4U) | (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__fault_over) 
                                          << 3U) | 
                                         (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__run) 
                                           << 2U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__state)))));
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__status 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__status;
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__status 
                = vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__status;
        }
    }
    if ((((0x000000000a000003ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__61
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
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__gap 
                = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_asked)) 
                                  - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__iq_paced))));
        }
    }
    if ((((0x0000000018000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__62
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__value 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__hi) 
                    << 8U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__regs__DOT__rx_rdata));
        }
    }
    if ((((0x000000002a000001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__63
            vlSelfRef.dual_top__DOT__pick = (1U & ((::IData)(vlSelfRef.dual_top__DOT__s_active)
                                                    ? (::IData)(vlSelfRef.dual_top__DOT__sel)
                                                    : (::IData)(
                                                                (2U 
                                                                 == (::IData)(vlSelfRef.dual_top__DOT__start_v)))));
            vlSelfRef.dual_top__DOT__ident__DOT__start 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__start_v) 
                         >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
            vlSelfRef.dual_top__DOT__ident__DOT__i_test 
                = (0x0000ffffU & (vlSelfRef.dual_top__DOT__itest_v 
                                  >> ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                      << 4U)));
            vlSelfRef.dual_top__DOT__ident__DOT__tol 
                = (0x0000ffffU & ((::IData)(6U) + VL_SHIFTRS_III(16,16,32, (::IData)(vlSelfRef.dual_top__DOT__ident__DOT__i_test), 9U)));
        }
    }
    if ((((0x0000000022002001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__64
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
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__gap 
                = (0x0001ffffU & (VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_asked)) 
                                  - VL_EXTENDS_II(17,16, (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__iq_paced))));
        }
    }
    if ((((0x0000000060000000ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__65
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__value 
                = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__hi) 
                    << 8U) | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__regs__DOT__rx_rdata));
        }
    }
    if ((((0x0000000000202202ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__66
            vlSelfRef.dual_top__DOT__en_v = (((::IData)(vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__ident_enabled) 
                                              << 1U) 
                                             | (::IData)(vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__ident_enabled));
        }
    }
    if ((((0x0000000002642001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__67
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
            vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__mul__DOT__a 
                = ((0x07fe0000U & ((- (::IData)((1U 
                                                 & (vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a 
                                                    >> 0x00000010U)))) 
                                   << 0x00000011U)) 
                   | vlSelfRef.dual_top__DOT__ch__BRA__0__KET____DOT__core__DOT__m_a);
        }
    }
    if ((((0x0000000002000643ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__68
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
            vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__mul__DOT__a 
                = ((0x07fe0000U & ((- (::IData)((1U 
                                                 & (vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a 
                                                    >> 0x00000010U)))) 
                                   << 0x00000011U)) 
                   | vlSelfRef.dual_top__DOT__ch__BRA__1__KET____DOT__core__DOT__m_a);
        }
    }
    if ((((0x00000000257c2001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__69(vlSelf);
    }
    if ((((0x000000000c0017c3ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        Vdual_top___024root___nba_comb__TOP__70(vlSelf);
    }
    if ((((0x000000002a400401ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__71
            vlSelfRef.dual_top__DOT__ident__DOT__speed 
                = (0x0000ffffU & (vlSelfRef.dual_top__DOT__speed_v 
                                  >> ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                      << 4U)));
            vlSelfRef.dual_top__DOT__ident__DOT__position 
                = (::IData)((vlSelfRef.dual_top__DOT__pos_v 
                             >> ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                 << 5U)));
            vlSelfRef.dual_top__DOT__ident__DOT__moved 
                = (vlSelfRef.dual_top__DOT__ident__DOT__position 
                   - vlSelfRef.dual_top__DOT__ident__DOT__p0);
            vlSelfRef.dual_top__DOT__ident__DOT__moved_abs 
                = ((vlSelfRef.dual_top__DOT__ident__DOT__moved 
                    >> 0x0000001fU) ? (- vlSelfRef.dual_top__DOT__ident__DOT__moved)
                    : vlSelfRef.dual_top__DOT__ident__DOT__moved);
        }
    }
    if ((((0x000000002a800801ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__72
            vlSelfRef.dual_top__DOT__ident__DOT__count 
                = ((0x19U >= (0x0000001fU & ((::IData)(0x0000000dU) 
                                             * (::IData)(vlSelfRef.dual_top__DOT__pick))))
                    ? (0x00001fffU & (vlSelfRef.dual_top__DOT__count_v 
                                      >> (0x0000001fU 
                                          & ((::IData)(0x0000000dU) 
                                             * (::IData)(vlSelfRef.dual_top__DOT__pick)))))
                    : 0U);
        }
    }
    if ((((0x000000002a040041ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__73
            vlSelfRef.dual_top__DOT__ident__DOT__vq 
                = (0x0000ffffU & (vlSelfRef.dual_top__DOT__vq_v 
                                  >> ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                      << 4U)));
            vlSelfRef.dual_top__DOT__ident__DOT__id 
                = (0x0000ffffU & (vlSelfRef.dual_top__DOT__id_v 
                                  >> ((::IData)(vlSelfRef.dual_top__DOT__pick) 
                                      << 4U)));
        }
    }
    if ((((0x000000002b001001ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__74
            vlSelfRef.dual_top__DOT__ident__DOT__tick 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__tick_v) 
                         >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
        }
    }
    if ((((0x000000002a202203ULL & vlSelfRef.__VnbaTriggered[0U])) != 0ULL)) {
        {
            // Inlined CFunc: _nba_comb__TOP__75
            vlSelfRef.dual_top__DOT__ident__DOT__enabled 
                = (1U & ((::IData)(vlSelfRef.dual_top__DOT__en_v) 
                         >> (::IData)(vlSelfRef.dual_top__DOT__pick)));
        }
    }
}

void Vdual_top___024root___trigger_orInto__act_vec_vec(::VlUnpacked<::QData/*63:0*/, 1> &out, const ::VlUnpacked<::QData/*63:0*/, 1> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___trigger_orInto__act_vec_vec\n"); );
    // Locals
    ::IData/*31:0*/ n;
    // Body
    n = 0U;
    do {
        out[n] = (out[n] | in[n]);
        n = ((::IData)(1U) + n);
    } while ((0U >= n));
}

void Vdual_top___024root___trigger_clear__act(::VlUnpacked<::QData/*63:0*/, 1> &out) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___trigger_clear__act\n"); );
    // Locals
    ::IData/*31:0*/ n;
    // Body
    n = 0U;
    do {
        out[n] = 0ULL;
        n = ((::IData)(1U) + n);
    } while ((1U > n));
}

#ifdef VL_DEBUG
void Vdual_top___024root___eval_debug_assertions(Vdual_top___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vdual_top___024root___eval_debug_assertions\n"); );
    Vdual_top__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.clk 
                      & 0xfeU)))) {
        Verilated::overWidthError("clk");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.hold 
                      & 0xfeU)))) {
        Verilated::overWidthError("hold");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.nfault 
                      & 0xfcU)))) {
        Verilated::overWidthError("nfault");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.adc_miso_a 
                      & 0xfcU)))) {
        Verilated::overWidthError("adc_miso_a");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.adc_miso_b 
                      & 0xfcU)))) {
        Verilated::overWidthError("adc_miso_b");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.enc_a 
                      & 0xfcU)))) {
        Verilated::overWidthError("enc_a");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.enc_b 
                      & 0xfcU)))) {
        Verilated::overWidthError("enc_b");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.enc_z 
                      & 0xfcU)))) {
        Verilated::overWidthError("enc_z");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.trip 
                      & 0xfcU)))) {
        Verilated::overWidthError("trip");
    }
    if (VL_UNLIKELY(((vlSelfRef.__VprimaryPorts.can_rx 
                      & 0xfeU)))) {
        Verilated::overWidthError("can_rx");
    }
}
#endif  // VL_DEBUG
