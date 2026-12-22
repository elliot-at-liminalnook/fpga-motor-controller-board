// SPDX-License-Identifier: MIT
// Planar chain of n links in a vertical plane, exact coupled rigid-body dynamics.
// q[i] is the angle of joint i relative to the link before it. Angle 0 is horizontal, y is up.
// Rotor inertia sits on the motor side of each gear (bench/plant.hpp). The gyroscopic term from a rotor being
// carried by a moving link is left out, as in Spong's flexible-joint model; it is of order 1/ratio.
#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>
constexpr int MAXN = 4;
struct Links {
#ifdef JOINTS
  static constexpr int n = JOINTS;      // changed from the snapshot, for count.cpp only
#else
  int n = 0;
#endif
  double l[MAXN] = {}, m[MAXN] = {}, c[MAXN] = {}, I[MAXN] = {}, tip = 0, g = 9.81;   // tip: point mass at the end
  struct Pose { double jx[MAXN + 1], jy[MAXN + 1], cx[MAXN], cy[MAXN], a[MAXN]; };                // joints (last = tip), centres of mass, absolute angles
  Pose pose(const double *q) const { Pose p; double s = 0; p.jx[0] = p.jy[0] = 0;
    for (int i = 0; i < n; ++i) { s += q[i]; p.a[i] = s; double C = std::cos(s), S = std::sin(s); p.cx[i] = p.jx[i] + c[i] * C; p.cy[i] = p.jy[i] + c[i] * S; p.jx[i + 1] = p.jx[i] + l[i] * C; p.jy[i + 1] = p.jy[i] + l[i] * S; } return p; }
  // M(q) qdd + h(q, qd) = joint torque + (tip Jacobian)' * tip force
  void terms(const double *q, const double *qd, double M[MAXN][MAXN], double *h) const {
    Pose p = pose(q); for (int i = 0; i < n; ++i) { h[i] = 0; for (int j = 0; j < n; ++j) M[i][j] = 0; }
    double ax = 0, ay = 0, w = 0;                                            // acceleration of joint i when qdd = 0
    auto body = [&](int k, double x, double y, double ma, double in, double bx, double by) {
      for (int i = 0; i <= k; ++i) { double ux = -(y - p.jy[i]), uy = x - p.jx[i]; h[i] += ma * (ux * bx + uy * (by + g));
        for (int j = 0; j <= k; ++j) M[i][j] += ma * (ux * -(y - p.jy[j]) + uy * (x - p.jx[j])) + in; } };
    for (int k = 0; k < n; ++k) { w += qd[k]; double C = std::cos(p.a[k]), S = std::sin(p.a[k]), r = w * w;
      body(k, p.cx[k], p.cy[k], m[k], I[k], ax - r * c[k] * C, ay - r * c[k] * S); ax -= r * l[k] * C; ay -= r * l[k] * S; }
    if (tip > 0) body(n - 1, p.jx[n], p.jy[n], tip, 0, ax, ay); }
  void jac(const double *q, double J[2][MAXN]) const { Pose p = pose(q); for (int i = 0; i < n; ++i) { J[0][i] = -(p.jy[n] - p.jy[i]); J[1][i] = p.jx[n] - p.jx[i]; } }
  void solve(double M[MAXN][MAXN], double *b) const {                         // Cholesky, in place
    for (int j = 0; j < n; ++j) { double d = M[j][j]; for (int k = 0; k < j; ++k) d -= M[j][k] * M[j][k]; if (!(d > 0)) throw std::runtime_error("mass matrix"); M[j][j] = std::sqrt(d);
      for (int i = j + 1; i < n; ++i) { double s = M[i][j]; for (int k = 0; k < j; ++k) s -= M[i][k] * M[j][k]; M[i][j] = s / M[j][j]; } }
    for (int i = 0; i < n; ++i) { for (int k = 0; k < i; ++k) b[i] -= M[i][k] * b[k]; b[i] /= M[i][i]; }
    for (int i = n - 1; i >= 0; --i) { for (int k = i + 1; k < n; ++k) b[i] -= M[k][i] * b[k]; b[i] /= M[i][i]; } }
  void accel(const double *q, const double *qd, const double *tau, double Fx, double Fy, double *qdd) const {
    double M[MAXN][MAXN], h[MAXN], J[2][MAXN]; terms(q, qd, M, h); jac(q, J); for (int i = 0; i < n; ++i) qdd[i] = tau[i] + J[0][i] * Fx + J[1][i] * Fy - h[i]; solve(M, qdd); }
  void inverse(const double *q, const double *qd, const double *qdd, double *tau) const {
    double M[MAXN][MAXN], h[MAXN]; terms(q, qd, M, h); for (int i = 0; i < n; ++i) { tau[i] = h[i]; for (int j = 0; j < n; ++j) tau[i] += M[i][j] * qdd[j]; } }
  double energy(const double *q, const double *qd) const { Pose p = pose(q); double E = 0, vx = 0, vy = 0, w = 0;
    for (int k = 0; k < n; ++k) { w += qd[k]; double C = std::cos(p.a[k]), S = std::sin(p.a[k]), ux = vx - w * c[k] * S, uy = vy + w * c[k] * C;
      E += .5 * m[k] * (ux * ux + uy * uy) + .5 * I[k] * w * w + m[k] * g * p.cy[k]; vx -= w * l[k] * S; vy += w * l[k] * C; }
    return E + .5 * tip * (vx * vx + vy * vy) + tip * g * p.jy[n]; }
  // Three links with the last one held at absolute angle phi. up: elbow above the line from shoulder to wrist.
  bool ik(double x, double y, double phi, bool up, double *q) const { if (n != 3) return false; double u = x - l[2] * std::cos(phi), v = y - l[2] * std::sin(phi), r2 = u * u + v * v, k = (r2 - l[0] * l[0] - l[1] * l[1]) / (2 * l[0] * l[1]);
    if (std::fabs(k) >= 1) return false; q[1] = up ? -std::acos(k) : std::acos(k); q[0] = std::atan2(v, u) - std::atan2(l[1] * std::sin(q[1]), l[0] + l[1] * std::cos(q[1])); q[2] = phi - q[0] - q[1]; return true; }
};
struct Wall { bool on = false; double x = 0, k = 25000, c = 18, t0 = 0;       // vertical, frictionless, one-sided; stops motion towards +x
  double force(double t, double px, double vx) const { if (!on || t < t0 || px <= x) return 0; return std::max(0., k * (px - x) + c * vx); } };
