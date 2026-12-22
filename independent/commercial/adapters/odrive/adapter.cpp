/* ODrive v0.5.6 open firmware behind bm_api.h. SPDX-License-Identifier: MIT
 * The firmware itself (vendor/ODrive, MIT) is compiled unmodified. This file is the
 * "wiring": it loads converter registers, raises the two timer interrupts, delivers
 * CAN messages and reads back the PWM registers. Substitutions are in README.md.
 * M1 (axis 1, TIM8) is used because its current sample falls exactly on the interrupt. */
#include <cmath>
#include <cstdio>
#include <cstring>
#include <map>
#include <string>
#include "odrive_main.h"
#include "shim.hpp"
#include "bm_api.h"
#define X extern "C"
X int odrive_main(void); X void TIM8_UP_TIM13_IRQHandler(void); X void OTG_HS_IRQHandler(void);
extern Controller controllers[];
extern uint16_t adc_measurements_[];
static constexpr int AX = 1, HALVES = 2 * (TIM_1_8_RCR + 1);
static constexpr double TWO_PI = 2 * M_PI;
static bm_config C; static bm_board B; static bool booted, inited, have_cmd; static bm_cmd cmd; static char note[64];
static int sent_mode = -1; static float sent[8]; static double vsign = 1;
static double dith[3]; static uint32_t evt; static uint16_t cnt_enc; static uint32_t prev_enc; static float code_lsb;
static std::map<std::string, double> opt = {      /* every key accepted by set_option; NAN = vendor default / derived */
  {"csa_gain", 40}, {"current_control_bandwidth_rad_s", NAN}, {"encoder_incremental", 0},
  {"encoder_bandwidth", NAN}, {"R_wL_FF_enable", 0}, {"bEMF_FF_enable", 0}, {"dc_max_negative_current_a", -INFINITY},
  {"vel_limit_turn_s", NAN}, {"current_lim_margin_a", NAN}, {"vel_integrator_bandwidth_hz", 0}, {"input_mode", NAN}, {"input_filter_bandwidth", NAN},
  {"enable_torque_mode_vel_limit", NAN}, {"pre_calibrated", 1}, {"calibration_current_a", NAN}, {"calibration_voltage_v", NAN},
  {"anticogging_enabled", 1}, {"trap_vel_limit", NAN}, {"trap_accel_limit", NAN},
  /* procedures an owner starts by hand; here they run before host commands are let through */
  {"run_full_calibration", 0}, {"run_anticogging_calibration", 0}};
static float o(const char* k, float dflt) { double v = opt.at(k); return std::isnan(v) ? dflt : (float)v; }
static Axis& ax() { return axes[AX]; }
static uint32_t cpr() { return opt["encoder_incremental"] ? C.enc_cpr : 16384u; }

/* ---- hooks called from vendor code ------------------------------------------------ */
void shim_mid_cycle() {            /* the timer interrupt half-way through the control loop (zero-current sample) */
  if (!(TIM8->CR1 & TIM_CR1_CEN)) return;
  if (TIM8->BDTR & TIM_BDTR_AOE) TIM8->BDTR |= TIM_BDTR_MOE;
  TIM8->CR1 |= TIM_CR1_DIR; TIM8_UP_TIM13_IRQHandler();
  double off[3]; for (int k = 0; k < 3; ++k) { double w = C.adc_offset_code[k] + dith[k]; off[k] = std::floor(w + 0.5); dith[k] = w - off[k]; }
  ADC2->DR = ADC2->JDR1 = (uint32_t)off[0]; ADC3->DR = ADC3->JDR1 = (uint32_t)off[1];
  ADC1->SR = ADC2->SR = ADC3->SR = ADC_SR_EOC | ADC_SR_JEOC;
}
X osStatus osKernelStart(void) { throw 1; }          /* leave the vendor main(); threads run from step() */

/* The gate driver has four amplifier gains; the user picks one through requested_current_range (motor.cpp:318-332).
 * bm_api asks for the board before the options, so here the case picks it as board.csa_gain = 80, 40, 20 or 10. */
static double range_for(double g) { return 0.97 * 0.9 * 1.35 / SHUNT_RESISTANCE / g; }
/* ---- what a user would type into odrivetool, before the firmware applies it -------- */
static void configure() {
  auto& m = motors[AX].config_; auto& e = encoders[AX].config_; auto& c = controllers[AX].config_;
  bool pre = opt["pre_calibrated"] != 0;
  odrv.config_.enable_uart_a = false; odrv.config_.gpio_modes[1] = odrv.config_.gpio_modes[2] = ODriveIntf::GPIO_MODE_DIGITAL;
  odrv.config_.dc_max_negative_current = o("dc_max_negative_current_a", -0.01f);
  m.pole_pairs = C.pole_pairs; m.pre_calibrated = pre;
  if (pre) { m.phase_resistance = C.r_ohm; m.phase_inductance = C.l_h; }
  m.torque_constant = C.kt_nm_a; m.current_lim = C.i_max_a; m.current_lim_margin = o("current_lim_margin_a", m.current_lim_margin);
  m.requested_current_range = range_for(B.csa_gain);
  m.current_control_bandwidth = o("current_control_bandwidth_rad_s", C.current_bw_hz > 0 ? TWO_PI * C.current_bw_hz : m.current_control_bandwidth);
  m.R_wL_FF_enable = opt["R_wL_FF_enable"]; m.bEMF_FF_enable = opt["bEMF_FF_enable"];
  m.calibration_current = o("calibration_current_a", m.calibration_current); m.resistance_calib_max_voltage = o("calibration_voltage_v", m.resistance_calib_max_voltage);
  ax().config_.calibration_lockin.current = m.calibration_current;
  e.mode = opt["encoder_incremental"] ? Encoder::MODE_INCREMENTAL : Encoder::MODE_SPI_ABS_AMS;
  e.cpr = cpr(); e.abs_spi_cs_gpio_pin = 7; e.pre_calibrated = pre; e.bandwidth = o("encoder_bandwidth", e.bandwidth);
  if (pre) {
    /* theta_e = enc_sign*pp*2pi*enc/cpr + offset. Output leg 0 is wired to ODrive phase B, 1 to C, 2 to A
     * (A has no shunt), so the drive's own angle is theta_e + 120 deg, or -theta_e + 120 deg with swapped leads. */
    int sw = C.phase_swap ? -1 : 1, dir = C.enc_sign * sw;
    double po = -dir * (sw * C.enc_elec_offset_rad + TWO_PI / 3) * cpr() / (TWO_PI * C.pole_pairs), i = std::floor(po);
    e.phase_offset = (int32_t)i; e.phase_offset_float = (float)(po - i); e.direction = dir;
  }
  /* user must raise the 2 turn/s default; use the speed at which back-EMF fills the bus */
  double w0 = C.flux_wb > 0 ? C.vbus_nominal / std::sqrt(3.0) / (C.flux_wb * C.pole_pairs) / TWO_PI : 2.0;
  c.vel_limit = o("vel_limit_turn_s", (float)w0); c.anticogging.anticogging_enabled = opt["anticogging_enabled"];
  c.input_filter_bandwidth = o("input_filter_bandwidth", c.input_filter_bandwidth);
  c.enable_torque_mode_vel_limit = o("enable_torque_mode_vel_limit", c.enable_torque_mode_vel_limit);
  if (C.kd_nm_s_rad > 0) { c.vel_gain = C.kd_nm_s_rad * TWO_PI; c.pos_gain = C.kp_nm_rad / C.kd_nm_s_rad; }
  c.vel_integrator_gain = 0.5f * (float)opt["vel_integrator_bandwidth_hz"] * c.vel_gain;    /* docs/control.rst formula */
  ax().trap_traj_.config_.vel_limit = o("trap_vel_limit", ax().trap_traj_.config_.vel_limit);
  ax().trap_traj_.config_.accel_limit = ax().trap_traj_.config_.decel_limit = o("trap_accel_limit", ax().trap_traj_.config_.accel_limit);
  ax().config_.enable_watchdog = C.watchdog_s > 0; ax().config_.watchdog_timeout = C.watchdog_s;
}
/* The firmware reads its settings from flash, finds it blank, loads defaults and applies
 * them. A user would then set values, save and reboot. Writing them at the first board
 * call after that point and applying them with the vendor's own functions gives the same
 * state as the second boot. */
void shim_user_config() {
  configure();
  for (auto& x : axes) { x.encoder_.apply_config(x.motor_.config_.motor_type); x.controller_.apply_config(); x.motor_.apply_config(); x.apply_config(); }
}

/* ---- one 125 us control event ------------------------------------------------------ */
static uint16_t therm_code(double t) {
  double lo = 0.02, hi = 0.98; static const float fet_thermistor_poly_coeffs[] = {363.93910201f, -462.15369634f, 307.55129571f, -27.72569531f};  /* Board/v3/board.cpp:53-54 */
  auto f = [](double x) { double y = 0; for (int i = 0; i < 4; ++i) y = y * x + fet_thermistor_poly_coeffs[i]; return y; };
  for (int i = 0; i < 40; ++i) { double m = 0.5 * (lo + hi); (f(m) < t ? lo : hi) = m; } return (uint16_t)std::lround(lo * 4096);
}
static void event(const bm_obs* b, bool quiet) {
  if (TIM8->BDTR & TIM_BDTR_AOE) TIM8->BDTR |= TIM_BDTR_MOE;        /* hardware: outputs switch on at the update event */
  int c1 = quiet ? (int)std::lround(C.adc_offset_code[0]) : b->adc_i[0], c2 = quiet ? (int)std::lround(C.adc_offset_code[1]) : b->adc_i[1];
  ADC1->JDR1 = b->adc_vbus; ADC2->DR = c1; ADC3->DR = c2; ADC2->JDR1 = ADC3->JDR1 = 2048;   /* M0 has no motor */
  ADC1->SR = ADC2->SR = ADC3->SR = ADC_SR_EOC | ADC_SR_JEOC;
  adc_measurements_[4] = therm_code(b->temp_fet_c); adc_measurements_[15] = therm_code(25);
  if (opt["encoder_incremental"]) {                                  /* quadrature lines: a missing encoder just stops counting */
    if (b->enc_ok) { int32_t d = (int32_t)(b->enc - prev_enc), n = (int32_t)C.enc_cpr; if (d > n / 2) d -= n; if (d < -n / 2) d += n; cnt_enc += (uint16_t)d; prev_enc = b->enc; }
    TIM4->CNT = cnt_enc;
  } else { shim.enc_ok = b->enc_ok; shim.enc14 = (uint16_t)(((uint64_t)b->enc * 16384u) / C.enc_cpr); }
  if (TIM8->CR1 & TIM_CR1_CEN) { TIM8->CR1 &= ~TIM_CR1_DIR; TIM8_UP_TIM13_IRQHandler(); OTG_HS_IRQHandler(); }
  if (++evt % 8 == 0) ++shim.ms;                                     /* 8 events of 125 us = 1 ms tick */
  shim_run_threads();
}
static void boot(const bm_obs* b) {                                  /* board was powered 2 s earlier, holding still at this reading */
  prev_enc = b->enc; cnt_enc = (uint16_t)b->enc;
  try { odrive_main(); } catch (int) {}
  for (int i = 0; i < 8 * 2100; ++i) event(b, true);
  if (opt["encoder_incremental"]) {                                  /* index search already done before the test */
    auto& e = encoders[AX]; e.set_circular_count(b->enc, false); if (opt["pre_calibrated"]) e.is_ready_ = true;
    for (int i = 0; i < 800; ++i) event(b, true);
  }
  odrv.clear_errors(); ax().watchdog_feed(); booted = true;      /* the host was already talking to the board */
}

/* ---- host commands, sent as real CAN frames to the vendor's decoder ---------------- */
static void can(int id, const void* a, int na, const void* b = nullptr, int nb = 0, const void* c = nullptr, int nc = 0) {
  uint8_t d[8] = {}; memcpy(d, a, na); if (b) memcpy(d + na, b, nb); if (c) memcpy(d + na + nb, c, nc);
  shim_can_push((AX << 5) | id, d, 8);
}
static void can2f(int id, float a, float b) { can(id, &a, 4, &b, 4); }
static void can2i(int id, int32_t a, int32_t b) { can(id, &a, 4, &b, 4); }
static int16_t milli(double v) { return (int16_t)std::lround(std::fmin(std::fmax(v * 1000, -32767), 32767)); }
static int host_send(const bm_cmd& q) {
  using S = CANSimple; const double s = C.enc_sign;
  if (q.mode == BM_STOP) { if (sent_mode != BM_STOP) can2i(S::MSG_SET_AXIS_REQUESTED_STATE, Axis::AXIS_STATE_IDLE, 0); sent_mode = BM_STOP; return 0; }
  if (q.mode < 0 || q.mode > BM_VELOCITY) return -1;
  if (q.mode == BM_CURRENT && q.id_a != 0) return -1;                /* no user d-axis current command in this firmware */
  double kp = q.kp_nm_rad, kd = q.kd_nm_s_rad;
  if (q.mode == BM_IMPEDANCE && kp > 0 && kd <= 0) return -1;        /* stiffness is made as pos_gain*vel_gain: needs damping */
  float lim = q.max_torque_nm > 0 ? (float)std::fmin(C.i_max_a, q.max_torque_nm / C.kt_nm_a) : (float)C.i_max_a;
  if (sent[0] != lim || sent_mode < 0) { can2f(S::MSG_SET_LIMITS, controllers[AX].config_.vel_limit, lim); sent[0] = lim; }
  int cm = q.mode == BM_CURRENT || q.mode == BM_TORQUE ? Controller::CONTROL_MODE_TORQUE_CONTROL
         : q.mode == BM_VELOCITY ? Controller::CONTROL_MODE_VELOCITY_CONTROL : Controller::CONTROL_MODE_POSITION_CONTROL;
  int im = q.mode == BM_POSITION ? (int)o("input_mode", Controller::INPUT_MODE_PASSTHROUGH) : (int)Controller::INPUT_MODE_PASSTHROUGH;
  if (q.mode != sent_mode) can2i(S::MSG_SET_CONTROLLER_MODES, cm, im);
  float pg, vg, vi;
  if (q.mode == BM_IMPEDANCE) { vg = kd * TWO_PI; pg = kd > 0 ? kp / kd : 0; vi = 0; }
  else { auto kd0 = C.kd_nm_s_rad; vg = kd0 > 0 ? kd0 * TWO_PI : 1.0f / 6; pg = kd0 > 0 ? C.kp_nm_rad / kd0 : 20.0f; vi = 0.5f * (float)opt["vel_integrator_bandwidth_hz"] * vg; }
  if (sent_mode < 0 || pg != sent[1]) { can2f(S::MSG_SET_POS_GAIN, pg, 0); sent[1] = pg; }
  if (sent_mode < 0 || vg != sent[2] || vi != sent[3]) { can2f(S::MSG_SET_VEL_GAINS, vg, vi); sent[2] = vg; sent[3] = vi; }
  if (cm == Controller::CONTROL_MODE_TORQUE_CONTROL) { float t = s * (q.mode == BM_CURRENT ? q.iq_a * C.kt_nm_a : q.torque_nm); can(S::MSG_SET_INPUT_TORQUE, &t, 4); }
  else if (cm == Controller::CONTROL_MODE_VELOCITY_CONTROL) can2f(S::MSG_SET_INPUT_VEL, s * q.vel_rad_s / TWO_PI, s * q.ff_nm);
  else { float p = s * q.pos_rad / TWO_PI; int16_t v = milli(s * q.vel_rad_s / TWO_PI), t = milli(s * q.ff_nm); can(S::MSG_SET_INPUT_POS, &p, 4, &v, 2, &t, 2); }
  if (sent_mode <= BM_STOP) can2i(S::MSG_SET_AXIS_REQUESTED_STATE, Axis::AXIS_STATE_CLOSED_LOOP_CONTROL, 0);
  sent_mode = q.mode; return 0;
}

/* Dead time: 20 timer clocks (119 ns) from the processor PLUS the gate driver's own. DRV8301 datasheet: 50 ns with
 * 0 ohm to 500 ns with 150 kohm on pin DTC, linear, added to the processor's in 6-input mode. ODrive v3.5 schematic: 18 kohm. */
static constexpr double DRIVER_DEAD_S = 50e-9 + (500e-9 - 50e-9) * 18.0 / 150.0;   /* 104 ns */
/* ---- bm_api ------------------------------------------------------------------------ */
static void board(bm_board* b) {
  *b = {}; b->pwm_hz = (double)TIM_1_8_CLOCK_HZ / (2 * TIM_1_8_PERIOD_CLOCKS); b->control_halves = HALVES; b->latch_halves = HALVES;
  b->shunt_ohm = SHUNT_RESISTANCE; b->csa_gain = opt["csa_gain"];   /* default 40: gain at the firmware default range of 60 A */ b->adc_vref = 3.3; b->csa_bias_v = 1.65; b->adc_bits = 12;
  b->current_channels = 2; b->vbus_scale = VBUS_S_DIVIDER_RATIO; b->deadtime_s = (double)TIM_1_8_DEADTIME_CLOCKS / TIM_1_8_CLOCK_HZ + DRIVER_DEAD_S; b->max_duty = 0.9; b->low_side_sense = 1;
}
static int init(const bm_board* b, const bm_config* c) {
  if (inited || !b || !c || c->pole_pairs <= 0 || c->enc_cpr < 2 || c->kt_nm_a <= 0 || (c->enc_sign != 1 && c->enc_sign != -1)) return -1;
  bm_board want; board(&want);
  if (b->control_halves != want.control_halves || b->latch_halves != want.latch_halves) return -2;
  if (b->csa_gain != 80 && b->csa_gain != 40 && b->csa_gain != 20 && b->csa_gain != 10) return -4;
  if (opt["encoder_incremental"] && c->enc_cpr > 65536) return -3;   /* 16-bit counter */
  C = *c; B = *b; inited = true; return 0;
}
static int phase_ = 0, wait_ = 0;    /* 0 normal, 1 full calibration, 2 anticogging calibration, 3 waiting for the encoder filter */
static double held = 0;              /* seconds spent in procedures */
static void procedures() {
  if (!phase_) return;
  if (phase_ == 3) { if (++wait_ < 80) return; phase_ = 0; if (have_cmd) host_send(cmd); return; }   /* 10 ms idle so the encoder filter locks before arming, as it would on a powered board */
  held += (double)HALVES * TIM_1_8_PERIOD_CLOCKS / TIM_1_8_CLOCK_HZ;
  static int settle = 0;
  if (phase_ == 1) { if (held < .1 || ax().current_state_ != Axis::AXIS_STATE_IDLE || ax().requested_state_ != Axis::AXIS_STATE_UNDEFINED) return;
    phase_ = opt["run_anticogging_calibration"] && !odrv.any_error() ? 2 : 0; settle = 0; if (!phase_ && have_cmd) host_send(cmd); if (!phase_) return; }
  if (phase_ == 2) {                 /* hold position, wait 0.5 s, start the vendor routine, wait until it finishes */
    if (settle == 0) { bm_cmd h{}; h.mode = BM_POSITION; h.pos_rad = C.enc_sign * TWO_PI * encoders[AX].pos_estimate_.any().value_or(0); host_send(h); }
    if (++settle == 4000) { uint8_t z[8] = {}; can(CANSimple::MSG_START_ANTICOGGING, z, 8); }
    if (settle > 4100 && (odrv.any_error() || !controllers[AX].config_.anticogging.calib_anticogging)) { phase_ = 0; sent_mode = BM_STOP; if (have_cmd) host_send(cmd); }
  }
}
static int command(const bm_cmd* q) {
  if (!inited) return -1;
  if (!booted || phase_) { cmd = *q; have_cmd = true; if (booted) ax().watchdog_feed();   /* delivered as soon as the board is ready */
    return (q->mode < 0 || q->mode > BM_VELOCITY || (q->mode == BM_CURRENT && q->id_a != 0) || (q->mode == BM_IMPEDANCE && q->kp_nm_rad > 0 && q->kd_nm_s_rad <= 0)) ? (have_cmd = false, -1) : 0; }
  return host_send(*q);
}
static int step(const bm_obs* b, bm_out* u) {
  if (!inited) return -1;
  if (!booted) { boot(b);
    if (opt["run_full_calibration"]) { phase_ = 1; can2i(CANSimple::MSG_SET_AXIS_REQUESTED_STATE, Axis::AXIS_STATE_FULL_CALIBRATION_SEQUENCE, 0); }
    else if (opt["run_anticogging_calibration"]) phase_ = 2; else phase_ = 3;
    shim_run_threads(); }
  procedures(); event(b, false);
  uint32_t r[3] = {TIM8->CCR2, TIM8->CCR3, TIM8->CCR1};      /* legs 0,1,2 = ODrive phases B,C,A */
  for (int k = 0; k < 3; ++k) u->duty[k] = 1.0 - (double)r[k] / TIM_1_8_PERIOD_CLOCKS;   /* PWM mode 2: on while counter > CCR */
  u->enable = (TIM8->BDTR & TIM_BDTR_AOE) != 0; u->brake = 0; return 0;
}
static void telemetry(bm_tele* t) {
  *t = {}; if (!booted) return; auto& m = motors[AX]; auto& cc = m.current_control_; const double s = C.enc_sign;
  t->id_a = cc.Id_measured_; t->iq_a = cc.Iq_measured_ * m.direction_ * s; t->torque_nm = t->iq_a * m.config_.torque_constant;
  t->pos_rad = s * TWO_PI * encoders[AX].pos_estimate_.any().value_or(0); t->vel_rad_s = s * TWO_PI * encoders[AX].vel_estimate_.any().value_or(0);
  t->vbus_v = vbus_voltage; t->mode = ax().current_state_;
  t->fault = odrv.any_error();
  snprintf(t->note, sizeof t->note, "o%x a%x m%llx e%x c%x", (unsigned)odrv.error_, (unsigned)ax().error_, (unsigned long long)m.error_, (unsigned)encoders[AX].error_, (unsigned)controllers[AX].error_);
}
static int set_option(const char* k, double v) {
  std::string s = k;
  if (booted) {
    auto& m = motors[AX];
    if (s == "clear_errors") { uint8_t z[8] = {}; can(CANSimple::MSG_CLEAR_ERRORS, z, 8); sent_mode = BM_STOP; return 0; }
    if (s == "start_anticogging_calibration") { uint8_t z[8] = {}; can(CANSimple::MSG_START_ANTICOGGING, z, 8); return 0; }
    if (s == "remove_anticogging_bias") { controllers[AX].remove_anticogging_bias(); return 0; }
    if (s == "requested_state") { can2i(CANSimple::MSG_SET_AXIS_REQUESTED_STATE, (int)v, 0); sent_mode = BM_STOP; return 0; }
    if (s == "vel_integrator_bandwidth_hz") { opt[s] = v; return 0; }
    if (s == "anticogging_enabled") { controllers[AX].config_.anticogging.anticogging_enabled = v != 0; return 0; }
    if (s == "R_wL_FF_enable") { m.config_.R_wL_FF_enable = v; return 0; }
    if (s == "bEMF_FF_enable") { m.config_.bEMF_FF_enable = v; return 0; }
    return -1;                                                        /* others need a reboot, as on the board */
  }
  if (!opt.count(s)) return -1; opt[s] = v; return 0;
}
/* read-only results of the vendor's own calibration, for tests and reports */
X double odrive_probe(const char* k) {
  std::string s = k; auto& m = motors[AX]; auto& e = encoders[AX]; auto& a = controllers[AX].config_.anticogging;
  if (s == "R") return m.config_.phase_resistance; if (s == "L") return m.config_.phase_inductance;
  if (s == "phase_offset") return e.config_.phase_offset + (double)e.config_.phase_offset_float; if (s == "direction") return e.config_.direction;
  if (s == "state") return ax().current_state_; if (s == "cog_index") return a.index; if (s == "cog_running") return a.calib_anticogging; if (s == "cog_valid") return controllers[AX].anticogging_valid_;
  if (s.rfind("cog:", 0) == 0) return a.cogging_map[std::stoi(s.substr(4)) % 3600];
  if (s == "p_gain") return m.current_control_.pi_gains_.value().first; if (s == "i_gain") return m.current_control_.pi_gains_.value().second;
  if (s == "rev_gain") return m.phase_current_rev_gain_; if (s == "max_allowed_current") return m.max_allowed_current_; if (s == "deadtime_counts") return TIM8->BDTR & 0xff; if (s == "arr") return TIM8->ARR; if (s == "rcr") return TIM8->RCR;
  if (s == "ck_div") return TIM8->CR1 >> 8 & 3; if (s == "ocmode") return TIM8->CCMR1 >> 4 & 7; if (s == "misconfigured") return odrv.misconfigured_;
  if (s == "fet_temp") return fet_thermistors[AX].temperature_;
  if (s == "iq_setpoint") { auto q = m.current_control_.Idq_setpoint_; return q ? q->second : NAN; }
  return NAN;
}
/* tests read the probes after a run through a side file, because bm_api has no place for them */
struct Dump { ~Dump() { const char* f = getenv("ODRIVE_PROBE_OUT"); if (!f || !booted) return; FILE* o = fopen(f, "w"); if (!o) return;
  static const char* k[] = {"R", "L", "phase_offset", "direction", "state", "cog_index", "cog_running", "cog_valid", "p_gain", "i_gain", "max_allowed_current", "rev_gain", "deadtime_counts", "arr", "rcr", "ck_div", "ocmode", "misconfigured", "fet_temp"};
  fprintf(o, "{"); for (auto x : k) fprintf(o, "\"%s\":%.9g,", x, odrive_probe(x)); bm_tele t; telemetry(&t);
  fprintf(o, "\"held_s\":%.6f,\"note\":\"%s\",\"cog\":[", held, t.note); for (int i = 0; i < 3600; ++i) fprintf(o, "%s%.6g", i ? "," : "", controllers[AX].config_.anticogging.cogging_map[i]); fprintf(o, "]}\n"); fclose(o); } };
static Dump dump;
static const bm_api api = {BM_ABI, "ODrive open firmware v0.5.6 on the discontinued ODrive v3.6 (not S1/Pro/Micro)", "vendor-code-executed",
  "3a2e4dd1bfbda9e4c534d5c7d8428a99c361e783", "MIT", board, init, command, step, telemetry, set_option};
X const bm_api* bm_get_api(void) { return &api; }
