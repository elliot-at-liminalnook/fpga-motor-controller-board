// SPDX-License-Identifier: MIT (each drive library it loads keeps its own licence)
// One finger, one force job, one real drive's control code. The switched bridge of
// bench/ is replaced by its cycle average, which makes a run about ten times cheaper.
// test_showdown.py compares this file with the full switched bench.
// Mechanics: copied from bench/plant.hpp (gear, Dahl friction, spring) with the soft
// fingertip and object of studies/fingers/finger.c. Laws: F is the cascade of finger.c,
// T is the force law of studies/tasks/law.hpp. The laws never see the plant's truth.
#include <dlfcn.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <vector>
#include "../../bench/bm_ext.h"
constexpr double TAU = 6.283185307179586;
#define PARS(X) \
  /* finger */ X(N,10) X(Jm,5e-7) X(Jl,5e-5) X(K,2) X(Dg,0) X(f0,0) X(f1,0) X(pre,2e-3) X(cog1,0) X(cogk1,7) X(cog2,0) X(cogk2,42) X(cogp,0) X(arm,.035) \
  /* object */ X(d1,4e-4) X(p,1) X(skin,0) X(cc,0) X(wc,0) X(gap,0) X(creep,0) X(tcreep,.3) \
  /* motor */ X(pp,7) X(R,.35) X(L,9e-4) X(kt,.02) X(vbus,24) X(imax,5) X(the0,0) X(th0,0) X(path,.015) \
  /* reading of current: amperes per code, fast and slow noise in codes */ X(apc,.0201) X(fast,0) X(slow,0) X(slow_hz,100) /* share of the slow noise's power common to all phases; noise with equal power in every octave, 1 to 3000 Hz, codes */ X(common,0) X(pink,0) X(o1,0) X(o2,0) X(o3,0) X(g1,0) X(g2,0) X(g3,0) X(inl,0) X(late,0) \
  X(mount,0) X(ecc,0) X(eccp,0) X(enc_lat,0) \
  /* what the user would enter */ X(rerr,0) X(lerr,0) X(kterr,0) X(offerr,0) X(bw,1000) \
  /* perfect source and its planted defects */ X(ibias,0) X(iwhite,0) X(iwhite_T,1e-3) X(islow,0) X(istep,0) X(ibw,0) X(coarse,0) \
  /* pad sensor */ X(stau,1e-3) X(soff,0) X(sgain,0) X(snoise,.002) \
  /* helper */ X(law,0) X(Ts,1e-3) X(delay,1e-3) X(fscale,1) X(f0n,0) X(f1n,0) X(ksn,2000) X(skinn,6e-4) X(umax,20) X(native,0) \
  X(ki,.05) X(kp,.2) X(kx,2000) X(kd,30) X(fc,1) X(va,.02) X(thr,.5) X(est,5e-4) X(dith,0) X(dn,2) \
  X(tD,.01) X(tki,30) X(tcomp,0) X(tfv,1000) X(til,.1) \
  /* job */ X(sine,0) X(sine0,.5) X(sinehz,5) X(T0,.06) X(T,1) X(seed,1)
struct Par {
#define X(n, d) double n = d;
  PARS(X)
#undef X
};
static const char *NAMES =
#define X(n, d) #n " "
  PARS(X)
#undef X
  ;
struct Rng { uint64_t s; double sp = 0; bool have = false; void seed(uint64_t a, uint64_t k) { s = a * 0x9e3779b97f4a7c15ULL ^ (k + 1) * 0xd1b54a32d192ed03ULL; have = false; for (int i = 0; i < 4; ++i) u(); }
  uint64_t n() { uint64_t x = (s += 0x9e3779b97f4a7c15ULL); x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
  double u() { return (n() >> 11) * 0x1p-53; }
  double g() { if (have) { have = false; return sp; } double r = std::sqrt(-2 * std::log(1 - u())), a = TAU * u(); sp = r * std::sin(a); have = true; return r * std::cos(a); }
  // sum of 12 uniforms from two draws would be cruder; four 16-bit uniforms per draw, three draws: sigma 1, tails to 6
  double q() { double z = 0; for (int k = 0; k < 3; ++k) { uint64_t x = n(); z += double(x & 65535) + double(x >> 16 & 65535) + double(x >> 32 & 65535) + double(x >> 48); } return z / 65536. - 6 + 6 / 65536.; }
  double q4() { uint64_t x = n(); return (double(x & 65535) + double(x >> 16 & 65535) + double(x >> 32 & 65535) + double(x >> 48) - 131070.) * (1.7320508075688772 / 65536.); } };   // only where 75 readings are averaged
struct Mech { Par a; double th, w = 0, thl = 0, wl = 0, am = 0, al = 0, z = 0, xc = 0, F = 0;
  double pad(double d) const { if (d <= 0) return 0; if (a.p > 1.5) { double q = d / (a.d1 + a.skin); return q * q; } if (a.skin <= 0) return d / a.d1; double q = 2 * d / (a.skin + std::sqrt(a.skin * a.skin + 4 * a.d1 * d)); return q * q; }
  void step(double h, double T) { double wm = w + .5 * h * am, an = th + .5 * h * w, vl = wl + .5 * h * al, b = thl + .5 * h * wl, g = a.K * (an / a.N - b) + a.Dg * (wm / a.N - vl);
    double ss = (a.f0 + a.f1 * std::fabs(g)) / a.N, f = 0; if (ss > 0) { double e = std::exp(-(wm / .5) * (wm / .5)), s0 = ss / a.pre, zs = a.pre, z1 = z; if (wm != 0) { double t = wm > 0 ? zs : -zs; z1 = t + (z - t) * std::exp(-std::fabs(wm) * h / zs); } f = s0 * .5 * (z + z1) + .6 * std::sqrt(s0 * a.Jm) * e * (z1 - z) / h; z = z1; }
    double k = a.cog1 * std::sin(a.cogk1 * an + a.cogp) + (a.cog2 > 0 ? a.cog2 * std::sin(a.cogk2 * an + 2 * a.cogp + 1) : 0), d = b * a.arm - a.gap - xc, v = vl * a.arm; F = 0; if (d > 0) { double Fe = pad(d); F = std::max(0., Fe + a.cc * Fe * v + a.wc * v); }
    if (a.creep > 0) xc = std::max(0., xc + h * (a.creep * std::max(b * a.arm - a.gap, 0.) - xc) / a.tcreep);
    am = (T + k - f - g / a.N) / a.Jm; al = (g - F * a.arm) / a.Jl; double w1 = w + h * am, l1 = wl + h * al; th += h * .5 * (w + w1); thl += h * .5 * (wl + l1); w = w1; wl = l1; } };
struct Speed { double x = 0, v = 0; bool on = false; void put(double a, double T, double hz) { if (!on) { x = a; on = true; return; } double r = std::exp(-TAU * hz * T), e; x += v * T; e = a - x; x += (1 - r * r) * e; v += (1 - r) * (1 - r) / T * e; } };
struct Cmd { double ff = 0, D = 0; };                 // newtons at the pad; output-side damping run inside the drive
struct Helper { Par p; double u = 0, xref = 0, xqold = 0, vh = 0, Fr0 = 0, t = 0, I = 0; int cnt = 0, dc = 0, sg = 1, dir = 1; bool seen = false, back = false, first = true;
  double fric(double F) const { return p.fscale * (p.f0n + p.f1n * std::fabs(F) * p.arm) / p.arm; }
  Cmd step(double Fr, double Fm, double xq) { const double Ts = p.Ts; if (first) { xref = xqold = xq; first = false; } double vraw = (xq - xqold) / Ts; xqold = xq; vh += .4 * (vraw - vh);
    double dF = (Fr - Fr0) / Ts; if (Fr > Fr0 + 1e-9) dir = 1; else if (Fr < Fr0 - 1e-9) dir = -1; Fr0 = Fr; double ub;
    if (p.law > .5) {                                  // T: force feedforward, sum of force error, damping in the drive (tasks/law.hpp force())
      if (Fr <= -1) return {-.3 - fric(0), p.tD}; I = std::clamp(I + p.tki * Ts * (Fr - Fm) * p.arm, -p.til, p.til); return {Fr + I / p.arm + p.tcomp * dir * fric(Fr), p.tD}; }
    if (back || Fr <= -1) { if (!back) { back = true; xref = xq; } double vr = -.10; xref += vr * Ts; if (xref < -.003) { xref = -.003; vr = 0; } ub = p.kx * (xref - xq) + p.kd * (vr - vh) - fric(0) * p.fc * (vr < 0); }
    else { double e = Fr - Fm; if (!seen) { cnt = Fm > .006 ? cnt + 1 : 0; if (cnt >= 2) { seen = true; cnt = 0; } } else { cnt = Fm < .003 ? cnt + 1 : 0; if (cnt >= 5) { seen = false; cnt = 0; } }
      double vl = seen ? .08 : p.va, vr = std::clamp(seen ? p.ki * e : p.va, -vl, vl); if (seen) vr += dF * (1 / p.ksn + (p.skinn + p.est) / (2 * std::sqrt(std::max(Fr, .01))));
      xref += vr * Ts; double lead = (6 + p.umax * .5) / std::max(p.kx, 1.); xref = std::clamp(xref, xq - lead, xq + lead);
      ub = Fr * seen + p.kp * e * seen + p.kx * (xref - xq) + p.kd * (vr - vh) + p.fc * fric(Fr) * std::tanh(vr / (p.thr * 1e-3)); }
    if (++dc >= p.dn) { dc = 0; sg = -sg; } if (p.dith > 0) ub += sg * p.dith * fric(std::max(Fr, 0.)); return {std::clamp(ub, -p.umax, p.umax), 0}; } };
static double sched(const double *s, int n, double t) { if (t <= s[0]) return s[1]; for (int i = 1; i < n; ++i) if (t <= s[2 * i]) { double a = s[2 * i - 2], b = s[2 * i]; return b <= a ? s[2 * i + 1] : s[2 * i - 1] + (s[2 * i + 1] - s[2 * i - 1]) * (t - a) / (b - a); } return s[2 * n - 1]; }
static const bm_api *api = nullptr; static const bm_ext *(*gext)() = nullptr;
static std::vector<double> lags;                      // seconds added to `delay`, one per command, in turn; empty: none
extern "C" void set_lags(const double *x, int n) { lags.assign(x, x + n); }
extern "C" const char *names() { return NAMES; }
extern "C" int open_drive(const char *so) { if (!so || !*so) { api = nullptr; return 0; } void *h = dlopen(so, RTLD_NOW | RTLD_LOCAL); if (!h) return -1; auto g = (const bm_api *(*)())dlsym(h, "bm_get_api"); if (!g) return -2; api = g(); gext = (const bm_ext *(*)())dlsym(h, "bm_get_ext"); return api->abi == BM_ABI ? 0 : -3; }
extern "C" int set_opt(const char *k, double v) { return api ? api->set_option(k, v) : 0; }
// out rows: force, true q current, requested pad force. sum: peak force, first contact, control rate, fault, seconds simulated
extern "C" int run(const double *par, const double *sch, int ns, double *out, int cap, int dec, double *sum) {
  Par a; std::memcpy(static_cast<void *>(&a), par, sizeof a); Mech m; m.a = a; m.th = a.th0; m.thl = a.th0 / a.N; const double x0 = m.thl; m.a.gap = a.gap + x0 * a.arm;
  bm_board b{}; const bm_ext *ext = nullptr; double Tc = 1. / 30000; const double seed = a.seed; Rng rn[3], rs, rf, ri; for (int k = 0; k < 3; ++k) rn[k].seed(uint64_t(seed), k); rs.seed(uint64_t(seed), 5); rf.seed(uint64_t(seed), 6); ri.seed(uint64_t(seed), 7);
  double ou[3], off[3] = {a.o1, a.o2, a.o3}, ge[3] = {a.g1, a.g2, a.g3}; for (double &x : ou) x = rs.g();
  double oc = 0, pw[3][8] = {}; Rng rp; rp.seed(uint64_t(seed), 9); if (a.common > 0) oc = rp.g(); if (a.pink > 0) for (auto &x : pw) for (double &y : x) y = rp.g();   // a stream of its own, so that runs without these stay the same
  auto drift = [&](int l) { double z = a.slow * (a.common > 0 ? std::sqrt(1 - a.common) * ou[l] + std::sqrt(a.common) * oc : ou[l]); if (a.pink > 0) { double s = 0; for (double y : pw[l]) s += y; z += a.pink * s / std::sqrt(8.); } return z; };
  const double PC[3] = {1, -.5, -.5}, PS[3] = {0, .8660254037844386, -.8660254037844386}; double mid = 2048, full = 4096;
  auto bend = [&](int l, double amps) { return a.inl * std::sin(TAU * 5 * (mid + (amps * (1 + ge[l]) + off[l]) / a.apc) / full + 1.3 * l); };   // integral nonlinearity, codes
  auto code = [&](int l, double amps, double n, double inl) { double u = mid + (amps * (1 + ge[l]) + off[l]) / a.apc + inl + a.fast * n + drift(l); return (int32_t)std::clamp(std::floor(u + .5), 0., full - 1); };
  auto wander = [&](double T) { static double e, q, last = -1, lh = -1; if (T != last || lh != a.slow_hz) { last = T; lh = a.slow_hz; e = std::exp(-TAU * a.slow_hz * T); q = std::sqrt(1 - e * e); } if (a.slow > 0) { for (double &x : ou) x = e * x + q * rs.g(); if (a.common > 0) oc = e * oc + q * rp.g(); }
    if (a.pink > 0) { static double pe[8], pq[8], lp = -1; if (T != lp) { lp = T; for (int k = 0; k < 8; ++k) { pe[k] = std::exp(-TAU * std::pow(3000., k / 7.) * T); pq[k] = std::sqrt(1 - pe[k] * pe[k]); } } for (auto &x : pw) for (int k = 0; k < 8; ++k) x[k] = pe[k] * x[k] + pq[k] * rp.g(); } };
  bm_config c{}; bool lag2 = false;
  if (api) { api->board(&b); Tc = b.control_halves * .5 / b.pwm_hz; full = std::ldexp(1, b.adc_bits); mid = b.csa_bias_v / b.adc_vref * full; if (std::fabs(b.latch_halves - b.control_halves) > 0) return -10; if (std::fabs(a.apc / (b.adc_vref / full / (b.shunt_ohm * b.csa_gain)) - 1) > 1e-6) return -14;   // the reading must be scaled as the firmware believes: a mismatch once doubled every current unnoticed. Latch: both drives used here put the new voltage out exactly one period later
    const double flux = a.kt / (1.5 * a.pp); c.pole_pairs = int(a.pp); c.r_ohm = (a.R + a.path) * (1 + a.rerr); c.l_h = a.L * (1 + a.lerr); c.flux_wb = flux * (1 + a.kterr); c.kt_nm_a = 1.5 * c.pole_pairs * c.flux_wb; c.vbus_nominal = a.vbus; c.i_max_a = a.imax; c.v_max_v = a.vbus + 6; c.current_bw_hz = a.bw; c.enc_cpr = 16384; c.enc_sign = 1;
    c.enc_elec_offset_rad = std::remainder(a.the0 - a.pp * a.mount + a.offerr, TAU); c.watchdog_s = .1;
    { double s[3] = {0, 0, 0}; int n = int(.017 / Tc); for (int k = 0; k < n; ++k) { wander(Tc); for (int l = 0; l < 3; ++l) s[l] += code(l, 0, rn[l].q(), bend(l, 0)); } for (int l = 0; l < 3; ++l) c.adc_offset_code[l] = s[l] / n; }   // a zero taken over 17 ms, as moteus takes its own
    if (api->init(&b, &c)) return -11; if (gext) ext = gext(); lag2 = a.enc_lat > 0; }
  Helper H; H.p = a; std::deque<std::pair<double, Cmd>> line; Cmd now; double next = 0, id = 0, iq = 0, id0 = 0, iq0 = 0, Ff = 0, peak = 0, tc = -1, bus = 0, ih = 0, ib = 0, uq = 0, ud = 0, wprev = m.th; Speed sm; bm_tele z{}; double pos0 = 0; bool have = false; int fault = 0, rows = 0;
  double unw = 0, lastw = -1; size_t nc = 0; bool en = false, brk = false; double duty[3] = {0, 0, 0}; std::vector<int32_t> buf(ext ? 3 * ext->n_samples : 3); const int sub = a.coarse > 0 ? 1 : std::max(1, int(std::ceil(Tc / 1.7e-5 - 1e-9))); const double h = Tc / sub; const long n = std::lround((a.T0 + a.T) / Tc); double tnoise = 0, iw = 0, io = ri.g();
  const double ioe = std::exp(-TAU * a.slow_hz * Tc), ioq = std::sqrt(1 - ioe * ioe); (void)bus; (void)uq; (void)ud;
  for (long k = 0; k < n; ++k) { const double t = k * Tc, u = t - a.T0; bool fresh = false;
    double ang = (lag2 ? wprev : m.th) + a.mount; wprev = m.th; ang += a.ecc * std::sin(ang + a.eccp) ; double frac = ang / TAU; frac -= std::floor(frac); uint32_t word = uint32_t(frac * 16384) & 16383; if (lastw >= 0) unw += std::remainder(word - lastw, 16384.); lastw = word; const double qm = unw * TAU / 16384 / a.N;
    if (u >= next - 1e-9) { next += a.Ts; double Fr = sched(sch, ns, u); if (a.sine > 0 && u > a.sine0) Fr += a.sine * std::sin(TAU * a.sinehz * (u - a.sine0)); double Fm = Ff * (1 + a.sgain) + a.soff + a.snoise * rf.g(); const double lag = lags.empty() ? 0 : lags[(size_t(seed) + nc++) % lags.size()]; line.push_back({u + a.delay + lag, H.step(Fr, Fm, qm * a.arm)}); }
    while (!line.empty() && line.front().first <= u + 1e-9) { now = line.front().second; line.pop_front(); fresh = true; }
    sm.put(qm, Tc, a.tfv);
    const double tn = now.ff * a.arm; double want;
    if (!api) { want = std::clamp((tn - now.D * sm.v) / a.N / (a.kt * (1 + a.kterr)), -a.imax, a.imax);
      if (t >= tnoise - 1e-12) { tnoise += a.iwhite_T; iw = ri.g(); } if (a.islow > 0) io = ioe * io + ioq * ri.g();
      double x = want + a.ibias + a.iwhite * iw + a.islow * io; if (a.istep > 0) x = std::floor(x / a.istep + .5) * a.istep; ih += (x - ih) * (a.ibw > 0 ? 1 - std::exp(-TAU * a.ibw * Tc) : 1); iq = ib; ib = ih;   // one period late, like the drives
      for (int s = 0; s < sub; ++s) { m.step(h, a.kt * iq); Ff += h * (m.F - Ff) / a.stau; peak = std::max(peak, m.F); } }
    else { const bool dl = a.law > .5; if (fresh || !have || (dl && a.native < 1)) { bm_cmd K{}; const double Tm = std::clamp(tn / a.N, -c.i_max_a * c.kt_nm_a, c.i_max_a * c.kt_nm_a); if (dl && a.native > 0) { K.mode = BM_IMPEDANCE; K.pos_rad = pos0; K.kd_nm_s_rad = now.D / a.N / a.N; K.ff_nm = Tm; K.max_torque_nm = c.i_max_a * c.kt_nm_a; } else { K.mode = BM_TORQUE; K.torque_nm = Tm - (dl ? now.D * sm.v / a.N : 0); } if (api->command(&K) != 0) return -12; have = true; }
      const double the = a.pp * m.th + a.the0, we = a.pp * m.w, flux = a.kt / (1.5 * a.pp); auto ph = [&](double d, double q, double an, int l) { double co = std::cos(an), si = std::sin(an); return (co * PC[l] + si * PS[l]) * d - (si * PC[l] - co * PS[l]) * q; };
      bm_obs o{}; o.seq = uint32_t(k); wander(Tc);
      if (ext) { double A[3], Z[3]; for (int l = 0; l < 3; ++l) { A[l] = ph(id0, iq0, the - we * Tc, l); Z[l] = ph(id, iq, the, l); } const int M = ext->n_samples; double B[3]; for (int l = 0; l < 3; ++l) B[l] = bend(l, .5 * (A[l] + Z[l])); for (int j = 0; j < M; ++j) for (int l = 0; l < 3; ++l) buf[3 * j + l] = code(l, A[l] + (Z[l] - A[l]) * (j + .5) / M, rn[l].q4(), B[l]); for (int l = 0; l < 3; ++l) o.adc_i[l] = buf[3 * (M - 1) + l]; }
      else { // read `late` seconds too old inside the all-low vector, where current falls by R i + EMF
        const double dd = (-(a.R + a.path) * id + we * a.L * iq) / a.L, dq = (-(a.R + a.path) * iq - we * (a.L * id + flux)) / a.L; for (int l = 0; l < 3; ++l) { const double i = ph(id - dd * a.late, iq - dq * a.late, the, l); o.adc_i[l] = code(l, i, rn[l].q(), bend(l, i)); } }
      o.adc_vbus = int32_t(a.vbus / b.vbus_scale / b.adc_vref * full + .5); o.enc = word; o.enc_ok = 1; o.temp_fet_c = o.temp_motor_c = 25; if (ext) ext->samples((const int32_t(*)[3])buf.data(), ext->n_samples);
      bm_out x{}; api->step(&o, &x); if (k == 0) { api->telemetry(&z); pos0 = z.pos_rad; } id0 = id; iq0 = iq;
      // the voltage chosen one period ago acts now
      if (!en) { id = iq = 0; for (int s = 0; s < sub; ++s) { m.step(h, 0); Ff += h * (m.F - Ff) / a.stau; peak = std::max(peak, m.F); } }
      else { const double am = the + .5 * we * Tc; double vd = 0, vq = 0; if (!brk) for (int l = 0; l < 3; ++l) { double co = std::cos(am), si = std::sin(am); vd += 2. / 3 * (co * PC[l] + si * PS[l]) * duty[l] * a.vbus; vq -= 2. / 3 * (si * PC[l] - co * PS[l]) * duty[l] * a.vbus; }
        const double r = a.R + a.path, e = std::exp(-r * h / a.L); for (int s = 0; s < sub; ++s) { double w = a.pp * m.w, ed = vd + w * a.L * iq, eq = vq - w * (a.L * id + flux), nd = ed / r + (id - ed / r) * e, nq = eq / r + (iq - eq / r) * e; m.step(h, a.kt * .5 * (iq + nq)); id = nd; iq = nq; Ff += h * (m.F - Ff) / a.stau; peak = std::max(peak, m.F); } }
      en = x.enable != 0; brk = x.brake != 0; for (int l = 0; l < 3; ++l) duty[l] = std::isfinite(x.duty[l]) ? std::clamp(x.duty[l], 0., 1.) : 0;
      if (u > 0 && !en && !fault) { api->telemetry(&z); fault = z.fault ? z.fault : -1; } }
    if (tc < 0 && m.F > 0) tc = u; if (!(std::fabs(m.w) < 1e6)) return -13;
    if (k % dec == 0 && rows < cap) { double *y = out + 3 * rows++; y[0] = m.F; y[1] = iq; y[2] = now.ff; } }
  sum[0] = peak; sum[1] = tc; sum[2] = 1 / Tc; sum[3] = fault; sum[4] = n * Tc; return rows; }
