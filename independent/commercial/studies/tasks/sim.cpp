// SPDX-License-Identifier: MIT
// Removal study plant: the bench's own mechanics (plant.hpp mech()) driven by a
// current source with chosen defects. No switching, so thousands of runs are cheap.
#include "../../bench/plant.hpp"
#include "law.hpp"
#define ACT_PARAMS(X) \
  X(Jm, 1e-6) X(Jl, 0) X(N, 1) X(K, 1e4) X(Dg, 0) X(lash, 0) X(f0, 0) X(f1, 0) X(visc, 0) X(cog1, 0) X(cogk1, 7) X(cog2, 0) X(cogk2, 42) X(cogp, 0) \
  X(kt, .02) X(imax, 5) X(bias, 0) X(noise, 0) X(noise_hz, 100) X(bw, 0) X(calc, 0) \
  X(wall, 0) X(gap, 0) X(wk, 2500) X(wc, 0) X(arm, .035) X(grav, 0) X(tconst, 0) X(w0, 0) X(th0, 0) \
  X(text, 0) X(tx0, 1e9) X(tx1, 1e9) \
  X(bm, 0) X(bo, 0) X(ecc, 0) X(eccp, 0) X(T, 1) X(h, 1e-5) X(dec, 10) X(seed, 1)
struct Act {
#define X(n, d) double n = d;
  ACT_PARAMS(X)
#undef X
  bool set(const char *k, double v) {
#define X(n, d) if (!std::strcmp(k, #n)) { n = v; return true; }
    ACT_PARAMS(X)
#undef X
    return false; } };
// out: rows of t, force, thl, wl, th, current, tout. sum: peak force, contact time, detect time, peak residual, peak |thl|, peak current, commands sent
extern "C" int task_run(const char *spec, double *out, int cap, double *sum) {
  Act a; task::Par p; { std::string s(spec); size_t i = 0; while (i < s.size()) { size_t e = s.find(' ', i); if (e == std::string::npos) e = s.size(); std::string w = s.substr(i, e - i); i = e + 1; if (w.empty()) continue;
      size_t q = w.find('='); if (q == std::string::npos) return -1; std::string k = w.substr(2, q - 2); double v = std::strtod(w.c_str() + q + 1, nullptr); if (!(w[0] == 'a' ? a.set(k.c_str(), v) : p.set(k.c_str(), v))) return -2; } }
  bm::Plant P; auto &m = P.me; m.Jm = a.Jm; m.Jl = a.Jl; m.geared = a.N != 1 || a.lash > 0; m.N = a.N; m.K = a.K; m.D = a.Dg; m.lash = a.lash; m.f0 = a.f0; m.f1 = a.f1; m.fm.b = a.visc; m.tconst = a.tconst; m.grav = a.grav;
  if (a.cog1 > 0) { m.cog_k = {a.cogk1, a.cogk2}; m.cog_a = {a.cog1, a.cog2}; m.cog_p = {a.cogp, 2 * a.cogp + 1}; }
  m.wall = a.wall > 0; m.wpos = a.gap; m.wk = a.wk; m.wc = a.wc; m.wr = a.arm;
  P.w = a.w0; P.th = a.th0 * a.N; P.thl = a.th0; P.wl = a.w0 / a.N;
  task::Split s; s.init(p); bm::Rng r; r.seed(uint64_t(a.seed), 11);
  const long every = std::max(1L, std::lround(1 / (p.loop_hz * a.h))), n = std::lround(a.T / a.h), dec = long(a.dec); const double T = every * a.h;
  auto word = [&](double x, double bits) { double y = x + a.ecc * std::sin(x + a.eccp); if (bits <= 0) return y; double c = std::ldexp(1., int(bits)) / bm::TAU; return (std::floor(y * c) + .5) / c; };
  double want = 0, held = 0, i = 0, ou = 0, e = std::exp(-bm::TAU * a.noise_hz * a.h), q = a.noise * std::sqrt(1 - e * e), lag = a.bw > 0 ? 1 - std::exp(-bm::TAU * a.bw * a.h) : 1; int rows = 0;
  double fp = 0, tc = -1, far = 0, ip = 0;
  for (long k = 0; k < n; ++k) { double t = k * a.h; P.ext = t >= a.tx0 && t < a.tx1 ? a.text : 0;
    if (k % every == 0) { if (a.calc > 0) want = held; double u = s.tick(t, word(P.th, a.bm) / a.N, word(P.thl, a.bo), P.force, T) / (p.N * p.kt); u = std::clamp(u, -a.imax, a.imax); held = u; if (a.calc <= 0) want = u; }
    ou = e * ou + (a.noise > 0 ? q * r.g() : 0); i += (want - i) * lag; double x = i + a.bias + ou; P.mech(a.h, a.kt * x);
    fp = std::max(fp, P.force); if (tc < 0 && P.force > 0) tc = t; far = std::max(far, std::fabs(P.thl)); ip = std::max(ip, std::fabs(x));
    if (!(std::fabs(P.w) < 1e6)) return -3;
    if (k % dec == 0 && rows < cap) { double *z = out + 7 * rows++; z[0] = t; z[1] = P.force; z[2] = P.thl; z[3] = P.wl; z[4] = P.th; z[5] = x; z[6] = P.tout; } }
  sum[0] = fp; sum[1] = tc; sum[2] = s.law.tdet; sum[3] = s.law.resmax; sum[4] = far; sum[5] = ip; sum[6] = double(s.sent); return rows; }
