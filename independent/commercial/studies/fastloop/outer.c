/* SPDX-License-Identifier: MIT (the drive it loads keeps its own licence)
 * The same joint law in front of any drive, so that only the drive's current loop differs. The drive's library is
 * loaded unchanged and asked for current. The law sees the motor encoder word and its own clock, nothing else, and
 * runs once per control event of that drive. Options o_* belong to the law, all others go to the drive.
 *   torque = o_kp*(q* - q) + o_kd*(v* - v) + o_ff [+ o_step after o_ts] + o_amp*sin(2 pi o_hz (t - o_t0))
 *   q* = o_q0 until o_t0, then moves at o_v0 and stops at o_q1. Motor-side units. */
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bm_ext.h"
#define TAU 6.283185307179586
static const bm_api *in; static bm_api me; static void *lib; static bm_config C; static double T, x, v, sum; static uint32_t last; static long n; static int on;
#define P(X) X(kp, 0) X(kd, 0) X(q0, 0) X(v0, 0) X(q1, 1e9) X(ff, 0) X(step, 0) X(ts, 1e9) X(amp, 0) X(hz, 1) X(t0, .02) X(fv, 400) X(lim, 1e9)
#define D(k, d) static double k = d;
P(D)
static void load(void) { if (in) return; lib = dlopen(INNER, RTLD_NOW | RTLD_LOCAL); if (!lib) { fprintf(stderr, "outer: %s\n", dlerror()); exit(3); }
  const bm_api *(*g)(void) = (const bm_api *(*)(void))dlsym(lib, "bm_get_api"); if (!g) exit(3); in = g(); }
static int init(const bm_board *b, const bm_config *c) { C = *c; T = b->control_halves * .5 / b->pwm_hz; n = 0; on = 0; sum = 0; return in->init(b, c); }
static int command(const bm_cmd *k) { (void)k; return 0; }         /* the bench's command is only a clock */
static int step_(const bm_obs *o, bm_out *u) {
  const double t = n++ * T; int32_t d = on ? (int32_t)(o->enc - last) : 0; const int32_t c = (int32_t)C.enc_cpr;
  if (d > c / 2) d -= c;
  if (d < -c / 2) d += c;
  last = o->enc; sum += d * C.enc_sign * TAU / C.enc_cpr;
  if (!on) { x = 0; v = 0; on = 1; }
  const double r = exp(-TAU * fv * T); x += v * T; const double e = sum - x; x += (1 - r * r) * e; v += (1 - r) * (1 - r) / T * e;   /* critically damped tracker */
  const double s = t - t0; double q = q0, w = 0; if (s > 0 && v0 != 0) { q = q0 + v0 * s; w = v0; if ((v0 > 0) == (q > q1)) { q = q1; w = 0; } }
  double tau = kp * (q - sum) + kd * (w - v) + ff + (t >= ts ? step : 0) + (s > 0 ? amp * sin(TAU * hz * s) : 0);
  const double m = fmin(lim, .97 * C.i_max_a * C.kt_nm_a); tau = fmin(fmax(tau, -m), m);
  bm_cmd k; memset(&k, 0, sizeof k); k.mode = BM_CURRENT; k.torque_nm = tau; k.iq_a = tau / C.kt_nm_a; in->command(&k);
  return in->step(o, u);
}
static int option(const char *k, double val) {
#define S(a, b_) if (!strcmp(k, "o_" #a)) { a = val; return 0; }
  P(S)
  return in->set_option ? in->set_option(k, val) : -1; }
const bm_api *bm_get_api(void) { load(); me = *in; me.init = init; me.command = command; me.step = step_; me.set_option = option; return &me; }
const bm_ext *bm_get_ext(void) { load(); const bm_ext *(*g)(void) = (const bm_ext *(*)(void))dlsym(lib, "bm_get_ext"); return g ? g() : 0; }
