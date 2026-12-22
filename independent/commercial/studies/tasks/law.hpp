// SPDX-License-Identifier: MIT
// One task law for every controller. sim.cpp runs it on an actuator model;
// wrap.cpp runs the same text in front of a real drive's code in the bench.
// It sees sampled angles and force readings only, never the plant's truth.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <deque>
#include <vector>
namespace task {
constexpr double TWO_PI = 6.283185307179586;
enum { FORCE = 1, SLIP, DETECT, WALL, TRACK, HOLD, BALANCE, LAND };
// name, default. Output-side SI units unless said otherwise.
#define TASK_PARAMS(X) \
  X(kind, 1) X(t0, .06) X(N, 1) X(arm, .035) X(kt, .02) X(imax, 5) \
  X(K, 0) X(D, 0) X(Ki, 0) X(tff, 0) X(jff, 0) X(q0, 0) \
  X(f0h, 0) X(f1h, 0) X(comp, 0) \
  X(sens, 0) X(ki, 0) X(ilim, 1) X(thr, 1e9) X(vapp, 0) X(fhold, 0) X(retreat, 0) X(amp, 0) X(hz, 1) \
  X(prof, 0) X(nud, 0) X(trim, 0) X(ktrim, 0) X(f_pre, 1.5) X(f_new, 3) X(t_slip, .4) \
  X(fv, 200) X(place, 0) X(where, 0) X(outer_hz, 1000) X(delay_s, 0) X(native, 0) X(loop_hz, 20000) \
  X(s_hz, 1000) X(s_win, .001) X(s_lat, 0) X(s_noise, 0) X(s_gain, 0) X(s_off, 0) X(seed, 1)
struct Par {
#define X(n, d) double n = d;
  TASK_PARAMS(X)
#undef X
  bool set(const char *k, double v) {
#define X(n, d) if (!std::strcmp(k, #n)) { n = v; return true; }
    TASK_PARAMS(X)
#undef X
    return false; } };
struct Cmd { double q = 0, v = 0, K = 0, D = 0, ff = 0; };        // output side: torque = K(q-qm) + D(v-vm) + ff
struct Speed { double x = 0, v = 0; bool on = false;             // critically damped alpha-beta tracker, stable at any rate
  void put(double a, double T, double hz) { if (!on) { x = a; v = 0; on = true; return; } double r = std::exp(-TWO_PI * hz * T), e;
    x += v * T; e = a - x; x += (1 - r * r) * e; v += (1 - r) * (1 - r) / T * e; } };
struct Unwrap { double last = 0, sum = 0; bool on = false;
  double put(double word, double cpr) { if (on) sum += std::remainder(word - last, cpr); last = word; on = true; return sum * TWO_PI / cpr; } };
struct Gauss { uint64_t s = 1; double u() { uint64_t x = (s += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return ((x ^ (x >> 31)) >> 11) * 0x1p-53; }
  double g() { return std::sqrt(-2 * std::log(1 - u())) * std::cos(TWO_PI * u()); } };
struct Pad {   // cheap force sensor: average over s_win, one word every 1/s_hz, delivered s_lat later
  std::deque<std::pair<double, double>> h; std::deque<std::pair<double, double>> out; double area = 0, next = 0, val = 0; long n = 0; Gauss r;
  void put(double t, double F, double T, const Par &p) { area += F * T; h.push_back({t + T, area}); while (h.size() > 2 && h[1].first < t + T - p.s_win) h.pop_front();
    if (t >= next - 1e-9) { next += 1 / p.s_hz; double w = std::max(1e-12, h.back().first - h.front().first), m = h.size() > 1 ? (area - h.front().second) / w : F;
      out.push_back({t + p.s_lat, m * (1 + p.s_gain) + p.s_off + p.s_noise * r.g()}); }
    while (!out.empty() && out.front().first <= t + 1e-12) { val = out.front().second; ++n; out.pop_front(); } } };
struct Law {
  Par p; double I = 0, Iq = 0, zero = 0, zsum = 0, zt = 0, tdet = -1, qdet = 0, tq = 0, dir = 1; long seen = -1, trig = 0; Cmd c; double res = 0, resmax = 0;
  double fric(double d, double load) const { return p.comp * d * (p.f0h + p.f1h * std::fabs(load)); }
  static double ramp(double x) { return std::clamp(x, 0., 1.); }
  static double level(double t) { static const double L[6] = {0, .05, .1, .3, 1, .1}; if (t < 0) return 0; int k = std::min(4, int(t / .4)); return L[k] + (L[k + 1] - L[k]) * ramp((t - .4 * k) / .06); }
  // Force to ask for. prof 1-3 are jobs 3, 10 and 5 of PROTOCOL.md: a 1 gf nudge on 4.5 N, a 5 Hz wave, and a light-strong-light grip (GRIP.md times).
  double ask(double u) const { switch (int(p.prof)) {
      case 1: return 4.5 * ramp(u / .15) + (u >= .45 && u < .65 ? p.nud : 0);
      case 2: return ramp(u / .06) + (u >= .3 ? .1 * std::sin(TWO_PI * 5 * (u - .3)) : 0);
      case 3: { const double g = .00980665; return u < .44 ? g * ramp(u / .06) : g + (4 - g) * (ramp((u - .44) / .15) - ramp((u - .79) / .15)); }
      default: return level(u); } }
  Cmd force(double F, double Fm, bool fresh, double T, double d) { double tau = F * p.arm;
    // one sum per word used: a 1 kHz host reading a 20,000/s pad once summed 1/20,000 s per 1 ms step and was 20 times too slow
    if (p.sens && fresh) I = std::clamp(I + p.ki / std::min(p.s_hz, 1 / T) * (F - Fm) * p.arm, -p.ilim, p.ilim);
    return {0, 0, 0, p.D, zero + tau + (p.sens ? I : 0) + fric(d, tau)}; }
  // qm, vm: the angle and speed this decision may use. Fm: latest force word.
  Cmd step(double t, double qm, double vm, double Fm, long nF, double T) {
    double u = t - p.t0; bool fresh = nF != seen; seen = nF; int k = int(p.kind);
    if (u < 0 && p.trim > 0) {   // free-air zero: hang on a soft virtual spring just clear of the object; the torque it needs is the drive's own error
      double q = -p.trim * ramp(t / .05), e = q - qm; if (t > .5 * p.t0) { zsum += (p.ktrim * e - p.D * vm) * T; zt += T; zero = zsum / zt; } return c = {q, 0, p.ktrim, p.D, 0}; }
    if (u < 0) return c = (k == HOLD || k == BALANCE || k == LAND) ? Cmd{0, 0, p.K, p.D, p.tff} : Cmd{};
    if (k == FORCE) { double F = ask(u); dir = p.prof < 1 && u >= 1.6 ? -1 : int(p.prof) == 2 && u >= .3 ? std::tanh(std::cos(TWO_PI * 5 * (u - .3)) / .1) : 1; return c = force(F, Fm, fresh, T, dir); }
    if (k == SLIP) { double F = u < p.t_slip ? p.f_pre * ramp(u / .06) : p.f_new; return c = force(F, Fm, fresh, T, 1); }
    if (k == TRACK) { double w = TWO_PI * p.hz, r = ramp(u / .25), q = r * p.amp * std::sin(w * u), v = r * p.amp * w * std::cos(w * u), a = -w * w * q;
      return c = {q, v, p.K, p.D, p.jff * a + fric(std::tanh(v / (.05 * p.amp * w)), 0)}; }
    if (k == HOLD || k == BALANCE || k == LAND) { Iq = std::clamp(Iq - p.Ki * qm * T, -p.ilim, p.ilim); return c = {0, 0, p.K, p.D, p.tff + Iq}; }
    // DETECT and WALL: creep forward, notice contact, then back off or press
    if (tdet < 0) { double q = p.vapp * u; c = {q, p.vapp, p.K, p.D, fric(1, 0)};
      double tau = p.K * (q - qm) + p.D * (p.vapp - vm), F = tau / p.arm, a = 1 - std::exp(-TWO_PI * 150 * T); res += a * (F - res);
      double x = p.sens ? Fm : res; if (p.sens || u > .04) {  // without a sensor, wait out the starting jerk
        resmax = std::max(resmax, x); if (x > p.thr) { tdet = t; qdet = qm; } }
      if (tdet < 0) return c; }
    double s = t - tdet;
    if (k == DETECT) { double r = ramp(s / .03); return c = {qdet - p.retreat * r, r < 1 ? -p.retreat / .03 : 0, p.K, p.D, fric(-1, 0)}; }
    return c = force(p.fhold, Fm, fresh, T, 1); }
};
// Splits the law between a robot computer and the drive, with sampling and delay.
struct Split {
  Par p; Law law; Pad pad; Speed sm, so, hs, ho; std::deque<std::pair<double, Cmd>> line; Cmd now; double next = 0; long sent = 0; bool fresh = false;
  void init(const Par &q) { *this = Split(); p = q; law.p = q; pad.r.s = uint64_t(q.seed) * 7919 + 17; }
  static double inner(const Cmd &c, double q, double v) { return c.K * (c.q - q) + c.D * (c.v - v) + c.ff; }
  // one drive tick: motor angle/N, output angle, true pad force at the sensor. Returns output torque request.
  double tick(double t, double qm, double qo, double F, double T) {
    pad.put(t, F, T, p); sm.put(qm, T, p.fv); if (p.place > 0) so.put(qo, T, p.fv); const bool o = p.place > 0; fresh = false;
    double q = o ? qo : qm, v = p.place == 1 ? so.v : sm.v;       // 0 motor, 1 output, 2 output position with motor speed
    if (p.where < 1) { now = law.step(t, q, v, pad.val, pad.n, T); fresh = true; return lim(inner(now, q, v)); }
    const double H = 1 / p.outer_hz;
    if (t >= next - 1e-9) { next += H; hs.put(qm, H, std::min(p.fv, .3 * p.outer_hz)); if (o) ho.put(qo, H, std::min(p.fv, .3 * p.outer_hz)); double hv = p.place == 1 ? ho.v : hs.v;
      Cmd c = law.step(t, q, hv, pad.val, pad.n, H); if (p.where > 1) c = {0, 0, 0, 0, lim(inner(c, q, hv))}; line.push_back({t + p.delay_s, c}); }
    while (!line.empty() && line.front().first <= t + 1e-9) { now = line.front().second; line.pop_front(); ++sent; fresh = true; }
    return lim(inner(now, q, v)); }
  double lim(double x) const { double m = p.imax * p.kt * p.N; return std::clamp(x, -m, m); }
};
}  // namespace task
