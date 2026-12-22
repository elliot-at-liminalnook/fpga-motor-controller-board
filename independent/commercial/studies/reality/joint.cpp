// SPDX-License-Identifier: MIT
// Runs the open environment's own gear and friction code (openstack/twin/joint.hpp, Short::mech, unchanged) on recorded signals.
// Only the motor torque is replaced: kt x recorded current, since the winding and drive of a stranger's robot are unknown.
#include "../../openstack/twin/joint.hpp"
#include <cstring>
// p: N, k (output N.m per A), current zero A, f0 N.m, f1, drag N.m.s/rad, reflected inertia kg.m2, spring N.m/rad, spring damping, lead (samples)
extern "C" int rl_forward(long n, double dt, int sub, const double *p, const double *i, const double *q, double *T, double *twist) {
  tw::Short s; const double N = p[0]; s.N = N; s.f0 = p[3]; s.f1 = p[4]; s.fm.b = p[5] / (N * N); s.Jm = p[6] / (N * N); s.K = p[7]; s.D = p[8]; s.fm.fc = s.fm.fs = 0;
  auto cur = [&](double x) { x = std::min(std::max(x + p[9], 0.), n - 1.); const long a = std::min((long)x, n - 2); return i[a] + (x - a) * (i[a + 1] - i[a]) - p[2]; };
  const double h = dt / sub; s.th = N * (q[0] + p[1] * cur(0) / p[7]); T[0] = p[1] * cur(0); twist[0] = T[0] / p[7];
  for (long a = 0; a + 1 < n; ++a) { const double v = (q[a + 1] - q[a]) / dt; s.sg = 0;
    for (int k = 0; k < sub; ++k) { const double x = (k + .5) / sub; s.Tstep = p[1] / N * cur(a + x); s.mech(h, q[a] + x * (q[a + 1] - q[a]), v); if (!(std::fabs(s.w) < 1e6)) return 1; }
    T[a + 1] = s.gear; twist[a + 1] = s.th / N - q[a + 1]; }
  return 0; }
// Drive current a joint needs to make a known motion against a known load, same friction law. load: torque the link needs, N.m.
// p: k, zero A, f0, f1, drag, reflected inertia
extern "C" void rl_need(long n, double dt, int sub, double N, const double *p, const double *v, const double *a, const double *load, double *i) {
  tw::FricP f; f.b = p[4] / (N * N); const double J = std::max(1e-9, p[5] / (N * N));
  for (long k = 0; k < n; ++k) { double m = 0; for (int s = 0; s < sub; ++s) m += f.step(N * v[k], dt / sub, (p[2] + p[3] * std::fabs(load[k])) / N, J); i[k] = (load[k] + p[5] * a[k] + N * m / sub) / p[0] + p[1]; } }
// Two-lump heating, same equations as Short::cool_down with one lump for winding and one for case. p: W per A2, W idle, Rwc, Cw, Rca, Cc, room C
extern "C" void rl_heat(long n, double dt, const double *p, const double *i2, double tw, double tc, double *Tc) {
  for (long k = 0; k < n; ++k) { const double x = (tw - tc) / p[2]; tw += dt * (p[0] * i2[k] - x) / p[3]; tc += dt * (x + p[1] - (tc - p[6]) / p[4]) / p[5]; Tc[k] = tc; } }
