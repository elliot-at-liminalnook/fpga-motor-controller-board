/* SPDX-License-Identifier: MIT
 * Revision E's newer 20 kHz controller (e_regulate + the software part of the
 * pulse-timing path) behind the bench ABI. Control code: the repository's own
 * headers, extracted unchanged at e77d0b5 by build.py. This file converts units
 * and sequences calls the way reve/lab/terminal.cpp does at that commit.
 * Selected profile: "rapid1" (reve/evidence/regulation.json), charge prediction
 * "charge" = strategy 4, shape 1 (reve/lab/edge_search.py). No edge capture
 * hardware, no angle table, no field-harmonic table: this bench supplies none.
 * PWM 60 kHz, one new vector per carrier, 75 readings per 50 us. */
#include <math.h>
#include <string.h>
#include "bm_ext.h"
#include "regulate.h"
#include "commutation.h"
#include "profile.h"            /* generated: numbers from the pinned evidence files */
#ifdef REVE_SMALL
#define SHUNT .005
#define CEILING 5.f
#define NAME "reve-new-small"
#else
#define SHUNT .0005
#define CEILING 60.f
#define NAME "reve-new-heavy"
#endif
enum { N = 75, SUB = 25, HALF = 1400, GUARD = 112 };
#define TICK 5e-5
#define TURN 6.283185307179586
#define BIN (1. / (168e6 * 8))

static bm_board B; static bm_config C; static bm_tele T; static bm_cmd K;
static ECycle cyc; static ECycleState st; static EForecastState view; static EMotion mot;
static EForecast pred; static EAlignment boot; static EHeading head; static ERegulator reg;
static ETiming timing; static ETransition gap; static EError err[3];
static int raw[3][SUB][3]; static unsigned have;
static unsigned sent[3][3]; static int ready, running; static unsigned seq, tick, fault;
static double age, dead_s = STAGE_GAP, coss = STAGE_COSS, gain_scale = 1; static int predict = 1;

static void board(bm_board *b) {
  *b = (bm_board){.pwm_hz = 60000, .control_halves = 2, .latch_halves = 4,
    .sample_offset_s = 49 * TICK / N + 6. / 42e6 - TICK / 3, .shunt_ohm = SHUNT, .csa_gain = 50,
    .adc_vref = 5, .csa_bias_v = 2.5, .adc_bits = 12, .current_channels = 3, .vbus_scale = 20,
    .deadtime_s = STAGE_GAP, .max_duty = 1. - (double)GUARD / HALF, .low_side_sense = 0};
}
static void fresh(int all) {
  if (all) memset(&st, 0, sizeof st);
  memset(&st.work, 0, sizeof st.work); memset(&view, 0, sizeof view); memset(err, 0, sizeof err);
  seq = 0; fault = 0; ready = 0;
}
static int init(const bm_board *b, const bm_config *c) {
  B = *b; C = *c; memset(&T, 0, sizeof T); memset(&K, 0, sizeof K); fresh(1);
  tick = 0; running = 0; have = 0; age = 1e9;
  if (fabs(b->pwm_hz - 60000) > 1e-6 || b->control_halves != 2 || b->latch_halves != 4 || b->current_channels != 3) return 1;
  const double k = b->adc_vref / ldexp(1, b->adc_bits) / (b->shunt_ohm * b->csa_gain);
  const int mid = 1 << (b->adc_bits - 1), v = c->phase_swap ? 2 : 1, map[3] = {0, v, 3 - v};
  memset(&cyc, 0, sizeof cyc);
  cyc.cal.count = N; cyc.cal.rail = mid;
  for (int x = 0; x < 3; ++x) { cyc.cal.zero[x] = (float)(c->adc_offset_code[map[x]] - mid); cyc.cal.amperes[x] = (float)k; }
  const double ratio = c->r_ohm * TICK / c->l_h, p = ratio / expm1(ratio);
  const double hz = PROFILE_HZ * gain_scale, kp = TURN * hz * c->l_h * p;
  cyc.drive = (EDrive){15, 3, HALF, GUARD, (float)kp, (float)(TURN * hz * TICK * c->r_ohm), (float)(c->flux_wb / TICK),
    (float)(c->l_h / TICK), (float)fmin(c->i_max_a, CEILING), (float)(1.4 * k * mid), (float)fmax(1., .5 * c->vbus_nominal), (float)c->v_max_v};
  cyc.field.ohms = (float)c->r_ohm; cyc.field.alpha = .2f;
  ETracker *t = &cyc.tracker;
  t->kind = EA_AS5047; t->pairs = (unsigned)c->pole_pairs; t->transport_us = 1; t->algorithm = ET_QUADRATIC;
  t->encoder_sign = c->enc_sign; t->phase_sign = 1; t->rate = .125f; t->max_step = .2f; t->delay = -.02f;
  t->phi = (float)remainder(c->enc_elec_offset_rad + c->pole_pairs * c->enc_sign * .5 * TURN / 16384. + .25 * TURN, TURN);
  cyc.back = .5f; cyc.age = .5f + 1.f / 3.f;
  mot = (EMotion){(float)(c->l_h / TICK), (float)(c->l_h / TICK), M_UPDATE, M_TREND, M_AHEAD, M_WEIGHT, M_BLEND, M_CHANGE, M_HISTORY, M_OPTIONS, M_QUIET};
  pred.count = sizeof TAPS / sizeof *TAPS; memcpy(pred.tap, TAPS, sizeof TAPS);
  memset(&boot, 0, sizeof boot); head = (EHeading){H_GAIN, H_VOLT, H_SLOPE};
  reg = (ERegulator){(float)kp, (float)kp, (float)(1. / PROFILE_LIMIT), 1};
  timing = (ETiming){predict ? EC_PREDICT : EC_NONE, 0, (int)lround(dead_s / BIN), 1024, 256};
  gap = (ETransition){(float)(coss / BIN), STAGE_SLEW, STAGE_DROP, 0.f, 1};
  if (!e_cycle_legal(&cyc) || !e_motion_valid(&mot) || !e_forecast_ok(&pred) || !e_regulator_ok(&reg) || !e_accept_timing(&timing) || !e_transition_ok(&gap)) return 2;
  return 0;
}
static int command(const bm_cmd *k) {
  if (k->mode != BM_STOP && k->mode != BM_CURRENT && k->mode != BM_TORQUE) return -1;
  if (k->id_a != 0) return -1;
  if (k->mode != BM_STOP && !running) { if (fault && K.mode != BM_STOP) return -1; fresh(0); running = 1; }
  if (k->mode == BM_STOP) running = 0;
  K = *k; if (k->mode == BM_TORQUE) K.iq_a = k->torque_nm / C.kt_nm_a;
  age = 0; return 0;
}
static void samples(const int32_t (*code)[3], int n) {
  const int mid = 1 << (B.adc_bits - 1), v = C.phase_swap ? 2 : 1;
  if (n != SUB) return;
  memmove(raw[0], raw[1], sizeof raw[0]); memmove(raw[1], raw[2], sizeof raw[1]);
  for (int j = 0; j < SUB; ++j) { raw[2][j][0] = code[j][0] - mid; raw[2][j][1] = code[j][v] - mid; raw[2][j][2] = code[j][3 - v] - mid; }
  if (have < 3) have++;
}
static void frame(const bm_obs *o) {          /* once per 50 us, after 75 consecutive readings */
  age += TICK; tick++; ready = 0;
  EAngleArrival a; memset(&a, 0, sizeof a);
  unsigned w = (unsigned)((double)o->enc * 16384. / C.enc_cpr) & 0x3fffu; w |= e_odd16(w) << 15;
  a.kind = EA_AS5047; a.serial = tick; a.capture = 50u * tick; a.received = a.capture + 1; a.length = 2; a.data[0] = (uint8_t)(w >> 8); a.data[1] = (uint8_t)w;
  const float bus = (float)(o->adc_vbus * B.adc_vref / ldexp(1, B.adc_bits) * B.vbus_scale);
  const unsigned now = 50u * tick + 1; const EAngleArrival *in = o->enc_ok ? &a : 0;
  T.vbus_v = bus; T.mode = K.mode; T.fault = (int)fault;
  if (tick <= 20 || !running || fault || have < 3) {     /* 1 ms of angle history before any pulse */
    EEstimate e; unsigned why = e_track(&cyc.tracker, &st.shaft, in, now, cyc.back, &e);
    if (why && why != ET_WARM) { fault |= E_SAMPLE | why << 8; T.fault = (int)fault; }
    T.pos_rad = e.shaft; return; }
  EIntegral sum; e_begin(&sum);
  for (int q = 0; q < 3; ++q) for (int j = 0; j < SUB; ++j) e_measure(&sum, &cyc.cal, raw[q][j]);
  ECycleInput ci = {now, ++seq, age <= C.watchdog_s, (float)K.iq_a, bus, &sum, in};
  ECycleOutput out; memset(&out, 0, sizeof out); EMotionEvent ev; memset(&ev, 0, sizeof ev);
  unsigned bad = e_regulate(&cyc, &st, &ci, &out, &mot, &view, &pred, &ev, &boot, &head, &reg);
  T.iq_a = out.frame.current.x; T.id_a = -out.frame.current.y; T.torque_nm = T.iq_a * C.kt_nm_a;
  T.pos_rad = out.estimate.shaft; T.vel_rad_s = out.estimate.turn / TICK / C.pole_pairs;
  if (!bad && out.action.valid != 3) bad = E_STATE;
  for (unsigned j = 0; !bad && j < 3; ++j) {
    int extra[3] = {0, 0, 0};
    if (predict) bad = e_anticipate(&gap, &timing, &mot, &cyc.tracker, &out.frame, out.action.width[j], j, extra);
    for (int h = 0; !bad && h < 3; ++h) { unsigned clip = 0; EError s = err[h]; s.loss = extra[h];
      bad = e_adjust(&timing, &s, out.action.width[j][h], 0, &sent[j][h], &clip); err[h].carry = s.carry; }
  }
  if (bad) { fault |= bad; T.fault = (int)fault; return; }
  ready = 1;
}
static int step(const bm_obs *o, bm_out *u) {
  memset(u, 0, sizeof *u);
  const unsigned slot = (o->seq + 2u) % 3u;     /* event 1 of each three closes the 75-reading window */
  if (slot == 0) frame(o);
  if (!ready || !running || fault) return 0;
  const int v = C.phase_swap ? 2 : 1;
  u->duty[0] = (double)sent[slot][0] / HALF; u->duty[v] = (double)sent[slot][1] / HALF; u->duty[3 - v] = (double)sent[slot][2] / HALF;
  u->enable = 1; return 0;
}
static void tele(bm_tele *t) { *t = T; }
static int option(const char *k, double v) {
  if (!strcmp(k, "dead_s")) { dead_s = v; return 0; }      /* what the controller believes; set beside bridge.deadtime_s */
  if (!strcmp(k, "coss_f")) { coss = v; return 0; }
  if (!strcmp(k, "predict")) { predict = v != 0; return 0; }
  if (!strcmp(k, "gain_scale")) { gain_scale = v; return 0; }
  return -1;
}
static const bm_api A = {BM_ABI, NAME, "project-code", REVE_PIN, "MIT", board, init, command, step, tele, option};
const bm_api *bm_get_api(void) { return &A; }
static const bm_ext X = {BM_ABI, SUB, TICK / N, samples};
const bm_ext *bm_get_ext(void) { return &X; }
