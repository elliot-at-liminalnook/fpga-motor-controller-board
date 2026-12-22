// SPDX-License-Identifier: MIT
// A plain stepping controller: shift the weight, lift a foot, place it, repeat. It sees ONLY each joint drive's last answer (angle, speed) and a
// rate gyro and accelerometer on the trunk. It never gets the simulator's position, tilt, contact forces or fault list.
// The tilt filter, the "walk up from the foot" kinematics and the statics are copied from openstack/balance/controller.hpp as it stood at
// sha256 COPIED_FROM (see __init__.py); everything about steps is new.
//
// Every message cycle:
//   1 tilt      gyro for speed, accelerometer for the long run; the gyro's zero comes from standing still at the start.
//   2 where     weight centre c and its speed v from joint angles, measured from the foot (or feet) the PLAN says is carrying. A loaded gear twists, so each
//               motor angle is first corrected by (expected torque / drawing stiffness) + half the drawing's play.  xi = c + v / w0 is the capture point.
//   3 floor     push point p = p_plan + (1 + k) (xi - xi_plan) + slow sum, cut to the sole of the carrying foot, or to the line between the feet while both carry.
//   4 joints    each leg joint gets the torque that balances floor force and weight below it. The drive adds a soft pull to the planned angle; the swinging leg gets a stiff
//               one, aimed so that the foot goes to its planned place seen from the carrying foot, whatever the trunk is doing.
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
namespace wk {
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
inline V back(const M &m, V v) { return {dot(m.x, v), dot(m.y, v), dot(m.z, v)}; }
constexpr double G = 9.81;

struct Part { int up = -1, iq = -1; M R; V at, axis; double m = 0; V c; };
struct Sense { std::vector<double> q, qd; std::vector<char> fresh; V gyro, acc; };   // fresh: this drive answered in the last cycle
struct Ask { double q, qd, ff, ks, kd; };
struct Gains { double rest0, rest1, tau_u, kb, slow, gate, vf, k, ki, kis, Kt, Kd, Mmax, lean, ks, kd, ks_ank, kd_ank, ksw, kdw, edge, twist, aim, soft, place, vlp, Kz, Dz, measure; };
// one row of the plan: 24 angles, 24 speeds, weight centre x y z, its speed x y, push point x y, load share of the left foot, how far the share may move, then per foot x y z and its speed
constexpr int NQ = 24, ROW = 2 * NQ + 9 + 12;

struct Walk {
  std::vector<Part> P; int foot[2] = {-1, -1}; double sole = 0, mid = 0, hx = 0, hy = 0; Gains g{}; double dt = .004; std::vector<double> plan; double pdt = .002; size_t rows = 0;
  std::vector<double> K, lash, tmax;                                        // drawing values: gear stiffness, play; torque limit asked of the drive
  // memory
  V u{0, 0, 1}, sa, sg, bias, usual; int still = 0; double t = 0, s = 0, rate = 1, sgoal = 1e9; V oc, ov; bool first = true; double sum[2] = {0, 0}, shift[2][2] = {}; M W; std::vector<double> tau, slow, qe; std::vector<int> miss; int gone = -1; double noticed = -1; int rule = 0; bool frozen = false, up_[2] = {false, false}; std::vector<double> held; double on_ = 0;                // on_: 0 stiff joints only, 1 balancing
  std::vector<double> marks;                                                // plan times at which both feet carry half
  // last results, for the record
  V c, v; double xi[2] = {0, 0}, e[2] = {0, 0}, pc[2] = {0, 0}, ps[2] = {0, 0}, al = .5, tx = 0, ty = 0, h = 0, mass = 0, Mx = 0, My = 0;
  std::vector<M> R; std::vector<V> o, a, om, vo; std::vector<double> r;

  void estimate(const Sense &x) {
    if (t < g.rest1) { if (t >= g.rest0) { sa = sa + x.acc; sg = sg + x.gyro; bias = (1. / ++still) * sg; } u = t >= g.rest0 ? unit(sa) : V{0, 0, 1}; return; }
    const V w = x.gyro - bias, m = unit(x.acc), d = m - u, jolt = d - usual; const double trust = 1 / (1 + dot(jolt, jolt) / (g.gate * g.gate)); usual = usual + (dt / g.slow) * jolt; bias = bias + dt * g.kb * trust * cross(u, d); u = unit(u - dt * cross(w, u) + (dt / g.tau_u * trust) * d); }

  void kinematics(const Sense &x) {
    const V z = u, xx = unit(V{1, 0, 0} - z.x * z), y = cross(z, xx); W = {{xx.x, y.x, z.x}, {xx.y, y.y, z.y}, {xx.z, y.z, z.z}}; const size_t n = P.size(); R.resize(n); o.resize(n); a.resize(n); om.resize(n); vo.resize(n); mass = 0; c = v = {};
    for (size_t i = 0; i < n; ++i) { const Part &l = P[i];
      if (l.up < 0) { R[i] = W; o[i] = {}; om[i] = t < g.rest1 ? V{} : W * (x.gyro - bias); vo[i] = {}; }
      else { const M J = R[l.up] * l.R; const V d = R[l.up] * l.at; const double q = qe[l.iq], S = std::sin(q), C = std::cos(q); a[i] = J * l.axis; R[i] = {turn(a[i], S, C, J.x), turn(a[i], S, C, J.y), turn(a[i], S, C, J.z)}; o[i] = o[l.up] + d; vo[i] = vo[l.up] + cross(om[l.up], d); om[i] = om[l.up] + x.qd[l.iq] * a[i]; }
      const V k = R[i] * l.c; mass += l.m; c = c + l.m * (o[i] + k); v = v + l.m * (vo[i] + cross(om[i], k)); }
    c = (1 / mass) * c; v = (1 / mass) * v; }

  void lookup(double x) { r.resize(ROW); x = std::clamp(x, 0., (rows - 1) * pdt); const size_t k = std::min((size_t)(x / pdt), rows - 2); const double f = x / pdt - k; for (int i = 0; i < ROW; ++i) r[i] = (1 - f) * plan[k * ROW + i] + f * plan[(k + 1) * ROW + i]; }

  // Six joint angles that put the ankle at `f` (level axes, from the trunk's origin) with the sole flat, for a trunk leaning by W. Legs: thigh and shin 0.35 m each.
  void leg(int side, V f, double *q) const { const double y0 = side ? -.09 : .09; const V d = back(W, f) - V{0, y0, -.05}; const double L = std::hypot(d.y, d.z), D = std::min(.6995, std::hypot(d.x, L)), roll = std::atan2(d.y, -d.z), kn = 2 * std::acos(D / .7), th = std::atan2(-d.x, L) - kn / 2; q[0] = 0; q[1] = roll; q[2] = th; q[3] = kn; q[4] = -(th + kn) - ty; q[5] = -roll - tx; }

  double relax(double q, double z) const { return q - z; }
  double wound(int j, const std::vector<double> &by) const { return g.twist * (by[j] / K[j] + .5 * lash[j] * std::clamp(by[j] / 2., -1., 1.)); }     // how far the motor is ahead of the joint, from the expected torque and the drawing

  void step(const Sense &x, std::vector<Ask> &out) {
    const size_t nj = NQ; out.resize(nj); if (tau.empty()) { tau.assign(nj, 0.); slow.assign(nj, 0.); qe.assign(nj, 0.); miss.assign(nj, 0); }
    estimate(x); for (size_t j = 0; j < nj; ++j) { qe[j] = x.q[j] - (sensed_after_gear ? 0. : wound((int)j, slow)); miss[j] = x.fresh[j] ? 0 : miss[j] + 1; if (t > .1 && miss[j] >= 4 && gone < 0) { gone = (int)j; noticed = t; notice(x); } }
    if (frozen) { for (size_t j = 0; j < nj; ++j) out[j] = {held[j], 0, tau[j], 1, 1}; t += dt; return; }
    kinematics(x);
    if (t >= g.rest1) { if (sgoal < 1e8 && (sgoal - s) * rate <= 0) rate = 0; s += dt * rate; }
    on_ = t >= g.rest1 ? std::min(1., on_ + dt / .3) : 0.; lookup(s); const double *ref = r.data() + 2 * NQ; const double mg = mass * G, wl = ref[7], band = ref[8]; V sl[2], vs[2]; for (int f = 0; f < 2; ++f) { const V k = R[foot[f]] * V{0, 0, sole}; sl[f] = o[foot[f]] + k; vs[f] = vo[foot[f]] + cross(om[foot[f]], k); }
    const double w[2] = {wl, 1 - wl}; const double *fr[2] = {ref + 9, ref + 15}; h = -(w[0] * sl[0].z + w[1] * sl[1].z) + c.z; const double w0 = std::sqrt(G / h), fa = std::min(1., 6.2832 * g.vf * dt);
    V cw{}, kin{}, base{};
    // A foot never lands exactly where the plan put it. At the moment it starts to carry, measure where it is from the other foot, with the joint angles, and use that from then on
    for (int k = 0; k < 2; ++k) { const int m = 1 - k; if (w[k] > 0 && up_[k]) { const double at[2] = {fr[m][0] + shift[m][0] + sl[k].x - sl[m].x, fr[m][1] + shift[m][1] + sl[k].y - sl[m].y}; if (g.measure > 0) for (int i = 0; i < 2; ++i) shift[k][i] = std::clamp(at[i] - fr[k][i], -.25, .25); } up_[k] = w[k] <= 0; }
    for (int f = 0; f < 2; ++f) { base = base + w[f] * (V{fr[f][0] + shift[f][0], fr[f][1] + shift[f][1], 0} - V{sl[f].x, sl[f].y, sl[f].z}); kin = kin - w[f] * vs[f]; } cw = c + base; h = cw.z;      // base: where the trunk is, seen from the carrying feet
    // Weight centre and speed: the accelerometer says how the speed changes, the joint angles pull position and speed back with corner vf. Joint SPEEDS are not used: a gear that crosses its play looks like 0.4 m/s.
    c = cw; const V acc = W * x.acc - V{0, 0, G}; (void)fa; (void)kin; const double wo = 6.2832 * g.vf; if (first || on_ <= 0) { oc = c; ov = {}; first = false; } else { const V d = c - oc; oc = oc + dt * (ov + (1.4 * wo) * d); ov = ov + dt * (acc + (wo * wo) * d); } c = oc; v = ov; xi[0] = c.x + v.x / w0; xi[1] = c.y + v.y / w0;
    const double off[2] = {w[0] * shift[0][0] + w[1] * shift[1][0], w[0] * shift[0][1] + w[1] * shift[1][1]}; e[0] = xi[0] - (ref[0] + ref[3] * rate / w0) - off[0]; e[1] = xi[1] - (ref[1] + ref[4] * rate / w0) - off[1]; for (int i = 0; i < 2; ++i) { e[i] *= on_; ps[i] = ref[5 + i] + off[i] + (1 + g.k) * e[i] + sum[i]; }
    // Foot placement: if the capture point is off by e while a foot is in the air, put that foot `place` times as far aside. Fixed for the last 12 mm of the way down. The plan then carries on from there.
    if (g.place > 0 && rate > 0 && on_ >= 1) for (int k = 0; k < 2; ++k) if (w[k] <= 0 && fr[k][2] > 0 && !(fr[k][5] < 0 && fr[k][2] < .012)) for (int i = 0; i < 2; ++i) { const int m = 1 - k; const double out_ = k ? -1 : 1, hi = i == 0 ? .08 : out_ > 0 ? .07 : .035, lo = i == 0 ? -.08 : out_ > 0 ? -.035 : -.07; const double go = shift[m][i] + std::clamp(g.place * e[i], lo, hi) - shift[k][i]; shift[k][i] += std::clamp(go, -.6 * dt, .6 * dt); }
    // where the floor can push: along the line between the feet as far as the plan allows, plus a part inside the sole
    const V foot_[2] = {{fr[0][0] + shift[0][0] + mid, fr[0][1] + shift[0][1], 0}, {fr[1][0] + shift[1][0] + mid, fr[1][1] + shift[1][1], 0}}; const V ln = foot_[0] - foot_[1]; const double L2 = std::max(1e-6, dot(ln, ln)); al = std::clamp(((ps[0] - foot_[1].x) * ln.x + (ps[1] - foot_[1].y) * ln.y) / L2, std::max(0., wl - band), std::min(1., wl + band));
    const double on[2] = {foot_[1].x + al * ln.x, foot_[1].y + al * ln.y}, lim[2] = {hx - g.edge, hy - g.edge}; double in[2]; for (int i = 0; i < 2; ++i) { in[i] = std::clamp(ps[i] - on[i], -lim[i], lim[i]); pc[i] = on[i] + in[i]; if (t >= g.rest1 && (std::fabs(ps[i] - pc[i]) < 1e-9 || e[i] * sum[i] < 0)) sum[i] = std::clamp(sum[i] + dt * g.ki * e[i], -g.kis, g.kis); }
    tx = std::asin(std::clamp(u.y, -1., 1.)); ty = std::asin(std::clamp(-u.x, -1., 1.)); const V rt = om[0];
    auto swing = [&](double d, double th) { double m = mg * d; if (m * th > 0) m *= std::max(0., 1 - std::fabs(th) / g.lean); return m; };
    My = std::clamp(swing(ps[0] - pc[0], ty) - g.Kt * ty - g.Kd * rt.y, -g.Mmax, g.Mmax); Mx = std::clamp(-swing(ps[1] - pc[1], -tx) - g.Kt * tx - g.Kd * rt.x, -g.Mmax, g.Mmax);
    My *= on_; Mx *= on_; if (on_ <= 0) c.x = pc[0], c.y = pc[1]; const V F{(mg * (c.x - pc[0]) - My) / h, (mg * (c.y - pc[1]) + Mx) / h, mg + on_ * std::clamp(g.Kz * (ref[2] - h) - g.Dz * v.z, -.4 * mg, .4 * mg)}; const double sh[2] = {al, 1 - al};
    const double cap[2] = {.5 * sh[0] * F.z, .5 * sh[1] * F.z}, side = std::clamp(std::clamp(sh[0] * F.y, F.y - cap[1], F.y + cap[1]), -cap[0], cap[0]);
    for (size_t j = 0; j < nj; ++j) out[j] = {r[j], rate * r[NQ + j], 0, 1, 1};
    for (int k = 0; k < 2; ++k) {
      const V at{sl[k].x + mid + in[0], sl[k].y + in[1], sl[k].z}, Ff{sh[k] * F.x, k ? F.y - side : side, sh[k] * F.z}; V fm{}, fc{};
      for (int i = foot[k]; P[i].up >= 0; i = P[i].up) { fc = fc + P[i].m * (o[i] + R[i] * P[i].c); fm.z += P[i].m; const V up_ = cross(at - o[i], Ff), wt = cross(fc - fm.z * o[i], V{0, 0, -G}); const int j = P[i].iq; tau[j] = std::clamp(-dot(a[i], up_ + wt), -tmax[j], tmax[j]); }
      const double b = on_ * std::max(std::clamp(w[k] / .1, 0., 1.), 1 - std::clamp(fr[k][2] / g.soft, 0., 1.));                    // 0 swinging, 1 carrying
      if (g.aim > 0 && w[k] < 1 && on_ > 0) { const V tr = V{fr[k][0] + shift[k][0], fr[k][1] + shift[k][1], fr[k][2]} - V{base.x, base.y, base.z}; double q[6]; leg(k, {tr.x, tr.y, tr.z - sole}, q); for (int i = 0; i < 6; ++i) { double &z = out[6 * k + i].q; z += g.aim * on_ * (1 - b) * std::clamp(q[i] - z, -.25, .25); } }
      for (int i = 0; i < 6; ++i) { const int j = 6 * k + i; const bool ank = i >= 4; out[j].ks = g.ksw + b * ((ank ? g.ks_ank : g.ks) - g.ksw); out[j].kd = g.kdw + b * ((ank ? g.kd_ank : g.kd) - g.kdw); }
    }
    for (size_t j = 12; j < nj; ++j) out[j].ff = 0;
    for (size_t j = 0; j < 12; ++j) { out[j].ff = tau[j]; }
    for (size_t j = 0; j < nj; ++j) out[j].q += wound((int)j, tau);
    for (size_t j = 0; j < 12; ++j) slow[j] += std::min(1., 6.2832 * g.vlp * dt) * (tau[j] - slow[j]);      // slowly: a torque that moved the angle it was worked out from would chase itself
    t += dt; }
  bool sensed_after_gear = false;

  // What to do when one drive has stopped answering for 4 cycles. 0 carry on. 1 hold every joint where it is, stiffly. 2 undo or finish the step, whichever is nearer, then stand with both feet loaded.
  // 3 always finish the step, then stand.  4 always undo it.
  void notice(const Sense &x) { if (rule == 0) return; if (rule == 1) { frozen = true; held = x.q; return; }
    if (t < g.rest1) return; double lo = 0, hi = (rows - 1) * pdt; for (double m : marks) { if (m <= s) lo = std::max(lo, m); else hi = std::min(hi, m); }
    const bool undo = rule == 4 || (rule == 2 && s - lo < hi - s); sgoal = undo ? lo : hi; rate = undo ? -1 : 1; }
};
} // namespace wk
