/* SPDX-License-Identifier: MIT
 * Revision E current controller behind the bench ABI. The control code is the
 * repository's own reve/controller/{vector,observe,current,angle,track}.h,
 * extracted unchanged from the pinned commit by the Makefile. This file only
 * converts units. Assumptions and gaps: README.md beside this file. */
#include <math.h>
#include <string.h>
#include "bm_ext.h"
#include "current.h"
#include "track.h"
#ifndef REVE_PIN
#define REVE_PIN "unknown"
#endif
#ifdef REVE_SMALL
#define SHUNT .005
#define CEILING 5.f
#define NAME "reve-small"
#else
#define SHUNT .0005
#define CEILING 60.f
#define NAME "reve-heavy"
#endif
/* DYNAMOMETER.md at the pin: 168 MHz timer, 60 kHz carrier, 8% guard, 75 readings per 50 us. */
enum { N = 75, M = 50, CARRIERS = 3, HALF = 1400, GUARD = 112 };
#define TICK 5e-5
#define PHASE (6. / 42e6) /* aperture.py PHASE: 6 converter clocks */
#define TURN 6.283185307179586

static bm_board B;
static bm_config C;
static bm_tele T;
static bm_cmd K;
static ECalibration cal;
static EIntegral sum;
static EDrive drv;
static EHistory hist;
static ETracker trk;
static ETrackState ts;
static unsigned seq, tick, fault, taken_ok;
static double age, enc_delay, gain_hz;
static int running;
static float rate = .125f; /* tracking.json at the pin: selected for the AS5047 reader */
static unsigned algorithm = ET_QUADRATIC, mode = E_SPIN + E_CARRY + E_DECOUPLE;

static void board(bm_board *b) {
  *b = (bm_board){.pwm_hz = 60000, .control_halves = 6, .latch_halves = 6,
    .sample_offset_s = (M - 1) * TICK / N + PHASE, .shunt_ohm = SHUNT, .csa_gain = 50,
    .adc_vref = 5, .csa_bias_v = 2.5, .adc_bits = 12, .current_channels = 3, .vbus_scale = 20,
    .deadtime_s = 0, .max_duty = 1. - (double)GUARD / HALF, .low_side_sense = 0};
}

static void fresh(void) {
  memset(&hist, 0, sizeof hist);
  memset(&ts, 0, sizeof ts);
  seq = 0;
  fault = 0;
}

static int init(const bm_board *b, const bm_config *c) {
  B = *b;
  C = *c;
  memset(&K, 0, sizeof K);
  fresh();
  tick = 0;
  running = 0;
  age = 1e9;
  if (fabs(b->control_halves * .5 / b->pwm_hz - TICK) > 1e-12 || b->control_halves != 2 * CARRIERS ||
      b->current_channels != 3 || b->adc_bits > 17) return 1;
  const double k = b->adc_vref / ldexp(1, b->adc_bits) / (b->shunt_ohm * b->csa_gain);
  const double bw = gain_hz > 0 ? gain_hz : c->current_bw_hz;
  const int mid = 1 << (b->adc_bits - 1), v = c->phase_swap ? 2 : 1, map[3] = {0, v, 3 - v};
  cal.count = N;
  cal.rail = mid;
  for (int x = 0; x < 3; ++x) {
    cal.zero[x] = (float)(c->adc_offset_code[map[x]] - mid);
    cal.amperes[x] = (float)k;
  }
  drv = (EDrive){mode, CARRIERS, HALF, GUARD, (float)(TURN * bw * c->l_h), (float)(TURN * bw * TICK * c->r_ohm),
    (float)(c->flux_wb / TICK), (float)(c->l_h / TICK), (float)fmin(c->i_max_a, CEILING),
    (float)(1.4 * k * mid), (float)fmax(1., .5 * c->vbus_nominal), (float)c->v_max_v};
  memset(&trk, 0, sizeof trk);
  trk.kind = EA_AS5047;
  trk.pairs = (unsigned)c->pole_pairs;
  trk.transport_us = 1;
  trk.algorithm = algorithm;
  trk.encoder_sign = c->enc_sign;
  trk.phase_sign = 1;
  /* The word is a floor: add half a count. The q axis leads the d axis by 90 degrees. */
  trk.phi = (float)remainder(c->enc_elec_offset_rad + c->pole_pairs * c->enc_sign * .5 * TURN / 16384. + .25 * TURN, TURN);
  trk.delay = (float)(enc_delay / TICK - .02);
  trk.rate = rate;
  trk.max_step = .2f;
  if (!e_cal_ok(&cal) || !e_drive_ok(&drv) || !e_table_valid(&trk)) return 2;
  return 0;
}

static int command(const bm_cmd *k) {
  if (k->mode != BM_STOP && k->mode != BM_CURRENT && k->mode != BM_TORQUE) return -1;
  if (k->id_a != 0) return -1; /* current.h regulates the d axis to zero only */
  if (k->mode != BM_STOP && !running) {
    /* A latched fault needs an explicit stop before a restart. */
    if ((fault || hist.fault) && K.mode != BM_STOP) return -1;
    fresh();
    running = 1;
  }
  if (k->mode == BM_STOP) running = 0;
  K = *k;
  if (k->mode == BM_TORQUE) K.iq_a = k->torque_nm / C.kt_nm_a;
  age = 0;
  return 0;
}

static void samples(const int32_t (*code)[3], int n) {
  const int mid = 1 << (B.adc_bits - 1), v = C.phase_swap ? 2 : 1;
  e_begin(&sum);
  for (int j = 0; j < n; ++j) {
    const int z[3] = {code[j][0] - mid, code[j][v] - mid, code[j][3 - v] - mid};
    e_measure(&sum, &cal, z);
  }
  taken_ok = n == N;
}

static int step(const bm_obs *o, bm_out *u) {
  memset(u, 0, sizeof *u);
  age += TICK;
  tick++;
  /* Re-frame the bench word as the 14-bit AS5047 record that track.h decodes. */
  EAngleArrival a;
  memset(&a, 0, sizeof a);
  unsigned w = (unsigned)((double)o->enc * 16384. / C.enc_cpr) & 0x3fffu;
  w |= e_odd16(w) << 15;
  a.kind = EA_AS5047;
  a.serial = tick;
  a.capture = 50u * tick;
  a.received = a.capture + 1;
  a.length = 2;
  a.data[0] = (uint8_t)(w >> 8);
  a.data[1] = (uint8_t)w;
  EEstimate est;
  const unsigned why = e_track(&trk, &ts, o->enc_ok ? &a : 0, 50u * tick + 1, (float)((N - 1) * .5 / N), &est);
  const float bus = (float)(o->adc_vbus * B.adc_vref / ldexp(1, B.adc_bits) * B.vbus_scale);
  EPair qu = e_xy(0, 0);
  const int ok = taken_ok && e_average(&cal, &sum, est.axis, est.turn, 1, &qu);
  taken_ok = 0;
  T.iq_a = qu.x;
  T.id_a = -qu.y;
  T.vbus_v = bus;
  T.pos_rad = est.shaft;
  T.vel_rad_s = est.turn / TICK / C.pole_pairs;
  T.torque_nm = qu.x * C.kt_nm_a;
  T.mode = K.mode;
  T.fault = (int)((why & ~(unsigned)ET_WARM) | (fault << 16));
  if (!running || fault) return 0;
  if (why == ET_WARM) { /* 1 ms of position history before any pulse */
    memset(&hist, 0, sizeof hist);
    seq = 0;
    return 0;
  }
  EFrame f;
  memset(&f, 0, sizeof f);
  f.sequence = ++seq;
  f.permit = why == 0 && age <= C.watchdog_s;
  f.observed = (unsigned)ok;
  f.bus = bus;
  f.request = (float)K.iq_a;
  f.current = qu;
  f.axis = est.axis;
  f.turn = est.turn;
  f.age = (float)(1.5 - (M - .5) / N);
  EAction act;
  const unsigned bad = e_control(&drv, &f, &hist, &act);
  if (bad) {
    fault |= bad;
    T.fault = (int)((why & ~(unsigned)ET_WARM) | (fault << 16));
    return 0;
  }
  const int v = C.phase_swap ? 2 : 1;
  u->duty[0] = (double)act.width[0][0] / HALF;
  u->duty[v] = (double)act.width[0][1] / HALF;
  u->duty[3 - v] = (double)act.width[0][2] / HALF;
  u->enable = 1;
  return 0;
}

static void tele(bm_tele *t) { *t = T; }

static int option(const char *k, double v) {
  if (!strcmp(k, "track_rate")) { rate = (float)v; return 0; }
  if (!strcmp(k, "track_algorithm")) { algorithm = (unsigned)v; return 0; }
  if (!strcmp(k, "mode")) { /* one duty per control event: a new vector every carrier cannot be applied */
    if (v < 0 || v > 15 || ((unsigned)v & E_ADVANCE)) return -1;
    mode = (unsigned)v;
    return 0;
  }
  if (!strcmp(k, "enc_delay_s")) { enc_delay = v; return 0; }
  if (!strcmp(k, "gain_hz")) { gain_hz = v; return 0; }
  return -1;
}

static const bm_api A = {BM_ABI, NAME, "project-code", REVE_PIN, "MIT", board, init, command, step, tele, option};
const bm_api *bm_get_api(void) { return &A; }
static const bm_ext X = {BM_ABI, N, TICK / N, samples};
const bm_ext *bm_get_ext(void) { return &X; }
