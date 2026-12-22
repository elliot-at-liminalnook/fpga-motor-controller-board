/* SimpleFOC (Arduino-FOC v2.4.0) behind bm_api.h. SPDX-License-Identifier: MIT
 * The library is compiled unmodified; this file is the user's sketch plus the board's
 * timer, converter and SPI. The sketch runs as a coroutine with its own clock, so the
 * control loop is NOT locked to the PWM. Every substitution is listed in README.md. */
#include <ucontext.h>
#include <cstdio>
#include <map>
#include <new>
#include "BLDCMotor.h"
#include "current_sense/LowsideCurrentSense.h"
#include "drivers/BLDCDriver6PWM.h"
#include "sensors/MagneticSensorSPI.h"
#include "communication/SimpleFOCDebug.h"
#include "bm_api.h"
/* board: ST B-G431B-ESC1 as set up by the library's own example and driver files */
static constexpr double PWM_HZ = 25000;       /* stm32_mcu.h:35 */
static constexpr int ARR1 = 3400;             /* ARR+1 = 170 MHz / 2 / 25 kHz; the clock is an assumption, see README */
static constexpr double DEAD_S = 136 / 170e6; /* dead_zone 2 % (BLDCDriver6PWM.cpp:21) through __LL_TIM_CALC_DEADTIME (stm32_mcu.cpp:337-339) */
static constexpr double SHUNT = 0.003, GAIN = 64.0 / 7.0;   /* B_G431B_ESC1.ino:12 */
static constexpr double TWO_PI = 2 * M_PI, TPWM = 1 / PWM_HZ;
static bm_config C; static bm_board B; static bm_obs obs; static bool inited, started, live, failed;
static double now_s = 5, step_end = 5; static ucontext_t uc_main, uc_sketch; static char stack_[1 << 20];
static double duty[3]; static bool on_; static double dith[3];
static bm_cmd pend; static bool have; static int mode_ = -1; static bm_cmd act;
static double alive_s; static int char_rc = -1, tune_rc = -1, foc_rc = -1; static double align_done_s = -1;
Print Serial; SPIClass SPI;
static std::map<std::string, double> opt = {
  {"loop_hz", 10000}, {"foc_compute_us", 40}, {"current_bw_hz", NAN}, {"modulation", 1}, {"torque_mode", 2}, {"velocity_filter_s", NAN},
  {"velocity_integral", NAN}, {"velocity_limit_rad_s", NAN}, {"voltage_limit_v", NAN}, {"library_default_gains", 0}, {"spi_clock_hz", 1000000},
  {"run_align", 0}, {"run_characterise", 0}, {"align_voltage_v", NAN}, {"motion_downsample", NAN},
  {"dirty_memory", 0}, {"omit_ld", 0}};   /* 1 = give the constructor one inductance only, see README: the library then mis-tunes the d axis */
static double o(const char* k, double d) { double v = opt.at(k); return std::isnan(v) ? d : v; }

/* ---- the sketch's clock -------------------------------------------------------------- */
static void spend(double s) { now_s += s; while (live && now_s >= step_end) swapcontext(&uc_sketch, &uc_main); }
unsigned long micros() { return (uint32_t)(now_s * 1e6); }
void delay(unsigned long ms) { spend(ms * 1e-3); }
void delayMicroseconds(unsigned int us) { spend(us * 1e-6); }
uint16_t SPIClass::transfer16(uint16_t) {
  spend(16.0 / s.hz); if (!obs.enc_ok) return 0xFFFF;         /* nobody drives the line: pulled high */
  uint16_t w = (uint16_t)(((uint64_t)obs.enc * 16384u) / C.enc_cpr); return w | ((__builtin_popcount(w) & 1) << 15);
}

/* ---- hardware_api.h for this board: same arithmetic as the vendor's STM32 file --------- */
void* _configure6PWM(long f, const float dz, const int, const int, const int, const int, const int, const int) { static GenericDriverParams p; p.pwm_frequency = f; p.dead_zone = dz; return &p; }
void _writeDutyCycle6PWM(float a, float b, float c, PhaseState* st, void*) {
  spend(opt["foc_compute_us"] * 1e-6);
  float d[3] = {a, b, c}; bool all = true;
  for (int k = 0; k < 3; ++k) { uint32_t n = d[k] * ARR1; if (st[k] == PhaseState::PHASE_OFF) { n = 0; all = false; } duty[C.phase_swap && k ? 3 - k : k] = (double)n / ARR1; }   /* stm32_mcu.cpp:689-694 */
  on_ = all;
}
void* _configureADCLowSide(const void*, const int a, const int b, const int c) { static GenericCurrentSenseParams p; p.pins[0] = a; p.pins[1] = b; p.pins[2] = c; p.adc_voltage_conv = 3.3f / 4096.0f; return &p; }   /* b_g431_mcu.cpp:12-13 */
void* _driverSyncLowSide(void*, void* p) { return p; }
void _startADC3PinConversionLowSide() {}
float _readADCVoltageLowSide(const int pin, const void* p) {      /* pins 1,2,3 = legs A,B,C; newest DMA result */
  int k = pin - 1; k = C.phase_swap && k ? 3 - k : k; double z = B.csa_bias_v / B.adc_vref * 4096, x = obs.adc_i[k];
  if (!live) { double w = C.adc_offset_code[k] + dith[k]; x = std::floor(w + .5); dith[k] = w - x; }
  uint32_t raw = (uint32_t)std::fmin(std::fmax(2 * z - x, 0), 4095);  /* the real amplifier inverts: hence the example's -64/7 */
  return raw * ((const GenericCurrentSenseParams*)p)->adc_voltage_conv;
}

/* ---- the user's sketch ----------------------------------------------------------------- */
/* In every example the objects are globals, so memory starts at zero. That matters: the library never
 * initialises feed_forward_current. A plain "new" made the drive run away on random memory (test_simplefoc). */
template <class T, class... A> static T* global(A... a) { alignas(T) static unsigned char m[sizeof(T)]; if (opt["dirty_memory"]) for (auto& c : m) c = 0x41; return new (m) T(a...); }
static BLDCMotor* motor; static BLDCDriver6PWM* driver; static LowsideCurrentSense* sense; static MagneticSensorSPI* sensor;
static float impedance(FOCMotor* m) {                                /* the library has no impedance mode; this is its documented user hook */
  return (act.kp_nm_rad * (act.pos_rad - m->shaft_angle) + act.kd_nm_s_rad * (act.vel_rad_s - m->shaft_velocity) + act.ff_nm) / C.kt_nm_a;
}
static void setup_board() {
  SimpleFOCDebug::enable(&Serial);
  sensor = global<MagneticSensorSPI>(AS5047_SPI, 10, (long)opt["spi_clock_hz"]); sensor->init();
  driver = global<BLDCDriver6PWM>(1, 2, 3, 4, 5, 6); driver->voltage_power_supply = C.vbus_nominal; driver->pwm_frequency = PWM_HZ; driver->init();
  motor = global<BLDCMotor>(C.pole_pairs, C.r_ohm, NOT_SET, C.l_h, opt["omit_ld"] ? NOT_SET : (float)C.l_h); auto& m = *motor;
  m.linkSensor(sensor); m.linkDriver(driver);
  sense = global<LowsideCurrentSense>(SHUNT, -64.0f / 7.0f, 1, 2, 3); sense->linkDriver(driver); sense->init(); sense->skip_align = true; m.linkCurrentSense(sense);
  m.foc_modulation = opt["modulation"] != 0 ? FOCModulationType::SpaceVectorPWM : FOCModulationType::SinePWM;
  m.torque_controller = (TorqueControlType)(int)opt["torque_mode"]; m.controller = MotionControlType::torque;
  m.voltage_limit = o("voltage_limit_v", opt["modulation"] != 0 ? 0.9 * C.vbus_nominal / std::sqrt(3.0) : 0.45 * C.vbus_nominal);
  m.voltage_sensor_align = o("align_voltage_v", m.voltage_sensor_align); m.current_limit = C.i_max_a;
  m.velocity_limit = o("velocity_limit_rad_s", C.flux_wb > 0 ? C.vbus_nominal / std::sqrt(3.0) / (C.flux_wb * C.pole_pairs) : m.velocity_limit);
  m.LPF_velocity.Tf = o("velocity_filter_s", m.LPF_velocity.Tf); if (!std::isnan(opt["motion_downsample"])) m.motion_downsample = opt["motion_downsample"];
  if (C.kd_nm_s_rad > 0) { m.PID_velocity.P = C.kd_nm_s_rad / C.kt_nm_a; m.PID_velocity.I = 0; m.P_angle.P = C.kp_nm_rad / C.kd_nm_s_rad; }
  m.PID_velocity.I = o("velocity_integral", m.PID_velocity.I);
  m.linkCustomMotionControl(impedance); if (!m.init()) failed = true;
}
static void tune() {                                                 /* docs: 5 to 10 % of the loop rate; the library refuses above 50 % */
  double cap = 0.1 * opt["loop_hz"], bw = o("current_bw_hz", C.current_bw_hz > 0 ? std::fmin(C.current_bw_hz, cap) : cap);
  if (!opt["library_default_gains"]) tune_rc = motor->tuneCurrentController(bw);
}
static void apply(const bm_cmd& q) {
  auto& m = *motor; act = q;
  if (q.mode == BM_STOP) { if (m.enabled) m.disable(); mode_ = q.mode; return; }
  double lim = q.max_torque_nm > 0 ? std::fmin(C.i_max_a, q.max_torque_nm / C.kt_nm_a) : C.i_max_a; if (m.current_limit != (float)lim) m.updateCurrentLimit(lim);
  if (q.mode != mode_) {
    if (!m.enabled) m.enable();
    m.updateMotionControlType(q.mode == BM_POSITION ? MotionControlType::angle : q.mode == BM_VELOCITY ? MotionControlType::velocity : q.mode == BM_IMPEDANCE ? MotionControlType::custom : MotionControlType::torque);
    mode_ = q.mode;
  }
  m.feed_forward_current.d = q.mode == BM_CURRENT ? q.id_a : 0; m.feed_forward_velocity = q.mode == BM_POSITION ? q.vel_rad_s : 0;
  m.target = q.mode == BM_CURRENT ? q.iq_a : q.mode == BM_TORQUE ? q.torque_nm / C.kt_nm_a : q.mode == BM_VELOCITY ? q.vel_rad_s : q.pos_rad;
}
static void sketch() {
  setup_board(); auto& m = *motor; bool align = opt["run_align"] != 0;
  if (!align) { m.sensor_direction = C.enc_sign > 0 ? Direction::CW : Direction::CCW; m.zero_electric_angle = _normalizeAngle(-C.enc_elec_offset_rad); }
  now_s = std::ceil(now_s); step_end = now_s; double t0 = now_s; live = true; spend(0);         /* power-up is over; from here the plant sees us */
  foc_rc = m.initFOC(); if (!foc_rc) failed = true;
  if (!failed && opt["run_characterise"]) char_rc = m.characteriseMotor(m.voltage_sensor_align);
  if (!failed) tune(); align_done_s = now_s - t0;
  mode_ = BM_CURRENT;                                                 /* as in the example: live at zero target as soon as setup ends */
  double T = 1 / opt["loop_hz"], next = now_s;
  for (;;) {
    m.loopFOC(); m.move(); if (have && !failed) { have = false; apply(pend); }
    alive_s = now_s; next += T; if (next > now_s) spend(next - now_s); else { next = now_s; spend(1e-6); }
  }
}

/* ---- bm_api ------------------------------------------------------------------------------ */
static void board(bm_board* b) {
  *b = {}; b->pwm_hz = PWM_HZ; b->control_halves = 2; b->latch_halves = 2; b->shunt_ohm = SHUNT; b->csa_gain = GAIN; b->adc_vref = 3.3; b->csa_bias_v = 1.65; b->adc_bits = 12;
  b->current_channels = 3; b->vbus_scale = 10.4; b->deadtime_s = DEAD_S; b->max_duty = 1; b->low_side_sense = 1;   /* vbus_scale is not used by this library: a placeholder */
}
static int init(const bm_board* b, const bm_config* c) {
  if (inited || !b || !c || c->pole_pairs <= 0 || c->enc_cpr < 2 || c->kt_nm_a <= 0 || (c->enc_sign != 1 && c->enc_sign != -1) || !(opt["loop_hz"] >= 100)) return -1;
  if (b->control_halves != 2 || b->latch_halves != 2 || std::fabs(b->pwm_hz - PWM_HZ) > 1e-6) return -2;
  C = *c; B = *b; inited = true; return 0;
}
static int command(const bm_cmd* q) { if (!inited || q->mode < 0 || q->mode > BM_VELOCITY) return -1; pend = *q; have = true; return 0; }
static int step(const bm_obs* b, bm_out* u) {
  if (!inited) return -1; obs = *b;
  if (!started) { started = true; getcontext(&uc_sketch); uc_sketch.uc_stack.ss_sp = stack_; uc_sketch.uc_stack.ss_size = sizeof stack_; uc_sketch.uc_link = &uc_main; makecontext(&uc_sketch, sketch, 0); swapcontext(&uc_main, &uc_sketch); }
  step_end += TPWM; swapcontext(&uc_main, &uc_sketch);
  for (int k = 0; k < 3; ++k) u->duty[k] = duty[k]; u->enable = on_; u->brake = 0; return 0;
}
static void telemetry(bm_tele* t) {
  *t = {}; if (!started) return; auto& m = *motor; t->id_a = m.current.d; t->iq_a = m.current.q; t->torque_nm = m.current.q * C.kt_nm_a; t->pos_rad = m.shaft_angle; t->vel_rad_s = m.shaft_velocity;
  t->vbus_v = C.vbus_nominal; t->mode = m.controller; t->fault = m.motor_status == FOCMotorStatus::motor_calib_failed || m.motor_status == FOCMotorStatus::motor_init_failed;
  snprintf(t->note, sizeof t->note, "status %d loop %u us", (int)m.motor_status, (unsigned)m.loopfoc_time_us);
}
static int set_option(const char* k, double v) { if (inited || !opt.count(k)) return -1; opt[k] = v; return 0; }
struct Dump { ~Dump() { const char* f = getenv("SIMPLEFOC_PROBE_OUT"); if (!f || !started) return; FILE* o = fopen(f, "w"); if (!o) return; auto& m = *motor;
  std::string s; for (char c : Serial.log) s += c == '\n' ? '|' : (c == '"' || c == '\\' || (unsigned char)c < 32) ? ' ' : c;
  fprintf(o, "{\"p\":%.9g,\"i\":%.9g,\"tf\":%.9g,\"r\":%.9g,\"ld\":%.9g,\"lq\":%.9g,\"zero\":%.9g,\"direction\":%d,\"loop_us\":%u,\"foc_rc\":%d,\"char_rc\":%d,\"tune_rc\":%d,\"setup_s\":%.6f,\"voltage_limit\":%.9g,\"log\":\"%s\"}\n",
    m.PID_current_q.P, m.PID_current_q.I, m.LPF_current_q.Tf, m.phase_resistance, m.axis_inductance.d, m.axis_inductance.q, m.zero_electric_angle, (int)m.sensor_direction, (unsigned)m.loopfoc_time_us, foc_rc, char_rc, tune_rc, align_done_s, m.voltage_limit, s.c_str()); fclose(o); } };
static Dump dump;
static const bm_api api = {BM_ABI, "SimpleFOC v2.4.0 on a B-G431B-ESC1 board model", "vendor-code-executed", "b3d8f3931342ae68a980d0140e24b9048eba098b", "MIT", board, init, command, step, telemetry, set_option};
extern "C" const bm_api* bm_get_api(void) { return &api; }
