/* SPDX-License-Identifier: MIT
 * Revision E's 60 kHz current loop (reve/controller/carrier.h at e77d0b5) behind the bench ABI, plus the
 * 20 kHz loop it was compared with, in one library. Control headers are extracted unchanged by build.py.
 * This file converts units and orders the calls the way reve/lab/slots.cpp does. It is derived from
 * studies/faceoff/reve_new.c. Option `variant`:
 *   0  revised 20 kHz (rapid1): 75 readings, three pulses decided together
 *   1  60 kHz fast (fast_full): each pulse uses the 25 readings of the pulse just before it. The duty must be
 *      ready 0.5 us after the last reading. NOBODY HAS SHOWN HARDWARE THAT DOES THIS.
 *   2  60 kHz, one more pulse of delay (late_full)
 * Angle and speed estimation stay at 20 kHz in all three. No angle table or field-harmonic table. */
#include <math.h>
#include <string.h>
#include "bm_ext.h"
#include "regulate.h"
#include "commutation.h"
#include "carrier.h"
#include "profile.h"
#ifdef SMALL
#define SHUNT .005
#define CEILING 5.f
#else
#define SHUNT .0005
#define CEILING 60.f
#endif
enum { N = 75, SUB = 25, HALF = 1400, GUARD = 112 };
#define TICK 5e-5
#define TURN 6.283185307179586
#define BIN (1. / (168e6 * 8))
#define FIRST (6. / 42e6)               /* first reading after the start of the pulse period */

static bm_board B; static bm_config C; static bm_tele T; static bm_cmd K;
static ECycle cyc; static ECycleState st; static EForecastState view; static EMotion mot;
static EForecast pred; static EAlignment boot; static EHeading head; static ERegulator reg;
static ETiming timing; static ETransition gap; static EError err[3];
static ECarrier tune; static ECarrierState fast; static EEstimate ref; static ECycleInput ci; static EAction all; static float bus;
static int raw[3][SUB][3]; static unsigned have;
static unsigned sent[3][3]; static int ready, running, primed; static unsigned seq, tick, fault, variant = VARIANT;
static double age, dead_s = STAGE_GAP, coss = STAGE_COSS, lag_s = .25e-6; static int predict = 1;
static unsigned clipped;

static void board(bm_board *b) {
  *b = (bm_board){.pwm_hz = 60000, .control_halves = 2, .latch_halves = variant == 1 ? 2 : 4,
    .sample_offset_s = 24 * TICK / N + FIRST, .shunt_ohm = SHUNT, .csa_gain = 50,
    .adc_vref = 5, .csa_bias_v = 2.5, .adc_bits = 12, .current_channels = 3, .vbus_scale = 20,
    .deadtime_s = STAGE_GAP, .max_duty = 1. - (double)GUARD / HALF, .low_side_sense = 0};
}
static void fresh(int every) {
  if (every) memset(&st, 0, sizeof st);
  memset(&st.work, 0, sizeof st.work); memset(&view, 0, sizeof view); memset(err, 0, sizeof err); memset(&fast, 0, sizeof fast); memset(&all, 0, sizeof all);
  seq = 0; fault = 0; ready = 0; primed = 0; clipped = 0;
}
static int init(const bm_board *b, const bm_config *c) {
  B = *b; C = *c; memset(&T, 0, sizeof T); memset(&K, 0, sizeof K); fresh(1);
  tick = 0; running = 0; have = 0; age = 1e9;
  if (fabs(b->pwm_hz - 60000) > 1e-6 || b->control_halves != 2 || b->current_channels != 3) return 1;
  const double k = b->adc_vref / ldexp(1, b->adc_bits) / (b->shunt_ohm * b->csa_gain);
  const int mid = 1 << (b->adc_bits - 1), v = c->phase_swap ? 2 : 1, map[3] = {0, v, 3 - v};
  memset(&cyc, 0, sizeof cyc);
  cyc.cal.count = N; cyc.cal.rail = mid;
  for (int x = 0; x < 3; ++x) { cyc.cal.zero[x] = (float)(c->adc_offset_code[map[x]] - mid); cyc.cal.amperes[x] = (float)k; }
  const double ratio = c->r_ohm * TICK / c->l_h, kp = TURN * PROFILE_HZ * c->l_h * ratio / expm1(ratio);
  cyc.drive = (EDrive){15, 3, HALF, GUARD, (float)kp, (float)(TURN * PROFILE_HZ * TICK * c->r_ohm), (float)(c->flux_wb / TICK),
    (float)(c->l_h / TICK), (float)fmin(c->i_max_a, CEILING), (float)(1.4 * k * mid), (float)fmax(1., .5 * c->vbus_nominal), (float)c->v_max_v};
  cyc.field.ohms = (float)c->r_ohm; cyc.field.alpha = .2f;
  ETracker *t = &cyc.tracker;
  t->kind = EA_AS5047; t->pairs = (unsigned)c->pole_pairs; t->transport_us = 1; t->algorithm = ET_QUADRATIC;
  t->encoder_sign = c->enc_sign; t->phase_sign = 1; t->rate = .125f; t->max_step = .2f; t->delay = -.02f;
  t->phi = (float)remainder(c->enc_elec_offset_rad + c->pole_pairs * c->enc_sign * .5 * TURN / 16384. + .25 * TURN, TURN);
  /* readings 0..24 of a pulse centre on 12*TICK/75+FIRST, not on its middle; lag_s is the nominal amplifier plus gate delay */
  cyc.back = .5f; cyc.age = (float)(5. / 6. + (TICK / 6 - 12 * TICK / N - FIRST + lag_s) / TICK);
  mot = (EMotion){(float)(c->l_h / TICK), (float)(c->l_h / TICK), M_UPDATE, M_TREND, M_AHEAD, M_WEIGHT, M_BLEND, M_CHANGE, M_HISTORY, M_OPTIONS, M_QUIET};
  pred.count = sizeof TAPS / sizeof *TAPS; memcpy(pred.tap, TAPS, sizeof TAPS);
  memset(&boot, 0, sizeof boot); head = (EHeading){H_GAIN, H_VOLT, H_SLOPE};
  reg = (ERegulator){(float)kp, (float)kp, (float)(1. / PROFILE_LIMIT), 1};
  timing = (ETiming){predict ? EC_PREDICT : EC_NONE, 0, (int)lround(dead_s / BIN), 1024, 256};
  gap = (ETransition){(float)(coss / BIN), STAGE_SLEW, STAGE_DROP, 0.f, 1};
  if (variant) {                                   /* reve/lab/slots.py packet() */
    memset(&tune, 0, sizeof tune);
    const int f = variant == 1; const double ts = TICK / 3, ki = c->r_ohm * ts * TURN * (f ? FAST_HZ : LATE_HZ), p = ki / expm1(c->r_ohm * ts / c->l_h);
    tune.wait = f ? 0 : 1; tune.kp_q = tune.kp_u = (float)p; tune.ki = (float)ki; tune.first = 0; tune.length = SUB;
    tune.count = f ? sizeof FAST / sizeof *FAST : sizeof LATE / sizeof *LATE; memcpy(tune.weight, f ? FAST : LATE, tune.count * sizeof(float));
    if (!e_carrier_ok(&tune)) return 3;
  }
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
  memmove(raw[0], raw[1], 2 * sizeof raw[0]);
  for (int j = 0; j < SUB; ++j) { raw[2][j][0] = code[j][0] - mid; raw[2][j][1] = code[j][v] - mid; raw[2][j][2] = code[j][3 - v] - mid; }
  if (have < 3) have++;
}
static void stop(unsigned why) { fault |= why; T.fault = (int)fault; ready = 0; }
static unsigned adjust(const EFrame *f, unsigned width[3], unsigned at, unsigned out[3]) {
  int extra[3] = {0, 0, 0}; unsigned bad = 0;
  if (predict) bad = e_anticipate(&gap, &timing, &mot, &cyc.tracker, f, width, at, extra);
  for (int h = 0; !bad && h < 3; ++h) { unsigned clip = 0; EError s = err[h]; s.loss = extra[h];
    bad = e_adjust(&timing, &s, width[h], 0, &out[h], &clip); err[h].carry = s.carry; clipped += clip > 0; }
  return bad;
}
static void frame(const bm_obs *o) {           /* once per 50 us: angle, speed and, for variant 0, all three pulses */
  age += TICK; tick++; ready = 0;
  EAngleArrival a; memset(&a, 0, sizeof a);
  unsigned w = (unsigned)((double)o->enc * 16384. / C.enc_cpr) & 0x3fffu; w |= e_odd16(w) << 15;
  a.kind = EA_AS5047; a.serial = tick; a.capture = 50u * tick; a.received = a.capture + 1; a.length = 2; a.data[0] = (uint8_t)(w >> 8); a.data[1] = (uint8_t)w;
  bus = (float)(o->adc_vbus * B.adc_vref / ldexp(1, B.adc_bits) * B.vbus_scale);
  const unsigned now = 50u * tick + 1; const EAngleArrival *in = o->enc_ok ? &a : 0;
  T.vbus_v = bus; T.mode = K.mode; T.fault = (int)fault;
  if (tick <= 20 || !running || fault || have < 3) {
    EEstimate e; unsigned why = e_track(&cyc.tracker, &st.shaft, in, now, cyc.back, &e);
    if (why && why != ET_WARM) stop(E_SAMPLE | why << 8);
    T.pos_rad = e.shaft; return; }
  static EIntegral sum; e_begin(&sum);
  for (int q = 0; q < 3; ++q) for (int j = 0; j < SUB; ++j) e_measure(&sum, &cyc.cal, raw[q][j]);
  ci = (ECycleInput){now, ++seq, age <= C.watchdog_s, (float)K.iq_a, bus, &sum, in};
  EMotionEvent ev; memset(&ev, 0, sizeof ev);
  if (variant) {
    unsigned bad = ci.permit ? e_heading(&cyc, &st, &ci, &ref, &mot, &view, &pred, &ev, &boot, &head, &reg) : E_REFUSED;
    T.pos_rad = ref.shaft; T.vel_rad_s = ref.turn / TICK / C.pole_pairs;
    if (bad) { stop(bad); return; }
    ready = primed = 1; return;
  }
  ECycleOutput out; memset(&out, 0, sizeof out);
  unsigned bad = e_regulate(&cyc, &st, &ci, &out, &mot, &view, &pred, &ev, &boot, &head, &reg);
  T.iq_a = out.frame.current.x; T.id_a = -out.frame.current.y; T.torque_nm = T.iq_a * C.kt_nm_a;
  T.pos_rad = out.estimate.shaft; T.vel_rad_s = out.estimate.turn / TICK / C.pole_pairs;
  if (!bad && out.action.valid != 3) bad = E_STATE;
  clipped += out.action.limited;
  for (unsigned j = 0; !bad && j < 3; ++j) bad = adjust(&out.frame, out.action.width[j], j, sent[j]);
  if (bad) { stop(bad); return; }
  ready = 1;
}
static void pulse(unsigned j) {                /* variants 1 and 2: one pulse from the newest 25 readings */
  EIntegral s; ECarrierOutput y; memset(&y, 0, sizeof y); e_begin(&s);
  ECalibration cal = cyc.cal; cal.count = SUB;
  for (int q = 0; q < SUB; ++q) e_measure(&s, &cal, raw[2][q]);
  unsigned bad = e_carrier(&cyc, &mot, &tune, &fast, &ci, &ref, &s, j, &y);
  if (!bad && y.drive.valid != 1) bad = E_STATE;
  if (!bad) { memcpy(all.width[j], y.drive.width[0], sizeof all.width[j]); clipped += y.drive.limited > 0; bad = adjust(&y.frame, y.drive.width[0], 0, sent[j]); }
  if (bad) { stop(bad); primed = 0; return; }
  T.iq_a = y.frame.current.x; T.id_a = -y.frame.current.y; T.torque_nm = T.iq_a * C.kt_nm_a;
  if (j == 2) e_issued(&cyc, &all, ci.bus, &view.observer);
}
static int step(const bm_obs *o, bm_out *u) {
  memset(u, 0, sizeof *u);
  const unsigned at = o->seq % 3u;             /* which pulse of the 50 us tick was just read */
  unsigned j;
  if (variant == 1) {                          /* pulses 2, 0, 1 read -> decide pulses 0, 1, 2 */
    j = (at + 1u) % 3u;
    if (primed && !fault && running) pulse(j);
    if (at == 1) { int was = primed; frame(o); (void)was; }   /* the new angle serves the next three pulses */
    if (!running || fault || !primed || (at == 1 && seq == 1)) return 0;
  } else {
    j = (at + 2u) % 3u;
    if (at == 1) frame(o);
    if (!running || fault || !ready) return 0;
    if (variant == 2) { pulse(j); if (fault) return 0; }
  }
  const int v = C.phase_swap ? 2 : 1;
  u->duty[0] = (double)sent[j][0] / HALF; u->duty[v] = (double)sent[j][1] / HALF; u->duty[3 - v] = (double)sent[j][2] / HALF;
  u->enable = 1; return 0;
}
static void tele(bm_tele *t) { *t = T; t->mode = (int)clipped; }
static int option(const char *k, double v) {
  if (!strcmp(k, "variant")) { if (v < 0 || v > 2) return -1; variant = (unsigned)v; return 0; }
  if (!strcmp(k, "dead_s")) { dead_s = v; return 0; }
  if (!strcmp(k, "coss_f")) { coss = v; return 0; }
  if (!strcmp(k, "lag_s")) { lag_s = v; return 0; }
  if (!strcmp(k, "predict")) { predict = v != 0; return 0; }
  return -1;
}
static const bm_api A = {BM_ABI, "reve-carrier", "project-code", REVE_PIN, "MIT", board, init, command, step, tele, option};
const bm_api *bm_get_api(void) { return &A; }
static const bm_ext X = {BM_ABI, SUB, TICK / N, samples};
const bm_ext *bm_get_ext(void) { return &X; }
