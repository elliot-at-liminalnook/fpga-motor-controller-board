/* A drive learns its own winding, slowly, from signals it already has. SPDX-License-Identifier: MIT
 * Every control step: phase voltages it asked for, phase currents, encoder angle. Once a second it solves three unknowns by weighted least squares:
 * resistance r, magnet strength psi and the volts lost to dead time, from   v_along_current_axis = r i + psi w + vd s(i).
 * Three brakes keep it from learning a fault away: it stops learning while the check is past half its room, it never leaves a band around the set-up
 * values, and it moves slowly. Reaching the band's edge is itself reported, as "service", not as a stop. */
#ifndef LEARN_H
#define LEARN_H
#include <math.h>
#include <string.h>
typedef struct { float r0, psi0, l, dt; int pp; float forget_s, r_lo, r_hi, psi_band, i_full; } ln_cfg;
typedef struct { ln_cfg c; double A[3][3], b[3]; float r, psi, vd, ia, ib, iq, vq, w; int n, service, solved; long k; } ln;
static inline void ln_init(ln *s, const ln_cfg *c) { memset(s, 0, sizeof *s); s->c = *c; s->r = c->r0; s->psi = c->psi0; }
static inline float ln_s(float i) { return i > 1 ? 1 : i < -1 ? -1 : i; }
static inline int ln_solve(const double A_[3][3], const double *b_, double *x, double keep_r, double keep_p) {
  /* a gentle pull towards the present values makes a joint that never moves, or never loads, keep them */
  double A[3][4]; for (int i = 0; i < 3; ++i) { for (int j = 0; j < 3; ++j) A[i][j] = A_[i][j]; A[i][3] = b_[i]; } (void)keep_r; (void)keep_p;
  for (int i = 0; i < 3; ++i) { int p = i; for (int j = i + 1; j < 3; ++j) if (fabs(A[j][i]) > fabs(A[p][i])) p = j; if (fabs(A[p][i]) < 1e-12) return 0; for (int k = 0; k < 4; ++k) { double t = A[i][k]; A[i][k] = A[p][k]; A[p][k] = t; }
    for (int j = 0; j < 3; ++j) if (j != i) { const double f = A[j][i] / A[i][i]; for (int k = i; k < 4; ++k) A[j][k] -= f * A[i][k]; } }
  for (int i = 0; i < 3; ++i) x[i] = A[i][3] / A[i][i]; return 1; }
/* i, v: phase currents and voltages. th: electrical angle of the magnets. w: electrical speed. share: how full the winding check's room is now */
static inline void ln_step(ln *s, const float i[3], const float v[3], float th, float w, float share) {
  const ln_cfg *c = &s->c; const float ia = (2 * i[0] - i[1] - i[2]) / 3, ib = (i[1] - i[2]) * .57735027f, va = (2 * v[0] - v[1] - v[2]) / 3, vb = (v[1] - v[2]) * .57735027f, cs = cosf(th), sn = sinf(th);
  const float iq = ib * cs - ia * sn, id = ia * cs + ib * sn, xa = va - c->l * (ia - s->ia) / c->dt, xb = vb - c->l * (ib - s->ib) / c->dt, vq = xb * cs - xa * sn, k = c->dt * 6.2831853f * 150.f; (void)id;
  if (s->k++) { s->iq += k * (iq - s->iq); s->vq += k * (vq - s->vq); s->w += k * (w - s->w); } s->ia = ia; s->ib = ib;
  if (s->k % 15) return;
  const double f = 1 - 15 * c->dt / c->forget_s;      /* 1 kHz from here on */
  if (share < .5f) { const double p[3] = {s->iq / c->i_full, s->w * c->psi0, ln_s(s->iq)}; for (int a = 0; a < 3; ++a) { for (int b = 0; b < 3; ++b) s->A[a][b] = f * s->A[a][b] + p[a] * p[b]; s->b[a] = f * s->b[a] + p[a] * s->vq; } if (s->n < 1000000) ++s->n; }
  if (s->k % 15000 || s->n < 5000) return;      /* once a second, after five seconds of data */
  /* pull: worth 0.5 % of a full window at rated current and at 10 % of rated speed voltage */
  double A[3][3], b[3], x[3]; memcpy(A, s->A, sizeof A); memcpy(b, s->b, sizeof b); const double N = c->forget_s * 1000, g[3] = {.002 * N, .002 * N, .002 * N}, x0[3] = {s->r * c->i_full, s->psi / c->psi0, s->vd}; for (int a = 0; a < 3; ++a) { A[a][a] += g[a]; b[a] += g[a] * x0[a]; }
  if (!ln_solve((const double(*)[3])A, b, x, 0, 0)) return;
  float r = (float)(x[0] / c->i_full), psi = (float)(x[1] * c->psi0), step = .003f * c->r0; int out = 0;      /* at most 0.3 % a second */
  r = r > s->r + step ? s->r + step : r < s->r - step ? s->r - step : r; step = .003f * c->psi0; psi = psi > s->psi + step ? s->psi + step : psi < s->psi - step ? s->psi - step : psi;
  if (r < c->r_lo * c->r0) r = c->r_lo * c->r0, out = 1; if (r > c->r_hi * c->r0) r = c->r_hi * c->r0, out = 1; if (psi < (1 - c->psi_band) * c->psi0) psi = (1 - c->psi_band) * c->psi0, out = 1; if (psi > (1 + c->psi_band) * c->psi0) psi = (1 + c->psi_band) * c->psi0, out = 1;
  s->r = r; s->psi = psi; s->vd = (float)x[2]; s->service = out; s->solved = 1; }
#endif
