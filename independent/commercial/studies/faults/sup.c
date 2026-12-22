/* A supervisor for one joint, as a separate small processor would run it. SPDX-License-Identifier: MIT
 * Sees only its own output encoder, supply current, bus voltage, the position commands it overhears on the bus (1 ms late), and the drive's
 * replies to its own 1 kHz poll. A reply carries the drive's fault code and a counter advanced by the drive's control interrupt. Replies arrive
 * `delay` later and can be lost, singly or in one block. The stop, once started, is never undone.
 * Two stop sequences, each three delays from the decision (gates off, supply cut, brake; negative = not fitted). `held` leaves the drive alone until
 * the brake grips. It is used when the drive is silent (a frozen motor holds the load) or says it has stopped itself. Every other rule uses
 * `quick`, and moves a `held` stop to `quick`.
 * Settings and commands come from "<this file>.txt"; decisions are logged to "<this file>.log". */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bm_sup.h"
#include "link.h"
enum { POS, VEL, OVER, BEAT, VBUS, AMPS, ENC, CODE, NRULE };
#define Q 64
static double lim[NRULE], hold[NRULE], seq[2][3], since[NRULE], *ref, dt = 1e-3, ang, trip[2] = {-1, -1}, late = 1e-3;
static double due[3] = {1e300, 1e300, 1e300}, sent[3] = {1e300, 1e300, 1e300}, delay, loss, b0, blen, fresh, qt[Q]; static link_t q[Q]; static int qn, qh;
static double top[NRULE]; static int n, have, first[2] = {-1, -1}, use, code; static long seed, same, most, lost; static unsigned long count; static double iq, id; static uint32_t last; static char path[600]; static const link_t *L;
static int init(double hz, uint32_t cpr) {
  Dl_info d; char p[700]; (void)cpr; (void)hz;
  if (!dladdr((void *)init, &d)) return 1;
  snprintf(path, sizeof path, "%s", d.dli_fname); snprintf(p, sizeof p, "%s.txt", path);
  FILE *f = fopen(p, "r"); if (!f) return 2;
  for (int i = 0; i < NRULE; ++i) { if (fscanf(f, "%lf %lf", lim + i, hold + i) != 2) return 3; since[i] = -1; }
  for (int s = 0; s < 2; ++s) for (int i = 0; i < 3; ++i) if (fscanf(f, "%lf", &seq[s][i]) != 1) return 4;
  if (fscanf(f, "%d %lf %lf %lf %lf %ld", &use, &delay, &loss, &b0, &blen, &seed) != 6) return 6;
  if (fscanf(f, "%d", &n) != 1 || n < 1) return 4;
  ref = malloc(2 * sizeof *ref * (size_t)n);
  for (int i = 0; i < 2 * n; ++i) if (fscanf(f, "%lf", ref + i) != 1) return 5;
  fclose(f); srand48(seed);
  if (use) { const char *e = getenv("FAULTS_LINK"); void *v; if (!e || sscanf(e, "%p", &v) != 1) return 7; L = v; }
  return 0;
}
static void decide(int s, double t, int why) {
  trip[s] = t; first[s] = why;
  for (int i = 0; i < 3; ++i) if (seq[s][i] >= 0) due[i] = fmin(due[i], t + seq[s][i]);
}
static void note(void) {
  char p[700]; snprintf(p, sizeof p, "%s.log", path); FILE *f = fopen(p, "w"); if (!f) return;
  fprintf(f, "%.9f %d %.9f %d %ld %ld", trip[0], first[0], trip[1], first[1], most, lost); for (int i = 0; i < NRULE; ++i) fprintf(f, " %.6g", top[i]);
  fputc('\n', f); fclose(f);
}
static int step(const bm_sup_obs *o, bm_sup_out *u) {
  const double t = o->t_s;
  if (o->enc_ok) {
    if (have) ang += remainder((double)o->enc - (double)last, (double)o->enc_cpr) * 6.283185307179586 / o->enc_cpr;
    last = o->enc; have = 1;
  }
  double age = o->heartbeat_age_s;
  if (use) {        /* replies that have arrived by now, then the next poll */
    while (qn && qt[qh] + delay <= t + 1e-9) {
      const link_t *m = &q[qh]; if (m->count != count) { count = m->count; fresh = qt[qh]; if (m->iq == iq && m->id == id) { if (++same > most) most = same; } else same = 0; iq = m->iq; id = m->id; }
      if (m->fault) code = m->fault;
      qh = (qh + 1) % Q; --qn;
    }
    const int gone = (t >= b0 && t < b0 + blen) || drand48() < loss; lost += gone;
    if (!gone && qn < Q) { int k = (qh + qn++) % Q; q[k] = *L; qt[k] = t; }
    age = t - fresh;
  }
  int k = (int)((t - late) / dt); if (k < 0) k = 0; if (k >= n) k = n - 1;
  if (trip[0] < 0) {
    const double x[NRULE] = {fabs(ang - ref[2 * k]), fabs(o->speed_rad_s) - fabs(ref[2 * k + 1]), fabs(o->speed_rad_s), age, o->vbus_v, o->supply_a, o->enc_ok ? 0 : 1, code};
    for (int i = 0; i < NRULE; ++i) {
      if (t < .1 && i != VBUS && (use || i != BEAT)) continue;       /* armed 100 ms after start */
      if (trip[0] < 0 && trip[1] < 0) top[i] = fmax(top[i], x[i]);          /* margins in healthy runs */
      if (!(x[i] > lim[i])) { since[i] = -1; continue; }
      if (since[i] < 0) since[i] = t;
      const int s = i == BEAT || i == CODE;
      if (t - since[i] >= hold[i] - 1e-9 && trip[s] < 0 && trip[0] < 0) { decide(s, t, i); note(); }
    }
  }
  if (t > .1 && trip[0] < 0 && trip[1] < 0 && fmod(t + 1e-9, .01) < 1e-3) note();      /* running record for healthy runs */
  /* one delay per call: ask for the soonest outstanding action and any due at the same moment, the rest a step later. Times are absolute from the decision */
  int b = -1; for (int i = 0; i < 3; ++i) if (due[i] < sent[i] - 1e-9 && (b < 0 || due[i] < due[b])) b = i;
  if (b < 0) return 0;
  const double at = due[b]; u->delay_s = fmax(0, at - t);
  for (int i = 0; i < 3; ++i) if (due[i] < sent[i] - 1e-9 && due[i] <= at + 1e-9) { sent[i] = due[i]; if (i == 0) u->ext_off = 1; else if (i == 1) u->supply_cut = 1; else u->ext_brake = 1; }
  return 0;
}
static const bm_sup api = {BM_SUP_ABI, init, step};
const bm_sup *bm_get_sup(void) { return &api; }
