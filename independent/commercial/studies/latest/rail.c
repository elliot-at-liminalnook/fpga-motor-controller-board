/* Shared supply of a robot where every joint group has its own sign and schedule, so a neighbour can pull and then vanish.
 * SPDX-License-Identifier: MIT. OUR SIMULATION. Same circuit, order of steps and fixed step as studies/regen/bus.c (2026-12-22), which knows
 * only joints that all brake. New: pulling joints, start and stop times, one clamp per branch that may be dead or have its own threshold,
 * a clamp on the common node, and a switch or fuse that cuts one branch off. With everything braking it must equal bus.c (tested).
 *
 *  battery --Rb--Lb--(opens at t_open; diode: refuses current)--> common node C0 [clamp] --Rh--Lh--(branch opens at t_cut)--> branch Cb [clamp][diodes] <-- joints
 */
#include <math.h>
#include <string.h>
#define MB 8
#define MG 3
typedef struct { double n, kt, r, i, w, j, t_on, t_off, pull; } group;      /* pull 1: draws power at constant speed; 0: brakes and slows down */
typedef struct { double c, r, l, t_cut, body, clamp_r, on, off, delay, tvs_n, tvs_vbr, tvs_rd, own_n, own_vbr, own_rd, v_min, v_max; group g[MG]; } branch;      /* v_min: the drives stop below it and stay off. v_max: they let go above it and stay off, 0 for never */
typedef struct { double vs, rb, lb, t_open, diode, c0, clamp_r, on, off, delay, nb, tend, dt; branch b[MB]; } par;
typedef struct { double main_peak, t_peak, low, batt_J, in_J, out_J, stored_J, loss_J, peak[MB], clamp_J[MB + 1], clamp_W[MB + 1], tvs_J[MB], end[MB], t46, off_at[MB]; } res;
typedef struct { int want, on; double when; } gate;

static double burn(gate *g, double t, double v, double r, double on, double off, double delay) {      /* clamp current */
  if (r <= 0) return 0;
  int a = g->want ? v > off : v > on;
  if (a != g->want) { g->want = a; g->when = t + delay; }
  if (t >= g->when) g->on = g->want;
  return g->on ? v / r : 0;
}

int rail(const par *p, res *r, double *trace, int nt) {
  int n = (int)p->nb; if (n < 1 || n > MB) return 1;
  double v0 = p->vs, ib = 0, v[MB], i[MB], w[MB][MG]; int dead[MB] = {0}; gate q[MB + 1]; memset(q, 0, sizeof q); memset(r, 0, sizeof *r); r->low = p->vs; r->t46 = -1; for (int k = 0; k < n; k++) r->off_at[k] = -1;
  for (int k = 0; k < n; k++) { v[k] = p->vs; i[k] = 0; for (int g = 0; g < MG; g++) w[k][g] = p->b[k].g[g].w; }
  long N = (long)(p->tend / p->dt), every = nt > 0 ? N / nt + 1 : N + 1; int m = 0; double dt = p->dt;
  for (long s = 0; s < N; s++) {
    double t = s * dt;
    if (t < p->t_open) { ib += dt / p->lb * (p->vs - p->rb * ib - v0); if (p->diode > 0 && ib < 0) ib = 0; } else ib = 0;
    r->batt_J += ib * p->vs * dt; r->loss_J += ib * ib * p->rb * dt; double q0 = ib;
    double ic = burn(&q[n], t, v0, p->clamp_r, p->on, p->off, p->delay); q0 -= ic; r->clamp_J[n] += ic * v0 * dt; if (ic * v0 > r->clamp_W[n]) r->clamp_W[n] = ic * v0;
    for (int k = 0; k < n; k++) {
      const branch *b = &p->b[k]; ic = burn(&q[k], t, v[k], b->clamp_r, b->on, b->off, b->delay);
      r->clamp_J[k] += ic * v[k] * dt; if (ic * v[k] > r->clamp_W[k]) r->clamp_W[k] = ic * v[k]; v[k] -= ic / b->c * dt;
    }
    for (int k = 0; k < n; k++) {
      const branch *b = &p->b[k];
      if (t < b->t_cut) i[k] += dt / b->l * (v[k] - v0 - b->r * i[k]);
      else if (b->body > 0) { i[k] += dt / b->l * (v[k] - v0 - b->body - b->r * i[k]); if (i[k] < 0) i[k] = 0; }      /* open transistor: its built-in diode still lets current out of the branch */
      else i[k] = 0;                                                                                            /* open fuse or plug */
      q0 += i[k]; r->loss_J += i[k] * i[k] * b->r * dt + (b->body > 0 && t >= b->t_cut ? i[k] * b->body * dt : 0); double P = 0;
      if (!dead[k] && ((b->v_max > 0 && v[k] > b->v_max) || v[k] < b->v_min)) { dead[k] = 1; r->off_at[k] = t; }      /* the drives' own limits. Without v_min a cut branch once ran to -4,229 V: slow motors need power to go on braking and there was none */
      if (!dead[k]) for (int g = 0; g < MG; g++) { const group *a = &b->g[g]; double *x = &w[k][g];
        if (a->n <= 0 || *x <= 0 || t < a->t_on || t >= a->t_off) continue;
        if (a->pull > 0) P -= a->n * (a->kt * a->i * *x + 1.5 * a->r * a->i * a->i);
        else { P += a->n * (a->kt * a->i * *x - 1.5 * a->r * a->i * a->i); *x -= dt * a->kt * a->i / a->j; } }
      double is = P / (v[k] > 1 ? v[k] : 1), it = b->tvs_n > 0 && v[k] > b->tvs_vbr ? b->tvs_n * (v[k] - b->tvs_vbr) / b->tvs_rd : 0, io = b->own_n > 0 && v[k] > b->own_vbr ? b->own_n * (v[k] - b->own_vbr) / b->own_rd : 0;
      if (P > 0) r->in_J += P * dt; else r->out_J -= P * dt;
      r->tvs_J[k] += (it + io) * v[k] * dt; v[k] += dt / b->c * (is - it - io - i[k]);
      if (v[k] > r->peak[k]) r->peak[k] = v[k];
      if (v[k] < r->low) r->low = v[k];
      if (v[k] > 46 && r->t46 < 0) r->t46 = t;
    }
    v0 += dt / p->c0 * q0; if (v0 > r->main_peak) { r->main_peak = v0; r->t_peak = t; }
    if (nt > 0 && s % every == 0 && m < nt) { double *x = trace + (2 + n) * m++; x[0] = t; x[1] = v0; for (int k = 0; k < n; k++) x[2 + k] = v[k]; }
  }
  r->stored_J = .5 * p->c0 * (v0 * v0 - p->vs * p->vs); for (int k = 0; k < n; k++) { r->end[k] = v[k]; r->stored_J += .5 * p->b[k].c * (v[k] * v[k] - p->vs * p->vs); }
  return 0;
}
