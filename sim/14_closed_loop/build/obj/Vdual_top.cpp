// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Model implementation (design independent parts)

#include "Vdual_top__pch.h"

//============================================================
// Constructors

Vdual_top::Vdual_top(VerilatedContext* _vcontextp__, const char* _vcname__)
    : Vdual_top{_vcontextp__, _vcname__, true} {}

Vdual_top::Vdual_top(VerilatedContext* _vcontextp__, const char* _vcname__, bool _vcisRoot__)
    : VerilatedModel{*_vcontextp__}
    , vlSymsp{new Vdual_top__Syms(contextp(), this, _vcname__, _vcisRoot__)}
    , m_evalLoop{*this, /*convergeLimit:*/ 10000}
    , clk{vlSymsp->vlInst.TOP.__VprimaryPorts.clk}
    , hold{vlSymsp->vlInst.TOP.__VprimaryPorts.hold}
    , inh{vlSymsp->vlInst.TOP.__VprimaryPorts.inh}
    , inl{vlSymsp->vlInst.TOP.__VprimaryPorts.inl}
    , fpga_en{vlSymsp->vlInst.TOP.__VprimaryPorts.fpga_en}
    , cs_drv_n{vlSymsp->vlInst.TOP.__VprimaryPorts.cs_drv_n}
    , nfault{vlSymsp->vlInst.TOP.__VprimaryPorts.nfault}
    , adc_sclk{vlSymsp->vlInst.TOP.__VprimaryPorts.adc_sclk}
    , adc_cs_n{vlSymsp->vlInst.TOP.__VprimaryPorts.adc_cs_n}
    , adc_mosi{vlSymsp->vlInst.TOP.__VprimaryPorts.adc_mosi}
    , adc_miso_a{vlSymsp->vlInst.TOP.__VprimaryPorts.adc_miso_a}
    , adc_miso_b{vlSymsp->vlInst.TOP.__VprimaryPorts.adc_miso_b}
    , enc_a{vlSymsp->vlInst.TOP.__VprimaryPorts.enc_a}
    , enc_b{vlSymsp->vlInst.TOP.__VprimaryPorts.enc_b}
    , enc_z{vlSymsp->vlInst.TOP.__VprimaryPorts.enc_z}
    , trip{vlSymsp->vlInst.TOP.__VprimaryPorts.trip}
    , trip_reset{vlSymsp->vlInst.TOP.__VprimaryPorts.trip_reset}
    , can_rx{vlSymsp->vlInst.TOP.__VprimaryPorts.can_rx}
    , can_tx{vlSymsp->vlInst.TOP.__VprimaryPorts.can_tx}
    , wdt_kick{vlSymsp->vlInst.TOP.__VprimaryPorts.wdt_kick}
    , rootp{&(vlSymsp->vlInst.TOP)}
{
    // Register model with the context
    contextp()->addModel(this);
}

Vdual_top::Vdual_top(const char* _vcname__)
    : Vdual_top(Verilated::threadContextp(), _vcname__)
{
}

//============================================================
// Destructor

Vdual_top::~Vdual_top() {
    delete vlSymsp;
}

//============================================================
// Evaluation function

#ifdef VL_DEBUG
void Vdual_top___024root___eval_debug_assertions(Vdual_top___024root* vlSelf);
#endif  // VL_DEBUG
VL_ATTR_COLD void Vdual_top___024root___eval_static(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_initial(Vdual_top___024root* vlSelf);
VL_ATTR_COLD bool Vdual_top___024root___eval_stl(Vdual_top___024root* vlSelf, ::CData/*0:0*/ firstIteration);
void Vdual_top___024root___eval_sample(Vdual_top___024root* vlSelf);
bool Vdual_top___024root___eval_ico(Vdual_top___024root* vlSelf, ::CData/*0:0*/ firstIteration);
bool Vdual_top___024root___eval_act(Vdual_top___024root* vlSelf);
bool Vdual_top___024root___eval_inact(Vdual_top___024root* vlSelf);
bool Vdual_top___024root___eval_nba(Vdual_top___024root* vlSelf);
bool Vdual_top___024root___eval_obs(Vdual_top___024root* vlSelf);
bool Vdual_top___024root___eval_react(Vdual_top___024root* vlSelf);
void Vdual_top___024root___eval_postponed(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_final(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__stl(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__ico(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__act(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__nba(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__obs(Vdual_top___024root* vlSelf);
VL_ATTR_COLD void Vdual_top___024root___eval_dump_triggers__react(Vdual_top___024root* vlSelf);

void Vdual_top::eval_step() {
    VL_DEBUG_IF(VL_DBG_MSGF("+++++TOP Evaluate Vdual_top::eval_step\n"); );
    m_evalLoop.eval();
}

void Vdual_top::evalBegin() {
#ifdef VL_DEBUG
    // Debug assertions
    Vdual_top___024root___eval_debug_assertions(&(vlSymsp->vlInst.TOP));
#endif  // VL_DEBUG
    vlSymsp->__Vm_deleter.deleteAll();
}

void Vdual_top::evalEnd() {
    // Evaluate cleanup
    Verilated::endOfEval(vlSymsp->__Vm_evalMsgQp);
}

void Vdual_top::evalStatic() {
    Vdual_top___024root___eval_static(&(vlSymsp->vlInst.TOP));
}

void Vdual_top::evalInitial() {
    Vdual_top___024root___eval_initial(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalStl(bool firstIteration) {
    return Vdual_top___024root___eval_stl(&(vlSymsp->vlInst.TOP), firstIteration);
}

void Vdual_top::evalSample() {
    Vdual_top___024root___eval_sample(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalIco(bool firstIteration) {
    return Vdual_top___024root___eval_ico(&(vlSymsp->vlInst.TOP), firstIteration);
}

bool Vdual_top::evalAct() {
    return Vdual_top___024root___eval_act(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalInact() {
    return Vdual_top___024root___eval_inact(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalNba() {
    return Vdual_top___024root___eval_nba(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalObs() {
    return Vdual_top___024root___eval_obs(&(vlSymsp->vlInst.TOP));
}

bool Vdual_top::evalReact() {
    return Vdual_top___024root___eval_react(&(vlSymsp->vlInst.TOP));
}

void Vdual_top::evalPostponed() {
    Vdual_top___024root___eval_postponed(&(vlSymsp->vlInst.TOP));
}

void Vdual_top::evalFinal() {
    Vdual_top___024root___eval_final(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersStl() {
    Vdual_top___024root___eval_dump_triggers__stl(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersIco() {
    Vdual_top___024root___eval_dump_triggers__ico(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersAct() {
    Vdual_top___024root___eval_dump_triggers__act(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersNba() {
    Vdual_top___024root___eval_dump_triggers__nba(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersObs() {
    Vdual_top___024root___eval_dump_triggers__obs(&(vlSymsp->vlInst.TOP));
}

VL_ATTR_COLD void Vdual_top::dumpTriggersReact() {
    Vdual_top___024root___eval_dump_triggers__react(&(vlSymsp->vlInst.TOP));
}

//============================================================
// Events and timing
bool Vdual_top::eventsPending() { return false; }

uint64_t Vdual_top::nextTimeSlot() {
    VL_FATAL_MT(__FILE__, __LINE__, "", "No delays in the design");
    return 0;
}

//============================================================
// Utilities

const char* Vdual_top::name() const {
    return vlSymsp->name();
}

//============================================================
// Invoke final blocks

VL_ATTR_COLD void Vdual_top::final() {
    contextp()->executingFinal(true);
    evalFinal();
    contextp()->executingFinal(false);
}

//============================================================
// Implementations of abstract methods from VerilatedModel

const char* Vdual_top::hierName() const { return vlSymsp->name(); }
const char* Vdual_top::modelName() const { return "Vdual_top"; }
unsigned Vdual_top::threads() const { return 1; }
void Vdual_top::prepareClone() const { contextp()->prepareClone(); }
void Vdual_top::atClone() const {
    contextp()->threadPoolpOnClone();
}
