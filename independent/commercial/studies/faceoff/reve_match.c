/* SPDX-License-Identifier: MIT
 * Revision E's first pinned current law (current.h, track.h, b4a9646) on ANY
 * board: one reading per PWM period, one pulse per 50 us. It answers "is the
 * algorithm better when the electronics are the same?" and is not a Revision E
 * design. Timer 168 MHz, 4,200 counts per half period at 20 kHz. */
#include <math.h>
#include <string.h>
#include "bm_api.h"
#include "current.h"
#include "track.h"
#define TICK 5e-5
#define TURN 6.283185307179586
enum { HALF = 4200, GUARD = 336 };
static bm_board B; static bm_config C; static bm_tele T; static bm_cmd K;
static ECalibration cal; static EDrive drv; static EHistory hist; static ETracker trk; static ETrackState ts;
static unsigned seq, tick, fault; static double age, gain_hz; static int running;
static void board(bm_board *b) {
  *b = (bm_board){.pwm_hz = 20000, .control_halves = 2, .latch_halves = 1, .shunt_ohm = .0005, .csa_gain = 20,
    .adc_vref = 3.3, .csa_bias_v = 1.65, .adc_bits = 12, .current_channels = 3, .vbus_scale = 20, .deadtime_s = 200e-9, .max_duty = .92};
}
static void fresh(void) { memset(&hist, 0, sizeof hist); memset(&ts, 0, sizeof ts); seq = fault = 0; }
static int init(const bm_board *b, const bm_config *c) {
  B = *b; C = *c; memset(&T, 0, sizeof T); memset(&K, 0, sizeof K); fresh(); tick = 0; running = 0; age = 1e9;
  if (fabs(b->pwm_hz - 20000) > 1e-6 || b->control_halves != 2) return 1;
  const double k = b->adc_vref / ldexp(1, b->adc_bits) / (b->shunt_ohm * b->csa_gain), bw = gain_hz > 0 ? gain_hz : c->current_bw_hz;
  const int mid = 1 << (b->adc_bits - 1), v = c->phase_swap ? 2 : 1, map[3] = {0, v, 3 - v};
  cal.count = 1; cal.rail = mid;
  for (int x = 0; x < 3; ++x) { cal.zero[x] = (float)(c->adc_offset_code[map[x]] - mid); cal.amperes[x] = (float)k; }
  drv = (EDrive){E_SPIN + E_CARRY + E_DECOUPLE, 1, HALF, GUARD, (float)(TURN * bw * c->l_h), (float)(TURN * bw * TICK * c->r_ohm), (float)(c->flux_wb / TICK),
    (float)(c->l_h / TICK), (float)c->i_max_a, (float)(1.4 * k * mid), (float)fmax(1., .5 * c->vbus_nominal), (float)c->v_max_v};
  memset(&trk, 0, sizeof trk);
  trk.kind = EA_AS5047; trk.pairs = (unsigned)c->pole_pairs; trk.transport_us = 1; trk.algorithm = ET_QUADRATIC; trk.encoder_sign = c->enc_sign; trk.phase_sign = 1;
  trk.phi = (float)remainder(c->enc_elec_offset_rad + c->pole_pairs * c->enc_sign * .5 * TURN / 16384. + .25 * TURN, TURN);
  trk.delay = -.02f; trk.rate = .125f; trk.max_step = .2f;
  return !e_cal_ok(&cal) || !e_drive_ok(&drv) || !e_table_valid(&trk) ? 2 : 0;
}
static int command(const bm_cmd *k) {
  if ((k->mode != BM_STOP && k->mode != BM_CURRENT && k->mode != BM_TORQUE) || k->id_a != 0) return -1;
  if (k->mode != BM_STOP && !running) { if (fault && K.mode != BM_STOP) return -1; fresh(); running = 1; }
  if (k->mode == BM_STOP) running = 0;
  K = *k; if (k->mode == BM_TORQUE) K.iq_a = k->torque_nm / C.kt_nm_a; age = 0; return 0;
}
static int step(const bm_obs *o, bm_out *u) {
  memset(u, 0, sizeof *u); age += TICK; tick++;
  EAngleArrival a; memset(&a, 0, sizeof a);
  unsigned w = (unsigned)((double)o->enc * 16384. / C.enc_cpr) & 0x3fffu; w |= e_odd16(w) << 15;
  a.kind = EA_AS5047; a.serial = tick; a.capture = 50u * tick; a.received = a.capture + 1; a.length = 2; a.data[0] = (uint8_t)(w >> 8); a.data[1] = (uint8_t)w;
  EEstimate est; const unsigned why = e_track(&trk, &ts, o->enc_ok ? &a : 0, 50u * tick + 1, 0.f, &est);
  const int mid = 1 << (B.adc_bits - 1), v = C.phase_swap ? 2 : 1, z[3] = {o->adc_i[0] - mid, o->adc_i[v] - mid, o->adc_i[3 - v] - mid};
  EIntegral sum; e_begin(&sum); e_measure(&sum, &cal, z);
  EPair qu = e_xy(0, 0); const int ok = !(why & ~(unsigned)ET_WARM) && why != ET_WARM && e_average(&cal, &sum, est.axis, est.turn, 1, &qu);
  const float bus = (float)(o->adc_vbus * B.adc_vref / ldexp(1, B.adc_bits) * B.vbus_scale);
  T.iq_a = qu.x; T.id_a = -qu.y; T.vbus_v = bus; T.mode = K.mode; T.fault = (int)((why & ~(unsigned)ET_WARM) | fault << 16);
  if (!running || fault) return 0;
  if (why == ET_WARM) { memset(&hist, 0, sizeof hist); seq = 0; return 0; }
  EFrame f; memset(&f, 0, sizeof f);
  f.sequence = ++seq; f.permit = why == 0 && age <= C.watchdog_s; f.observed = (unsigned)ok; f.bus = bus; f.request = (float)K.iq_a;
  f.current = qu; f.axis = est.axis; f.turn = est.turn; f.age = (float)(B.latch_halves * .5 - B.sample_offset_s / TICK);
  EAction act; const unsigned bad = e_control(&drv, &f, &hist, &act);
  if (bad) { fault |= bad; T.fault = (int)(why | fault << 16); return 0; }
  u->duty[0] = (double)act.width[0][0] / HALF; u->duty[v] = (double)act.width[0][1] / HALF; u->duty[3 - v] = (double)act.width[0][2] / HALF; u->enable = 1; return 0;
}
static void tele(bm_tele *t) { *t = T; }
static int option(const char *k, double v) { if (!strcmp(k, "gain_hz")) { gain_hz = v; return 0; } return -1; }
static const bm_api A = {BM_ABI, "reve-law-on-matched-board", "project-code", REVE_PIN, "MIT", board, init, command, step, tele, option};
const bm_api *bm_get_api(void) { return &A; }
