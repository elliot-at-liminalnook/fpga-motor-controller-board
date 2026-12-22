// SPDX-License-Identifier: MIT
// Physical plant: switched bridge + PM motor + bus + heat + mechanics.
// Nothing here is visible to a controller. See README.md for the equations,
// the sign conventions and the list of effects left out.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <vector>
namespace bm {
constexpr double PI = 3.14159265358979323846, TAU = 2 * PI;
constexpr double PC[3] = {1., -.5, -.5}, PS[3] = {0., .86602540378443864676, -.86602540378443864676};
struct Rng {  // independent stream per physical process
  uint64_t s = 0; bool have = false; double spare = 0;
  void seed(uint64_t a, uint64_t stream) { s = a * 0x9e3779b97f4a7c15ULL ^ (stream + 1) * 0xd1b54a32d192ed03ULL; have = false; for (int i = 0; i < 4; ++i) u(); }
  double u() { uint64_t x = (s += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return ((x ^ (x >> 31)) >> 11) * 0x1p-53; }
  double g() { if (have) { have = false; return spare; }
    double r = std::sqrt(-2 * std::log(1 - u())), a = TAU * u(); spare = r * std::sin(a); have = true; return r * std::cos(a); }
};
enum Gate { OFF = 0, LO = 1, HI = 2 };
enum Mode { OPEN = 0, ONLO, ONHI, DLO, DHI, FLT };   // DLO/DHI: body diode to 0 V / to the bus. FLT: both off, current moves the node capacitance
constexpr int NS = 6;                               // id, iq, capacitor voltage, three node voltages
struct MotorP { int pp = 7; double R = .044, Ld = 16e-6, Lq = 16e-6, flux = .08 / 10.5;
  double h[4] = {0, 0, 0, 0}, hp[4] = {0, 0, 0, 0};  // back-EMF harmonics 5,7,11,13 (fraction, phase)
  double isat = 0, iksat = 0;   // incremental L halves at isat; flux halves at iksat. 0 = linear
  std::vector<double> ci, ct;   // measured torque curve: |iq| and linear-equivalent current T/(kt), both from 0
  // Flux kept at |iq|. Used for torque AND back-EMF, so power balances; its small extra d-axis coupling is left out.
  double kept(double i) const { if (ci.empty()) return 1; double a = std::fabs(i), v; size_t n = ci.size(), k = 1; if (a < 1e-9) return ct[1] / ci[1];
    while (k < n - 1 && a > ci[k]) ++k;
    double sl = (ct[k] - ct[k - 1]) / (ci[k] - ci[k - 1]); if (a > ci[k]) sl = std::max(0., sl); v = ct[k] + sl * (a - ci[k]); return v / a; }
  double tc_r = .00393, tc_m = 0; };
struct BridgeP { double rds[3] = {.004, .004, .004}, vf = .8, rd = .004, tc = .004, sw_s = 0;
  double c = 0, curve = 0, coast = 20e-6;  // node capacitance per leg (both transistors), cubic charge shape, ringing kept after all-off
  double at(double x) const { x = std::clamp(x, 0., 1.) - .5; return c * (1 + curve * (12 * x * x - 1)); }     // F at v = x * bus
  double charge(double v, double V) const { double x = v / V, y = std::clamp(x, 0., 1.), z = y - .5;             // C moved from 0 V
    return c * V * (y + curve * (4 * z * z * z - z) + (1 + 2 * curve) * (x - y)); } };
struct ClampP { double on = 0, off = 0, r = 0, delay = 0; bool conducting = false; double due = -1, E = 0, t_on = 0, peak = 0; int n = 0; };
struct BusP { double vs = 42, rs = .02, c = 1e-3, esr = 0; bool refuse = false, stiff = false, open = false; };
struct FricP { double fc = 0, fs = 0, ws = .5, b = 0, pre = 2e-3; double z = 0;
  // Dahl/LuGre bristle, exact for constant speed over the step. Returns opposing torque.
  double step(double w, double h, double extra, double J) {
    double cc = fc + extra, ss = std::max(fs + extra, cc);
    if (ss <= 0) return b * w;
    double e = std::exp(-(w / ws) * (w / ws)), g = cc + (ss - cc) * e, s0 = ss / pre, zs = g / s0;
    double z1 = z;
    if (w != 0) { double t = w > 0 ? zs : -zs; z1 = t + (z - t) * std::exp(-std::fabs(w) * h / zs); }
    double f = s0 * .5 * (z + z1) + .6 * std::sqrt(s0 * J) * e * (z1 - z) / h + b * w;
    z = z1; return f; } };
struct MechP { bool imposed = false; double w0 = 0, acc = 0, amp = 0, hz = 0;       // dynamometer
  double Jm = 1e-4, Jl = 0; bool geared = false; double N = 1, eta = 1, lash = 0, K = 1e4, D = 0;
  FricP fm, fl; std::vector<double> cog_k, cog_a, cog_p;
  double grav = 0, grav0 = 0, tconst = 0;
  double f0 = 0, f1 = 0; std::vector<double> rk, ra, rf, rp;            // output friction f0 + f1*|load|; tooth ripple: order per output turn, N.m, fraction of load, phase
  FricP bk; bool bk_on = false, bk_out = false;                         // mechanical brake
  bool wall = false; double wpos = 0, wk = 0, wc = 0, wr = 1; int wdir = 1; };
struct HeatP { double amb = 25, Cw = 30, Rwc = .5, Cc = 100, Rca = 2, Cf = .05, Rfh = 2, Ch = 50, Rha = 5; };
struct SenseP { double tau = 0, lead = 0, cm_dc = 0, cm_kick = 0, cm_tau = 150e-9; bool low = false; };

struct Quad { double id = 0, iq = 0, T = 0, pdc = 0, i2 = 0, ps[3] = {0, 0, 0}, src = 0, esr = 0, d2 = 0, q2 = 0, ec[3] = {0, 0, 0}, cl = 0, qs = 0;
  void add(const Quad &a, double k) { id += k * a.id; iq += k * a.iq; T += k * a.T; pdc += k * a.pdc; i2 += k * a.i2;
    for (int x = 0; x < 3; ++x) { ps[x] += k * a.ps[x]; ec[x] += k * a.ec[x]; } src += k * a.src; esr += k * a.esr; cl += k * a.cl; qs += k * a.qs; } };

struct Plant {
  MotorP m; BridgeP br; BusP bus; MechP me; HeatP ht; SenseP se; ClampP cl;
  double t = 0, y[NS] = {0, 0, 42, 0, 0, 0};   // id, iq, capacitor voltage, node voltages (used while a leg floats)
  double th = 0, w = 0, thl = 0, wl = 0, the0 = 0, am = 0, al = 0, ext = 0;
  int gate[3] = {OFF, OFF, OFF}, perm[3] = {0, 1, 2}, mode[3] = {OPEN, OPEN, OPEN};
  bool cut[3] = {false, false, false}, locked = false;
  double hmax = 4e-6, R = 0, lam = 0, r_on[3];
  double Tw = 25, Tc = 25, Tf[3] = {25, 25, 25}, Th = 25;
  Quad tot, half; double Wem = 0, Wfr = 0, Wcog = 0, Wload = 0, Wgear = 0, tout = 0, tout_s = 0, force = 0, peak = 0;
  double xs[3] = {0, 0, 0}, ys[3] = {0, 0, 0}, kick[3] = {0, 0, 0}, vt = 0;
  double ecap[3] = {0, 0, 0}, Whard = 0, Wcl = 0, Wcut = 0, toff = -1e9, node[3] = {0, 0, 0}, yv[3] = {0, 0, 0}, vtau = 0;  // node energy, hard-switching loss
  long steps = 0, crossings = 0, hard_on = 0, soft_on = 0; mutable long limited = 0;  // limited: evaluations where the saturation model was cut back

  void heat_params() { R = m.R * (1 + m.tc_r * (Tw - 25)); lam = m.flux * (1 + m.tc_m * (Tc - 25));
    for (int x = 0; x < 3; ++x) r_on[x] = br.rds[x] * (1 + br.tc * (Tf[x] - 25)); }
  void init(double vbus0) {
    y[2] = vbus0; vt = vbus0; Tw = Tc = Th = ht.amb; for (double &f : Tf) f = ht.amb;
    if (me.imposed) w = me.w0 ; heat_params();
    if (!(m.R > 0 && m.Ld > 0 && m.Lq > 0 && m.pp > 0 && (bus.stiff || (bus.c > 0 && bus.rs > 0)))) throw std::runtime_error("plant parameters");
    if (!bus.stiff) { hmax = std::min(hmax, .25 * bus.rs * bus.c); if (hmax < 1e-8) throw std::runtime_error("bus time constant below solver range"); }
    if (m.iksat > 0 && .6495 * lam / m.iksat > std::sqrt(.95 * m.Ld * m.Lq)) throw std::runtime_error("saturation settings imply a non-passive winding (mutual exceeds self inductance)");
    if (cl.r > 0) { if (bus.stiff) throw std::runtime_error("clamp needs a bus capacitor"); hmax = std::min(hmax, .25 * cl.r * bus.c); }
    if (me.geared) { wl = w / me.N; thl = th / me.N; } else { thl = th; wl = w; }
  }
  double elec(double t_mech) const { return m.pp * t_mech + the0; }
  static double rot(const double *q, double the, int x) { double c = std::cos(the), s = std::sin(the);
    return (c * PC[x] + s * PS[x]) * q[0] - (s * PC[x] - c * PS[x]) * q[1]; }
  double iph(int x) const { return rot(y, elec(th), x); }
  double field() const {  // stored magnetic energy
    double a = m.isat, e = a > 0 ? .5 * a * a * (m.Ld * std::log1p(y[0] * y[0] / a / a) + m.Lq * std::log1p(y[1] * y[1] / a / a))
                                 : .5 * (m.Ld * y[0] * y[0] + m.Lq * y[1] * y[1]);
    if (m.iksat > 0) { double u = y[1] / m.iksat, g = 1 / (1 + u * u); e += lam * (-2 * u / m.iksat * g * g) * y[0] * y[1]; }
    return 1.5 * e; }
  double cap() const { return bus.stiff ? 0 : .5 * bus.c * y[2] * y[2]; }
  double kinetic() const { return .5 * me.Jm * w * w + .5 * me.Jl * wl * wl; }

  // node[] receives motor-phase terminal voltages, including a floating one.
  void deriv(double the, double we, const double *s, double *dy, Quad &q, double *node) const {
    double c = std::cos(the), sn = std::sin(the), cx[3], sx[3], i[3], ib = 0; int no = 0, op = -1;
    for (int x = 0; x < 3; ++x) { cx[x] = c * PC[x] + sn * PS[x]; sx[x] = sn * PC[x] - c * PS[x];
      i[x] = cx[x] * s[0] - sx[x] * s[1]; if (mode[x] == ONHI || mode[x] == DHI) ib += i[x]; else if (mode[x] == FLT) ib += .5 * i[x]; if (mode[x] == OPEN) { ++no; op = x; } }
    double v, is = 0, ic = 0;
    if (bus.stiff) { v = s[2]; is = ib; dy[2] = 0; }
    else { const double gc = cl.conducting ? 1 / cl.r : 0; v = (s[2] - bus.esr * ib) / (1 + bus.esr * gc);
      if (!bus.open) { double v2 = (s[2] + bus.esr * (bus.vs / bus.rs - ib)) / (1 + bus.esr / bus.rs + bus.esr * gc); is = (bus.vs - v2) / bus.rs;
        if (is < 0 && bus.refuse) is = 0; else v = v2; }
      ic = v * gc; dy[2] = (is - ib - ic) / bus.c; }
    double vd = 0, vq = 0;
    for (int x = 0; x < 3; ++x) { double a = 0;
      switch (mode[x]) { case ONLO: a = -r_on[perm_inv(x)] * i[x]; q.ps[x] = -a * i[x]; break;
        case ONHI: a = v - r_on[perm_inv(x)] * i[x]; q.ps[x] = (v - a) * i[x]; break;
        case DLO: a = -br.vf - br.rd * i[x]; q.ps[x] = -a * i[x]; break;
        case DHI: a = v + br.vf - br.rd * i[x]; q.ps[x] = (v - a) * i[x]; break;
        case FLT: a = s[3 + x]; q.ps[x] = 0; q.ec[x] = (.5 * v - a) * i[x]; break;
        default: q.ps[x] = 0; }
      dy[3 + x] = mode[x] == FLT ? -i[x] / br.at(a / v) : 0;
      node[x] = a; vd += cx[x] * a; vq -= sx[x] * a; }
    vd *= 2. / 3; vq *= 2. / 3;
    double ld = m.Ld * s[0], lq = m.Lq * s[1], Ldd = m.Ld, Lqq = m.Lq, Lx = 0, g = m.kept(s[1]);
    if (m.isat > 0) { double a = m.isat, u = s[0] / a, z = s[1] / a; ld = m.Ld * a * std::atan(u); lq = m.Lq * a * std::atan(z);
      Ldd = m.Ld / (1 + u * u); Lqq = m.Lq / (1 + z * z); }
    if (m.iksat > 0) { double k = m.iksat, u = s[1] / k; g = 1 / (1 + u * u); double g1 = -2 * u / k * g * g,
      g2 = (-2 * g * g + 8 * u * u * g * g * g) / (k * k); Lx = lam * g1; Lqq += lam * g2 * s[0]; lq += lam * g1 * s[0]; }
    ld += lam * g;
    double ed = 0, eq = 0;  // harmonic EMF per electrical rad/s in the rotor frame
    for (int k = 0; k < 4; ++k) if (m.h[k] != 0) { bool neg = !(k & 1); double a = (k < 2 ? 6 : 12) * the * (neg ? -1 : 1) + m.hp[k], u = lam * m.h[k] * (neg ? -1 : 1);
      ed -= u * std::sin(a); eq += u * std::cos(a); }
    double rd = vd - R * s[0] + we * (lq - ed), rq = vq - R * s[1] - we * (ld + eq), det = Ldd * Lqq - Lx * Lx;
    if (!(Lqq > .05 * m.Lq && det > .05 * Ldd * m.Lq)) {  // beyond the smooth saturation model's range: keep the winding passive, flag the run
      ++limited; Lqq = std::max(Lqq, .1 * m.Lq); Lx = std::copysign(std::min(std::fabs(Lx), std::sqrt(.5 * Ldd * Lqq)), Lx); det = Ldd * Lqq - Lx * Lx; }
    if (locked || no >= 2) { dy[0] = dy[1] = 0; }
    else { double a = (Lqq * rd - Lx * rq) / det, b = (Ldd * rq - Lx * rd) / det;
      if (no == 1) { double u = cx[op], z = -sx[op], pa = (Lqq * u - Lx * z) / det, pb = (Ldd * z - Lx * u) / det;
        double vx = (we * (sx[op] * s[0] + cx[op] * s[1]) - u * a - z * b) / ((u * pa + z * pb) * 2 / 3);
        node[op] = vx; a += 2. / 3 * pa * vx; b += 2. / 3 * pb * vx; }
      dy[0] = a; dy[1] = b; }
    q.id = s[0]; q.iq = s[1]; q.i2 = s[0] * s[0] + s[1] * s[1]; q.pdc = v * ib; q.src = v * is; q.esr = bus.stiff ? 0 : bus.esr * (is - ib - ic) * (is - ib - ic); q.cl = v * ic; q.qs = is;
    q.T = 1.5 * m.pp * (ld * s[1] - lq * s[0] + ed * s[0] + eq * s[1]);
    q.d2 = v;  // terminal bus voltage, not integrated
  }
  int perm_inv(int x) const { return perm[0] == x ? 0 : perm[1] == x ? 1 : 2; }
  void emf_open(double the, double we, double *e) const { double s0[3] = {0, 0, y[2]}, d = 0, q = lam;
    (void)s0; for (int k = 0; k < 4; ++k) if (m.h[k] != 0) { bool neg = !(k & 1); double a = (k < 2 ? 6 : 12) * the * (neg ? -1 : 1) + m.hp[k], u = lam * m.h[k] * (neg ? -1 : 1);
      d -= u * std::sin(a); q += u * std::cos(a); }
    double v[2] = {we * d, we * q}; for (int x = 0; x < 3; ++x) e[x] = rot(v, the, x); }
  // Zero one phase current exactly without changing the orthogonal component.
  void project(int x) { double a = iph(x), the = elec(th), c = std::cos(the), s = std::sin(the);
    y[0] -= a * (c * PC[x] + s * PS[x]); y[1] += a * (s * PC[x] - c * PS[x]); }
  double open_node(int x) { double d[NS], n[3]; Quad q; deriv(elec(th), m.pp * w, y, d, q, n); vt = q.d2; return n[x]; }
  // Node capacitance is used while any gate is on, and for a short ring-down after all go off. Then, or with a lead
  // open, the simpler rule applies: a phase that reaches zero current stays there.
  bool capacitive() const { return br.c > 0 && !cut[0] && !cut[1] && !cut[2] && (gate[0] || gate[1] || gate[2] || t - toff < br.coast); }
  double pin(int x) const { double i = iph(x); int l = perm_inv(x); return mode[x] == ONLO ? -r_on[l] * i : mode[x] == ONHI ? vt - r_on[l] * i : mode[x] == DLO ? -br.vf - br.rd * i : mode[x] == DHI ? vt + br.vf - br.rd * i : mode[x] == FLT ? y[3 + x] : node[x]; }
  void settle_cap() { locked = false;
    for (int leg = 0; leg < 3; ++leg) { int x = perm[leg]; if (gate[leg]) { mode[x] = gate[leg] == LO ? ONLO : ONHI; continue; }
      if (mode[x] == DLO || mode[x] == DHI || mode[x] == FLT) continue;
      double v = pin(x); mode[x] = v <= -br.vf ? DLO : v >= vt + br.vf ? DHI : FLT; y[3 + x] = v; } }
  // A transistor closes on a node still at `from`: the remaining charge is moved through its channel at once.
  void hard(int leg, double from) { int x = perm[leg]; const bool hi = gate[leg] == HI; double to = hi ? vt : 0, V = std::max(vt, 1e-6);
    double qb = .5 * (hi ? br.charge(to, V) - br.charge(from, V) : br.charge(from, V)), e = bus.stiff ? vt * qb : (y[2] - .5 * qb / bus.c) * qb;
    if (!bus.stiff) y[2] -= qb / bus.c; tot.pdc += e; e += ecap[x]; ecap[x] = 0; Whard += e; half.ps[x] += e;
    kick[leg] += (to - from) * se.cm_kick; double ov = .5 * std::fabs(to - from) * std::fabs(iph(x)) * br.sw_s; half.ps[x] += ov; Wsw += ov; ++(std::fabs(to - from) > 1.5 * br.vf ? hard_on : soft_on); }
  void settle() {  // choose conducting elements for the present gates and currents
    if (capacitive()) { settle_cap(); return; }
    for (int x = 0; x < 3; ++x) if (ecap[x] != 0) { Whard += ecap[x]; ecap[x] = 0; }
    int n = 0; locked = false;
    for (int leg = 0; leg < 3; ++leg) { int x = perm[leg]; double i = iph(x);
      if (cut[x]) { if (i != 0) project(x); mode[x] = OPEN; continue; }
      mode[x] = gate[leg] == LO ? ONLO : gate[leg] == HI ? ONHI : i > 1e-9 ? DLO : i < -1e-9 ? DHI : OPEN;
    }
    for (int x : mode) n += x != OPEN;
    if (n == 3) return;
    if (n <= 1) { y[0] = y[1] = 0; double e[3]; emf_open(elec(th), m.pp * w, e);
      if (n == 1) { int p = mode[0] ? 0 : mode[1] ? 1 : 2; double vp = mode[p] == ONHI ? vt : 0, worst = 1e-6; int who = -1, how = 0;
        if (mode[p] == DLO || mode[p] == DHI) { mode[p] = OPEN; locked = true; return; }
        for (int x = 0; x < 3; ++x) if (x != p && !cut[x]) { double v = vp - e[p] + e[x];
          if (v - vt - br.vf > worst) { worst = v - vt - br.vf; who = x; how = DHI; }
          if (-br.vf - v > worst) { worst = -br.vf - v; who = x; how = DLO; } }
        if (who < 0) { locked = true; return; } mode[who] = how; }
      else { int a = -1, b = -1; for (int x = 0; x < 3; ++x) if (!cut[x]) { if (a < 0 || e[x] > e[a]) a = x; if (b < 0 || e[x] < e[b]) b = x; }
        if (a < 0 || a == b || e[a] - e[b] <= vt + 2 * br.vf + 1e-6) { locked = true; return; } mode[a] = DHI; mode[b] = DLO; } }
    int x = !mode[0] ? 0 : !mode[1] ? 1 : 2; project(x);
    if (cut[x]) return;
    double v = open_node(x); if (v > vt + br.vf + 1e-6) mode[x] = DHI; else if (v < -br.vf - 1e-6) mode[x] = DLO;
  }
  void rk(double h, double *out, Quad &acc) const {
    double k[4][NS], s[NS], n[3], a = elec(th), we = m.pp * (w + .5 * h * am); Quad q[4];
    deriv(a, we, y, k[0], q[0], n);
    for (int j = 0; j < NS; ++j) s[j] = y[j] + .5 * h * k[0][j];
    deriv(a + .5 * h * we, we, s, k[1], q[1], n);
    for (int j = 0; j < NS; ++j) s[j] = y[j] + .5 * h * k[1][j];
    deriv(a + .5 * h * we, we, s, k[2], q[2], n);
    for (int j = 0; j < NS; ++j) s[j] = y[j] + h * k[2][j];
    deriv(a + h * we, we, s, k[3], q[3], n);
    for (int j = 0; j < NS; ++j) out[j] = y[j] + h / 6 * (k[0][j] + 2 * k[1][j] + 2 * k[2][j] + k[3][j]);
    acc = Quad(); acc.add(q[0], h / 6); acc.add(q[1], h / 3); acc.add(q[2], h / 3); acc.add(q[3], h / 6);
  }
  double cog(double a) const { double r = 0; for (size_t k = 0; k < cog_n(); ++k) r += me.cog_a[k] * std::sin(me.cog_k[k] * a + me.cog_p[k]); return r; }
  size_t cog_n() const { return me.cog_k.size(); }
  double load(double a, double v, double h) {
    double r = -me.grav * std::sin(a - me.grav0) + me.tconst + ext - me.fl.step(v, h, 0, std::max(me.Jl, 1e-9)); force = 0;
    if (me.wall) { double d = me.wdir * (a - me.wpos) * me.wr; if (d > 0) { force = std::max(0., me.wk * d + me.wc * me.wdir * v * me.wr); r -= me.wdir * force * me.wr; } }
    if (me.bk_on && me.bk_out) r -= me.bk.step(v, h, 0, std::max(me.Jl, 1e-9)); return r; }
  double ripple(double a, double g) const { double r = 0; for (size_t k = 0; k < me.rk.size(); ++k) r += (me.ra[k] + me.rf[k] * std::fabs(g)) * std::sin(me.rk[k] * a + me.rp[k]); return r; }
  void mech(double h, double T) {
    double wm = w + .5 * h * am, a = th + .5 * h * w;
    if (me.imposed) { double t1 = t + h, w1 = me.w0 + me.acc * t1 + me.amp * std::sin(TAU * me.hz * t1);
      double f = me.fm.step(w, h, 0, me.Jm), k = cog(a); tout = T + k - f; th += .5 * h * (w + w1); Wem += T * .5 * (w + w1) * h; am = (w1 - w) / h; w = w1; thl = th / me.N; wl = w / me.N; return; }
    if (!me.geared) { double J = me.Jm + me.Jl, f = me.fm.step(wm, h, 0, J) + (me.bk_on && !me.bk_out ? me.bk.step(wm, h, 0, J) : 0), k = cog(a), L = load(a, wm, h);
      am = (T + k - f + L) / J; double w1 = w + h * am, v = .5 * (w + w1); th += h * v; w = w1; tout = me.Jl * am - L;
      Wem += T * v * h; Wfr += f * v * h; Wcog += k * v * h; Wload += L * v * h; thl = th; wl = w; return; }
    double vl = wl + .5 * h * al, b = thl + .5 * h * wl, tw = a / me.N - b, rate = wm / me.N - vl, z = 0, g = 0;
    if (tw > .5 * me.lash) z = tw - .5 * me.lash; else if (tw < -.5 * me.lash) z = tw + .5 * me.lash;
    if (z != 0) { g = me.K * z + me.D * rate; if (g * z < 0) g = 0; }
    double drive = std::tanh(g * wm / (std::fabs(g) + 1e-12) / .5), mu = .5 * ((1 / me.eta - 1) + (1 - me.eta)) + .5 * drive * ((1 / me.eta - 1) - (1 - me.eta));
    double f = me.fm.step(wm, h, (mu * std::fabs(g) + me.f0 + me.f1 * std::fabs(g)) / me.N, me.Jm) + (me.bk_on && !me.bk_out ? me.bk.step(wm, h, 0, me.Jm) : 0), k = cog(a) + ripple(b, g) / me.N, L = load(b, vl, h);
    am = (T + k - f - g / me.N) / me.Jm; al = (g + L) / me.Jl; double w1 = w + h * am, l1 = wl + h * al, v = .5 * (w + w1), u = .5 * (wl + l1);
    th += h * v; thl += h * u; w = w1; wl = l1; tout = g; Wem += T * v * h; Wfr += f * v * h; Wcog += k * v * h; Wload += L * u * h; Wgear += g * (v / me.N - u) * h;
  }
  // Leg-side sensor input in amperes for the present state.
  double sensed(int leg) const { int x = perm[leg]; double i = iph(x);
    if (se.low && !(mode[x] == ONLO || mode[x] == DLO)) i = 0;
    return i + se.cm_dc * ((mode[x] == ONHI || mode[x] == DHI) ? vt : mode[x] == FLT ? y[3 + x] : 0); }
  void advance(double dt) {
    int stuck = 0;
    while (dt > 0) {
      settle(); double h = std::min(dt, hmax), n[NS], i0[3], v0 = vt; Quad q; const bool cm = capacitive();
      if (cm) { const double lc = std::sqrt(std::min(m.Ld, m.Lq) * br.c * (1 - br.curve)) * (m.isat > 0 || m.iksat > 0 ? .5 : 1);
        for (int x = 0; x < 3; ++x) if (mode[x] == FLT) { h = std::min(h, .2 * lc); if (br.curve > 0) h = std::min(h, std::max(1e-10, .05 * vt * br.c / (std::fabs(iph(x)) + 1e-9))); } }
      if (cl.r > 0) { h = std::min(h, 1e-6); if (cl.due >= 0) { if (cl.due <= t + 1e-15) { cl.conducting = !cl.conducting; cl.n += cl.conducting; cl.due = -1; } else h = std::min(h, cl.due - t); } }
      for (int l = 0; l < 3; ++l) i0[l] = sensed(l);
      rk(h, n, q); int who = -1; double best = h;
      for (int x = 0; x < 3; ++x) if (mode[x] == DLO || mode[x] == DHI || mode[x] == FLT) { double sg = mode[x] == DLO ? 1 : -1;
        const bool fl = mode[x] == FLT; auto room = [&](const double *o) { return std::min(o[3 + x] + br.vf, vt + br.vf - o[3 + x]); };
        auto cur = [&](double u) { double o[NS]; Quad z; rk(u, o, z); if (fl) return room(o); return sg * rot(o, elec(th) + m.pp * (w + .5 * u * am) * u, x); };
        double fb = fl ? room(n) : sg * rot(n, elec(th) + m.pp * (w + .5 * h * am) * h, x);
        if (fb < (fl ? -1e-9 : 0)) { double a = 0, b = h, fa = std::max(0., fl ? room(y) : sg * iph(x)); // bracketed regula falsi, Illinois variant
          for (int k = 0; k < 40 && b - a > 1e-15; ++k) { double c = (a * fb - b * fa) / (fb - fa); if (!(c > a && c < b)) c = .5 * (a + b); double fc = cur(c);
            if (std::fabs(fc) < 1e-10) { a = b = c; break; } if (fc < 0) { b = c; fb = fc; fa *= .5; } else { a = c; fa = fc; fb *= .5; } }
          if (b < best) { best = b; who = x; } } }
      if (who >= 0) { ++crossings; h = best;
        if (h < 1e-13) { if (++stuck > 6) throw std::runtime_error("diode commutation did not settle"); }
        else stuck = 0;
        rk(h, n, q); }
      for (int j = 0; j < NS; ++j) y[j] = n[j];
      for (int x = 0; x < 3; ++x) ecap[x] += q.ec[x];
      mech(h, h > 0 ? q.T / h : 0); tout_s += tout * h; t += h; dt -= h; if (dt < 1e-16) dt = 0; ++steps;
      if (who >= 0) { if (!cm) project(who); else if (mode[who] == FLT) { bool lo = y[3 + who] < .5 * vt; mode[who] = lo ? DLO : DHI; y[3 + who] = lo ? -br.vf : vt + br.vf; } else { y[3 + who] = mode[who] == DLO ? -br.vf : vt + br.vf; mode[who] = FLT; } }
      tot.add(q, 1); half.add(q, 1);
      for (int x = 0; x < 3; ++x) peak = std::max(peak, std::fabs(iph(x)));
      { double s[NS], nd[3]; Quad z; deriv(elec(th), m.pp * w, y, s, z, nd); vt = z.d2;
        if (vtau >= 0) { if (locked || (!mode[0] && !mode[1] && !mode[2])) { double e[3]; emf_open(elec(th), m.pp * w, e); int p = mode[0] ? 0 : mode[1] ? 1 : mode[2] ? 2 : -1;  // no current: dividers hold the lowest lead at 0 V
            double base = p >= 0 ? nd[p] - e[p] : -std::min({e[0], e[1], e[2]}); for (int x = 0; x < 3; ++x) if (x != p) nd[x] = base + e[x]; }
          for (int x = 0; x < 3; ++x) { yv[x] = vtau > 0 ? nd[x] + (yv[x] - nd[x]) * std::exp(-h / vtau) : nd[x]; node[x] = nd[x]; } } }
      if (cl.r > 0) { if (cl.conducting) { cl.t_on += h; cl.peak = std::max(cl.peak, vt * vt / cl.r); } cl.E += q.cl;
        const double lim = cl.conducting ? cl.off : cl.on; const bool want = vt > lim;
        if (want == cl.conducting) cl.due = -1; else if (cl.due < 0) { double u = vt != v0 ? std::clamp((vt - lim) / (vt - v0), 0., 1.) : 0; cl.due = std::max(t, t - u * h + cl.delay); } }
      for (int l = 0; l < 3; ++l) { double x1 = sensed(l); // one-pole amplifier, linear input, exact update
        if (se.tau > 0) { double sl = h > 0 ? (x1 - i0[l]) / h : 0, e = std::exp(-h / se.tau), c = sl * (se.lead - se.tau); ys[l] = x1 + c + (ys[l] - i0[l] - c) * e; }
        else ys[l] = x1;
        if (kick[l] != 0) kick[l] *= std::exp(-h / se.cm_tau); }
    }
  }
  void set_gate(int leg, int g) { if (gate[leg] == g) return; int x = perm[leg];
    if (br.c > 0) { const double from = pin(x); gate[leg] = g; if (!gate[0] && !gate[1] && !gate[2]) toff = t; settle(); if (g && capacitive()) hard(leg, from); return; }
    bool was = mode[x] == ONHI || mode[x] == DHI; double i = std::fabs(iph(x));
    gate[leg] = g; settle(); bool is = mode[x] == ONHI || mode[x] == DHI;
    if (was != is) { kick[leg] += (is ? 1 : -1) * se.cm_kick * vt; double e = .5 * vt * i * br.sw_s; half.ps[x] += e; Wsw += e; } }
  double Wsw = 0, dcu = 0;
  void warm(double h) { // lumped heat, once per half period
    double pc = 1.5 * R * half.i2; dcu += pc;
    double qw = (Tw - Tc) / ht.Rwc * h, qc = (Tc - ht.amb) / ht.Rca * h, sum = 0;
    Tw += (pc - qw) / ht.Cw; Tc += (qw - qc) / ht.Cc;
    for (int l = 0; l < 3; ++l) { double f = (Tf[l] - Th) / ht.Rfh * h; Tf[l] += (half.ps[perm[l]] - f) / ht.Cf; sum += f; }
    Th += (sum - (Th - ht.amb) / ht.Rha * h) / ht.Ch; half = Quad(); heat_params(); }
};
} // namespace bm
