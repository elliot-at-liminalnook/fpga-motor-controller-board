// SPDX-License-Identifier: MIT
// Keeps a two-legged robot standing on both feet. It sees ONLY what a real robot would: the last answer of each joint drive, and a
// body sensor (rate gyro and accelerometer) on the trunk. It is never given the simulator's true position, tilt or contact forces.
//
// The robot is treated as one weight on a leg of length h. Four steps, once per message cycle:
//   1 tilt     up vector u in trunk axes:  du/dt = -gyro x u + (accel/|accel| - u) / tau     (gyro for speed, accelerometer for the long run;
//              gyro is first freed of its zero offset: the average of the still second before balance comes on, then slowly corrected, db/dt = kb u x (accel/|accel| - u).
//              Without that a warm sensor's drift beats the accelerometer and the robot leans over within a minute (found the hard way).
//              tau grows when the disagreement jumps by more than `gate` from its average over the last `slow` seconds, because a shove also moves the accelerometer.
//              A lasting disagreement keeps full weight: judged by its size alone, a wrong gyro zero above gate / (2 tau) runs away and the robot leans over.
//   2 where    c, v: weight centre and its speed over the feet, from joint angles and speeds, u and the gyro. The trunk's own speed adds up the
//              accelerometer and is pulled, with corner vf, to the speed that keeps both feet still.   xi = c + v / w0,  w0 = sqrt(g / h)
//              xi is the "capture point": the spot where the push of the floor must act for the robot to come to rest above it.
//   3 floor    wanted push point  p* = xi + k (xi - xi0) + s,  ds/dt = ki (xi - xi0)  (s leans into a steady push and hides small sensor offsets), cut to p inside the feet and inside what the ankles can hold.
//              What was cut off, p* - p, is made up by swinging the trunk: moment M = kh m g (p* - p) - Kt tilt - Kd rate, limited.
//              floor force: Fx = (m g (cx - px) - My) / h,  Fy = (m g (cy - py) + Mx) / h,  Fz = m g
//   4 joints   share the force between the feet by p, then each leg joint gets the torque that balances force and weight below it (statics).
//              The drives also hold a soft share of their own stiffness around the starting pose; that pose leans sideways with xi0.
// Limits: both feet stay where they are (no step), level floor, level heading, slow legs. Joint torque is asked for, not measured.
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
namespace bal {
struct V { double x = 0, y = 0, z = 0; };
inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V operator*(double s, V a) { return {s * a.x, s * a.y, s * a.z}; }
inline double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline V unit(V a) { return (1 / std::sqrt(dot(a, a))) * a; }
struct M { V x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}; };                          // three columns
inline V operator*(const M &m, V v) { return v.x * m.x + v.y * m.y + v.z * m.z; }
inline M operator*(const M &a, const M &b) { return {a * b.x, a * b.y, a * b.z}; }
inline V turn(V a, double s, double c, V v) { return c * v + s * cross(a, v) + ((1 - c) * dot(a, v)) * a; }
constexpr double G = 9.81;

struct Part { int up = -1, iq = -1; M R; V at, axis; double m = 0; V c; };   // parent, joint number, fixed offset, joint axis, mass, its centre
struct Sense { std::vector<double> q, qd; V gyro, acc; };                    // drives' last answers (rad, rad/s at the joint), body sensor in trunk axes (rad/s, m/s2)
struct Ask { double q, qd, ff, ks, kd; };                                    // to a drive: target, speed, extra torque (N.m at the joint), share of its stiffness and damping
struct Gains { double on, tau_u, k, kh, Kt, Kd, Mmax, lean, ks, kd, ks_ank, kd_ank, pmax, edge, x0, y0, tmax, rest0, rest1, blend, kb, slow, vf, gate, ki; };

struct Balance {
  std::vector<Part> P; int foot[2] = {-1, -1}; double fx0 = 0, fx1 = 0, fy = 0, sole = 0; Gains g{}; double dt = .002; std::vector<double> qref; std::vector<bool> leg, ankle; std::vector<double> roll;
  // memory
  V u{0, 0, 1}, sa, sg, bias, usual; int still = 0; double t = 0, w = 0; V vb; M W; double sum[2] = {0, 0}; bool hold = false; std::vector<double> qhold;
  // last results, for the record
  V c, v, up; double xi[2] = {0, 0}, pc[2] = {0, 0}, Mx = 0, My = 0, mass = 0, h = 0;
  std::vector<M> R; std::vector<V> o, a, om, vo;

  void estimate(const Sense &s) {
    if (t < g.rest1) { if (t >= g.rest0) { sa = sa + s.acc; sg = sg + s.gyro; bias = (1. / ++still) * sg; } u = unit(t >= g.rest0 ? sa : s.acc); return; }          // standing still: the accelerometer alone, and the gyro's zero
    const V r = s.gyro - bias, m = unit(s.acc), e = m - u, jolt = e - usual; const double trust = 1 / (1 + dot(jolt, jolt) / (g.gate * g.gate)); usual = usual + (dt / g.slow) * jolt; bias = bias + dt * g.kb * trust * cross(u, e); u = unit(u - dt * cross(r, u) + (dt / g.tau_u * trust) * e); }

  void kinematics(const Sense &s) {                                         // trunk axes turned level; origin at the trunk
    const V z = u, x = unit(V{1, 0, 0} - z.x * z), y = cross(z, x); W = {{x.x, y.x, z.x}, {x.y, y.y, z.y}, {x.z, y.z, z.z}}; const size_t n = P.size(); R.resize(n); o.resize(n); a.resize(n); om.resize(n); vo.resize(n); mass = 0; c = v = {};
    for (size_t i = 0; i < n; ++i) { const Part &l = P[i];
      if (l.up < 0) { R[i] = W; o[i] = {}; om[i] = t < g.rest1 ? V{} : W * (s.gyro - bias); vo[i] = {}; }
      else { const M J = R[l.up] * l.R; const V d = R[l.up] * l.at; const double q = s.q[l.iq], S = std::sin(q), C = std::cos(q); a[i] = J * l.axis; R[i] = {turn(a[i], S, C, J.x), turn(a[i], S, C, J.y), turn(a[i], S, C, J.z)}; o[i] = o[l.up] + d; vo[i] = vo[l.up] + cross(om[l.up], d); om[i] = om[l.up] + s.qd[l.iq] * a[i]; }
      const V k = R[i] * l.c; mass += l.m; c = c + l.m * (o[i] + k); v = v + l.m * (vo[i] + cross(om[i], k)); }
    c = (1 / mass) * c; v = (1 / mass) * v; }

  void step(const Sense &s, std::vector<Ask> &out) {
    estimate(s); const size_t nj = s.q.size(); out.resize(nj); for (size_t j = 0; j < nj; ++j) out[j] = {qref[j], 0, 0, 1, 1};
    if (hold) { for (size_t j = 0; j < nj; ++j) out[j].q = qhold[j]; t += dt; return; }
    if (!g.on || t < g.rest1) { t += dt; return; }                            // stiff joints only
    kinematics(s); w = std::min(1., w + dt / g.blend); const double mg = mass * G; V sl[2], vs; for (int f = 0; f < 2; ++f) { const V k = R[foot[f]] * V{0, 0, sole}; sl[f] = o[foot[f]] + k; vs = vs + .5 * (vo[foot[f]] + cross(om[foot[f]], k)); }
    const V mid = .5 * (sl[0] + sl[1]); c = c - mid; h = c.z; const double w0 = std::sqrt(G / h), fa = std::min(1., 6.2832 * g.vf * dt);
    // Trunk speed: add up the accelerometer, pulled to "the feet stand still" with corner vf. It notices a shove at once, where joint speeds alone are noisy or late.
    const V f = W * s.acc, kin = -1 * vs; vb = w > dt / g.blend * 1.5 ? vb + dt * (f - V{0, 0, G}) : kin; vb = vb + fa * (kin - vb); v = v + vb; xi[0] = c.x + v.x / w0; xi[1] = c.y + v.y / w0;
    const double wide = .5 * std::fabs(sl[0].y - sl[1].y); double ps[2] = {xi[0] + g.k * (xi[0] - g.x0) + sum[0], xi[1] + g.k * (xi[1] - g.y0) + sum[1]};
    pc[0] = std::clamp(ps[0], std::max(fx0 + g.edge, -g.pmax), std::min(fx1 - g.edge, g.pmax)); pc[1] = std::clamp(ps[1], -(wide + fy - g.edge), wide + fy - g.edge);
    { const double e[2] = {xi[0] - g.x0, xi[1] - g.y0}; for (int i = 0; i < 2; ++i) if (ps[i] == pc[i] || e[i] * sum[i] < 0) sum[i] = std::clamp(sum[i] + dt * g.ki * e[i], -.08, .08); }      // does not wind up while the push point is at its limit
    const double tx = std::asin(std::clamp(u.y, -1., 1.)), ty = std::asin(std::clamp(-u.x, -1., 1.)); const V r = om[0]; up = {tx, ty, 0};           // roll and pitch of the trunk
    auto swing = [&](double e, double th) { double m = g.kh * mg * e; if (m * th > 0) m *= std::max(0., 1 - std::fabs(th) / g.lean); return m; };        // trunk moment may not push the trunk past `lean`
    My = std::clamp(swing(ps[0] - pc[0], ty) - g.Kt * ty - g.Kd * r.y, -g.Mmax, g.Mmax); Mx = std::clamp(-swing(ps[1] - pc[1], -tx) - g.Kt * tx - g.Kd * r.x, -g.Mmax, g.Mmax);
    const V F{(mg * (c.x - pc[0]) - My) / h, (mg * (c.y - pc[1]) + Mx) / h, mg}; const double al = std::clamp((pc[1] + wide) / (2 * wide), 0., 1.), rest = pc[1] - (2 * al - 1) * wide, share[2] = {al, 1 - al};
    // Sideways force: half each, so both hips help, but never more than half of what a foot carries (it would slide)
    const double cap[2] = {.5 * share[0] * F.z, .5 * share[1] * F.z}, side = std::clamp(std::clamp(.5 * F.y, F.y - cap[1], F.y + cap[1]), -cap[0], cap[0]);
    std::vector<double> tau(nj, 0.);
    for (int f = 0; f < 2; ++f) { const V p{mid.x + pc[0], sl[f].y + rest, sl[f].z}, Ff{share[f] * F.x, f ? F.y - side : side, share[f] * F.z}; V fm{}, fc{};      // walk up from the foot, collecting weight below each joint
      for (int i = foot[f]; P[i].up >= 0; i = P[i].up) { fc = fc + P[i].m * (o[i] + R[i] * P[i].c); fm.z += P[i].m; const V up_ = cross(p - o[i], Ff), wt = cross(fc - fm.z * o[i], V{0, 0, -G}); tau[P[i].iq] = -dot(a[i], up_ + wt); } }
    for (size_t j = 0; j < nj; ++j) if (leg[j]) { const double ks = ankle[j] ? g.ks_ank : g.ks, kd = ankle[j] ? g.kd_ank : g.kd; out[j] = {qref[j] + roll[j] * std::asin(std::clamp(g.y0 / h, -.5, .5)), 0, w * std::clamp(tau[j], -g.tmax, g.tmax), 1 + w * (ks - 1), 1 + w * (kd - 1)}; }
    t += dt; }
  void freeze(const Sense &s) { hold = true; qhold = s.q; }
};
} // namespace bal
