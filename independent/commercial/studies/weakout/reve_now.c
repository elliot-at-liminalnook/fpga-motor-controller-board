/* SPDX-License-Identifier: MIT
 * Revision E's newest committed control loop (reve/controller/advance.h and prepared.h at the pin) behind the bench interface.
 * es_step() below is their own per-carrier sequence, unchanged. This file converts units and fills in their profile.
 *
 * PROFILE. PLAN is the profile their bench prints for motor D50 (39 mOhm, 16 uH: our heavy motor, apart from kt). Changed here:
 *   magnet strength, inductance, resistance, gains   from the settings of this machine, by their own formulas
 *   field harmonics                                  zero, our motor has none
 *   angle sensor                                     our 14-bit word without delay; pairs, zero angle and delay to suit
 *   dead time and diode drop                         100 ns and 0.8 V, those of our simulated bridge
 *   request ceiling                                  72 A, so that after their division by 1.2 our joint may still ask for 60 A
 * TIMING. Their schedule: 60 kHz; each pulse is chosen from readings 7 to 18 of the carrier before it; the angle work runs once in three carriers. */
#include <math.h>
#include <string.h>
#include "bm_ext.h"
#define EP_BOOK
#define EP_CLOCK_480
#include "lab/short_case.h"
#include "plan_d50.h"
enum { W = 25, FULL = 75, KEEP = 100 };
#define TICK 5e-5
#define PHASE (6. / 42e6)
#define TURN 6.283185307179586
static bm_board B; static bm_config C; static bm_tele T; static bm_cmd K;
static EPlan plan; static ESBody body; static ESWord word; static ESAnswer ans;
static int32_t ring[KEEP][3]; static unsigned events, frame, running, fault; static double age; static uint32_t old_word; static int old_ok, warm; static double center, raw, plant;

static void board(bm_board *b) {
  *b = (bm_board){.pwm_hz = 60000, .control_halves = 2, .latch_halves = 2, .sample_offset_s = 18 * TICK / FULL + PHASE, .shunt_ohm = .0005, .csa_gain = 50,
    .adc_vref = 5, .csa_bias_v = 2.5, .adc_bits = 12, .current_channels = 3, .vbus_scale = 20, .deadtime_s = 0, .max_duty = .92, .low_side_sense = 0};
}
static void clear(void) { ETrackState keep = body.h.control.shaft; memset(&body, 0, sizeof body); body.h.control.shaft = keep; }
static int init(const bm_board *b, const bm_config *c) {
  _Static_assert(sizeof(EPlan) == sizeof PLAN, "profile layout");
  B = *b; C = *c; memcpy(&plan, PLAN, sizeof plan); memset(&K, 0, sizeof K); memset(&body, 0, sizeof body); memset(ring, 0, sizeof ring);
  plant = 0; events = frame = running = fault = 0; age = 1e9; old_ok = warm = 0;
  if (c->phase_swap || b->adc_bits != 12) return 1;
  EProgram *p = &plan.p; const double k = b->adc_vref / 4096 / (b->shunt_ohm * b->csa_gain), bw = c->current_bw_hz;
  for (int x = 0; x < 3; ++x) { p->cycle.cal.zero[x] = (float)(c->adc_offset_code[x] - 2048); p->cycle.cal.amperes[x] = (float)k; }
  const float kp = p->cycle.drive.kp, ki = p->cycle.drive.ki, L = (float)(c->l_h / TICK);
  p->cycle.drive.kp = (float)(TURN * bw * c->l_h); p->cycle.drive.ki = (float)(TURN * bw * TICK * c->r_ohm);
  p->fast.kp_q *= p->cycle.drive.kp / kp; p->fast.kp_u *= p->cycle.drive.kp / kp; p->fast.ki *= p->cycle.drive.ki / ki;
  p->cycle.drive.back = (float)(c->flux_wb / TICK); p->cycle.drive.inductive = L; p->motion.q = p->motion.u = L; p->cycle.field.ohms = (float)c->r_ohm;
  memset(p->cycle.field.c, 0, sizeof p->cycle.field.c);
  p->cycle.drive.ceiling = 72; p->cycle.drive.bus_max = (float)c->v_max_v;
  p->timing.dead = 134; p->edges.drop = .8f;
  ETracker *t = &p->cycle.tracker; memset(t->map, 0, sizeof t->map); t->kind = EA_AS5047; t->pairs = (unsigned)c->pole_pairs; t->transport_us = 1; t->encoder_sign = c->enc_sign; t->phase_sign = 1; t->max_step = .2f;
  t->phi = (float)remainder(c->enc_elec_offset_rad + c->pole_pairs * c->enc_sign * .5 * TURN / 16384. + .25 * TURN, TURN);
  t->delay = (float)(p->cycle.back - .02 - 31. / FULL);      /* the word used was read 31 readings after the middle of the 75 */
  return ep_plan(&plan, plan.method, plan.retain) ? 0 : 2;
}
static int command(const bm_cmd *k) {
  if (k->mode != BM_STOP && k->mode != BM_CURRENT && k->mode != BM_TORQUE) return -1;
  if (k->id_a != 0) return -1;
  if (k->mode != BM_STOP && !running) { if (fault && K.mode != BM_STOP) return -1; clear(); fault = 0; running = 1; }
  if (k->mode == BM_STOP) running = 0;
  K = *k; if (k->mode == BM_TORQUE) K.iq_a = k->torque_nm / C.kt_nm_a;
  age = 0; return 0;
}
static void samples(const int32_t (*code)[3], int n) { memmove(ring, ring + n, sizeof ring - (size_t)n * sizeof ring[0]); memcpy(ring + KEEP - n, code, (size_t)n * sizeof ring[0]); }
static int run(unsigned task) { word.task = task; es_step(&plan, &word, &body, &ans); if (ans.fault && !fault) fault = ans.fault; return !fault; }
static void sums(int from, int n, int *s, unsigned *clip) { *clip = 0; s[0] = s[1] = s[2] = 0; for (int i = from; i < from + n; ++i) for (int x = 0; x < 3; ++x) { s[x] += ring[i][x] - 2048; *clip |= ring[i][x] <= 0 || ring[i][x] >= 4095; } }
static int step(const bm_obs *o, bm_out *u) {
  memset(u, 0, sizeof *u); age += TICK / 3; const unsigned j = events++ % 3; static int on; static int live;
  const float bus = (float)(o->adc_vbus * B.adc_vref / 4096 * B.vbus_scale);
  if (!j) {
    EAngleArrival a; memset(&a, 0, sizeof a); ++frame; unsigned w = (unsigned)((double)old_word * 16384. / C.enc_cpr) & 0x3fffu; w |= e_odd16(w) << 15;
    a.kind = EA_AS5047; a.serial = frame; a.capture = 50u * frame; a.received = a.capture + 1; a.length = 2; a.data[0] = (uint8_t)(w >> 8); a.data[1] = (uint8_t)w;
    on = running && !fault && warm;
    if (!on) { EEstimate e; const unsigned why = old_ok ? e_track(&plan.p.cycle.tracker, &body.h.control.shaft, &a, 50u * frame + 1, plan.p.cycle.back, &e) : 1u; warm = why == 0; T.pos_rad = e.shaft; live = 0; }
    else {
      word.header.sequence = body.h.sequence + 1; word.header.permit = age <= C.watchdog_s; word.header.now = 50u * frame + 1; word.header.command = (float)K.iq_a; word.header.supply = bus; word.header.reading = a;
      EIntegral *f = &word.header.current; e_begin(f); int z[3]; for (int i = KEEP - 19 - FULL; i < KEEP - 19; ++i) { for (int x = 0; x < 3; ++x) z[x] = ring[i][x] - 2048; e_measure(f, &plan.p.cycle.cal, z); }
      run(EP_ANGLE);
    }
  }
  old_word = o->enc; old_ok = o->enc_ok; T.vbus_v = bus; T.mode = K.mode;
  if (on && !fault && run(EP_PREP)) {
    int s[3]; unsigned clip; sums(KEEP - 12, 12, s, &clip); word.sample = (EPSample){.sequence = body.h.sequence, .carrier = j, .permit = age <= C.watchdog_s, .count = 12, .clip = clip, .sum = {s[0], s[1], s[2]}};
    if (run(EP_ISSUE)) {
      if (plant != 0) {      /* only when a test asks for it: the program works out the wrong voltage itself, and believes it. As PATCH in ../latest/wrong_output.py */
        EPair v = e_mul(e_xy((float)(plant * EP_CODES * .95 / sqrt(3.)), 0.f), body.prep.send); float p[3] = {v.x, -.5f * v.x + .8660254f * v.y, -.5f * v.x - .8660254f * v.y}; const float mid = .5f * (fmaxf(p[0], fmaxf(p[1], p[2])) + fminf(p[0], fminf(p[1], p[2])));
        for (int x = 0; x < 3; ++x) { ans.width[x] = body.sent.width[x] = (unsigned)lroundf(fminf(.92f * EP_CODES, EP_CODES * .5f + p[x] - mid)); body.sent.uncorrected[x] = (float)body.sent.width[x]; }
      }
      center = body.h.center; raw = body.sent.raw; T.iq_a = body.sent.current.x; T.id_a = -body.sent.current.y; T.torque_nm = T.iq_a * C.kt_nm_a; T.vel_rad_s = body.sent.rate / TICK / C.pole_pairs;
      for (int x = 0; x < 3; ++x) u->duty[x] = (double)ans.width[x] / EP_CODES;
      u->enable = 1; live = 1; run(EP_RETIRE);
    }
  }
  if (!running || fault) { live = 0; u->enable = 0; on = 0; }
  T.fault = (int)(fault << 16); T.note[0] = (char)live; return 0;
}
static void tele(bm_tele *t) { *t = T; }
static int option(const char *k, double v) { (void)k; (void)v; return -1; }
static const bm_api A = {BM_ABI, "reve-now", "project-code", REVE_PIN, "MIT", board, init, command, step, tele, option};
const bm_api *bm_get_api(void) { return &A; }
static const bm_ext X = {BM_ABI, W, TICK / FULL, samples};
const bm_ext *bm_get_ext(void) { return &X; }
/* angle at the middle of the 12 readings; motion worked out from the voltage (rad per 50 us); driving; 1: the second number is the loop's own estimate */
void weak_plant(double share) { plant = share; }
void weak_peek(double *o) { o[0] = center; o[1] = raw; o[2] = T.note[0]; o[3] = 1; }
