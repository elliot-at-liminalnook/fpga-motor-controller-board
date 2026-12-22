/* Shared DC bus of a robot: battery, main node, clamp, capacitor bank, supply branches with wiring, braking joints.
 * SPDX-License-Identifier: MIT. OUR SIMULATION. Symplectic Euler, fixed step; checked against ngspice in tests/test_regen.py.
 *
 *  battery --Rb--Lb--(switch opens at t_open)--> main node C0 --Rh--Lh--> branch node Cb (all its drives)
 *                                                 |- clamp resistor     |- braking joints: constant power per current
 *                                                 |- bank Cx + ESR      |- transient suppressor diodes
 */
#include <math.h>
#include <string.h>
#define MB 8
typedef struct {
  double vs, rb, lb, t_open; int diode;             /* source; diode=1: no current back into it */
  double c0, cx, esrx;                              /* main node, bank */
  double clamp_on, clamp_off, clamp_r, clamp_delay; int clamp_follow; int clamp_at_branch; /* follow=1: thresholds sit above battery voltage */
  int nb, active; double rh, lh, cb;                /* branches, how many brake */
  double tvs_n, tvs_vbr, tvs_rd;
  double own_n, own_vbr, own_rd;                    /* suppressor diodes the drive boards already carry, per branch */
  double nh, kth, rph, lph, ih, jh, wh0;            /* heavy joints per branch, rotor side */
  double na, kta, rpa, lpa, ia, ja, wa0;                 /* arm joints per branch */
  double vtrip, vlow, tpump, kp, toff;  /* toff: from seeing the trip to all gates off; then the windings' energy goes into the bus */
                          /* drive's own trip; tpump seconds of fault current loop with proportional gain kp; below vlow it stops */
  double tend, dt;
} par;
typedef struct { double main_peak, branch_peak, t_peak, clamp_J, clamp_W, tvs_J, tvs_A, returned_J, drawn_J, t_trip, wh_end, wa_end, batt_J, low, own_J, own_W; } res;

int run(const par *p, res *r, double *trace, int ntrace) {
  double v0 = p->vs, vx = p->vs, ib = 0, v[MB], i[MB], wh[MB], wa[MB], tr[MB]; int n = p->nb;
  if (n > MB || n < 1) return 1;
  memset(r, 0, sizeof *r); r->t_trip = -1; r->low = p->vs;
  for (int k = 0; k < n; k++) { v[k] = p->vs; i[k] = 0; wh[k] = k < p->active ? p->wh0 : 0; wa[k] = k < p->active ? p->wa0 : 0; tr[k] = -1; }
  int gone[MB] = {0}, dead[MB] = {0}, on[MB] = {0}, want[MB] = {0}; double when[MB] = {0};
  long N = (long)(p->tend / p->dt), every = ntrace > 0 ? N / ntrace + 1 : N + 1; int nt = 0; double shown = 0;
  for (long s = 0; s < N; s++) {
    double t = s * p->dt, dt = p->dt;
    if (t < p->t_open) { ib += dt / p->lb * (p->vs - p->rb * ib - v0); if (p->diode && ib < 0) ib = 0; } else ib = 0;
    r->batt_J -= ib * p->vs * dt;
    double q0 = ib, vref = p->clamp_follow ? p->vs : 0;
    int nc = p->clamp_at_branch ? n : 1;
    for (int c = 0; c < nc && p->clamp_r > 0; c++) {
      double vc = p->clamp_at_branch ? v[c] : v0; int a = want[c] ? vc > vref + p->clamp_off : vc > vref + p->clamp_on;
      if (a != want[c]) { want[c] = a; when[c] = t + p->clamp_delay; }
      if (t >= when[c]) on[c] = want[c];
      if (on[c]) { double ic = vc / p->clamp_r, w = ic * vc; r->clamp_J += w * dt; if (w > r->clamp_W) r->clamp_W = w; if (p->clamp_at_branch) v[c] -= ic / p->cb * dt; else q0 -= ic; }
    }
    if (p->cx > 0) { double ix = (v0 - vx) / p->esrx; q0 -= ix; vx += dt * ix / p->cx; }
    for (int k = 0; k < n; k++) {
      i[k] += dt / p->lh * (v[k] - v0 - p->rh * i[k]); q0 += i[k];     /* positive towards the main node */
      double P = 0;
      int pump = tr[k] >= 0 && t < tr[k] + p->tpump, live = (tr[k] < 0 || (p->tpump <= 0 && t < tr[k] + p->toff)) && !dead[k];
      if (tr[k] >= 0 && !live && !gone[k]) { gone[k] = 1;      /* .75 L i^2 per joint still turning; freewheel losses ignored. bus.py scales lph for current overshoot */
        double e = p->tpump > 0 || dead[k] ? 0 : .75 * ((wh[k] > 0) * p->nh * p->lph * p->ih * p->ih + (wa[k] > 0) * p->na * p->lpa * p->ia * p->ia); v[k] = sqrt(v[k] * v[k] + 2 * e / p->cb); r->returned_J += e; }
      for (int g = 0; g < 2; g++) {
        double nj = g ? p->na : p->nh, kt = g ? p->kta : p->kth, R = g ? p->rpa : p->rph, *w = g ? &wa[k] : &wh[k], J = g ? p->ja : p->jh, I = g ? p->ia : p->ih;
        if (nj <= 0 || *w <= 0) continue;
        double q = 0;
        if (live) q = I; else if (pump) q = kt / 1.5 * *w / (R + p->kp * v[k] / p->vs);   /* back-EMF peak = kt/1.5 * speed */
        P += nj * (kt * q * *w - 1.5 * R * q * q); *w -= dt * kt * q / J;
      }
      double is = P / (v[k] > 1 ? v[k] : 1), it = p->tvs_n > 0 && v[k] > p->tvs_vbr ? p->tvs_n * (v[k] - p->tvs_vbr) / p->tvs_rd : 0,
        io = p->own_n > 0 && v[k] > p->own_vbr ? p->own_n * (v[k] - p->own_vbr) / p->own_rd : 0;
      r->own_J += io * v[k] * dt; if (io * v[k] > r->own_W) r->own_W = io * v[k]; if (k == 0) shown = 0; shown += it * v[k];
      if (P > 0) r->returned_J += P * dt; else r->drawn_J -= P * dt; r->tvs_J += it * v[k] * dt; if (it > r->tvs_A) r->tvs_A = it;
      v[k] += dt / p->cb * (is - it - io - i[k]);
      if (v[k] > r->branch_peak) { r->branch_peak = v[k]; r->t_peak = t; } if (v[k] < r->low) r->low = v[k]; if (v[k] < p->vlow) dead[k] = 1;
      if (tr[k] < 0 && live && p->vtrip > 0 && v[k] > p->vtrip) { tr[k] = t; if (r->t_trip < 0) r->t_trip = t; }
    }
    v0 += dt / p->c0 * q0; if (v0 > r->main_peak) r->main_peak = v0;
    if (ntrace > 0 && s % every == 0 && nt < ntrace) { double *x = trace + 6 * nt++; x[0] = t; x[1] = v0; x[2] = v[0]; x[3] = wh[0]; x[4] = i[0]; x[5] = shown; }
  }
  r->wh_end = wh[0]; r->wa_end = wa[0];
  return 0;
}
