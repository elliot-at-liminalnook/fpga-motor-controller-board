// SPDX-License-Identifier: MIT. OUR SIMULATION.
// Corrected 2026-12-22, after studies/falsestop: each joint has its own order age. One age for all three was set to zero even where a joint had lost its
// order, so that joint replayed an old order as if new. own_age=0 gives the program behind the stored results in results/, bit for bit. Those were
// not rerun: at 1 message in 100 lost the count moved from 36 to 37 drops in 200 arm-hours, at 1 in 10,000 not at all (FALSESTOP.md).
// Hours of ordinary work, cheaply: the same arm, joint law, host and supervisor program as arm.cpp, but the drive is one line (torque follows the
// joint law, up to its limit) and the gear is stiff with a wind-up added afterwards. One step per millisecond. compare.py checks it against the
// maker's real control code. Corrected 2026-12-22 after review: every stop is now followed to its end (host stops its plan, brakes close, a reset joint
// loses its motor) and counted once. count=0 keeps the first version's count, which let the arm carry on 25 ms after a stop. usage: life key=value...   Keys and defaults are in struct Cfg. Prints one JSON line per simulated unit.
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <string>
#include <vector>
#include "arm.hpp"
#include "watcher.h"
constexpr double DT = 1e-3, TAU = 6.283185307179586;
struct Cfg { std::map<std::string, double> v = {
  {"arm", 1}, {"unit0", 0}, {"units", 1}, {"hours", 1}, {"stream", 1}, {"hz", 250}, {"snap_ms", 1.12}, {"back_ms", 1.54}, {"snap_jit_ms", .12},
  // disturbances. Rates are per hour. None is measured; all are our choices, swept in study.py
  {"loss", 1e-4}, {"block_h", 1}, {"block_ms", 4}, {"pause_h", 4}, {"pause_ms", 10}, {"bump_h", 20}, {"bump_n", 10}, {"bump_max", 60}, {"lean", .1}, {"wrong_load", .05}, {"load_max", 1}, {"load_sd", .05}, {"spike_h", 1}, {"bad_h", 1}, {"glitch_h", 1}, {"cold", 1.5}, {"warm", .8}, {"noise", 1e-4}, {"speed", 1}, {"mis", 1e-3},
  // supervisor
  {"cross_n", 2}, {"fast_n", 2}, {"sensor_n", 5}, {"silent_n", 3}, {"host_s", .25}, {"volts", 0}, {"amps", 1e9}, {"hist", 1},
  // count 1: follow each stop to its end. calm, settle: see watcher.h. force_h: healthy pauses planted per hour during moves, by the joint-range rule. list: print each drop
  {"own_age", 1}, {"count", 1}, {"calm", 0}, {"settle", 0}, {"force_h", 0}, {"brake_ms", 20}, {"slow_ms", 20}, {"list", 1}};
  std::map<std::string, std::vector<double>> a = {{"track", {}}, {"fast", {}}, {"over", {}}, {"cross", {}}};
  double operator[](const char *k) const { return v.at(k); } };
struct Gen { uint64_t s = 1; uint64_t e() { uint64_t x = (s += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); } double u() { return (e() >> 11) * 0x1p-53; } double u(double a, double b) { return a + (b - a) * u(); }
  double g() { return std::sqrt(-2 * std::log(1 - u())) * std::cos(TAU * u()); } double x(double m) { return -m * std::log(1 - u()); }
  float tab[65536]; void fill() { for (float &x : tab) x = (float)g(); } double q() { return tab[e() >> 48]; } };                 // q: quick sensor noise from a table of 65,536 draws
struct Event { double per_h, next; Gen &g; Event(Gen &g_, double r) : per_h(r), next(0), g(g_) { next = draw(0); } double draw(double t) { return per_h > 0 ? t + g.x(3600 / per_h) : 1e300; } bool hit(double t) { if (t < next) return false; next = draw(t); return true; } };   // random moments at a mean rate
struct Kind { int n; double l[3], m[3], c[3], I[3], jm[3], K[3], imax[3], kt[3], k[3], d[3], vmax[3], amax[3], V, Cb, bk[3]; };
static const Kind KINDS[2] = {
  {1, {.4}, {17.6}, {.1}, {.024}, {3.1e-4}, {21762}, {60}, {.08}, {400}, {13}, {6.5}, {60}, 42, 2.2e-3, {37.8}},                 // heavy leg joint of PROTECTION.md: 17.3 N.m when level
  {3, {.35, .30, .10}, {2.1, 1.2, .3}, {.225, .20, .05}, {.025, .012, .0008}, {3.125e-4, 5.6e-5, 5.6e-5}, {21762, 5440, 1614}, {60, 30, 20}, {.08, .05, .05}, {540, 240, 36}, {14.4, 3.6, .96}, {5, 7, 6}, {30, 60, 60}, 36, 2.4e-3, {45, 16, 3}}};
constexpr double N = 8, F0 = .4057, F1 = .0965, LASH = .00576;
static double mj(double u) { u = std::clamp(u, 0., 1.); return u * u * u * (10 - 15 * u + 6 * u * u); }
static double mjv(double u) { return u <= 0 || u >= 1 ? 0 : 30 * u * u * (1 - u) * (1 - u); }
static double mja(double u) { return u <= 0 || u >= 1 ? 0 : 60 * u * (1 - u) * (1 - 2 * u); }

static void unit(const Cfg &C, int id) {
  static Gen g; g.s = (uint64_t)C["stream"] * 1000003 + (uint64_t)id * 7919 + 4242; for (int i = 0; i < 9; ++i) g.e(); g.s = g.e(); g.fill(); Event e_pause(g, C["pause_h"]), e_block(g, C["block_h"]), e_bump(g, C["bump_h"]), e_glitch(g, C["glitch_h"]); std::vector<Event> e_bad(3, Event(g, C["bad_h"])), e_spike(3, Event(g, C["spike_h"])); for (auto *v_ : {&e_bad, &e_spike}) for (auto &x : *v_) x.next = x.draw(0); const double noise = C["noise"], p_loss = C["loss"], cold = C["cold"], warm = C["warm"], snap = 1e-3 * C["snap_ms"], back = 1e-3 * C["back_ms"], jit = 1e-3 * C["snap_jit_ms"]; const Kind &Z = KINDS[C["arm"] > 0]; const int n = Z.n; Links real, model; real.n = model.n = n;
  for (int i = 0; i < n; ++i) { model.l[i] = real.l[i] = Z.l[i]; model.m[i] = Z.m[i]; model.c[i] = Z.c[i]; model.I[i] = real.I[i] = Z.I[i]; real.m[i] = Z.m[i] * (1 + .03 * g.g()); real.c[i] = Z.c[i] * (1 + .02 * g.g()); }
  const double m0r = real.m[0], m0m = model.m[0];
  double fr[3], lash[3], K[3], cal0[3], cal1[3], ecc[3][4], home = 1e-3 * g.g(), drift[3] = {}, tmax[3], ke[3]; for (int i = 0; i < n; ++i) { fr[i] = g.u(.5, 1.5); lash[i] = LASH * g.u(.3, 1.5); K[i] = Z.K[i] * g.u(.5, 1.5); cal0[i] = .8 * fr[i] * (1 + .15 * g.g()); cal1[i] = .8 * fr[i] * (1 + .15 * g.g()); ecc[i][0] = .0015; ecc[i][1] = g.u(-3, 3); ecc[i][2] = .0007; ecc[i][3] = g.u(-3, 3); tmax[i] = Z.kt[i] * Z.imax[i] * N; ke[i] = 1 + .01 * g.g(); }
  wt_cfg wc{}; wc.joints = n; wc.track_n = 2; wc.fast_n = (int)C["fast_n"]; wc.over_n = 2; wc.cross_n = (int)C["cross_n"]; wc.sensor_n = (int)C["sensor_n"]; wc.volts_n = 2; wc.amps_n = 3; wc.tick_s = 1e-3f; wc.coast_s = .02f; wc.silent_n = (int)C["silent_n"]; wc.host_s = (float)C["host_s"]; wc.volts = (float)(C["volts"] > 0 ? C["volts"] : Z.V + 9); wc.amps = (float)C["amps"]; wc.grip_s = (float)(1e-3 * C["brake_ms"]); wc.cut_s = 5e-3f; wc.calm_s = (float)C["calm"]; wc.settle_s = (float)C["settle"];
  for (int i = 0; i < n; ++i) { auto z = [&](const char *k, double d) { auto &x = C.a.at(k); return (float)(i < (int)x.size() ? x[i] : d); }; wc.j[i] = {z("track", 1e9), z("fast", 1e9), z("over", 20), z("cross", 1e9), -1e9f, 1e9f}; }
  wt W; wt_init(&W, &wc); wt_in in{}; wt_out out{};
  double q[3] = {}, v[3] = {}, q0[3] = {}, q1[3] = {}, t0 = 0, T = 1, rest = 0; if (n == 3) { real.ik(.4, .05, 0, true, q0); std::copy(q0, q0 + 3, q1); } std::copy(q0, q0 + n, q);
  double cp[3], cv[3] = {}, cf[3] = {}, ca[3] = {}, tau[3] = {}, wind[3] = {}, acc[3] = {}; std::copy(q, q + n, cp); double heat_ = cold, asked_at = -1, nextc = 0, plan_t = 0, pause_until = -1, block_until = -1, load_next = 0, tip = 0, told = 0, bump_end = -1, bump_t0 = 0, bump_d = 1, bump_a = 0, bump_f = 0, Vb = Z.V, warm_t = 0; bool lean = false; int badleft[3] = {};
  struct Rep { double at; int j; double pos, asked, tau; uint32_t n; }; std::deque<Rep> reps; uint32_t cyc = 0; long stops[WT_NWHY] = {}, soft[WT_NWHY] = {}, during[WT_NWHY][5] = {}; double top[4][3] = {}, topg = 0, topa = 0, topv = 0; std::vector<long> hist(4 * 3 * 80); static const double OWN[4] = {1, 1.5, 2, 3}; double own_t[4] = {-9, -9, -9, -9}; long self[4] = {}; long moves = 0, limited = 0;
 const bool whole = C["count"] > 0; const long brake_t = std::lround(C["brake_ms"]); const double slow = 1e-3 * C["slow_ms"]; double rate = 1, begun = 0; int still = 0, kind0 = 0, near_[5] = {}, forced = 0; bool was_forced = false; long planted = 0, planted_drops = 0, turned[WT_NWHY] = {}; double off_s = 0; Event e_force(g, C["force_h"]); std::string drops;
  const long steps = std::lround(C["hours"] * 3600 / DT); const double hz = C["hz"], per = 1 / hz; double last_ev[5] = {-9, -9, -9, -9, -9}; std::vector<double> script_t;
  for (long s = 0; s < steps; ++s) { const double t = s * DT;
    // ---- the world changes
    if (e_pause.hit(t)) { pause_until = t + 1e-3 * g.x(C["pause_ms"]); last_ev[0] = pause_until; } if (e_block.hit(t)) { block_until = t + 1e-3 * g.x(C["block_ms"]); last_ev[1] = block_until; }
    if (t > bump_end && e_bump.hit(t)) { bump_t0 = t; lean = g.u() < C["lean"]; bump_d = lean ? g.u(1, 3) : g.u(.05, .4); bump_end = t + bump_d; bump_a = g.u(0, TAU); bump_f = lean ? g.u(5, 20) : std::min(C["bump_max"], g.x(C["bump_n"])); last_ev[2] = bump_end; }
    if (s % 3600000 == 0) warm_t = t;                                                                                    // every hour starts cold
    if (t >= load_next && t > t0 + T && !W.kind) { const bool was = tip > 0; load_next = t + g.u(10, 60); const double M = C["load_max"] * (n == 3 ? g.u(0, 1) : g.u(.3, 1)); tip = g.u() < .4 && n == 3 ? 0 : M; told = g.u() < C["wrong_load"] ? (was ? told : 0) : tip * (1 + C["load_sd"] * g.g()); last_ev[3] = t;
      if (n == 1) { real.m[0] = m0r * tip; model.m[0] = m0m * (told > 0 ? told : .3); } else { real.tip = tip; model.tip = std::max(0., told); } }
    const double heat = heat_ = s % 1000 ? heat_ : warm + (cold - warm) * std::exp(-(t - warm_t) / 900); if (s % 1000 == 0) for (int i = 0; i < n; ++i) drift[i] += .02 * (-drift[i]) + .02 * g.g();
    // ---- the plan: random moves near the arm's limits, with rests
    if (plan_t > t0 + T + rest) { std::copy(q1, q1 + n, q0); t0 = plan_t; ++moves; for (int k = 0; k < 50; ++k) { if (n == 3) { double r = g.u(.28, .62), a = g.u(-.9, .9), ph = g.u(-.5, .5); if (!real.ik(r * std::cos(a) + .1 * std::cos(ph), r * std::sin(a) + .1 * std::sin(ph), ph, true, q1)) continue; } else q1[0] = g.u(-.7, .7); break; }
      const double f = C["speed"] * g.u(.3, 1.); T = .15; for (int i = 0; i < n; ++i) { double D = std::fabs(q1[i] - q0[i]); T = std::max({T, 1.875 * D / Z.vmax[i] / f, std::sqrt(5.77 * D / Z.amax[i]) / f}); }
      for (int k = 0; k < 12; ++k) { bool ok = true; for (int z = 1; z < 10 && ok; ++z) { double a[3], b[3], c[3], h[3]; for (int i = 0; i < n; ++i) { double D = q1[i] - q0[i]; a[i] = q0[i] + D * mj(.1 * z); b[i] = D * mjv(.1 * z) / T; c[i] = D * mja(.1 * z) / T / T; } model.inverse(a, b, c, h); for (int i = 0; i < n; ++i) ok = ok && std::fabs(h[i] + Z.jm[i] * N * N * c[i]) < .8 * tmax[i]; } if (ok) break; T *= 1.15; } rest = g.u() < .3 ? g.u(0, 2) : g.u(0, .3); }
    // ---- host cycle
    if (t >= nextc - 1e-9) { nextc += per; ++cyc; if (t >= pause_until) { double a[3], b[3], h[3]; const double u = (plan_t + rate * .8e-3 - t0) / T; for (int i = 0; i < n; ++i) { double D = q1[i] - q0[i]; a[i] = q0[i] + D * mj(u); b[i] = rate * D * mjv(u) / T; } double um = (plan_t + rate * (.8e-3 + .5 * per) - t0) / T, am[3], bm[3], cm[3]; for (int i = 0; i < n; ++i) { double D = q1[i] - q0[i]; am[i] = q0[i] + D * mj(um); bm[i] = rate * D * mjv(um) / T; cm[i] = rate * rate * D * mja(um) / T / T; } model.inverse(am, bm, cm, h); plan_t += per * rate; if (whole && W.kind && t > begun + 1e-3) rate = std::max(0., rate - per / slow); const bool lost = t < block_until; if (!lost && !(C["own_age"] > 0)) for (double &x : ca) x = 0;      // the first version restarted the age for every joint, also where the order was lost
        for (int i = 0; i < n; ++i) { if (!lost && g.u() >= p_loss) { ca[i] = 0; cp[i] = a[i]; cv[i] = b[i]; cf[i] = h[i] + Z.jm[i] * N * N * cm[i] + std::tanh(bm[i] / .03) * (cal0[i] * F0 + cal1[i] * F1 * std::fabs(h[i])); } if (!lost && g.u() >= p_loss) { in.j[i].cmd_new = 1; in.j[i].cmd_pos = (float)a[i]; in.j[i].cmd_vel = (float)b[i]; } } }
      if (t >= pause_until) asked_at = t + 1e-3; if (t >= pause_until) for (int i = 0; i < n; ++i) if (t >= block_until && g.u() >= p_loss && !(whole && out.reset[i])) { const double off = snap + (g.u() < .3 ? g.x(jit) : -5e-5 * g.u()); reps.push_back({t + back, i, q[i] + v[i] * off + wind[i] + home, t + snap, tau[i], cyc}); } }
    for (double &x : ca) x += DT;
    // ---- drive and arm
    double M[MAXN][MAXN], h[MAXN], b[3], f[3]; real.terms(q, v, M, h); double Fx = 0, Fy = 0; if (t < bump_end) { double w = lean ? std::min({1., (t - bump_t0) / .1, (bump_end - t) / .1}) : std::sin(TAU / 2 * (t - bump_t0) / bump_d); Fx = bump_f * w * std::cos(bump_a); Fy = bump_f * w * std::sin(bump_a); } double J[2][MAXN], soft_[3]; real.jac(q, J); double P = 0;
    for (int i = 0; i < n; ++i) { const double age = std::min(ca[i], .02), vc = ca[i] < .02 ? cv[i] : 0, live = !(whole && out.reset[i]), kk = live * Z.k[i], dd = live * Z.d[i], raw = Z.k[i] * (cp[i] + cv[i] * age - q[i] - wind[i] - home) + Z.d[i] * (vc - v[i]) + cf[i]; tau[i] = live * std::clamp(raw * ke[i], -tmax[i], tmax[i]); limited += std::fabs(raw) > tmax[i]; { const double off = std::fabs(cp[i] + cv[i] * age - q[i] - wind[i]); for (int z = 0; z < 4 && !W.kind; ++z) if (off > OWN[z] * (n == 3 && i < 2 ? .12 : n == 3 ? .20 : .25) * TAU / N && t > own_t[z] + 1) { own_t[z] = t; ++self[z]; } }
      f[i] = fr[i] * heat * (1 + drift[i]) * (F0 + F1 * std::fabs(tau[i])); if (whole && W.kind && (long)(W.tick - W.t_stop) >= brake_t) f[i] += Z.bk[i]; M[i][i] += Z.jm[i] * N * N + (soft_[i] = DT * dd + DT * DT * kk); }
    for (int i = 0; i < n; ++i) { b[i] = soft_[i] * v[i] + DT * (tau[i] - h[i] + J[0][i] * Fx + J[1][i] * Fy); for (int j = 0; j < n; ++j) b[i] += (M[i][j] - (i == j ? soft_[i] : 0)) * v[j]; }
    double w[3], ch = 1; std::copy(v, v + n, w); for (int k = 0; k < (n == 1 ? 1 : 30) && ch > 1e-5; ++k) { ch = 0; for (int i = 0; i < n; ++i) { const double w0 = w[i]; double r = b[i]; for (int j = 0; j < n; ++j) if (j != i) r -= M[i][j] * w[j]; r = r > DT * f[i] ? r - DT * f[i] : r < -DT * f[i] ? r + DT * f[i] : 0; w[i] = r / M[i][i]; ch = std::max(ch, std::fabs(w[i] - w0)); } }
    for (int i = 0; i < n; ++i) { acc[i] = (w[i] - v[i]) / DT; v[i] = w[i]; q[i] += DT * v[i]; const double go = tau[i] - Z.jm[i] * N * N * acc[i]; wind[i] = go / K[i] + .5 * lash[i] * std::clamp(go / .3, -1., 1.); const double iq = tau[i] / N / Z.kt[i]; P += tau[i] * v[i] + 1.5 * .09 * iq * iq * (i ? 1 : .5); if (!(std::fabs(v[i]) < 200)) { std::fprintf(stderr, "life: diverged\n"); std::exit(1); } }
    // ---- supply: one-way battery, capacitors, clamp at 5 V above it
    double amps = P / Vb; if (amps > 0) { double left = .5 * Z.Cb * (Vb * Vb - Z.V * Z.V); if (left > P * DT) { Vb = std::sqrt(Vb * Vb - 2 * P * DT / Z.Cb); amps = 0; } else Vb = Z.V - .03 * amps; } else { Vb = std::min(Z.V + 5, std::sqrt(Vb * Vb - 2 * P * DT / Z.Cb)); amps = 0; }
    // ---- supervisor's own readings
    for (int i = 0; i < n; ++i) { double e = q[i] + ecc[i][0] * std::sin(q[i] + ecc[i][1]) + ecc[i][2] * std::sin(2 * q[i] + ecc[i][3]) + noise * g.q(); e = std::floor(e / TAU * 16384) / 16384 * TAU; in.j[i].enc_ok = 1; if (e_bad[i].hit(t)) { badleft[i] = 1 + (int)(3 * g.u()); last_ev[4] = t; } if (badleft[i]) { --badleft[i]; in.j[i].enc_ok = 0; } if (e_spike[i].hit(t)) { e = g.u(-TAU / 2, TAU / 2); last_ev[4] = t; } in.j[i].enc = (float)e; in.j[i].rep_new = 0; }
    while (!reps.empty() && reps.front().at <= t) { auto &r = reps.front(); auto &x = in.j[r.j]; x.rep_new = 1; x.rep_pos = (float)r.pos; x.rep_tau = (float)r.tau; x.rep_age_s = (float)(t + DT - r.asked); x.count = r.n; x.fault = 0; reps.pop_front(); }
    in.poll = std::fabs(t - asked_at) < .5 * DT; in.volts = (float)(Vb * 1.01 + .1 * g.q() + (e_glitch.hit(t) ? 10 : 0)); in.amps = (float)(amps * 1.02 + .2 * g.q());
    if (e_force.hit(t) && !W.kind && W.armed && plan_t > t0 && plan_t < t0 + T) forced = wc.track_n; if (forced) { W.c.j[0].hi = -1e9f; }
    const int k0 = W.kind; wt_step(&W, &in, &out); for (int i = 0; i < n; ++i) { in.j[i].cmd_new = in.j[i].rep_new = 0; }
    if (forced) { --forced; W.c.j[0].hi = 1e9f; } if (!k0 && W.kind) { begun = t; kind0 = W.kind; still = 0; was_forced = W.why == WT_LIMIT; for (int e = 0; e < 5; ++e) near_[e] = t - last_ev[e] < (e == 3 ? 3 : .5); }
    // First version (count=0): the arm carries on, the program gets 25 ms more. Now: wait until the brakes have stopped every joint and whatever caused it is over.
    bool quiet_ = true; for (int i = 0; i < n; ++i) quiet_ = quiet_ && std::fabs(v[i]) < .01; still = quiet_ ? still + 1 : 0; const long gone_ms = W.kind ? (long)(W.tick - W.t_stop) : 0;
    const bool over = W.kind && (whole ? gone_ms >= 150 && ((still >= 50 && t > bump_end && t > pause_until && t > block_until) || gone_ms > 5000) : gone_ms >= 25);
    if (over) { bool gone = false; for (int i = 0; i < n; ++i) gone |= out.reset[i]; if (was_forced) { ++planted; planted_drops += gone; } else { ++(gone ? stops : soft)[W.why]; if (gone && kind0 == WT_HOLD) ++turned[W.why]; } for (int e = 0; e < 5; ++e) during[W.why][e] += near_[e]; off_s += t - begun;
      if (gone && C["list"] > 0 && !was_forced) { char z[160]; std::snprintf(z, sizeof z, "%s[%.3f,%d,%d,%d,%ld,%d,%.3f]", drops.empty() ? "" : ",", begun, W.why, kind0, W.later, (long)(W.t_reset - W.t_stop), W.joint, std::min(1e4, begun - last_ev[2])); drops += z; } }
    if (over || (s % 10000 == 9999 && !W.kind)) { for (int i = 0; i < n; ++i) for (int r = 0; r < 4; ++r) { const double x = W.j[i].seen[r]; top[r][i] = std::max(top[r][i], x); const int k = std::clamp((int)std::floor(20 * std::log10(std::max(x, 1e-4) / 1e-3)), 0, 79); ++hist[(r * 3 + i) * 80 + k]; W.j[i].seen[r] = 0; } topg = std::max(topg, (double)W.top_miss); topa = std::max(topa, (double)W.top_amps); topv = std::max(topv, (double)W.top_volts); }
    if (over) { wt_init(&W, &wc); out = wt_out{}; }
    if (over && whole) { double z0[3] = {}, h0[3]; reps.clear(); asked_at = -1; rate = 1; for (double &x : ca) x = 0; plan_t = t0 = t; T = .2; rest = 0; model.inverse(q, z0, z0, h0); for (int i = 0; i < n; ++i) { v[i] = 0; cv[i] = 0; cf[i] = h0[i]; q0[i] = q1[i] = cp[i] = q[i] + wind[i] + home; } }      // start again from where the brakes left it
  }
  std::printf("{\"unit\":%d,\"hours\":%.6g,\"stops\":[", id, steps * DT / 3600); for (int i = 0; i < WT_NWHY; ++i) std::printf("%s%ld", i ? "," : "", stops[i]);
  std::printf("],\"holds\":["); for (int i = 0; i < WT_NWHY; ++i) std::printf("%s%ld", i ? "," : "", soft[i]); std::printf("],\"during\":["); for (int i = 0; i < WT_NWHY; ++i) { std::printf("%s[", i ? "," : ""); for (int e = 0; e < 5; ++e) std::printf("%s%ld", e ? "," : "", during[i][e]); std::printf("]"); }
  std::printf("],\"top\":["); for (int r = 0; r < 4; ++r) { std::printf("%s[", r ? "," : ""); for (int i = 0; i < n; ++i) std::printf("%s%.5g", i ? "," : "", top[r][i]); std::printf("]"); }
  std::printf("],\"turned\":["); for (int i = 0; i < WT_NWHY; ++i) std::printf("%s%ld", i ? "," : "", turned[i]); std::printf("],\"drops\":[%s],\"stopped_s\":%.4g,\"planted\":[%ld,%ld", drops.c_str(), off_s, planted, planted_drops);
  std::printf("],\"missed\":%.4g,\"amps\":%.4g,\"volts\":%.4g,\"self\":[%ld,%ld,%ld,%ld],\"limited_ms\":%ld,\"moves\":%ld", topg, topa, topv, self[0], self[1], self[2], self[3], limited, moves); if (C["hist"] > 0) { std::printf(",\"hist\":["); for (size_t i = 0; i < hist.size(); ++i) std::printf("%s%ld", i ? "," : "", hist[i]); std::printf("]"); } std::printf("}\n"); std::fflush(stdout); }
int main(int argc, char **argv) { Cfg C; for (int i = 1; i < argc; ++i) { std::string s = argv[i]; auto e = s.find('='); if (e == std::string::npos) return 2; std::string k = s.substr(0, e), x = s.substr(e + 1); if (C.a.count(k)) { char *p = x.data(); while (*p) { C.a[k].push_back(std::strtod(p, &p)); if (*p == ',') ++p; } } else if (C.v.count(k)) C.v[k] = std::atof(x.c_str()); else { std::fprintf(stderr, "life: unknown key %s\n", k.c_str()); return 2; } }
  for (int u = 0; u < (int)C["units"]; ++u) unit(C, (int)C["unit0"] + u); return 0; }
