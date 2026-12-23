/* A small, fast model of the healthy joint for many hours of work. OUR MODEL, no maker's code in it. SPDX-License-Identifier: MIT
 * Kept: rotor, gear with play, stiffness and friction, link, gravity, pushes, the drive's position control as a formula, 60 A limit, wrong torque constant, late orders and answers, sensor errors.
 * Left out: switching, current loop, supply, the drive's program, the board's other rules. study compares it with the big model run by run. */
#include <stddef.h>
#include "rules.c"
typedef struct { double gravity, j, rotor, fric0, fric1, k, lash, d, kt_err, kp, kd, top, ff_g, ff_j, noise, zero, scale, bend, drift, reads, from; } qk_joint;      /* joint side. kt_err: the drive believes this much more torque than there is. top: N.m at 60 A. drift: N.m the force sensor's zero has wandered. reads: from second `from` on the current sensors show only this share (0: healthy) */
static uint64_t mix(uint64_t *s) { uint64_t z = (*s += 0x9e3779b97f4a7c15ull); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull; z = (z ^ (z >> 27)) * 0x94d049bb133111ebull; return z ^ (z >> 31); }
static double gauss(uint64_t *s) { double a = 0; for (int i = 0; i < 6; ++i) a += (double)(mix(s) >> 11) * 0x1p-53; return (a - 3) * 1.41421356; }
/* moves: n x (start, seconds, to). push: m x (time, N.m). early[k]: s until rule k first fired, or -1. rec: optional, one wm_in a tick. off: largest distance from the plan, rad. lived: s until the joint was 0.1 rad off its path, which the board stops today, or `end`. -> 1, 2 for such a stop, 0 for numbers that are not finite */
int qk_run(const double *cfg, const qk_joint *p, double q0, const double *moves, int n, const double *push, int m, double end, uint64_t seed, double *early, double *near, double *rec, double *off, double *lived) {
  enum { SUB = 8 }; const double h = 1e-3 / SUB; wm s; wm_init(&s, cfg); double q = q0, qd = 0, r = q0, rd = 0, oq = q0, ov = 0, off_nm = 0, from = q0, tau = 0, told = 0, heard = 0, outside = 0, wire[4] = {q0, 0, 0, 0}, foot = 0, Tg = p->gravity * cos(q0); r += Tg / p->k + (Tg > 0 ? .5 : -.5) * p->lash; int im = 0, ip = 0; *off = 0; *lived = end;
  for (int k = 0; k < WM_RULES; ++k) early[k] = -1;
  const long ticks = (long)(end * 1e3); wm_in x = {0}; double f1 = Tg, q1 = q0;
  for (long i = 0; i < ticks; ++i) {
    const double t = (double)i * 1e-3; while (ip < m && push[2 * ip] <= t) outside = push[2 * ip++ + 1];
    x.t = t; x.armed = t > .1; x.order_new = x.reply_new = 0;
    if (i % 2 == 0) {                                                                /* the robot computer, 500 times a second */
      while (im < n && t >= moves[3 * im] + moves[3 * im + 1]) from = moves[3 * im++ + 2];
      double a0 = 0; oq = from; ov = 0;
      if (im < n && t >= moves[3 * im]) { const double T = moves[3 * im + 1], u = (t - moves[3 * im]) / T, L = moves[3 * im + 2] - from; oq += L * u * u * u * (10 - 15 * u + 6 * u * u); ov = L * 30 * u * u * (1 - u) * (1 - u) / T; a0 = L * 60 * u * (1 - u) * (1 - 2 * u) / T / T; }
      off_nm = p->ff_g * cos(oq) + p->ff_j * a0; wire[0] = oq; wire[1] = ov; wire[2] = off_nm; x.order_new = 1; x.order_t = t + 3e-4; x.order_q = oq; x.order_v = ov; x.order_ff = off_nm / cfg[0]; x.order_n = (double)(i / 2);
    } else { x.reply_new = 1; x.mode = 10; x.tau = told / cfg[0]; x.iq = 0; x.speed = heard * cfg[0]; }
    for (int b = 0; b < SUB; ++b) {
      if (b * h >= 2.5e-4 && i % 2 == 0) { wire[3] = 1; foot = t + 3e-4; }
      const double age = t + b * h - foot, cq = wire[0] + wire[1] * age, want = wire[2] + p->kp * (cq - r) + p->kd * (wire[1] - rd), lim = p->top; tau += (clip(want, lim) - tau) * .4;
      if (i % 2 == 0 && b == 5) { told = tau; heard = rd; }                                         /* what the drive believes */
      const double tw = r - q, z = tw > .5 * p->lash ? tw - .5 * p->lash : tw < -.5 * p->lash ? tw + .5 * p->lash : 0; Tg = z == 0 ? 0 : p->k * z + p->d * (rd - qd); if (Tg * z < 0) Tg = 0;
      const double T = (p->reads > 0 && t >= p->from ? tau / p->reads : tau) * (1 - p->kt_err) - Tg, F = p->fric0 + p->fric1 * fabs(Tg), free = rd + h * T / p->rotor, lose = h * F / p->rotor; rd = free > lose ? free - lose : free < -lose ? free + lose : 0; r += h * rd;
      qd += h * (Tg + outside - p->gravity * cos(q)) / p->j; q += h * qd;
    }
    const double e = fabs(q - oq); if (t > .15 && e > *off) *off = e;
    if (t > .15 && e > .1) { *lived = t; for (int k = 0; k < WM_RULES; ++k) near[k] = s.near[k]; return 2; }      /* the joint's own rule "off its path" ends this piece of work */
    x.ang = q1 + 2.6e-4 * gauss(&seed); q1 = q; x.force = f1; x.force_age = 1e-3; f1 = Tg * p->scale + 4 * p->bend * Tg / 100 * (1 - fabs(Tg) / 100) + p->zero + p->drift + p->noise * gauss(&seed); x.volts = x.drive_v = 36;
    if (rec) for (unsigned k = 0; k < sizeof x / sizeof(double); ++k) rec[(size_t)i * (sizeof x / sizeof(double)) + k] = ((double *)&x)[k];
    const int fired = wm_step(&s, &x); if (!x.armed) { for (int k = 0; k < WM_RULES; ++k) s.near[k] = 0; s.gap = 0; continue; }
    for (int k = 0; k < WM_RULES; ++k) if (fired >> k & 1 && early[k] < 0) early[k] = t;
  }
  for (int k = 0; k < WM_RULES; ++k) near[k] = s.near[k];
  return q == q;
}
