/* SPDX-License-Identifier: MIT. OUR SIMULATION. One winding, its sensors, and the drive's own checks (snap/guard/drivecheck.c, unchanged) at 15 kHz, fed with
 * the current and speed of a working arm (duty.cpp trace=). It asks how far a motor that differs from its set-up, and heats up, comes to the limits,
 * with set-up values left alone, corrected by a winding sensor, or learned by learn.h. A fault can be planted. usage: winding TRACE joint key=value ... */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "snap/guard/drivecheck.h"
#include "learn.h"
#define TAU 6.283185307179586
static uint64_t S = 1; static double u(void) { uint64_t x = (S += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return ((x ^ (x >> 31)) >> 11) * 0x1p-53; }
static double gs(void) { return sqrt(-2 * log(1 - u())) * cos(TAU * u()); }
/* true winding: r (cold, ohm), psi, l; set-up errors as shares: r_err, psi_err, l_err; dead: volts one phase loses that the check does not know, smooth over i_knee
 * rise: K at the end, tau: s; gain sd per channel, offset A per channel at the end, noise A; ang: electrical angle error; mode 0 fixed 1 winding sensor 2 learned
 * fault 1: encoder slips by size (electrical rad), 2: phase a reads zero, 3: joint resistance rises by size x r over fault_s, 4: phase a reads half */
static const char *K[] = {"r", "psi", "l", "r_err", "psi_err", "l_err", "dead", "knee", "rise", "tau", "gain", "offset", "noise", "ang", "mode", "emf", "tol", "mid", "imax", "fault", "size", "t_fault", "fault_s", "seed", "seconds", "sum", "t_off", "forget", "ramp", "pp", "fast"};
static double V[] = {.044, .00762, 16e-6, 0, 0, 0, .15, 1, 60, 749, .003, .1, .36, .05, 0, 150, .25, 1.2, 60, 0, .3, 1e9, 600, 1, 1800, .15, 0, 120, 0, 7, 0};
enum { R, PSI, L, RE, PE, LE, DEAD, KNEE, RISE, TAUH, GAIN, OFF, NOISE, ANG, MODE, EMF, TOL, MID, IMAX, FAULT, SIZE, TF, FS, SEED, SECS, SUM, TOFF, FORGET, RAMP, PPS, FAST };
int main(int n, char **a) { if (n < 3) return 2; for (int i = 3; i < n; ++i) { char *e = strchr(a[i], '='); int k = 0; if (!e) return 2; *e = 0; while (k < (int)(sizeof K / sizeof *K) && strcmp(K[k], a[i])) ++k; if (k == (int)(sizeof K / sizeof *K)) { fprintf(stderr, "winding: unknown key %s\n", a[i]); return 2; } V[k] = atof(e + 1); }
  FILE *f = fopen(a[1], "rb"); if (!f) return 3; const int j = atoi(a[2]); const double dt = 1 / 15000.; S = (uint64_t)V[SEED] * 7919 + 17; double g[3], o[3]; for (int k = 0; k < 3; ++k) g[k] = 1 + V[GAIN] * gs(), o[k] = V[OFF] * gs();
  const double r0 = V[R] * (1 + V[RE]), p0 = V[PSI] * (1 + V[PE]), l0 = V[L] * (1 + V[LE]); dc_cfg d = {.dt = (float)dt, .max_speed = 400, .r = (float)(r0 * V[MID]), .l = (float)l0, .flux = (float)p0, .emf_lim = (float)V[EMF], .r_tol = (float)V[TOL], .sum_lim = (float)(V[SUM] * V[IMAX]), .pp = (int)V[PPS], .jump_n = 10, .emf_n = 30, .sum_n = 10, .three = 1}; dc D; dc_init(&D, &d);
  ln_cfg lc = {.r0 = (float)r0, .psi0 = (float)p0, .l = (float)l0, .dt = (float)dt, .pp = (int)V[PPS], .forget_s = (float)V[FORGET], .r_lo = .8f, .r_hi = 1.6f, .psi_band = .15f, .i_full = (float)V[IMAX]}; ln N; ln_init(&N, &lc);
  float z[6], z1[6]; if (fread(z, 4, 6, f) != 6) return 3; double th = 0, t = 0, ia = 0, ib = 0, notice = -1; int why = 0, serv = 0; double serv_t = -1, top = 0, r_miss = 0, p_miss = 0; float sh = 0;
  while (t < V[SECS] && fread(z1, 4, 6, f) == 6) { const double hot = V[RISE] * (1 - exp(-t / V[TAUH])), slow = V[FAULT] == 3 && t > V[TF] ? V[SIZE] * fmin(1, (t - V[TF]) / V[FS]) : 0, r = V[R] * (1 + .0039 * hot + slow), p = V[PSI] * (1 - .00107 * .6 * hot);
    if (V[MODE] == 1) D.c.r = (float)(r0 * (1 + .0039 * (hot + 3))), D.c.flux = (float)(p0 * (1 - .00107 * .6 * hot)); if (V[MODE] == 2) D.c.r = N.r, D.c.flux = N.psi, D.c.v_dead = N.vd > 0 ? N.vd * .75f : 0;      /* 1: the sensor reads 3 K wrong. .75: a square-wave loss of vd per phase makes 4/3 vd along the current near a crest, so the check gets the phase figure */
    for (int s = 0; s < 15; ++s) { const double q = s / 15., iq = z[2 * j] + q * (z1[2 * j] - z[2 * j]), we = z[2 * j + 1] + q * (z1[2 * j + 1] - z[2 * j + 1]); th += we * dt; if (th > 1e4 * TAU) th -= 1e4 * TAU; if (th < -1e4 * TAU) th += 1e4 * TAU; const double cs = cos(th), sn = sin(th), na = -iq * sn, nb = iq * cs;
      float i[3], v[3]; const double pa[3] = {1, -.5, -.5}, pb[3] = {0, .8660254, -.8660254}, va = r * na + V[L] * (na - ia) / dt - we * p * sn, vb = r * nb + V[L] * (nb - ib) / dt + we * p * cs; ia = na; ib = nb;
      for (int k = 0; k < 3; ++k) { const double x = pa[k] * na + pb[k] * nb; i[k] = (float)(g[k] * x + o[k] * t / V[SECS] + V[NOISE] * gs()); v[k] = (float)(pa[k] * va + pb[k] * vb + V[DEAD] * tanh(x / V[KNEE])); }
      const int on = t > V[TF]; double enc = th / V[PPS]; if (on && V[FAULT] == 1) enc += V[SIZE] / V[PPS]; if (on && V[FAULT] == 2) i[0] = 0; if (on && V[FAULT] == 4) i[0] *= .5f; enc -= TAU * floor(enc / TAU + .5); enc = floor(enc / TAU * 16384) / 16384 * TAU;
      D.c.emf_lim = (float)(V[EMF] + V[FAST] * V[PPS] * fabs(D.w));      /* room that grows with speed. The check itself is unchanged: only its limit is set anew each step */
      dc_step(&D, (float)enc, (float)V[ANG], i, v); if (V[MODE] == 2) ln_step(&N, i, v, (float)(V[PPS] * enc + V[ANG]), (float)V[PPS] * D.w, sh); sh = hypotf(D.ea, D.eb) / D.c.flux / dc_room(&D.c, (float)fabs(iq)); if (D.fault && notice < 0 && !why) { why = D.fault; notice = t; } t += dt; }
    if (sh > top && (V[FAULT] == 0 || t < V[TF])) top = sh; if (V[MODE] == 2 && N.solved && t > 60) { if (fabs(N.r / r - 1) > r_miss) r_miss = fabs(N.r / r - 1); if (fabs(N.psi / p - 1) > p_miss) p_miss = fabs(N.psi / p - 1); } if (N.service && !serv) serv = 1, serv_t = t; memcpy(z, z1, sizeof z); }
  printf("{\"seconds\":%.4g,\"why\":%d,\"at\":%.5f,\"top\":%.4f,\"sum_top\":%.4g,\"sum_lim\":%.4g,\"r_true_end\":%.6g,\"r_learned\":%.6g,\"psi_true_end\":%.6g,\"psi_learned\":%.6g,\"vd\":%.4g,\"r_worst_miss\":%.4g,\"psi_worst_miss\":%.4g,\"service_at\":%.4g}\n", t, why, notice, top, D.top_sum, D.c.sum_lim, V[R] * (1 + .0039 * V[RISE] * (1 - exp(-t / V[TAUH])) + (V[FAULT] == 3 ? V[SIZE] * fmin(1, fmax(0, t - V[TF]) / V[FS]) : 0)), N.r, V[PSI] * (1 - .00107 * .6 * V[RISE] * (1 - exp(-t / V[TAUH]))), N.psi, N.vd, r_miss, p_miss, serv_t); return 0; }
