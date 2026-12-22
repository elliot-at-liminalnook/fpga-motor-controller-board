/* SPDX-License-Identifier: GPL-3.0-or-later
 * bm_api.h around the unmodified VESC firmware. All control arithmetic is vendor
 * code; this file only moves numbers between bm_obs/bm_cmd and STM32 registers. */
#include "ch.h"
#include "hal.h"
#include "stm32f4xx_conf.h"
#include "hw.h"
#include "conf_general.h"
#include "mc_interface.h"
#include "mcpwm_foc.h"
#include "encoder/encoder.h"
#include "encoder/encoder_cfg.h"
#include "app.h"
#include "timeout.h"
#include "timer.h"
#include "events.h"
#include "mempools.h"
#include "irq_handlers.h"
#include "commands.h"
#include "confgenerator.h"
#include "buffer.h"
#include "utils_math.h"
#include "main.h"
#include "port.h"
#include "stubs.h"
#include "vesc_ext.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

#define PI 3.14159265358979323846
extern volatile uint16_t ADC_Value[];

/* ---- options (vendor switches a user can set in VESC Tool) ------------------ */
typedef struct { const char *key; double v; const char *what; } opt_t;
static opt_t opts[] = {
  { "sample_mode", 0, "foc_control_sample_mode: 0 V0, 1 V0_V7, 2 V0_V7_INTERPOL" },
  { "f_zv", 0, "foc_f_zv, zero vectors per second; 0 = board default" },
  { "tc_us", 0, "current-loop time constant, us; 0 = from bm_config.current_bw_hz, else 1000" },
  { "pid_rate_hz", 1000, "sp_pid_loop_rate (25..10000)" },
  { "cc_min_current", -1, "cc_min_current, A; -1 = vendor default 0.05" },
  { "cc_decoupling", 0, "foc_cc_decoupling: 0 off, 1 cross, 2 bemf, 3 both" },
  { "sl_erpm", -1, "foc_sl_erpm: encoder below, observer above; -1 = vendor default" },
  { "phase_filter", -1, "foc_phase_filter_enable; -1 = vendor default" },
  { "abs_current_max", -1, "l_abs_current_max, A; -1 = 1.5 x i_max (VESC detection rule)" },
  { "slow_abs", -1, "l_slow_abs_current; -1 = vendor default" },
  { "fault_stop_ms", -1, "m_fault_stop_time_ms; -1 = vendor default 500" },
  { "timeout_brake_a", 0, "current-limited braking current on command timeout, A" },
  { "dt_us", -1, "foc_dt_us observer dead-time term; -1 = vendor default" },
  { "p_ki", 0, "p_pid_ki, per degree-second" },
  { "kd_filter", -1, "p_pid_kd_filter; -1 = vendor default" },
  { "gain_dec_angle", -1, "p_pid_gain_dec_angle, deg; -1 = vendor default" },
  { "boot_cal", 1, "1: run the vendor's boot offset calibration on idle codes" },
  { "emf_sense", 1, "while the bridge is off: 1 the bench's lead-voltage codes if it has them, else computed; 2 always computed; 0 zeros" },
  { "max_vin", 0, "l_max_vin, V; 0 = vendor board default" },
  { "latch_halves", 0, "half PWM periods from sample to new duty; 0 = 1. Use 2 at f_zv 60000: the vendor's ~25 us calculation misses the 16.7 us load point" },
  { "additional_faults", 0, "l_additional_faults bits; 1 = encoder slip check. Vendor default 0" },
};
#define NOPT ((int)(sizeof opts / sizeof *opts))
static double opt(const char *k) {
  for (int i = 0; i < NOPT; i++) if (!strcmp(opts[i].key, k)) return opts[i].v;
  return NAN;
}

/* ---- TIM1 output stage: preload + COM event ----------------------------------- */
static struct { uint32_t m1, m2, er; } act;
static void apply_com(void) {
  if (TIM1->EGR & TIM_EGR_COMG) {
    act.m1 = TIM1->CCMR1; act.m2 = TIM1->CCMR2; act.er = TIM1->CCER;
  }
  TIM1->EGR = 0; TIM2->EGR = 0; TIM8->EGR = 0;
}
void vesc_phase_state(int s[3]) {
  uint32_t ocm[3] = { act.m1 >> 4 & 7, act.m1 >> 12 & 7, act.m2 >> 4 & 7 };
  for (int i = 0; i < 3; i++) {
    bool p = act.er >> (4 * i) & 1, n = act.er >> (4 * i + 2) & 1;
#ifdef HW_HAS_DRV8313
    n = vesc_pad_read(GPIOB, 13 + i);   /* ENABLE_BRx pins, hw_edu_core.h:43-51 */
#endif
    s[i] = !(p && n) ? VESC_OFF : ocm[i] == 6 ? VESC_PWM : VESC_LOW;
  }
}

/* ---- boot --------------------------------------------------------------------- */
static double t_next; static uint32_t half_ix;
static int begun, booted, configured;
static bm_config cfg; static bm_board brd;
static double enc_scale;      /* harness counts -> 21-bit MT6835 counts */
static uint16_t ph_codes[3]; static int ph_ext;
static bm_obs last_obs;

static THD_FUNCTION(boot_main, arg) {     /* follows main.c:295-420, comm/USB/app threads left out */
  (void)arg;
  chRegSetThreadName("main");
  HW_EARLY_INIT();
#ifdef HW_HAS_DRV8313
  INIT_BR();
#endif
  chThdSleepMilliseconds(10);
  mempools_init();
  events_init();
  timer_init();
  hw_init_gpio();
  irq_handlers_init();
  /* conf_general_init() is NOT called: on a real unit it stores odometer data and, on the
   * way, reads through a null pointer in mcpwm.c:930 (motor_type is still 0 = BLDC). Address
   * 0 is readable flash on the STM32, so hardware survives; a PC does not. It only loads
   * odometer, runtime and encoder-correction data, which stay zero here. */
  stub_app_defaults();
  mc_interface_init(false);               /* empty EEPROM -> vendor defaults */
  timeout_init();
  timeout_configure(app_get_configuration()->timeout_msec, app_get_configuration()->timeout_brake_current,
      app_get_configuration()->kill_sw_mode);
  booted = 1;
}
static THD_WORKING_AREA(boot_wa, 2048);
bool main_init_done(void) { return booted; }

int vesc_begin(void) {
  if (begun) return -1;                   /* one device per process */
  if (port_map_registers()) return -2;
  begun = 1;
  crash_info.magic = CRASH_INFO_MAGIC;
  RCC->CR = ~0u; RCC->CSR = RCC_CSR_LSIRDY;
  TIM1->ARR = 5600; TIM8->ARR = 5600;
  port_after_vendor = apply_com;
  chThdCreateStatic(boot_wa, sizeof boot_wa, NORMALPRIO, boot_main, NULL);
  port_run_until(0);
  t_next = 0; half_ix = 0;
  return 0;
}
int vesc_booted(void) { return booted; }
double vesc_half_period(void) { return (double)TIM1->ARR / SYSTEM_CORE_CLOCK; }

static uint16_t ntc_fet(double c) {       /* inverse of NTC_TEMP, hw_60_core.h:210-211 */
  double r = 10000 * exp(3380.0 * (1 / (c + 273.15) - 1 / 298.15));
  return (uint16_t)lrint(4095.0 * 10000.0 / (r + 10000.0));
}
static uint16_t ntc_motor(double c) {     /* inverse of NTC_TEMP_MOTOR, hw_60_core.h:213-214 */
  double r = 10000 * exp(3380.0 * (1 / (c + 273.15) - 1 / 298.15));
  return (uint16_t)lrint(4095.0 / (10000.0 / r + 1));
}
static uint16_t code12(double x) { return (uint16_t)(x < 0 ? 0 : x > 4095 ? 4095 : lrint(x)); }

/* Phase-divider readings while the bridge is off and the caller gave none. A real MK6 measures
 * them (ADC_IND_SENS1..3) and starts its integrator from them so that switching on into a
 * turning motor makes no current spike (mcpwm_foc.c, "Track back emf"). bm_api has no such
 * field, so we compute what they would read from the CONFIGURED flux, the encoder word
 * and the encoder's own speed. A flux or offset error therefore shows up here too. */
static double emf_w, emf_prev; static int emf_have;
static void emf_track(const bm_obs *o, double h) {
  if (!o->enc_ok || !cfg.enc_cpr) return;
  double a = 2 * PI * o->enc / cfg.enc_cpr;
  if (emf_have) { double d = remainder(a - emf_prev, 2 * PI); emf_w += (d / h - emf_w) * (h / 1e-3); }
  emf_prev = a; emf_have = 1;
}
static void emf_volts(double v[3]) {
  int sg = cfg.enc_sign < 0 ? -1 : 1;
  double th = cfg.pole_pairs * sg * emf_prev + cfg.enc_elec_offset_rad, w = cfg.pole_pairs * sg * emf_w, lo = 0;
  for (int i = 0; i < 3; i++) {
    int m = cfg.phase_swap && i ? 3 - i : i;
    v[i] = -w * cfg.flux_wb * sin(th - m * 2 * PI / 3);
    if (v[i] < lo) lo = v[i];
  }
  for (int i = 0; i < 3; i++) v[i] -= lo;   /* the lowest phase sits at ground through its divider/diode */
}

static void one_step(const bm_obs *o, bm_out *out) {
  bool v7 = half_ix & 1;
  double h = vesc_half_period();
  port_run_until(t_next);                 /* threads whose tick fell exactly here */
  last_obs = *o;
  if (v7) TIM1->CR1 &= ~TIM_CR1_DIR; else TIM1->CR1 |= TIM_CR1_DIR;   /* mcpwm_foc.c:2865 */
  int st[3]; vesc_phase_state(st);
  double active[3] = { TIM1->CCR1, TIM1->CCR2, TIM1->CCR3 };          /* loaded at this update */
  double ev[3] = { 0, 0, 0 };
  emf_track(o, h);
  bool off = st[0] == VESC_OFF && st[1] == VESC_OFF && st[2] == VESC_OFF, real = off && o->adc_v_ok && opt("emf_sense") == 1;
  if (opt("emf_sense") > 0 && st[0] == VESC_OFF && st[1] == VESC_OFF && st[2] == VESC_OFF) emf_volts(ev);
  for (int i = 0; i < 3; i++) {
    ADC_Value[ADC_IND_CURR1 + i] = code12(o->adc_i[i]);
    ADC_Value[ADC_IND_SENS1 + i] = ph_ext ? ph_codes[i] : real ? code12(o->adc_v[i])
        : st[i] == VESC_PWM ? code12(o->adc_vbus * active[i] / TIM1->ARR)
        : code12(ev[i] / ((VIN_R1 + VIN_R2) / VIN_R2) / V_REG * 4095);
  }
  ADC_Value[ADC_IND_VIN_SENS] = code12(o->adc_vbus);
  ADC_Value[ADC_IND_TEMP_MOS] = ntc_fet(o->temp_fet_c);
  ADC_Value[ADC_IND_TEMP_MOTOR] = ntc_motor(o->temp_motor_c);
#ifdef ADC_IND_VREFINT
  ADC_Value[ADC_IND_VREFINT] = 1501;      /* 1.21 V / 3.3 V; only a health display uses it */
#endif
  port_enc_ok = o->enc_ok;
  if (o->enc_ok) port_enc21 = (uint32_t)((uint64_t)((double)o->enc * enc_scale)) & 0x1FFFFF;
  mcpwm_foc_tim_sample_int_handler();     /* TIM2 CC2 interrupt: COM event */
  apply_com();
  if (port_adc_isr) port_adc_isr(NULL, 0);/* DMA half-transfer interrupt */
  apply_com();
  t_next += h; half_ix++;
  port_run_until(t_next - 1e-9);          /* vendor threads until the next zero vector */
  apply_com();
  if (out) {
    vesc_phase_state(st);
    out->duty[0] = (double)TIM1->CCR1 / TIM1->ARR;
    out->duty[1] = (double)TIM1->CCR2 / TIM1->ARR;
    out->duty[2] = (double)TIM1->CCR3 / TIM1->ARR;
    out->enable = st[0] != VESC_OFF || st[1] != VESC_OFF || st[2] != VESC_OFF;
    out->brake = st[0] == VESC_LOW && st[1] == VESC_LOW && st[2] == VESC_LOW;
    if (out->brake) out->duty[0] = out->duty[1] = out->duty[2] = 0;
  }
}

/* ---- board constants, straight from the vendor header ----------------------------- */
static double f_zv_req(void) { double f = opt("f_zv"); return f > 0 ? f : MCCONF_FOC_F_ZV; }
static void board(bm_board *b) {
  memset(b, 0, sizeof *b);
  double dtg = conf_general_calculate_deadtime(HW_DEAD_TIME_NSEC, SYSTEM_CORE_CLOCK);
  b->pwm_hz = f_zv_req() / 2;             /* centre aligned, update at both ends: mcpwm_foc.c:179-, foc_math.c foc_precalc_values */
  b->control_halves = 1;                  /* interrupt at every zero vector; V0 mode returns early in V7 */
  b->latch_halves = 1;                    /* CCR preload loads at the next update; assumes the calculation is done by then, see option latch_halves */
  b->sample_offset_s = 0;                 /* 12-24 ns after the update event, below our resolution */
  b->shunt_ohm = CURRENT_SHUNT_RES; b->csa_gain = CURRENT_AMP_GAIN;
  b->adc_vref = V_REG; b->csa_bias_v = V_REG / 2; b->adc_bits = 12; b->current_channels = 3;
  b->vbus_scale = (VIN_R1 + VIN_R2) / VIN_R2;
  b->vphase_scale = b->vbus_scale;        /* same divider formula for the leads, mcpwm_foc.c uses VIN_R1/VIN_R2 for both */
  b->deadtime_s = dtg / SYSTEM_CORE_CLOCK;/* DTG < 128: tDTG = DTG x tDTS */
  b->max_duty = 1 - (1 - 0.95) / 2;       /* l_max_duty 0.95 in foc_svm t_max */
  b->low_side_sense = 0;                  /* HW_HAS_PHASE_SHUNTS */
}

static mc_configuration mc;
static PID_RATE pid_rate(double hz) {
  static const double r[] = { 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000 };
  for (int i = 0; i < 9; i++) if (fabs(r[i] - hz) < .5) return (PID_RATE)i;
  return PID_RATE_1000_HZ;
}
int vesc_configure(const bm_config *c) {
  if (!booted) return -1;
  cfg = *c;
  if (c->pole_pairs < 1 || !(c->l_h > 0) || !(c->r_ohm > 0) || !(c->flux_wb > 0) || !(c->kt_nm_a > 0)) return -3;
  mc = *(const mc_configuration *)mc_interface_get_configuration();   /* keeps measured offsets */
  if (!(opt("boot_cal") > 0)) for (int i = 0; i < 3; i++) mc.foc_offsets_current[i] = (float)c->adc_offset_code[i];
  mc.motor_type = MOTOR_TYPE_FOC;
  mc.foc_motor_r = (float)c->r_ohm; mc.foc_motor_l = (float)c->l_h; mc.foc_motor_flux_linkage = (float)c->flux_wb;
  double tc = opt("tc_us");
  if (!(tc > 0)) tc = c->current_bw_hz > 0 ? 1e6 / (2 * PI * c->current_bw_hz) : 1000;
  conf_general_calc_apply_foc_cc_kp_ki_gain(&mc, (float)tc);          /* vendor formula, conf_general.c:1521 */
  mc.foc_f_zv = (float)f_zv_req();
  mc.foc_control_sample_mode = (mc_foc_control_sample_mode)(int)opt("sample_mode");
  mc.foc_cc_decoupling = (mc_foc_cc_decoupling_mode)(int)opt("cc_decoupling");
  mc.sp_pid_loop_rate = pid_rate(opt("pid_rate_hz"));
  mc.l_current_max = (float)c->i_max_a; mc.l_current_min = -mc.l_current_max;
  mc.l_abs_current_max = opt("abs_current_max") > 0 ? (float)opt("abs_current_max") : mc.l_current_max * 1.5f; /* conf_general.c:1980 */
  if (opt("cc_min_current") >= 0) mc.cc_min_current = (float)opt("cc_min_current");
  if (opt("sl_erpm") >= 0) mc.foc_sl_erpm = (float)opt("sl_erpm");
  if (opt("phase_filter") >= 0) mc.foc_phase_filter_enable = opt("phase_filter") > 0;
  if (opt("slow_abs") >= 0) mc.l_slow_abs_current = opt("slow_abs") > 0;
  if (opt("fault_stop_ms") >= 0) mc.m_fault_stop_time_ms = (int32_t)opt("fault_stop_ms");
  if (opt("dt_us") >= 0) mc.foc_dt_us = (float)opt("dt_us");
  if (opt("kd_filter") >= 0) mc.p_pid_kd_filter = (float)opt("kd_filter");
  if (opt("gain_dec_angle") >= 0) mc.p_pid_gain_dec_angle = (float)opt("gain_dec_angle");
  if (opt("max_vin") > 0) mc.l_max_vin = (float)opt("max_vin");
  mc.l_additional_faults = (uint8_t)opt("additional_faults");
  /* Encoder: VESC phase = ratio * (inverted ? 360 - enc : enc) - offset, mcpwm_foc.c:3246-3266.
   * Harness: electrical = pp * sign * enc + enc_elec_offset. Exchanged motor leads mirror
   * the electrical angle; VESC handles that with the same flag plus m_invert_direction. */
  int mir = c->phase_swap ? -1 : 1;
  int sign = c->enc_sign < 0 ? -1 : 1;
  mc.m_sensor_port_mode = SENSOR_PORT_MODE_MT6835_SPI_HW;
  mc.foc_sensor_mode = FOC_SENSOR_MODE_ENCODER;
  mc.foc_encoder_ratio = (float)c->pole_pairs;
  mc.foc_encoder_inverted = sign * mir < 0;
  double off = fmod(-mir * c->enc_elec_offset_rad * 180 / PI, 360); if (off < 0) off += 360;
  mc.foc_encoder_offset = (float)off;
  mc.m_invert_direction = mir < 0;
  /* Position gains: VESC output is a fraction of l_current_max per degree, foc_math.c:391- */
  double u = PI / 180 / (c->kt_nm_a * c->i_max_a);
  mc.p_pid_kp = (float)(c->kp_nm_rad * u);
  mc.p_pid_ki = (float)opt("p_ki");
  mc.p_pid_kd = 0;
  mc.p_pid_kd_proc = (float)(c->kd_nm_s_rad * u);
  enc_scale = c->enc_cpr ? 2097152.0 / c->enc_cpr : 1;
  commands_apply_mcconf_hw_limits(&mc);
  mc_interface_set_configuration(&mc);
  systime_t to = c->watchdog_s > 0 ? (systime_t)lrint(c->watchdog_s * 1000) : app_get_configuration()->timeout_msec;
  timeout_configure(to ? to : 1, (float)opt("timeout_brake_a"), KILL_SW_MODE_DISABLED);
  timeout_reset();
  configured = 1;
  /* what the clamp changed is a real product limit, so say so */
  if (fabs(mc.l_current_max - c->i_max_a) > 1e-3) return 1;
  return 0;
}
static int init(const bm_board *b, const bm_config *c) {
  bm_board mine; board(&mine);
  if (fabs(b->pwm_hz - mine.pwm_hz) > 1 || b->control_halves != 1 || b->latch_halves != 1) return -4;
  brd = *b;
  int r = vesc_begin(); if (r) return r;
  bm_obs o; memset(&o, 0, sizeof o);
  for (int i = 0; i < 3; i++) o.adc_i[i] = (int32_t)lrint(c->adc_offset_code[i]);
  o.adc_vbus = (int32_t)lrint(c->vbus_nominal / b->vbus_scale / b->adc_vref * ((1 << b->adc_bits) - 1));
  o.enc_ok = 1; o.temp_fet_c = o.temp_motor_c = 25;
  enc_scale = 1;
  for (long n = 0; !booted && n < 2000000; n++) one_step(&o, NULL);
  if (!booted) return -5;
  /* The averages of integer codes lose the harness's fractional offset. VESC stores a
   * float offset, so use the harness calibration when it is finer than one code. */
  if (opt("boot_cal") > 0) for (int i = 0; i < 3; i++)
    ((mc_configuration *)mc_interface_get_configuration())->foc_offsets_current[i] = (float)c->adc_offset_code[i];
  r = vesc_configure(c);
  if (r < 0) return r;
  while (half_ix & 1) one_step(&o, NULL);
  if (fabs(vesc_half_period() * 2 * b->pwm_hz - 1) > 1e-3) return -6;
  return r > 0 ? -7 : 0;                  /* -7: the board cannot carry i_max_a */
}

/* ---- commands, as comm/comm_can.c:1617-1650 handles them ---------------------------- */
static float wire(double v, double scale) {   /* 32-bit fixed point as sent on CAN */
  uint8_t b[4]; int32_t i = 0; buffer_append_float32(b, (float)v, (float)scale, &i);
  i = 0; return buffer_get_float32(b, (float)scale, &i);
}
static char note[64];
static int command(const bm_cmd *c) {
  if (!configured) return -1;
  note[0] = 0;
  switch (c->mode) {
  case BM_STOP: mc_interface_release_motor(); timeout_reset(); return 0;
  case BM_CURRENT:
    if (fabs(c->id_a) > 1e-9) return -1;  /* no d-axis command exists in the protocol */
    mc_interface_set_current(wire(c->iq_a, 1e3)); timeout_reset(); return 0;
  case BM_TORQUE:
    mc_interface_set_current(wire(c->torque_nm / cfg.kt_nm_a, 1e3)); timeout_reset(); return 0;
  case BM_POSITION: {
    double d = fmod(c->pos_rad * 180 / PI, 360); if (d < 0) d += 360;
    mc_interface_set_pid_pos(wire(d, 1e6)); timeout_reset();
    snprintf(note, sizeof note, "single turn; vel/ff/gains in cmd ignored");
    return 0; }
  case BM_VELOCITY:
    mc_interface_set_pid_speed(wire(c->vel_rad_s * 60 / (2 * PI) * cfg.pole_pairs, 1e0)); timeout_reset(); return 0;
  default: return -1;                     /* BM_IMPEDANCE: no such mode in this firmware */
  }
}
static int step(const bm_obs *o, bm_out *out) {
  if (!configured) return -1;
  one_step(o, out);
  if (out && opt("latch_halves") > 0) out->latch_halves = (int)opt("latch_halves");
  return 0;
}
static double dir(void) { return mc.m_invert_direction ? -1 : 1; }
static void telemetry(bm_tele *t) {
  memset(t, 0, sizeof *t);
  t->id_a = mcpwm_foc_get_id();
  t->iq_a = dir() * mcpwm_foc_get_iq();
  t->torque_nm = t->iq_a * cfg.kt_nm_a;
  t->pos_rad = mc_interface_get_pid_pos_now() * PI / 180;
  t->vel_rad_s = mc_interface_get_rpm() * 2 * PI / 60 / (cfg.pole_pairs ? cfg.pole_pairs : 1);
  t->vbus_v = GET_INPUT_VOLTAGE();
  t->mode = mcpwm_foc_control_mode(); t->fault = mc_interface_get_fault();
  snprintf(t->note, sizeof t->note, "%s", t->fault ? mc_interface_fault_to_string(t->fault) : timeout_has_timeout() ? "command timeout" : note);
}
static int set_option(const char *k, double v) {
  for (int i = 0; i < NOPT; i++) if (!strcmp(opts[i].key, k)) {
    opts[i].v = v;
    if (configured) { int r = vesc_configure(&cfg); return r < 0 ? r : 0; }
    return 0;
  }
  return -1;
}
#ifdef HW_HAS_DRV8313
#define NAME "VESC EDU (FW 8.00)"
#else
#define NAME "VESC 6 MK6 (FW 8.00)"
#endif
static const bm_api api = { BM_ABI, NAME, "vendor-code-executed",
  "vedderb/bldc 87253a999e5a1b48315ca1260bdeacd83d8dc847", "GPL-3.0-or-later",
  board, init, command, step, telemetry, set_option };
const bm_api *bm_get_api(void) { return &api; }

/* ---- vendor detection routines in a thread ---------------------------------------------- */
static struct { char name[16]; double a, b, r[8]; int done, busy; } job;
static THD_WORKING_AREA(job_wa, 4096);
static THD_FUNCTION(job_thd, arg) {
  (void)arg;
  chRegSetThreadName("job");
  memset(job.r, 0, sizeof job.r);
  if (!strcmp(job.name, "dc_cal")) {
    job.r[0] = mcpwm_foc_dc_cal(job.a > 0);
    for (int i = 0; i < 3; i++) job.r[1 + i] = mc_interface_get_configuration()->foc_offsets_current[i];
  } else if (!strcmp(job.name, "res_ind")) {        /* terminal "measure_res_ind" / COMM_DETECT_MOTOR_R_L */
    float r = 0, l = 0, d = 0;
    job.r[0] = mcpwm_foc_measure_res_ind(&r, &l, &d);
    job.r[1] = r; job.r[2] = l * 1e-6; job.r[3] = d * 1e-6;
  } else if (!strcmp(job.name, "flux")) {
    float f = 0, fu = 0, us = 0, eo = 0, er = 0; bool ok = false, ei = false;
    job.r[0] = conf_general_measure_flux_linkage_openloop((float)job.a, 0.3f, 1800, (float)job.b,
        mc.foc_motor_l, &f, &fu, &us, &ok, &eo, &er, &ei);
    job.r[1] = f; job.r[2] = fu; job.r[3] = us; job.r[4] = ok; job.r[5] = eo; job.r[6] = er; job.r[7] = ei;
  } else if (!strcmp(job.name, "encoder")) {
    float o = 0, r = 0; bool inv = false;
    job.r[0] = mcpwm_foc_encoder_detect((float)job.a, stub_verbose, &o, &r, &inv);
    job.r[1] = o; job.r[2] = r; job.r[3] = inv;
  } else if (!strcmp(job.name, "detect_all")) {
    job.r[0] = conf_general_detect_apply_all_foc((float)job.a, false, false);
    const volatile mc_configuration *m = mc_interface_get_configuration();
    job.r[1] = m->foc_motor_r; job.r[2] = m->foc_motor_l; job.r[3] = m->foc_motor_flux_linkage;
    job.r[4] = m->l_current_max; job.r[5] = m->foc_current_kp; job.r[6] = m->foc_current_ki; job.r[7] = m->foc_sensor_mode;
  } else job.r[0] = -999;
  port_null_guard(0);
  job.done = 1; job.busy = 0;
}
int vesc_job(const char *n, double a, double b) {
  if (job.busy || !booted) return -1;
  snprintf(job.name, sizeof job.name, "%s", n); job.a = a; job.b = b; job.done = 0; job.busy = 1;
  port_null_guard(1);
  chThdCreateStatic(job_wa, sizeof job_wa, NORMALPRIO, job_thd, NULL);
  return 0;
}
int vesc_job_done(double r[8]) { if (r) memcpy(r, job.r, sizeof job.r); return job.done; }
void vesc_phase_volts(const double v[3], double vbus) {
  (void)vbus; ph_ext = 1;
  for (int i = 0; i < 3; i++) ph_codes[i] = code12(v[i] / ((VIN_R1 + VIN_R2) / VIN_R2) / V_REG * 4096.0);
}
double vesc_get(const char *k) {
  const volatile mc_configuration *m = mc_interface_get_configuration();
#define G(n, e) if (!strcmp(k, n)) return (e)
  G("t", port_now()); G("fault", mc_interface_get_fault()); G("fault_count", stub_fault_count); G("last_fault", stub_last_fault);
  G("kp", m->foc_current_kp); G("ki", m->foc_current_ki); G("f_zv", m->foc_f_zv); G("arr", TIM1->ARR);
  G("off0", m->foc_offsets_current[0]); G("off1", m->foc_offsets_current[1]); G("off2", m->foc_offsets_current[2]);
  G("phase_enc", mcpwm_foc_get_phase_encoder()); G("phase", mcpwm_foc_get_phase()); G("phase_obs", mcpwm_foc_get_phase_observer());
  G("erpm", mcpwm_foc_get_rpm()); G("state", mcpwm_foc_get_state()); G("mode", mcpwm_foc_control_mode());
  G("vd", mcpwm_foc_get_vd()); G("vq", mcpwm_foc_get_vq()); G("vbus", GET_INPUT_VOLTAGE());
  G("temp_fet", mc_interface_temp_fet_filtered()); G("temp_motor", mc_interface_temp_motor_filtered());
  G("l_current_max", m->l_current_max); G("lo_current_max", m->lo_current_max); G("abs_max", m->l_abs_current_max);
  G("cc_min_current", m->cc_min_current); G("max_vin", m->l_max_vin); G("sl_erpm", m->foc_sl_erpm);
  G("has_timeout", timeout_has_timeout()); G("enc_err", encoder_cfg_mt6835.state.spi_error_rate);
  G("p_kp", m->p_pid_kp); G("p_kd_proc", m->p_pid_kd_proc); G("abs_i", mcpwm_foc_get_abs_motor_current());
  G("null_stores", port_null_stores); G("switches", (double)port_switches()); G("dt_us", m->foc_dt_us); G("fault_stop_ms", m->m_fault_stop_time_ms);
  G("sample_mode", m->foc_control_sample_mode);
#undef G
  return NAN;
}
void vesc_verbose(int on) { stub_verbose = on; }
void vesc_drv_fault(int on) { port_drv_fault = on; }
/* step() before configuration, for the rig's boot and calibration */
int vesc_raw_step(const bm_obs *o, bm_out *out) { one_step(o, out); return 0; }
