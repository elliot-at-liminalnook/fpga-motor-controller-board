/* The fast half of outside/: the supply branch in 5 us steps, and a flat door to the bus watcher. SPDX-License-Identifier: MIT
 * watcher.c is INCLUDED unchanged from studies/watcher. OUR SIMULATION. */
#include "../../studies/watcher/watcher.c"
#include <string.h>
int wo_size(void) { return (int)sizeof(wt); }
/* f: track fast over cross volts amps grip_s cut_s host_s calm_s settle_s coast_s. n: silent_n cross_n fast_n sensor_n */
void wo_init(wt *w, const double *f, const int *n) { wt_cfg c; memset(&c, 0, sizeof c); c.joints = 1; c.track_n = 2; c.over_n = 2; c.volts_n = 2; c.amps_n = 3; c.tick_s = 1e-3f;
  c.j[0].track = (float)f[0]; c.j[0].fast = (float)f[1]; c.j[0].over = (float)f[2]; c.j[0].cross = (float)f[3]; c.j[0].lo = -1e9f; c.j[0].hi = 1e9f; c.volts = (float)f[4]; c.amps = (float)f[5]; c.grip_s = (float)f[6]; c.cut_s = (float)f[7];
  c.host_s = (float)f[8]; c.calm_s = (float)f[9]; c.settle_s = (float)f[10]; c.coast_s = (float)f[11]; c.silent_n = n[0]; c.cross_n = n[1]; c.fast_n = n[2]; c.sensor_n = n[3]; wt_init(w, &c); }
/* i: poll volts amps enc_ok enc cmd_new cmd_pos cmd_vel rep_new rep_pos rep_tau rep_age fault count. o: kind why reset brake cut, then the largest healthy track fast speed cross */
void wo_step(wt *w, const double *i, double *o) { wt_in x; wt_out y; memset(&x, 0, sizeof x); wt_joint_in *j = x.j; x.poll = (int)i[0]; x.volts = (float)i[1]; x.amps = (float)i[2]; j->enc_ok = (int)i[3]; j->enc = (float)i[4]; j->cmd_new = (int)i[5];
  j->cmd_pos = (float)i[6]; j->cmd_vel = (float)i[7]; j->rep_new = (int)i[8]; j->rep_pos = (float)i[9]; j->rep_tau = (float)i[10]; j->rep_age_s = (float)i[11]; j->fault = (int)i[12]; j->count = (uint32_t)i[13];
  wt_step(w, &x, &y); o[0] = w->kind; o[1] = w->why; o[2] = y.reset[0]; o[3] = y.brake; o[4] = y.cut; for (int k = 0; k < 4; ++k) o[5 + k] = w->j[0].seen[k]; }

/* One exchange step of the branch. Implicit Euler in steps of at most 5 us, the clamp comparator's delay (STOPBOARD.md): the gate obeys the voltage of the step before.
 * p: E rb L on off rc trip nc nr vbr rd body_V short (ohm, 0: none). s (state): battery A, neighbour V, gate, tripped. path: 1 closed, 2 contactor in, 4 battery takes no charge, 8 battery gone. clamp: 0 dead, 1 works, 2 stuck on
 * out: means of branch V, battery A, clamp A, diode and short A, neighbour A, expected drive A; then peak V, J in the clamp resistor, J in the diodes, share of time the gate was on, lowest V */
void sup(const double *p, double *s, int n, const double *x0, const double *inner, const double *C, const double *r, const int *on, double owed, double pn, int path, int clamp, double h, double *o) {
  const int N = (int)(h / 5e-6 + .999); const double d = h / N, Ld = p[2] / d; double x[8]; memcpy(x, x0, n * sizeof *x); memset(o, 0, 11 * sizeof *o); o[10] = 1e9;
  for (int k = 0; k < N; ++k) {
    const int gate = clamp == 2 || (clamp == 1 && s[2] > 0), closed = (path & 1) && !s[3] && !(path & 8), back = (path & 2) && !(path & 12); double g = 0, q = owed;
    for (int i = 0; i < n; ++i) if (on[i]) { const double a = 1 / (r[i] + d / C[i]); g += a; q += a * (x[i] - d / C[i] * inner[i]); }
    const double in = pn / (s[1] > 8 ? s[1] : 8) * (pn < 0 || s[1] > 8 ? 1 : s[1] > 0 ? s[1] / 8 : 0), an = 1 / (p[8] + d / p[7]); g += an; q += an * (s[1] - d / p[7] * in); if (gate) g += 1 / p[5];
    if (p[12] > 0) g += 1 / p[12];
    double v = 0, ib = 0, id = 0;
    for (int dio = 0; dio < 2; ++dio) { const double G = g + (dio ? 1 / p[10] : 0), Q = q + (dio ? p[9] / p[10] : 0), gb = 1 / (Ld + p[1]); v = Q / G; ib = 0;
      if (closed || back) { const double e = p[0] + (closed ? 0 : p[11]), w = (Q + gb * (e + Ld * s[0])) / (G + gb), i = gb * (e + Ld * s[0] - w); if ((i >= 0 && closed) || (i < 0 && back)) v = w, ib = i; }
      id = dio ? (v - p[9]) / p[10] : 0; if (!dio && v <= p[9]) break; }
    if (id < 0) id = 0;
    for (int i = 0; i < n; ++i) if (on[i]) x[i] += d / C[i] * ((v - x[i] + d / C[i] * inner[i]) / (r[i] + d / C[i]) - inner[i]);
    const double na = (v - s[1] + d / p[7] * in) * an; s[1] += d / p[7] * (na - in); s[0] = ib; if (ib > p[6]) s[3] = 1, s[0] = 0;
    const double ic = gate ? v / p[5] : 0; s[2] = v > (s[2] > 0 ? p[4] : p[3]); o[0] += v / N; o[1] += ib / N; o[2] += ic / N; o[3] += (id + (p[12] > 0 ? v / p[12] : 0)) / N; o[4] += na / N; if (v > o[6]) o[6] = v; if (v < o[10]) o[10] = v; o[7] += v * ic * d; o[8] += v * id * d; o[9] += (double)gate / N; }
  o[5] = o[1] - o[2] - o[3] - o[4]; }
