// SPDX-License-Identifier: MIT (the drive it loads keeps its own licence)
// Bench adapter = task law + somebody's drive. The drive's shared library is
// loaded unchanged; this file only decides what the host or the local loop asks of it.
// Options t_* belong to the law, all others go to the drive.
#include <dlfcn.h>
#include "../../bench/bm_ext.h"
#include "law.hpp"
#ifndef INNER
#error "define INNER"
#endif
static const bm_api *in = nullptr; static bm_board B; static bm_config C; static task::Par P; static task::Split S; static task::Unwrap um, uo;
static long n; static double T, off; static bool based; static bm_cmd K; static double asked;
static void *lib() { static void *h = dlopen(INNER, RTLD_NOW | RTLD_LOCAL); return h; }
static void load() { if (!in) { auto g = (const bm_api *(*)())dlsym(lib(), "bm_get_api"); in = g(); } }
static void board(bm_board *b) { in->board(b); }
static int init(const bm_board *b, const bm_config *c) { B = *b; C = *c; T = b->control_halves * .5 / b->pwm_hz; n = 0; based = false; um = uo = task::Unwrap(); P.kt = c->kt_nm_a; P.imax = c->i_max_a; S.init(P); K = {}; return in->init(b, c); }
static int command(const bm_cmd *) { return 0; }                  // the bench's own command is only a clock; the law decides
static int step(const bm_obs *o, bm_out *u) {
  const double t = (n + 1) * T; ++n; double qm = C.enc_sign * um.put(o->enc, C.enc_cpr) / P.N, qo = o->enc2_ok ? uo.put(o->enc2, 16384.) : 0;
  const double q0 = P.q0; double tau = S.tick(t, qm + q0, qo + q0, o->aux_ok ? o->aux * 1e-4 : 0, T); asked = tau / P.N;
  if (P.native > 0) { if (S.fresh || n == 1) { bm_tele z{}; in->telemetry(&z);
      if (!based) { off = z.pos_rad - qm * P.N; if (t > P.t0 * .5) based = true; }
      const task::Cmd &c = S.now; K = {}; K.mode = BM_IMPEDANCE; K.pos_rad = (c.q - q0) * P.N + off; K.vel_rad_s = c.v * P.N; K.kp_nm_rad = c.K / P.N / P.N; K.kd_nm_s_rad = c.D / P.N / P.N; K.ff_nm = c.ff / P.N; K.max_torque_nm = C.i_max_a * C.kt_nm_a; in->command(&K); } }
  else if (P.where > 1 ? (S.fresh || n == 1) : true) { K = {}; K.mode = P.native < 0 ? BM_CURRENT : BM_TORQUE; K.torque_nm = asked; K.iq_a = asked / C.kt_nm_a; in->command(&K); }
  return in->step(o, u); }
static void tele(bm_tele *t) { in->telemetry(t); t->id_a = S.law.tdet; }   // reuse one column: time at which the law noticed contact
static int option(const char *k, double v) { if (!std::strncmp(k, "t_", 2)) return P.set(k + 2, v) ? 0 : -1; return in->set_option ? in->set_option(k, v) : -1; }
static bm_api A;
extern "C" const bm_api *bm_get_api(void) { load(); A = *in; A.board = board; A.init = init; A.command = command; A.step = step; A.telemetry = tele; A.set_option = option; return &A; }
extern "C" const bm_ext *bm_get_ext(void) { auto g = (const bm_ext *(*)())dlsym(lib(), "bm_get_ext"); return g ? g() : nullptr; }
