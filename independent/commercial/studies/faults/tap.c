/* Sits between the bench and a drive adapter, inside the same process. SPDX-License-Identifier: MIT
 * 1. Publishes what the drive could put in a bus reply: a counter advanced by its control interrupt, its fault code, its reported currents.
 *    The supervisor (sup.c) polls these, with delay and loss. Nothing true about the motor passes through.
 * 2. Can plant a wrong program: from `run_t` the drive keeps steering by its own encoder but applies full voltage, with no current limit
 *    and no fault code. OUR CODE, not a vendor's.
 * 3. `trip_t`: from then on the drive reports code 33, as moteus does when its gate-driver chip trips (vendor/moteus/fw/error.h:37).
 * Settings come from "<this file>.txt": real adapter, run_t, direction, trip_t (negative time = never). */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bm_api.h"
#include "link.h"
static link_t L; static const bm_api *real; static bm_api api; static bm_board B; static bm_config C;
static double run_t, dir, trip_t, t, dt, last, w; static int have;
static int init(const bm_board *b, const bm_config *c) { B = *b; C = *c; dt = b->control_halves * .5 / b->pwm_hz; return real->init(b, c); }
static int wild(void) { return run_t >= 0 && t >= run_t; }
static void tele(bm_tele *x) { real->telemetry(x); if (wild()) x->fault = 0; if (trip_t >= 0 && t >= trip_t) x->fault = 33; }
static int step(const bm_obs *o, bm_out *u) {
  int r = real->step(o, u); bm_tele x; memset(&x, 0, sizeof x);
  double th = C.enc_sign * 6.283185307179586 * (o->enc + .5) / C.enc_cpr; w += .1 * ((have ? remainder(th - last, 6.283185307179586) / dt : 0) - w); last = th; have = 1;
  if (wild()) {
    double lead = (B.latch_halves + .5 * B.control_halves) * .5 / B.pwm_hz - (B.sample_offset_s < 0 ? B.sample_offset_s : 0);
    double e = C.pole_pairs * (th + w * lead) + C.enc_elec_offset_rad, v = dir * .95 / sqrt(3.), p[3], hi = -9, lo = 9; int s = C.phase_swap ? 2 : 1;
    for (int k = 0; k < 3; ++k) { p[k] = -v * sin(e - k * 2.0943951023931953); hi = fmax(hi, p[k]); lo = fmin(lo, p[k]); }
    memset(u, 0, sizeof *u); u->enable = 1;
    for (int k = 0; k < 3; ++k) { int n = k == 0 ? 0 : k == 1 ? s : 3 - s; u->duty[n] = fmin(B.max_duty, .5 + p[k] - .5 * (hi + lo)); }
  }
  t += dt; tele(&x); L.fault = x.fault; L.iq = x.iq_a; L.id = x.id_a; ++L.count; return r;
}
const bm_api *bm_get_api(void) {
  Dl_info d; char p[700], so[600]; if (!dladdr((void *)bm_get_api, &d)) return 0;
  snprintf(p, sizeof p, "%s.txt", d.dli_fname); FILE *f = fopen(p, "r"); if (!f) return 0;
  int n = fscanf(f, "%599s %lf %lf %lf", so, &run_t, &dir, &trip_t); fclose(f); if (n != 4) return 0;
  void *h = dlopen(so, RTLD_NOW | RTLD_LOCAL); if (!h) { fprintf(stderr, "tap: %s\n", dlerror()); return 0; }
  if (dlsym(h, "bm_get_ext")) { fprintf(stderr, "tap: adapter needs bm_ext, which is not passed on\n"); return 0; }
  const bm_api *(*g)(void) = (const bm_api *(*)(void))dlsym(h, "bm_get_api"); if (!g || !(real = g())) return 0;
  api = *real; api.init = init; api.step = step; api.telemetry = tele; snprintf(p, sizeof p, "%p", (void *)&L); setenv("FAULTS_LINK", p, 1); return &api;
}
