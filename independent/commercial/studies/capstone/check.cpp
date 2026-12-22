// SPDX-License-Identifier: MIT
// Small doors into arm.hpp and joint.hpp for tests/test_capstone.py. Not used by the study itself.
#include "arm.hpp"
#include "joint.hpp"
#include <fstream>
#include <sstream>
static Links make(int n, const double *p) { Links L; L.n = n; for (int i = 0; i < n; ++i) { L.l[i] = p[4 * i]; L.m[i] = p[4 * i + 1]; L.c[i] = p[4 * i + 2]; L.I[i] = p[4 * i + 3]; } L.tip = p[4 * n]; return L; }
extern "C" {
void accel(int n, const double *p, const double *q, const double *qd, const double *tau, double fx, double fy, double *out) { make(n, p).accel(q, qd, tau, fx, fy, out); }
void inverse(int n, const double *p, const double *q, const double *qd, const double *qdd, double *out) { make(n, p).inverse(q, qd, qdd, out); }
double energy(int n, const double *p, const double *q, const double *qd) { return make(n, p).energy(q, qd); }
// Free swing with no torque, the same half-step rule as arm.cpp. Returns the largest energy change; q and qd are updated.
double swing(int n, const double *p, double *q, double *qd, double dt, long steps) { Links L = make(n, p); double E = L.energy(q, qd), worst = 0, z[MAXN] = {}, a[MAXN], qh[MAXN], vh[MAXN];
  for (long k = 0; k < steps; ++k) { L.accel(q, qd, z, 0, 0, a); for (int i = 0; i < n; ++i) { qh[i] = q[i] + .5 * dt * qd[i]; vh[i] = qd[i] + .5 * dt * a[i]; } L.accel(qh, vh, z, 0, 0, a); for (int i = 0; i < n; ++i) { q[i] += dt * qd[i] + .5 * dt * dt * a[i]; qd[i] += dt * a[i]; } worst = std::max(worst, std::fabs(L.energy(q, qd) - E)); } return worst; }
// Run joint file A for t seconds with a step command, optionally taking turns with joint file B. Returns rotor angle, or NAN with the reason on stderr.
double alone(const char *A, const char *B, double t) { try { auto rd = [](const char *f) { std::ifstream s(f); std::stringstream b; b << s.rdbuf(); return J::parse(b.str()); };
    cap::Joint x, y; x.load(rd(A), 3); const bool two = B && *B; if (two) y.load(rd(B), 4); auto go = [](cap::Joint &z, double pos) { z.P.me.bk_on = false; bm_cmd c{}; z.in.push_back({0, c}); c.mode = BM_CURRENT; c.iq_a = pos; z.in.push_back({.01, c}); }; go(x, 2); if (two) go(y, -3);
    for (long k = 1; k * 1. / 120000 <= t; ++k) { x.until(k / 120000.); if (two) y.until(k / 120000.); } return x.P.th; } catch (const std::exception &e) { std::fprintf(stderr, "%s\n", e.what()); return NAN; } }
}
