/* Eases motor torque after a stop until the joint just holds. SPDX-License-Identifier: MIT
 * OUR CODE. Sits between the 1 kHz host message and a drive's adapter, so it could run on the limb computer or inside the drive.
 * It sees only what those would see: the command it is about to send, the motor angle word and the output angle word.
 *
 * REST  : command stands still and the output has moved less than `quiet` for `wait` seconds.
 * EASE  : move the feed-forward by `rate` N.m/s (at the joint) until the torque asked for is `floor` times the load the computer
 *         believes in (the feed-forward it was sent). 1: carry the load alone. 0: search, keep lowering until the joint slips.
 *         The position spring stays on all the time: a joint that slips loads the spring again by itself.
 * BACK  : the floor is reached: hold. Or the output sank (rose) by `slip` first: add (take off) `margin` of the torque asked for at
 *         that moment, and hold.
 * FULL  : the command moves, or the output is pushed more than `shove` from where it rested. All torque returns in `ret` seconds.
 * Settings in "<this file>.txt": adapter on motor_enc ratio quiet wait rate slip floor margin shove ret cpr2 ; log goes to "<this file>.log". */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "bm_api.h"
static const bm_api *real; static bm_api api; static bm_config C; static char log_[700];
static double on, use_motor, N, quiet, wait_, rate, slip, floor_, margin, shove, ret, cpr2, dt;
static double t, last_cmd = -1, u, u_top, mot, out_, m_prev, o_prev, fm, ref, rest0, still_t, pos_prev, t_ease = -1, t_back = -1, u_back; static int have, state, count, backs, fulls;
static double wrap(double x) { return remainder(x, 6.283185307179586); }
static int init(const bm_board *b, const bm_config *c) { C = *c; dt = b->control_halves * .5 / b->pwm_hz; return real->init(b, c); }
static int step(const bm_obs *o, bm_out *q) {
  double m = C.enc_sign * 6.283185307179586 * (o->enc + .5) / C.enc_cpr, p = 6.283185307179586 * (o->enc2 + .5) / cpr2;
  if (!have) { mot = wrap(m); out_ = wrap(p); } else { mot += wrap(m - m_prev); out_ += wrap(p - o_prev); }
  m_prev = m; o_prev = p; double x = use_motor ? mot / N : out_; if (!have) fm = x; have = 1; fm += (x - fm) * dt / .005; t += dt; return real->step(o, q); }
static void note(void) { FILE *f = fopen(log_, "w"); if (f) { fprintf(f, "%.6f %.6f %.6f %d %d %d\n", t_ease, t_back, u_back * N, state, backs, fulls); fclose(f); } }
static int command(const bm_cmd *c) {
  bm_cmd d = *c; double h = last_cmd < 0 ? 0 : t - last_cmd; last_cmd = t;
  if (!on || !have || c->mode != BM_IMPEDANCE) return real->command(c);
  int moving = fabs(c->vel_rad_s) > 1e-6 || fabs(c->pos_rad - pos_prev) > 1e-6; pos_prev = c->pos_rad;
  if (moving) { still_t = 0; ref = fm; if (state && state != 4) { ++fulls; state = 4; note(); } }
  else if (state == 0) {                                                    /* wait for quiet */
    if (fabs(fm - ref) > quiet) { ref = fm; still_t = 0; } else still_t += h;
    if (still_t >= wait_) { state = 1; rest0 = fm; u = 0;
      u_top = c->kp_nm_rad * (c->pos_rad - mot) + c->ff_nm; if (t_ease < 0) t_ease = t; note(); } }
  else if (state == 1 || state == 2) {
    double way = c->ff_nm >= 0 ? 1 : -1, sank = (rest0 - fm) * way;              /* torque up is `way`; sinking is the other way */
    if (fabs(fm - rest0) > shove) { state = 4; ++fulls; note(); }
    else if (state == 1) {
      double now = c->kp_nm_rad * (c->pos_rad - mot) + c->ff_nm - u, goal = floor_ * c->ff_nm, d = rate / N * h;   /* torque asked for, and wanted */
      if (sank > slip) { u -= margin * now; state = 2; }
      else if (-sank > slip) { u += margin * now; state = 2; }                                    /* it rises: the computer thinks the load is heavier than it is */
      else if (fabs(now - goal) <= d) { u += now - goal; state = 2; }
      else u += now > goal ? d : -d;
      if (state == 2) { ++backs; t_back = t; u_back = u; rest0 = fm; note(); } } }
  if (state == 4) { double k = fabs(u_top) * h / ret; if (fabs(u) <= k) { u = 0; state = 0; still_t = 0; ref = fm; } else u -= u > 0 ? k : -k; }
  d.ff_nm = c->ff_nm - u; ++count; return real->command(&d); }
const bm_api *bm_get_api(void) {
  Dl_info i; char p[700], so[600]; if (!dladdr((void *)bm_get_api, &i)) return 0;
  snprintf(p, sizeof p, "%s.txt", i.dli_fname); snprintf(log_, sizeof log_, "%s.log", i.dli_fname); FILE *f = fopen(p, "r"); if (!f) return 0;
  int n = fscanf(f, "%599s %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf", so, &on, &use_motor, &N, &quiet, &wait_, &rate, &slip, &floor_, &margin, &shove, &ret, &cpr2); fclose(f); if (n != 13) return 0;
  void *h = dlopen(so, RTLD_NOW | RTLD_LOCAL); if (!h) { fprintf(stderr, "ease: %s\n", dlerror()); return 0; }
  const bm_api *(*g)(void) = (const bm_api *(*)(void))dlsym(h, "bm_get_api"); if (!g || !(real = g())) return 0;
  api = *real; api.init = init; api.step = step; api.command = command; return &api; }
