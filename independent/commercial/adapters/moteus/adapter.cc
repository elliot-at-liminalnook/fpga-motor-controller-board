// SPDX-License-Identifier: Apache-2.0
// moteus behind bench/bm_api.h. See README.md for the substitution list.
//
// The vendor's bldc_servo.cc is included, not copied: its interrupt handler,
// ADC scaling, offset calibration, enable sequence, duty truncation, power
// limits and 1 kHz poll all run as written, over the memory-backed registers in
// shim/mbed.h. Settings go through the vendor's own "conf set" command parser.
#include "fw/bldc_servo.cc"

#include <map>
#include <memory>
#include <string>
#include <vector>

#include "bm_api.h"
#include "fw/drv8323.h"
#include "mjlib/micro/async_exclusive.h"
#include "mjlib/micro/command_manager.h"
#include "mjlib/micro/event_queue.h"
#include "mjlib/micro/persistent_config.h"
#include "mjlib/micro/pool_ptr.h"
#include "mjlib/micro/stream_pipe.h"
#include "mjlib/micro/telemetry_manager.h"

namespace moteus {
volatile uint8_t g_measured_hw_family = 2;   // fw/moteus.cc:146-149 own these on target
volatile uint8_t g_measured_hw_rev = 0;
MoteusHwPins g_hw_pins;
}

namespace {
using namespace moteus;
constexpr double kTau = 6.283185307179586476925;
const double kNan = std::numeric_limits<double>::quiet_NaN();

struct Flash : micro::FlashInterface {
  char b[16384] = {};
  Info GetInfo() override { return {b, b + sizeof(b)}; }
  void Erase() override { std::memset(b, 0, sizeof(b)); }
  void Unlock() override {}
  void Lock() override {}
  void ProgramByte(char* p, uint8_t v) override { *p = v; }
};

// Everything firmware main() builds (fw/moteus.cc), minus CAN and the aux pins.
struct Device {
  micro::SizedPool<400000> pool;
  micro::EventQueue events;
  micro::StreamPipe pipe{events.MakePoster()};
  micro::AsyncExclusive<micro::AsyncWriteStream> writer{pipe.side_a()};
  micro::CommandManager commands{&pool, pipe.side_a(), &writer};
  char out1[8192] = {}, out2[8192] = {};
  Flash flash;
  micro::PersistentConfig conf{pool, commands, flash, mjlib::base::string_span(out1)};
  micro::TelemetryManager tel{&pool, &commands, &writer, mjlib::base::string_span(out2)};
  MillisecondTimer timer;
  AuxADC aux_adc;
  AuxPort aux1, aux2;
  MotorPosition position{&conf, &tel, aux1.status(), aux2.status(), aux1.config(), aux2.config()};
  std::unique_ptr<Drv8323> drv;
  std::unique_ptr<BldcServo> servo;
  std::string reply; char rx[256];

  static Drv8323::Options DrvPins() { Drv8323::Options o; const auto& p = g_hw_pins;   // fw/moteus_controller.cc
    o.mosi = p.drv8323_mosi; o.miso = p.drv8323_miso; o.sck = p.drv8323_sck; o.cs = p.drv8323_cs;
    o.enable = p.drv8323_enable; o.fault = p.drv8323_fault; o.hiz = p.drv8323_hiz; return o; }
  static BldcServo::Options ServoPins() { BldcServo::Options o; const auto& p = g_hw_pins;
    o.pwm1 = p.pwm1; o.pwm2 = p.pwm2; o.pwm3 = p.pwm3; o.current1 = p.current1; o.current2 = p.current2; o.current3 = p.current3;
    o.vsense = p.vsense; o.tsense = p.tsense; o.msense = p.msense; o.debug_uart_out = NC; o.lptim_trigger_dma = DMA1_Channel1; return o; }

  Device() {
    drv = std::make_unique<Drv8323>(&pool, &conf, &tel, &timer, DrvPins());
    servo = std::make_unique<BldcServo>(&pool, &conf, &tel, &timer, drv.get(), &aux_adc, &aux1, &aux2, &position, ServoPins());
    Read(); commands.AsyncStart(); events.Poll();
    conf.Load();                                  // blank flash: factory defaults, then every update handler
    impl().ConfigureADC();                        // the part of Impl::Start() that sets the ADC channel numbers
  }
  BldcServo::Impl& impl() { return *servo->impl_; }
  void Read() { pipe.side_b()->AsyncReadSome(mjlib::base::string_span(rx, rx + sizeof(rx)),
      [this](micro::error_code, std::ptrdiff_t n) { reply.append(rx, n); Read(); }); }
  std::string Cli(const std::string& line) {
    reply.clear(); const std::string text = line + "\n"; bool sent = false;
    micro::AsyncWrite(*pipe.side_b(), text, [&](micro::error_code) { sent = true; });
    for (int i = 0; i < 400 && (!sent || reply.find('\n') == std::string::npos); ++i) events.Poll();
    return reply; }
  bool Set(const std::string& key, const std::string& v) { return Cli("conf set " + key + " " + v).rfind("OK", 0) == 0; }
  bool Set(const std::string& key, double v) { char s[64];
    if (std::isnan(v)) return Set(key, std::string("nan"));
    std::snprintf(s, sizeof s, v == std::rint(v) && std::fabs(v) < 1e9 ? "%.0f" : "%.9g", v); return Set(key, std::string(s)); }
};

std::unique_ptr<Device> dev; bm_board brd; bm_config cfg; bool have_cfg = false;
std::vector<std::pair<std::string, double>> pending;     // vendor settings given before init
#ifndef MOTEUS_FAMILY
#define MOTEUS_FAMILY 2
#endif
int family = MOTEUS_FAMILY, latch_opt = -1, latch_current = 0; double pwm_opt = 0, gain_opt = 0, enc_fail = 0;
double kp_rev = 4.0, kd_rev = 0.05; double t_s = 0, next_ms = 0; long pins_both = 0;
double isr_dt = 0; bool gate_on = false; double board_fault = 0;

uint32_t bit(PinName p) { return 1u << (static_cast<uint32_t>(p) & 0xf); }
struct Pin { bool level = false;
  void latch(PinName p) { auto& g = moteus_shim::gpio[STM_PORT(p)]; const bool s = g.BSRR & bit(p), r = g.BRR & bit(p);
    if (s && r) { ++pins_both; level = false; } else if (s) level = true; else if (r) level = false; } };
Pin pin_hiz, pin_en;
void sync_pins() { pin_hiz.latch(g_hw_pins.drv8323_hiz); pin_en.latch(g_hw_pins.drv8323_enable);
  for (auto& g : moteus_shim::gpio) { g.BSRR = 0; g.BRR = 0; }
  auto& g = moteus_shim::gpio[STM_PORT(g_hw_pins.drv8323_hiz)]; const uint32_t b = bit(g_hw_pins.drv8323_hiz);
  g.ODR = pin_hiz.level ? g.ODR | b : g.ODR & ~b; }

double default_pwm() { return family == 1 || family == 4 ? 20000 : family == 3 ? 15000 : 30000; }  // bldc_servo_structs.h:505-511
void board(bm_board* b) {
  *b = {}; b->pwm_hz = pwm_opt > 0 ? 2 * (static_cast<int>(std::min(60000., std::max(15000., pwm_opt))) / 2) : default_pwm();
  b->control_halves = b->pwm_hz > 30000 ? 4 : 2;
  // Position mode finishes about 3300 counts (19.4 us) after the event; the
  // compare registers are preloaded and move at the next half-period boundary.
  const double half = .5 / b->pwm_hz, isr = 3316. / 170e6;
  b->latch_halves = latch_opt > 0 ? latch_opt : static_cast<int>(std::ceil(isr / half));
  b->sample_offset_s = 0; b->shunt_ohm = family == 2 ? 0.002 : 0.0005;
  b->csa_gain = gain_opt > 0 ? gain_opt : 20; b->adc_vref = 3.3; b->csa_bias_v = 1.65; b->adc_bits = 12; b->current_channels = 3;
  b->vbus_scale = 0.017947 * 4096 / 3.3; b->deadtime_s = 50e-9;
  const double settle = b->csa_gain <= 5 ? .75e-6 : b->csa_gain <= 10 ? 1e-6 : b->csa_gain <= 20 ? 1.5e-6 : 2.5e-6;
  b->max_duty = 1 - std::max(.6e-6, settle) / half; b->low_side_sense = 1; }

// Inverse of vendor fw/thermistor.h so temperatures enter as converter codes.
uint16_t thermistor_code(double c, double r25) { const double r = r25 * std::exp(4050. * (1 / (273.15 + c) - 1 / 298.15));
  return static_cast<uint16_t>(std::lround(std::min(4095., std::max(0., 4096. * 10000. / (r + 10000.))))); }

bool set_conf(const std::string& key, double v) { if (!dev->Set(key, v)) return false;
  if (key == "servo.pid_position.kp") kp_rev = v; if (key == "servo.pid_position.kd") kd_rev = v; return true; }

int init(const bm_board* b, const bm_config* c) {
  if (!b || !c) return 1;
  // The harness may pick any PWM rate and amplifier gain the firmware accepts; the rest is soldered down.
  bm_board want; board(&want); const double gain = b->csa_gain;
  if (std::fabs(b->shunt_ohm - want.shunt_ohm) > 1e-9 || b->adc_bits != 12 || b->current_channels != 3 || (gain != 5 && gain != 10 && gain != 20 && gain != 40)) return 2;
  if (b->pwm_hz < 15000 || b->pwm_hz > 60000 || b->control_halves != (b->pwm_hz > 30000 ? 4 : 2)) return 2;      // RateConfig, bldc_servo_control.h
  if (c->pole_pairs < 1 || c->r_ohm <= 0 || c->l_h <= 0 || c->enc_cpr < 2) return 3;
  const double flux = c->flux_wb > 0 ? c->flux_wb : c->kt_nm_a / (1.5 * c->pole_pairs); if (!(flux > 0)) return 3;
  brd = *b; cfg = *c; dev.reset(); BldcServo::Impl::g_impl_ = nullptr;   // firmware never destroys its one instance
  pin_hiz = {}; pin_en = {}; t_s = 0; next_ms = 0; pins_both = 0; gate_on = false; board_fault = 0;
  for (auto& x : moteus_shim::tim) std::memset((void*)&x, 0, sizeof x);
  for (auto& x : moteus_shim::adc) { std::memset((void*)&x, 0, sizeof x); x.ISR = ADC_ISR_EOSMP | ADC_ISR_EOS; }
  for (auto& x : moteus_shim::gpio) std::memset((void*)&x, 0, sizeof x);
  moteus_shim::now_us = moteus_shim::busy_us = 0; moteus_shim::lptim1.ISR = LPTIM_ISR_ARROK | LPTIM_ISR_CMPOK;
  g_measured_hw_family = family; g_measured_hw_rev = 0; FamilyAndVersion fv; fv.family = family; fv.hw_version = 0; g_hw_pins = FindHardwarePins(fv);
  auto& d = moteus_shim::drv; d = {}; d.cs = g_hw_pins.drv8323_cs; d.sck = g_hw_pins.drv8323_sck; d.mosi = g_hw_pins.drv8323_mosi; d.miso = g_hw_pins.drv8323_miso; d.nfault = g_hw_pins.drv8323_fault;
  dev = std::make_unique<Device>(); sync_pins();
  kp_rev = dev->servo->config().pid_position.kp; kd_rev = dev->servo->config().pid_position.kd;
  if (c->vbus_nominal > dev->servo->config().max_voltage) return 4;   // the board would fault with code 34

  bool ok = true; auto set = [&](const char* k, double v) { ok = set_conf(k, v) && ok; };
  set("drv8323_conf.csa_gain", gain);
  set("servo.pwm_rate_hz", brd.pwm_hz);
  const double rate = brd.pwm_hz * 2 / brd.control_halves;
  // lib/python/moteus/moteus_tool.py: 1899-1908, 2036-2048, 2157, 2271-2272, 2676
  set("motor.poles", 2 * c->pole_pairs); set("motor.phase_invert", c->phase_swap ? 0 : 1);
  set("motor.resistance_ohm", c->r_ohm); set("motor.inductance_d_H", c->l_h); set("motor.inductance_q_H", c->l_h);
  set("motor.Kv", 60 / (std::sqrt(3.) * kTau * c->pole_pairs * flux));
  set("motor_position.sources.0.cpr", c->enc_cpr); set("motor_position.sources.0.sign", c->enc_sign < 0 ? -1 : 1);
  for (int i = 0; i < 64; ++i) set(("motor.offset." + std::to_string(i)).c_str(), std::remainder(c->enc_elec_offset_rad, kTau));
  const double bw = std::min(c->current_bw_hz > 0 ? c->current_bw_hz : 200., rate / 30);      // :2459-2478, --cal-bw-hz default :2922
  set("servo.pid_dq_hz", bw); set("motor_position.sources.0.pll_filter_hz", std::min(rate / 10, std::max(10., bw)));  // :2389-2450
  set("servopos.position_min", kNan); set("servopos.position_max", kNan);
  if (c->i_max_a > 0) set("servo.max_current_A", std::min<double>(c->i_max_a, dev->servo->config().max_current_A));
  if (c->kp_nm_rad > 0) set("servo.pid_position.kp", c->kp_nm_rad * kTau);
  if (c->kd_nm_s_rad > 0) set("servo.pid_position.kd", c->kd_nm_s_rad * kTau);
  if (c->watchdog_s > 0) set("servo.default_timeout_s", c->watchdog_s);
  for (auto& p : pending) ok = set_conf(p.first, p.second) && ok;
  isr_dt = brd.control_halves * .5 / brd.pwm_hz; have_cfg = ok; return ok ? 0 : 5; }

int command(const bm_cmd* c) {
  if (!have_cfg) return -1;
  BldcServoCommandData d; d.timeout_s = cfg.watchdog_s > 0 ? cfg.watchdog_s : kNan;
  if (c->max_torque_nm > 0) d.max_torque_Nm = c->max_torque_nm;
  auto direct = [&] { d.accel_limit = d.velocity_limit = -1.0f; };    // negative = no trajectory shaping for this command
  switch (c->mode) {
    case BM_STOP: d.mode = kStopped; break;
    case BM_CURRENT: d.mode = kCurrent; d.i_d_A = c->id_a; d.i_q_A = c->iq_a; break;
    case BM_TORQUE: d.mode = kPosition; d.position = kNan; d.velocity = 0; d.kp_scale = d.kd_scale = d.ilimit_scale = 0; d.feedforward_Nm = c->torque_nm; direct(); break;
    case BM_POSITION: d.mode = kPosition; d.position = c->pos_rad / kTau; d.velocity = c->vel_rad_s / kTau; d.feedforward_Nm = c->ff_nm; break;
    case BM_IMPEDANCE: d.mode = kPosition; d.position = c->pos_rad / kTau; d.velocity = c->vel_rad_s / kTau; d.feedforward_Nm = c->ff_nm;
      d.kp_scale = c->kp_nm_rad * kTau / kp_rev; d.kd_scale = c->kd_nm_s_rad * kTau / kd_rev; d.ilimit_scale = 0; direct(); break;
    case BM_VELOCITY: d.mode = kPosition; d.position = kNan; d.velocity = c->vel_rad_s / kTau; d.feedforward_Nm = c->ff_nm; break;
    default: return -1; }
  dev->servo->Command(d); return 0; }

int step(const bm_obs* o, bm_out* out) {
  *out = {}; if (!have_cfg) return 1;
  auto& im = dev->impl(); auto code = [](int32_t v) { return static_cast<uint32_t>(std::min(4095, std::max(0, v))); };
  moteus_shim::now_us = static_cast<uint32_t>(std::llround(t_s * 1e6));
  // Phase current k -> ADC, per fw/bldc_servo.cc ISR_DoSense.
  ADC_TypeDef* a[3] = {family == 1 ? ADC1 : ADC3, ADC2, family == 1 ? ADC3 : ADC1};
  for (int i = 0; i < 3; ++i) a[i]->DR = code(o->adc_i[i]);
  ADC4->DR = thermistor_code(o->temp_fet_c, 47000);
  const bool v_turn = ((ADC5->SQR1 >> ADC_SQR1_SQ1_Pos) & 0x1ff) == im.vsense_sqr_;     // vendor alternates ADC5
  ADC5->DR = v_turn ? code(o->adc_vbus) : thermistor_code(o->temp_motor_c, im.config_.motor_thermistor_ohm);
  // enc_ok = 0. Default: no new sample, as with an encoder whose frames carry a
  // checksum. The onboard AS5047/MA600 drivers check nothing (as5047.h, ma732.h:62);
  // encoder_fail=1 gives them the all-ones word of a dead line instead.
  dev->aux1.word_ = o->enc_ok || enc_fail == 0 ? o->enc : cfg.enc_cpr - 1; dev->aux1.present_ = o->enc_ok || enc_fail != 0; dev->aux2.word_ = o->enc2; dev->aux2.present_ = o->enc2_ok != 0;
  moteus_shim::drv.fault = board_fault != 0;
  for (int k = 0; k < im.rate_config_.interrupt_divisor; ++k) { im.timer_->SR = TIM_SR_UIF; im.timer_->CR1 = im.timer_->CR1 | TIM_CR1_DIR; SCB->ICSR = 0;
    BldcServo::Impl::GlobalInterrupt(); if (SCB->ICSR & SCB_ICSR_PENDSVSET_Msk) BldcServo::Impl::GlobalPendSv(); }
  sync_pins();
  t_s += isr_dt;
  while (t_s >= next_ms) { next_ms += 1e-3; moteus_shim::now_us = static_cast<uint32_t>(std::llround(t_s * 1e6));
    dev->timer.AdvanceMsSinceBoot(); dev->drv->PollMillisecond(); dev->position.PollMillisecond(); dev->servo->PollMillisecond(); dev->events.Poll(); sync_pins(); }
  gate_on = pin_hiz.level && pin_en.level;
  const double n = im.pwm_counts_; out->duty[0] = *im.pwm1_ccr_ / n; out->duty[1] = *im.pwm2_ccr_ / n; out->duty[2] = *im.pwm3_ccr_ / n;
  out->enable = gate_on; out->brake = gate_on && !*im.pwm1_ccr_ && !*im.pwm2_ccr_ && !*im.pwm3_ccr_;
  if (latch_current > 0 && dev->servo->status().mode == kCurrent) out->latch_halves = latch_current;
  return 0; }

void telemetry(bm_tele* t) {
  *t = {}; if (!dev) return; const auto& s = dev->servo->status();
  t->id_a = s.d_A; t->iq_a = s.q_A; t->torque_nm = s.torque_Nm; t->pos_rad = s.position * kTau; t->vel_rad_s = s.velocity * kTau; t->vbus_v = s.filt_bus_V;
  t->mode = s.mode; t->fault = s.mode == kFault ? static_cast<int>(s.fault) : 0;
  std::snprintf(t->note, sizeof t->note, "code=%d cog=%.4gA imax=%.4gA junc=%.0fC", static_cast<int>(s.fault), dev->impl().control_.q_comp_A,
                dev->servo->config().max_current_A, dev->impl().fet_model_status_.max_junction_C); }

int set_option(const char* key, double v) {
  const std::string k = key;
  if (k == "board") { if (v != 1 && v != 2 && v != 3) return -1; family = static_cast<int>(v); return 0; }   // 1 n1, 2 c1, 3 x1
  if (k == "pwm_hz") { pwm_opt = v; return 0; }
  if (k == "csa_gain") { if (v != 5 && v != 10 && v != 20 && v != 40) return -1; gain_opt = v; return 0; }
  if (k == "latch_halves") { latch_opt = static_cast<int>(v); return 0; }
  if (k == "latch_halves_current_mode") { if (v < 0) return -1; latch_current = static_cast<int>(v); return 0; }   // 0: same as every other mode
  if (k == "encoder_fail") { enc_fail = v; return 0; }
  if (k == "clear_settings") { pending.clear(); return 0; }
  if (k == "driver_fault") { board_fault = v; return 0; }                              // pulls the gate driver nFAULT pin low
  if (k == "zero_position_rad") { if (!have_cfg) return -1; dev->servo->SetOutputPosition(v / kTau); return 0; }
  if (k == "output_encoder_cpr") { bool ok = true;                                     // docs/guides/dual-encoders.md
    for (auto& p : std::vector<std::pair<std::string, double>>{{"motor_position.sources.1.aux_number", 2}, {"motor_position.sources.1.type", 1}, {"motor_position.sources.1.cpr", v},
         {"motor_position.sources.1.reference", 1}, {"motor_position.output.source", 1}}) ok = set_option(p.first.c_str(), p.second) == 0 && ok;
    return ok ? 0 : -1; }
  if (k.find('.') == std::string::npos) return -1;
  if (have_cfg && !set_conf(k, v)) return -1;                                          // running device: takes effect now
  pending.emplace_back(k, v); return 0; }                                              // and every later init(), which checks it

const bm_api api = {BM_ABI, "moteus", "vendor-code-executed", "dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5", "Apache-2.0",
                    board, init, command, step, telemetry, set_option};
}  // namespace
extern "C" __attribute__((visibility("default"))) const bm_api* bm_get_api(void) { return &api; }
