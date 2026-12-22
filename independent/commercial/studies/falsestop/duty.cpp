// SPDX-License-Identifier: MIT. OUR SIMULATION. Copy of studies/guard/count.cpp (snap/SHA256SUMS) with additions marked FALSESTOP:
// - env=1 writes, for every minute and joint, what the winding saw: the largest and smallest speed at each level of current, and the mean squared current. rates.py lays any motor over it.
// - a supply that can or cannot take current back, with or without a resistor, for one arm, and for two arms that are the same machine at two moments (branch=2).
// - gap0=1 switches the old formula for motor mismatch off, so that the drive check left here is the angle jump alone. Card rules are untouched.
// Hours of ordinary, healthy work, watched by several arrangements at once. The arm, friction, plan and disturbances are those of
// studies/watcher/life.cpp (snapshot 2026-12-22 06:57:48 UTC, hash in snap/SHA256SUMS), rewritten so that the whole machine can be copied.
// Every arrangement sees the SAME healthy machine. When one of them stops it, the machine is copied and only the copy is stopped: brakes, host and
// resets are followed to the end there, once more with dead brakes, and once with a plain hold for comparison. The original carries on, so one push
// gives one incident per arrangement and all arrangements are judged on identical pushes. usage: count key=value ...  One JSON line per machine.
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <map>
#include <string>
#include <vector>
#include "snap/guard/arm.hpp"
#include "snap/guard/snap/watcher.h"
#include "snap/guard/guard.h"
#include "snap/guard/drivecheck.h"
constexpr double DT = 1e-3, TAU = 6.283185307179586, F0 = .4057, F1 = .0965, LASH = .00576;
static double N = 8; static int PP[3] = {7, 7, 7};      // FALSESTOP: pack=1 gives the package's arm its own gear and motors
static std::map<std::string, double> C = {
  {"arm", 1}, {"unit0", 0}, {"units", 1}, {"hours", 1}, {"stream", 1}, {"hz", 250}, {"snap_ms", 1.12}, {"back_ms", 1.54}, {"snap_jit_ms", .12},
  // disturbances per hour, all our choices. faster: these come that many times as often; study.py divides by it again, cause by cause
  {"faster", 1}, {"loss", 1e-4}, {"block_h", 1}, {"block_ms", 4}, {"pause_h", 4}, {"pause_ms", 10}, {"bump_h", 20}, {"bump_n", 10}, {"bump_max", 60}, {"lean", .1}, {"spike_h", 1}, {"bad_h", 1}, {"wire_h", 1}, {"wire_ms", .3},
  {"wrong_load", .05}, {"load_max", 1}, {"load_sd", .05}, {"cold", 1.5}, {"warm", .8}, {"noise", 1e-4}, {"speed", 1}, {"brake_ms", 20}, {"brake_nm", 1},
  {"r_lo", -.05}, {"r_hi", .45}, {"r_tol", .25}, {"r_mid", 1.2}, {"emf0", 0}, {"v_sd", .15}, {"jump_khz", 15}, {"plant_drop_h", 0}, {"only", 63},      // only: which arrangements to run, one bit each
   {"env", 0}, {"trace_s", 0}, {"rail_w", 0}, {"gap0", 1}, {"cap_mf", 2.4}, {"law_scale", 1}, {"cross_scale", 1}, {"fast_scale", 1}, {"track_scale", 1}, {"over_scale", 1}, {"pack", 0}};
struct Gen { uint64_t s = 1; uint64_t e() { uint64_t x = (s += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
  double u() { return (e() >> 11) * 0x1p-53; } double u(double a, double b) { return a + (b - a) * u(); } double g() { return std::sqrt(-2 * std::log(1 - u())) * std::cos(TAU * u()); } double x(double m) { return -m * std::log(1 - u()); } };
static float tab[65536], wave[4097];
static double sn(double x) { x *= 4096 / TAU; const double f = std::floor(x); const int k = (int)f & 4095; return wave[k] + (x - f) * (wave[k + 1] - wave[k]); }      // sine from a table, error below 1e-6
struct Event { double per_h = 0, next = 1e300; void start(Gen &g, double r) { per_h = r; next = 0; draw(g, 0); } void draw(Gen &g, double t) { next = per_h > 0 ? t + g.x(3600 / per_h) : 1e300; } bool hit(Gen &g, double t) { if (t < next) return false; draw(g, t); return true; } };
struct Kind { int n; double l[3], m[3], c[3], I[3], jm[3], K[3], imax[3], kt[3], k[3], d[3], vmax[3], amax[3], V, bk[3], r[3]; };
// pack=1: the arm of studies/package/spec.py (read 2026-12-22). Shoulder: M8325s, 60 A. Elbow and wrist: be8108, 20 A. 14:1 everywhere. The shoulder of this arm needs up to 21 N.m to hold its
// load and be8108 gives 17, so it gets the heavy joint's motor (OUR CHOICE). Motors: studies/gearing/catalog.py. Links, load, motion and pushes as before. Stiffness 400 and 100 N.m/rad and damping as spec.py
static const Kind PACK = {3, {.35, .30, .10}, {2.1, 1.2, .3}, {.225, .20, .05}, {.025, .012, .0008}, {5.43e-4, 1.2e-4, 1.2e-4}, {1614, 1614, 1614}, {60, 20, 20}, {.083, .06148, .06148}, {400, 100, 100}, {14.9, 3.66, 3.66}, {5, 7, 6}, {30, 60, 60}, 37.8, {37.8, 7, 7}, {.024, .091, .091}};
static const Kind KINDS[2] = {
  {1, {.4}, {17.6}, {.1}, {.024}, {3.1e-4}, {21762}, {60}, {.08}, {400}, {13}, {6.5}, {60}, 42, {37.8}, {.044}},
  {3, {.35, .30, .10}, {2.1, 1.2, .3}, {.225, .20, .05}, {.025, .012, .0008}, {3.125e-4, 5.6e-5, 5.6e-5}, {21762, 5440, 1614}, {60, 30, 20}, {.08, .05, .05}, {540, 240, 36}, {14.4, 3.6, .96}, {5, 7, 6}, {30, 60, 60}, 36, {45, 16, 3}, {.044, .1, .1}}};
static FILE *ENV = nullptr, *TRACE = nullptr; static double C_cap = 2.4;      // FALSESTOP
static double C_sub = 15, C_mid = 1.2; static const Kind *Z; constexpr int n = JOINTS;      // JOINTS: 3 for the arm, 1 for the heavy joint. Fixed when compiled, for speed
constexpr int BINS = 30;      // FALSESTOP
struct Env { float hi[3][BINS], lo[3][BINS], i2[3], we_top[3], regen_w, rail[6]; void clear() { for (int i = 0; i < 3; ++i) { for (int k = 0; k < BINS; ++k) hi[i][k] = -1e9f, lo[i][k] = 1e9f; i2[i] = we_top[i] = 0; } regen_w = 0; for (float &x : rail) x = 0; } };
// one supply: battery through a diode when it refuses returned current. on: volts above the battery where the resistor switches in; off 2 V lower
struct Rail { double back, on, ohm; double v = 0; bool lit = false; void step(double V, double watts, double C) { if (v == 0) v = V; double e = .5 * C * v * v - watts * DT; if (v >= V + on) lit = true; if (v < V + on - 1) lit = false; if (ohm > 0 && lit) e -= v * v / ohm * DT; v = std::sqrt(std::max(e, 1.) * 2 / C); if (v < V) v = V; if (back > 0 && v > V) v = V + (v - V) * std::exp(-DT / (.03 * C)); } };
static double mj(double u) { u = std::clamp(u, 0., 1.); return u * u * u * (10 - 15 * u + 6 * u * u); }
static double mjv(double u) { return u <= 0 || u >= 1 ? 0 : 30 * u * u * (1 - u) * (1 - u); }
static double mja(double u) { return u <= 0 || u >= 1 ? 0 : 60 * u * (1 - u) * (1 - 2 * u); }

// ---- arrangements. follow: on a stop the host asks each joint to hold where it is, slowing with it. Otherwise it runs its plan down to zero in slow_s.
enum { OLD, FIXED, INDRIVE, OUTPUT, GRADED, COMBINED, NARR };
static const char *NAME[] = {"old", "a", "b", "c", "d", "f"};
static const double SLOW[] = {.02, 0, 0, 0, 0, 0};
struct Arr { int type; wt W; wt_out wo{}; gd G; gd_out go{}; bool drv[3] = {};
  bool old() const { return type <= FIXED; } bool indrive() const { return type == INDRIVE || type == COMBINED; }
  int kind() const { return old() ? W.kind : G.state; } int why() const { return old() ? W.why : 20 + G.why; } int joint() const { return old() ? W.joint : G.joint; } bool brake() const { return old() ? wo.brake : go.brake; } bool reset(int i) const { return old() ? wo.reset[i] : go.reset[i]; }
  void init(int t); void tick(const wt_in &a, const gd_in &b, const bool *f) { if (old()) wt_step(&W, &a, &wo); else { gd_in x = b; if (indrive()) for (int i = 0; i < n; ++i) { drv[i] |= f[i]; if (drv[i]) x.j[i].wire = 1; } else for (int i = 0; i < n; ++i) x.j[i].wire = 0; gd_step(&G, &x, &go); } } };
void Arr::init(int t) { type = t; std::memset(drv, 0, sizeof drv); wo = wt_out{}; go = gd_out{}; const bool arm = n == 3; const double cs = C["cross_scale"], fs = C["fast_scale"], ts = C["track_scale"], os = C["over_scale"], ls = C["law_scale"];
  static const float tr[2][3] = {{.10f}, {.08f, .10f, .12f}}, fa[2][3] = {{1.5f}, {1.2f, 2.f, 2.5f}}, ov[2][3] = {{10}, {9, 11, 11}}, cr[2][3] = {{.020f}, {.017f, .018f, .021f}};      // studies/watcher/results/limits.json, read 2026-12-22 07:00 UTC
  static const float law[2][3] = {{8}, {8, 4, 1.5f}};
  static const float wo_[2][3] = {{13}, {12, 15, 15}};      // f: speed only as a wide last-resort pause. A wide position rule was tried on development machines: 88 more pauses per 500 h, nothing caught      // guard rules: chosen on development machines, see results/limits.json
  if (old()) { wt_cfg w{}; w.joints = n; w.track_n = w.fast_n = w.over_n = w.cross_n = w.volts_n = 2; w.sensor_n = 5; w.amps_n = 3; w.tick_s = 1e-3f; w.coast_s = .02f; w.silent_n = 3; w.host_s = .25f; w.volts = 1e9f; w.amps = 1e9f; w.grip_s = .02f; w.cut_s = 5e-3f;
    if (type == FIXED) w.calm_s = .30f, w.settle_s = .15f; for (int i = 0; i < n; ++i) w.j[i] = {tr[arm][i], fa[arm][i], ov[arm][i], cr[arm][i], -1e9f, 1e9f}; wt_init(&W, &w); return; }
  gd_cfg g{}; g.joints = n; g.track_n = g.fast_n = g.over_n = g.proof_n = 2; g.sensor_n = 5; g.silent_n = 3; g.wire_n = 3; g.tick_s = 1e-3f; g.coast_s = .02f; g.host_s = .25f; g.grip_s = .03f; g.graded = type != OUTPUT; g.vote = type == COMBINED; if (type == COMBINED) g.host_s = .10f;
  const unsigned S_ = GD_BIT(GD_SILENT) | GD_BIT(GD_DRIVE), W_ = GD_BIT(GD_WIRE), X = GD_BIT(GD_CROSS) | GD_BIT(GD_SENSOR), L = GD_BIT(GD_LAW), M = GD_BIT(GD_TRACK) | GD_BIT(GD_FAST) | GD_BIT(GD_OVER) | GD_BIT(GD_HOST);
  if (type == INDRIVE || type == COMBINED) g.silent_n = 12;      // the fault wire tells of a dead drive or a cut cable, so silence alone may last 48 ms
  g.rules = type == INDRIVE ? S_ | W_ : type == OUTPUT ? S_ | X : type == GRADED ? S_ | X | L | M : S_ | X | L | W_ | GD_BIT(GD_OVER) | GD_BIT(GD_HOST);
  for (int i = 0; i < n; ++i) { const float tm = (float)(Z->kt[i] * Z->imax[i] * N); g.j[i] = {(float)(tr[arm][i] * ts), (float)(fa[arm][i] * fs), (float)(ov[arm][i] * os), (float)(cr[arm][i] * cs), (float)(law[arm][i] * ls), -1e9f, 1e9f, (float)Z->k[i], (float)Z->d[i], (float)(1 / Z->K[i]), tm}; if (type == COMBINED) g.j[i].over = wo_[arm][i]; } gd_init(&G, &g); }

struct Rep { double due, at; int j; bool taken; double pos, vel, asked, tau, jit; uint32_t n; };
struct World { Gen g; Links real, model; double fr[3], lash[3], K[3], cal0[3], cal1[3], ecc[3][4], home, drift[3] = {}, tmax[3], ke[3], rerr[3], verr[3], ferr[3], m0r, m0m;
  double q[3] = {}, v[3] = {}, q0[3] = {}, q1[3] = {}, t0 = 0, T = 1, rest = 0, cp[3], cv[3] = {}, cf[3] = {}, ca[3] = {}, tau[3] = {}, wind[3] = {}, plan_t = 0, asked_at = -1, nextc = 0, pause_until = -1, block_until = -1, load_next = 0, tip = 0, told = 0, bump_end = -1, bump_t0 = 0, bump_d = 1, bump_a = 0, bump_f = 0, heat = 1.5, qm[3] = {}, vm[3] = {};
  bool lean = false, planned_drop = false; int badleft[3] = {}, wireleft[3] = {}; uint32_t cyc = 0; long moves = 0, bumps = 0; std::deque<Rep> reps; Event pause, block, bump, bad[3], spike[3], wire[3]; double last[6] = {-9, -9, -9, -9, -9, -9}; long s = 0; dc D[3]; bool dfault[3] = {}; double top_gap[3] = {}, top_share[3] = {}, was[3] = {}; bool first[3] = {true, true, true}; int why_d[3] = {}; wt_in a{}; gd_in b{};
  double hold[3] = {}; Env env; double fi[3] = {}, fw[3] = {}; Rail rail[6] = {{1, 1e9, 0}, {0, 2.4, .5}, {0, 5, 1.5}, {0, 1e9, 0}, {0, 3, 1.}, {0, 2.4, .5}}      /* the fifth: the package's own clamp, 1 ohm from +3 V */; std::vector<float> past; size_t at_ = 0;      // FALSESTOP. Last one: this arm plus its own power 97 s earlier
  double t() const { return s * DT; }
  void step(const Arr *S, double begun, bool dead); };
static World *make(int id) { World *W = new World; World &w = *W; Gen &g = w.g; g.s = (uint64_t)C["stream"] * 1000003 + (uint64_t)id * 7919 + 4242; for (int i = 0; i < 9; ++i) g.e(); g.s = g.e(); const double f = C["faster"];
  w.pause.start(g, f * C["pause_h"]); w.block.start(g, f * C["block_h"]); w.bump.start(g, f * C["bump_h"]); for (int i = 0; i < 3; ++i) { w.bad[i].start(g, f * C["bad_h"]); w.spike[i].start(g, f * C["spike_h"]); w.wire[i].start(g, f * C["wire_h"]); }
  for (int i = 0; i < n; ++i) { w.model.l[i] = w.real.l[i] = Z->l[i]; w.model.m[i] = Z->m[i]; w.model.c[i] = Z->c[i]; w.model.I[i] = w.real.I[i] = Z->I[i]; w.real.m[i] = Z->m[i] * (1 + .03 * g.g()); w.real.c[i] = Z->c[i] * (1 + .02 * g.g()); }
  w.m0r = w.real.m[0]; w.m0m = w.model.m[0]; w.home = 1e-3 * g.g();
  for (int i = 0; i < n; ++i) { w.fr[i] = g.u(.5, 1.5); w.lash[i] = LASH * g.u(.3, 1.5); w.K[i] = Z->K[i] * g.u(.5, 1.5); w.cal0[i] = .8 * w.fr[i] * (1 + .15 * g.g()); w.cal1[i] = .8 * w.fr[i] * (1 + .15 * g.g()); w.ecc[i][0] = .0015; w.ecc[i][1] = g.u(-3, 3); w.ecc[i][2] = .0007; w.ecc[i][3] = g.u(-3, 3); w.tmax[i] = Z->kt[i] * Z->imax[i] * N; w.ke[i] = 1 + .01 * g.g();
    w.rerr[i] = C["r_lo"] + (C["r_hi"] - C["r_lo"]) * g.u(); w.verr[i] = C["v_sd"] * g.g(); w.ferr[i] = .03 * g.g();                                    // what the in-drive voltage check does not know: hot copper, dead time, magnet strength. ESTIMATES
    dc_cfg d{}; d.dt = (float)(1e-3 / C["jump_khz"]); d.max_speed = (float)(2.5 * Z->vmax[i] * N); d.flux = (float)(Z->kt[i] / (1.5 * PP[i])); d.pp = PP[i]; static const double lim[3] = {150, 150, 150}; d.emf_lim = (float)(C["emf0"] > 0 ? C["emf0"] : lim[n == 3 ? i : 0]); d.r = (float)(C["r_mid"] * Z->r[i]); d.r_tol = (float)C["r_tol"]; d.jump_n = 10; d.emf_n = (int)std::lround(2 * C["jump_khz"]); d.sum_n = 10; dc_init(&w.D[i], &d); }
  if (n == 3) { w.real.ik(.4, .05, 0, true, w.q0); std::copy(w.q0, w.q0 + 3, w.q1); } std::copy(w.q0, w.q0 + n, w.q); std::copy(w.q, w.q + n, w.cp); std::copy(w.q, w.q + n, w.qm); return W; }

void World::step(const Arr *S, double begun, bool dead) { const double t = s * DT; const Kind &z_ = *Z; const bool stopping = S && S->kind();
  if (pause.hit(g, t)) { pause_until = t + 1e-3 * g.x(C["pause_ms"]); last[0] = pause_until; } if (block.hit(g, t)) { block_until = t + 1e-3 * g.x(C["block_ms"]); last[1] = block_until; }
  if (t > bump_end && bump.hit(g, t)) { ++bumps; bump_t0 = t; lean = g.u() < C["lean"]; bump_d = lean ? g.u(1, 3) : g.u(.05, .4); bump_end = t + bump_d; bump_a = g.u(0, TAU); bump_f = lean ? g.u(5, 20) : std::min(C["bump_max"], g.x(C["bump_n"])); last[2] = bump_end; }
  if (t >= load_next && t > t0 + T && !stopping) { const bool was = tip > 0; load_next = t + g.u(10, 60); const double M = C["load_max"] * (n == 3 ? g.u(0, 1) : g.u(.3, 1)); tip = g.u() < .4 && n == 3 ? 0 : M; told = g.u() < C["wrong_load"] ? (was ? told : 0) : tip * (1 + C["load_sd"] * g.g()); last[3] = t;
    if (n == 1) { real.m[0] = m0r * tip; model.m[0] = m0m * (told > 0 ? told : .3); } else { real.tip = tip; model.tip = std::max(0., told); } }
  if (s % 1000 == 0) { heat = C["warm"] + (C["cold"] - C["warm"]) * std::exp(-std::fmod(t, 3600) / 900); for (int i = 0; i < n; ++i) drift[i] += .02 * (-drift[i]) + .02 * g.g(); }
  if (plan_t > t0 + T + rest) { std::copy(q1, q1 + n, q0); t0 = plan_t; ++moves; for (int k = 0; k < 50; ++k) { if (n == 3) { double r = g.u(.28, .62), a_ = g.u(-.9, .9), ph = g.u(-.5, .5); if (!real.ik(r * std::cos(a_) + .1 * std::cos(ph), r * std::sin(a_) + .1 * std::sin(ph), ph, true, q1)) continue; } else q1[0] = g.u(-.7, .7); break; }
    const double f = C["speed"] * g.u(.3, 1.); T = .15; for (int i = 0; i < n; ++i) { double D_ = std::fabs(q1[i] - q0[i]); T = std::max({T, 1.875 * D_ / z_.vmax[i] / f, std::sqrt(5.77 * D_ / z_.amax[i]) / f}); }
    for (int k = 0; k < 12; ++k) { bool ok = true; for (int z = 1; z < 10 && ok; ++z) { double a_[3], b_[3], c_[3], h[3]; for (int i = 0; i < n; ++i) { double D_ = q1[i] - q0[i]; a_[i] = q0[i] + D_ * mj(.1 * z); b_[i] = D_ * mjv(.1 * z) / T; c_[i] = D_ * mja(.1 * z) / T / T; } model.inverse(a_, b_, c_, h); for (int i = 0; i < n; ++i) ok = ok && std::fabs(h[i] + z_.jm[i] * N * N * c_[i]) < .8 * tmax[i]; } if (ok) break; T *= 1.15; } rest = g.u() < .3 ? g.u(0, 2) : g.u(0, .3); }
  // ---- host. After a stop it learns of it one cycle later
  const double hz = C["hz"], per = 1 / hz, ploss = C["loss"];
  if (t >= nextc - 1e-9) { nextc += per; ++cyc; const bool up = t >= pause_until, lost = t < block_until, told_ = stopping && t > begun + 1e-3;
    if (up) { double x[3], y[3], h[3], acc[3] = {}; double ff[3];
      if (told_ && SLOW[S->type] <= 0) { const double fade = std::max(0., 1 - (t - begun) / .1); double z0[3] = {}, qk[3]; for (int i = 0; i < n; ++i) { x[i] = qm[i]; y[i] = vm[i] * fade; qk[i] = qm[i]; } model.inverse(qk, z0, z0, h); std::copy(h, h + n, ff); if (fade <= 0) for (int i = 0; i < n; ++i) { x[i] = hold[i]; y[i] = 0; } else std::copy(qm, qm + n, hold); }
      else { const double rate = told_ ? std::max(0., 1 - (t - begun) / SLOW[S->type]) : 1, u = (plan_t + rate * .8e-3 - t0) / T, um = (plan_t + rate * (.8e-3 + .5 * per) - t0) / T; double am[3], bm[3]; for (int i = 0; i < n; ++i) { double D_ = q1[i] - q0[i]; x[i] = q0[i] + D_ * mj(u); y[i] = rate * D_ * mjv(u) / T; am[i] = q0[i] + D_ * mj(um); bm[i] = rate * D_ * mjv(um) / T; acc[i] = rate * rate * D_ * mja(um) / T / T; } model.inverse(am, bm, acc, h); plan_t += per * rate;
        for (int i = 0; i < n; ++i) ff[i] = h[i] + z_.jm[i] * N * N * acc[i] + std::tanh(bm[i] / .03) * (cal0[i] * F0 + cal1[i] * F1 * std::fabs(h[i])); }
      for (int i = 0; i < n; ++i) { if (!lost && g.u() >= ploss) { cp[i] = x[i]; cv[i] = y[i]; cf[i] = ff[i]; ca[i] = 0; }      /* its own age: one age for all joints restarted a lost order, which looked like a disobedient drive */ if (!lost && g.u() >= ploss) { a.j[i].cmd_new = b.j[i].cmd_new = 1; a.j[i].cmd_pos = b.j[i].cmd_pos = (float)x[i]; a.j[i].cmd_vel = b.j[i].cmd_vel = (float)y[i]; b.j[i].cmd_ff = (float)ff[i]; b.j[i].cmd_age_s = (float)DT; } }
      asked_at = t + 1e-3; for (int i = 0; i < n; ++i) if (!lost && g.u() >= ploss && !(S && S->reset(i))) { const double off = 1e-3 * C["snap_ms"] + (g.u() < .3 ? g.x(1e-3 * C["snap_jit_ms"]) : -5e-5 * g.u()); reps.push_back({t + 1e-3 * C["snap_ms"], t + std::max(1e-3 * C["back_ms"], 1e-3 * C["snap_ms"] + DT), i, false, 0, 0, 0, 0, off - 1e-3 * C["snap_ms"], cyc}); } } }
  // ---- drive and arm
  double M[MAXN][MAXN], h[MAXN], b_[3], f[3], J[2][MAXN], so[3], Fx = 0, Fy = 0; real.terms(q, v, M, h); if (t < bump_end) { double w = lean ? std::min({1., (t - bump_t0) / .1, (bump_end - t) / .1}) : std::sin(TAU / 2 * (t - bump_t0) / bump_d); Fx = bump_f * w * std::cos(bump_a); Fy = bump_f * w * std::sin(bump_a); real.jac(q, J); } else std::memset(J, 0, sizeof J);
  const bool grip = stopping && !dead && t - begun >= 1e-3 * C["brake_ms"] - 1e-9;
  for (int i = 0; i < n; ++i) { const double age = std::min(ca[i], .02), vc = ca[i] < .02 ? cv[i] : 0, live = !(S && (S->reset(i) || S->drv[i])), kk = live * z_.k[i], dd = live * z_.d[i], raw = z_.k[i] * (cp[i] + cv[i] * age - q[i] - wind[i] - home) + z_.d[i] * (vc - v[i]) + cf[i]; tau[i] = live * std::clamp(raw * ke[i], -tmax[i], tmax[i]);
    f[i] = fr[i] * heat * (1 + drift[i]) * (F0 + F1 * std::fabs(tau[i])) + (grip ? z_.bk[i] * C["brake_nm"] : 0); M[i][i] += z_.jm[i] * N * N + (so[i] = DT * dd + DT * DT * kk); }
  for (auto &r : reps) if (!r.taken && t >= r.due - .5 * DT) { r.taken = true; r.asked = t; r.pos = q[r.j] + wind[r.j] + home + v[r.j] * r.jit; r.vel = v[r.j]; r.tau = tau[r.j]; }      // position, speed and torque of one and the same moment, as a drive reports them
  for (int i = 0; i < n; ++i) { b_[i] = so[i] * v[i] + DT * (tau[i] - h[i] + J[0][i] * Fx + J[1][i] * Fy); for (int j = 0; j < n; ++j) b_[i] += (M[i][j] - (i == j ? so[i] : 0)) * v[j]; }
  double w[3], ch = 1, acc[3]; std::copy(v, v + n, w); for (int k = 0; k < (n == 1 ? 1 : 30) && ch > 1e-5; ++k) { ch = 0; for (int i = 0; i < n; ++i) { const double w0 = w[i]; double r = b_[i]; for (int j = 0; j < n; ++j) if (j != i) r -= M[i][j] * w[j]; r = r > DT * f[i] ? r - DT * f[i] : r < -DT * f[i] ? r + DT * f[i] : 0; w[i] = r / M[i][i]; ch = std::max(ch, std::fabs(w[i] - w0)); } }
  for (int i = 0; i < n; ++i) { acc[i] = (w[i] - v[i]) / DT; v[i] = w[i]; q[i] += DT * v[i]; const double go = tau[i] - z_.jm[i] * N * N * acc[i]; wind[i] = go / K[i] + .5 * lash[i] * std::clamp(go / .3, -1., 1.); if (!(std::fabs(v[i]) < 200)) { std::fprintf(stderr, "count: diverged\n"); std::exit(1); } }
  for (double &x : ca) x += DT;
  // ---- what the drive's own checks and the card see
  const double noise = C["noise"], fast_ = 1; (void)fast_;
  for (int i = 0; i < n; ++i) { const double iq = tau[i] / N / z_.kt[i], we = PP[i] * N * v[i], flux = z_.kt[i] / (1.5 * PP[i]), gap = C["gap0"] > 0 ? 0 : ((rerr[i] + 1 - C_mid) * z_.r[i] * iq + verr[i] * std::clamp(iq, -1., 1.) + ferr[i] * flux * we) / flux; top_gap[i] = std::max(top_gap[i], std::fabs(gap)); D[i].fault = 0; D[i].top_share = 0; const double x1 = (q[i] + wind[i]) * N, x0 = was[i]; was[i] = x1; const bool plain = std::fabs(x1 - x0) < .02 && std::fabs(gap) < dc_room(&D[i].c, (float)iq);      /* nothing can start to count: one call says it all */ const int sub = first[i] || plain ? 1 : (int)C_sub; first[i] = false;
    for (int k = 1; k <= sub; ++k) { const double x = x0 + (x1 - x0) * k / sub; dc_judge(&D[i], (float)(x - TAU * std::floor(x / TAU + .5)), (float)gap, (float)iq, 0); }      // at the drive's own rate, 15 kHz. Once per ms, a push past 20 rad/s looked like a slipped sensor
    dfault[i] = D[i].fault != 0; why_d[i] = D[i].fault; top_share[i] = std::max(top_share[i], (double)D[i].top_share);
    double e = q[i] + ecc[i][0] * sn(q[i] + ecc[i][1]) + ecc[i][2] * sn(2 * q[i] + ecc[i][3]) + noise * tab[g.e() >> 48]; e = std::floor(e / TAU * 16384) / 16384 * TAU; int ok = 1; if (bad[i].hit(g, t)) { badleft[i] = 1 + (int)(3 * g.u()); last[4] = t; } if (badleft[i]) { --badleft[i]; ok = 0; } if (spike[i].hit(g, t)) { e = g.u(-TAU / 2, TAU / 2); last[4] = t; }
    int wr = 0; if (wire[i].hit(g, t)) { wireleft[i] = 1 + (int)(g.x(C["wire_ms"]) / 1.); last[5] = t; } if (wireleft[i]) { --wireleft[i]; wr = 1; }
    a.j[i].enc_ok = b.j[i].enc_ok = ok; a.j[i].enc = b.j[i].enc = (float)e; a.j[i].rep_new = b.j[i].rep_new = 0; b.j[i].wire = wr; }
  if (!S && ENV) { double P = 0; for (int i = 0; i < n; ++i) { const double iq = tau[i] / N / z_.kt[i], we = PP[i] * N * v[i], k = 1 - std::exp(-DT * TAU * 150); fi[i] += k * (iq - fi[i]); fw[i] += k * (we - fw[i]); P += tau[i] * v[i] + 1.5 * z_.r[i] * iq * iq;      // FALSESTOP
      const double sg = fi[i] < 0 ? -1 : 1; const int b_ = std::min(BINS - 1, (int)(std::fabs(fi[i]) / z_.imax[i] * BINS)); env.hi[i][b_] = std::max(env.hi[i][b_], (float)(sg * fw[i])); env.lo[i][b_] = std::min(env.lo[i][b_], (float)(sg * fw[i])); env.i2[i] += (float)(iq * iq / 60000); env.we_top[i] = std::max(env.we_top[i], (float)std::fabs(fw[i])); }
    if (TRACE && t < C["trace_s"]) { float z[6]; for (int i = 0; i < n; ++i) z[2 * i] = (float)(tau[i] / N / z_.kt[i]), z[2 * i + 1] = (float)(PP[i] * N * v[i]); std::fwrite(z, 4, 2 * n, TRACE); }
    if (past.empty()) past.assign(97000, 0.f); const double old_ = past[at_]; past[at_] = (float)P; at_ = (at_ + 1) % past.size(); env.regen_w = std::max(env.regen_w, (float)-P);
    for (int k = 0; k < 6; ++k) { rail[k].step(z_.V, k == 5 ? P + old_ : P, 1e-3 * C_cap * (k == 5 ? 2 : 1)); env.rail[k] = std::max(env.rail[k], (float)(rail[k].v - z_.V)); }
    if (s % 60000 == 59999) { std::fwrite(&env, sizeof env, 1, ENV); env.clear(); } else if (s == 0) { const Env e_ = env; env.clear(); env.i2[0] = e_.i2[0]; } }
  while (!reps.empty() && reps.front().at <= t) { auto &r = reps.front(); auto &x = a.j[r.j]; auto &y = b.j[r.j]; x.rep_new = y.rep_new = 1; x.rep_pos = y.rep_pos = (float)r.pos; y.rep_vel = (float)r.vel; x.rep_tau = y.rep_tau = (float)r.tau; x.rep_age_s = y.rep_age_s = (float)(t + DT - r.asked); x.count = y.count = r.n; x.fault = y.fault = S && S->drv[r.j]; qm[r.j] = r.pos - home; vm[r.j] = r.vel; reps.pop_front(); }
  a.poll = b.poll = std::fabs(t - asked_at) < .5 * DT; a.volts = (float)z_.V; a.amps = 1; ++s; }

struct End { bool removed = false, before_grip = false; double removed_ms = -1, travel[3] = {}; bool alarm = false; };
static End aftermath(const World &w, const Arr &A, bool dead, bool pause_only) {      // follow one stop to its end, on a copy
  World x = w; Arr a = A; if (pause_only) { a.init(GRADED); a.G.c.rules = 0; a.G.state = GD_PAUSE; a.G.t_stop = a.G.tick; a.G.o.brake = 1; } const double begun = w.t() - DT; End e; double q0[3]; std::copy(x.q, x.q + n, q0); int still = 0;
  for (long k = 0; k < 5000; ++k) { x.step(&a, begun, dead); if (!pause_only) a.tick(x.a, x.b, x.dfault); for (int i = 0; i < n; ++i) { x.a.j[i].cmd_new = x.a.j[i].rep_new = x.b.j[i].cmd_new = x.b.j[i].rep_new = 0; }
    bool quiet = true; for (int i = 0; i < n; ++i) { e.travel[i] = std::max(e.travel[i], std::fabs(x.q[i] - q0[i])); quiet = quiet && std::fabs(x.v[i]) < .01; if (!pause_only && (a.reset(i) || a.drv[i]) && !e.removed) { e.removed = true; e.removed_ms = 1e3 * (x.t() - begun); e.before_grip = e.removed_ms <= C["brake_ms"]; } } still = quiet ? still + 1 : 0; e.alarm |= !a.old() && a.go.alarm;
    if (k >= 300 && still >= 50 && x.t() > x.bump_end && x.t() > x.pause_until && x.t() > x.block_until) break; if (dead && k >= 1000 && still >= 50) break; }
  return e; }

int main(int argc, char **argv) { for (int i = 1; i < argc; ++i) { std::string s = argv[i]; auto e = s.find('='); if (e == std::string::npos || !C.count(s.substr(0, e))) { std::fprintf(stderr, "count: unknown key %s\n", s.c_str()); return 2; } C[s.substr(0, e)] = std::atof(s.c_str() + e + 1); }
  { Gen g; g.s = 99; for (float &x : tab) x = (float)g.g(); for (int k = 0; k <= 4096; ++k) wave[k] = (float)std::sin(k * TAU / 4096); } if ((C["arm"] > 0) != (n == 3)) { std::fprintf(stderr, "count: wrong binary for this arm\n"); return 2; } Z = &KINDS[n == 3]; if (C["pack"] > 0) { if (n != 3) return 2; Z = &PACK; N = 14; PP[0] = 20; PP[1] = PP[2] = 21; } C_sub = C["jump_khz"]; C_mid = C["r_mid"]; C_cap = C["cap_mf"]; if (C["rail_w"] > 0) { Rail x[4] = {{1, 1e9, 0}, {0, 2.4, .5}, {0, 5, 1.5}, {0, 1e9, 0}}; for (auto &y : x) { for (int k = 0; k < 10; ++k) y.step(Z->V, -C["rail_w"], 1e-3 * C_cap); std::printf("%.6f\n", y.v); } return 0; }      // test_falsestop: 10 ms of returned power
  if (C["env"] > 0) { char f_[300]; const char *d_ = std::getenv("ENVDIR"); std::snprintf(f_, sizeof f_, "%s/env.%d.%05d.bin", d_ ? d_ : ".", n, (int)C["unit0"]); ENV = std::fopen(f_, "wb"); if (!ENV) return 3; if (C["trace_s"] > 0) { std::snprintf(f_, sizeof f_, "%s/trace.%d.%05d.f32", d_ ? d_ : ".", n, (int)C["unit0"]); TRACE = std::fopen(f_, "wb"); } } const long steps = std::lround(C["hours"] * 3600 / DT);
  const int only = (int)C["only"]; for (int u = 0; u < (int)C["units"]; ++u) { World *W = make((int)C["unit0"] + u); World &w = *W; Arr A[NARR]; double block[NARR]; for (int k = 0; k < NARR; ++k) { A[k].init(k); block[k] = -1; } std::string inc[NARR]; double top[6][3] = {}, wtop[4][3] = {}; Event plant; plant.start(w.g, C["plant_drop_h"]);
    for (long s = 0; s < steps; ++s) { w.step(nullptr, 0, false); const double t = w.t(); const bool planted = plant.hit(w.g, t);
      for (int k = 0; k < NARR; ++k) { if (!(only >> k & 1)) continue; Arr &a = A[k]; if (planted && !a.kind()) { if (a.old()) a.W.c.j[0].cross = -1; else a.G.c.j[0].cross = -1, a.G.c.rules |= GD_BIT(GD_CROSS); } a.tick(w.a, w.b, w.dfault); if (!a.kind()) continue;
        if (t > block[k]) { const End e = aftermath(w, a, false, false), d = aftermath(w, a, true, false), r = aftermath(w, a, false, true); double more = 0, fall = 0; for (int i = 0; i < n; ++i) { more = std::max(more, e.travel[i] - r.travel[i]); fall = std::max(fall, d.travel[i] - r.travel[i]); }
          int cause = -1; static const int order[] = {2, 1, 0, 5, 4, 3}; for (int c : order) if (cause < 0 && t - w.last[c] < (c == 3 ? 3 : .5)) cause = c;
          char z[200]; std::snprintf(z, sizeof z, "%s[%.3f,%d,%d,%d,%d,%d,%.1f,%.4f,%.4f,%.4f,%d]", inc[k].empty() ? "" : ",", t, cause, a.why(), a.joint(), e.removed, e.before_grip, e.removed_ms, more, fall, r.travel[0], d.removed); inc[k] += z; }
        block[k] = std::max(t + 2, w.bump_end + .5); a.init(k); }                          // same incident until 2 s pass without a stop, and the push is over
      for (int i = 0; i < n; ++i) { w.a.j[i].cmd_new = w.b.j[i].cmd_new = 0; }
      if (s % 1000 == 999) { for (int i = 0; i < n; ++i) { for (int r = 0; r < 6; ++r) top[r][i] = std::max(top[r][i], (double)A[GRADED].G.j[i].seen[r]); for (int r = 0; r < 4; ++r) wtop[r][i] = std::max(wtop[r][i], (double)A[OLD].W.j[i].seen[r]); } } }
    std::printf("{\"unit\":%d,\"hours\":%.6g,\"faster\":%g,\"moves\":%ld,\"bumps\":%ld,\"incidents\":{", (int)C["unit0"] + u, steps * DT / 3600, C["faster"], w.moves, w.bumps); for (int k = 0; k < NARR; ++k) std::printf("%s\"%s\":[%s]", k ? "," : "", NAME[k], inc[k].c_str());
    auto arr = [&](const char *nm, double (*x)[3], int R) { std::printf(",\"%s\":[", nm); for (int r = 0; r < R; ++r) { std::printf("%s[", r ? "," : ""); for (int i = 0; i < n; ++i) std::printf("%s%.4g", i ? "," : "", x[r][i]); std::printf("]"); } std::printf("]"); };
    std::printf("}"); arr("top", top, 6); arr("old_top", wtop, 4); std::printf(",\"gap\":[%.4g,%.4g,%.4g],\"share\":[%.4g,%.4g,%.4g]}\n", w.top_gap[0], w.top_gap[1], w.top_gap[2], w.top_share[0], w.top_share[1], w.top_share[2]); std::fflush(stdout); delete W; }
  return 0; }
