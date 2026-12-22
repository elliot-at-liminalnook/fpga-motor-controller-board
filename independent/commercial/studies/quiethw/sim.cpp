// SPDX-License-Identifier: MIT
// Fast finger simulator with a quiet, noisy or coarse current sensor. The bench's own mechanics (plant.hpp mech()),
// the task law of studies/tasks, and a one-axis current loop. No transistor switching: the vendor-code runs cover that.
// Three kinds of current trouble, separately: slow (true current wanders below noise_hz), white (a fresh error on every
// reading), rounded (whole codes). Readings are per phase, at the present rotor angle, then combined as a drive does.
#include "plant.hpp"
#include "law.hpp"
#define ACT(X) \
  X(Jm, 1e-6) X(Jl, 0) X(N, 1) X(K, 1e4) X(Dg, 0) X(lash, 0) X(f0, 0) X(f1, 0) X(cog1, 0) X(cogk1, 7) X(cog2, 0) X(cogk2, 42) X(cogp, 0) \
  X(kt, .02) X(imax, 5) X(wall, 0) X(gap, 0) X(wk, 2500) X(wc, 0) X(arm, .035) X(grav, 0) X(tconst, 0) X(w0, 0) X(th0, 0) \
  X(text, 0) X(tx0, 1e9) X(tx1, 1e9) X(ecc, 0) X(eccp, 0) X(T, 1) X(h, 1e-5) X(dec, 10) X(seed, 1) X(bm, 14) \
  X(r, .365) X(l, 900e-6) X(v, 24) X(pp, 7) X(bw, 1000) X(bias, 0) X(ramp, 0) X(slow, 0) X(slow_hz, 100) X(white, 0) X(lsb, 0) X(ideal, 0) X(ext_hz, 0) X(ext_n, 0) X(ext_lat, 2e-4)
struct Act {
#define X(n, d) double n = d;
  ACT(X)
#undef X
  bool set(const char *k, double u) {
#define X(n, d) if (!std::strcmp(k, #n)) { n = u; return true; }
    ACT(X)
#undef X
    return false; } };
// ext_*: a separate precise current sensor read 4,000 times a second by a helper, which slowly corrects the request.
// white: amperes RMS per phase reading. lsb: amperes per code. ramp: A/s of zero drift. ideal: 1 = perfect current source.
extern "C" int quiet_run(const char *spec, double *out, int cap, double *sum) {
  Act a; task::Par p; { std::string s(spec); size_t i = 0; while (i < s.size()) { size_t e = s.find(' ', i); if (e == std::string::npos) e = s.size(); std::string w = s.substr(i, e - i); i = e + 1; if (w.empty()) continue;
      size_t q = w.find('='); if (q == std::string::npos) return -1; std::string k = w.substr(2, q - 2); double v = std::strtod(w.c_str() + q + 1, nullptr); if (!(w[0] == 'a' ? a.set(k.c_str(), v) : p.set(k.c_str(), v))) return -2; } }
  bm::Plant P; auto &m = P.me; m.Jm = a.Jm; m.Jl = a.Jl; m.geared = a.N != 1 || a.lash > 0; m.N = a.N; m.K = a.K; m.D = a.Dg; m.lash = a.lash; m.f0 = a.f0; m.f1 = a.f1; m.tconst = a.tconst; m.grav = a.grav;
  if (a.cog1 > 0) { m.cog_k = {a.cogk1, a.cogk2}; m.cog_a = {a.cog1, a.cog2}; m.cog_p = {a.cogp, 2 * a.cogp + 1}; }
  m.wall = a.wall > 0; m.wpos = a.gap; m.wk = a.wk; m.wc = a.wc; m.wr = a.arm; P.w = a.w0; P.th = a.th0 * a.N; P.thl = a.th0; P.wl = a.w0 / a.N;
  task::Split s; s.init(p); bm::Rng r, rq; r.seed(uint64_t(a.seed), 11); rq.seed(uint64_t(a.seed), 12);
  const long every = std::max(1L, std::lround(1 / (p.loop_hz * a.h))), n = std::lround(a.T / a.h), dec = long(a.dec); const double T = every * a.h;
  auto word = [&](double x) { double y = x + a.ecc * std::sin(x + a.eccp), c = std::ldexp(1., int(a.bm)) / bm::TAU; return a.bm > 0 ? (std::floor(y * c) + .5) / c : y; };
  // current loop: gains for bandwidth bw, one update of calculation delay, as in the drives modelled
  const double Kp = bm::TAU * a.bw * a.l, Ki = bm::TAU * a.bw * a.r * T; double integ = 0, u0 = 0, u1 = 0, i = 0, ou = 0, held = 0, fp = 0; int rows = 0;
  const double e = std::exp(-bm::TAU * a.slow_hz * a.h), q = a.slow * std::sqrt(1 - e * e), th3 = bm::TAU / 3; double sq = 0, ea = 0, fix = 0; long nq = 0, en = 0; const long ek = std::lround(1 / (4000 * a.h)), el4 = std::lround(a.ext_lat / a.h); std::deque<std::pair<long, double>> line;
  for (long k = 0; k < n; ++k) { double t = k * a.h; P.ext = t >= a.tx0 && t < a.tx1 ? a.text : 0; ou = e * ou + (a.slow > 0 ? q * r.g() : 0); const double off = a.bias + a.ramp * t + ou;
    if (k % every == 0) { double want = held + fix; held = std::clamp(s.tick(t, word(P.th) / a.N, word(P.thl), P.force, T) / (p.N * p.kt), -a.imax, a.imax);
      if (a.ideal > 0) i = held; else {
        double im = 0, el = a.pp * P.th + a.cogp; for (int j = 0; j < 3; ++j) { double c = -std::sin(el - j * th3), x = i * c + a.white * rq.g(); if (a.lsb > 0) x = a.lsb * std::floor(x / a.lsb + .5); im += 2. / 3 * x * c; }
        double er = want - im; integ = std::clamp(integ + Ki * er, -.57 * a.v, .57 * a.v); u0 = u1; u1 = std::clamp(Kp * er + integ, -.57 * a.v, .57 * a.v); if (t > p.t0 + .1) { sq += (i - want + fix) * (i - want + fix); ++nq; } } }
    if (a.ideal <= 0) i += a.h * (u0 - a.r * i - p.kt / 1.5 * P.w) / a.l;
    if (a.ext_hz > 0) { ea += i + off; ++en; if ((k + 1) % ek == 0) { line.push_back({k + el4, held - ea / en + a.ext_n * rq.g()}); ea = 0; en = 0; }
      while (!line.empty() && line.front().first <= k) { fix = std::clamp(fix + bm::TAU * a.ext_hz * line.front().second / 4000, -.5, .5); line.pop_front(); } }
    double x = i + off; P.mech(a.h, a.kt * x); fp = std::max(fp, P.force); if (!(std::fabs(P.w) < 1e6)) return -3;
    if (k % dec == 0 && rows < cap) { double *z = out + 7 * rows++; z[0] = t; z[1] = P.force; z[2] = P.thl; z[3] = P.wl; z[4] = P.th; z[5] = x; z[6] = P.tout; } }
  sum[0] = fp; sum[1] = nq ? std::sqrt(sq / nq) : 0; return rows; }
