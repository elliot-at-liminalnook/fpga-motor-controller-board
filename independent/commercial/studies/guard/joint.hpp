// SPDX-License-Identifier: MIT
// One actuator: a controller library, its converter, switched bridge, motor and gear. The physics is bench/plant.hpp,
// unchanged. The scheduling follows bench/runner.cpp, cut down and made resumable so several joints can share one arm.
// The link side is driven from outside: a huge load inertia plus a matching torque prescribes the link's acceleration.
#pragma once
#include <dlfcn.h>
#include <deque>
#include <string>
#include "../../bench/bm_ext.h"
#include "../../bench/json.hpp"
#include "../../bench/plant.hpp"
#include "drivecheck.h"      // changed from the snapshot: checks inside the drive, a wrong-but-running program, a watchdog on bought drives
namespace cap {
using namespace bm;
constexpr double HUGE_J = 1e9, EPS = 1e-13;
struct Enc { uint32_t cpr = 16384; double mount = 0, noise = 0; std::vector<double> k, a, p; bool frozen = false; double jump = 0; uint32_t word = 0; Rng r;
  void load(const J &j, uint64_t seed, int s) { cpr = (uint32_t)j.num("cpr", cpr); mount = j.num("mount_rad", 0); noise = j.num("noise_rad", 0); for (auto &e : j.arr("ecc")) { k.push_back(e.a[0].n); a.push_back(e.a[1].n); p.push_back(e.a[2].n); } r.seed(seed, s); }
  uint32_t read(double th) { double n = r.g(); if (frozen) return word; double b = th + mount, s = b + jump + noise * n; for (size_t i = 0; i < k.size(); ++i) s += a[i] * std::sin(k[i] * b + p[i]); s /= TAU; s -= std::floor(s); word = std::min((uint32_t)(s * cpr), cpr - 1); return word; } };
struct Track { double x = 0, v = 0; bool on = false;                          // critically damped position and speed filter, as studies/tasks/law.hpp
  void put(double a, double T, double hz) { if (!on) { x = a; on = true; return; } double r = std::exp(-TAU * hz * T), e; x += v * T; e = a - x; x += (1 - r * r) * e; v += (1 - r) * (1 - r) / T * e; } };
struct Order { double t; bm_cmd c; };

struct Joint {
  Plant P; std::string kind; const bm_api *api = nullptr; const bm_ext *ext = nullptr; bm_board b{}; bm_config g{}; double half = 0; int CH = 2, LH = 1;
  double pon[3] = {}, poff[3] = {}, dead = 0, off[3] = {}, ge[3] = {}, otc[3] = {}, gtc[3] = {}, inl = 0, noise = 0, apc = 1, full = 4096, stuck[3] = {-1, -1, -1}; Rng rn[3], rv; Enc enc;
  std::vector<int32_t> sbuf; bm_obs obs{}; long k = 0, ns = 0, nst = 0; int sk = 0; bool in_half = false; double t = 0, ta = 0, tb = 0, edge[3] = {}; int elev[3] = {}, lev[3] = {}; double duty[3] = {}; bool en = false, brk = false;
  std::deque<std::pair<long, bm_out>> pend; struct GE { double t; int g; }; std::vector<GE> q[3];
  bool hang = false, dead_mcu = false, gate_stop = false; double off_due = 1e300, off_t = -1, hang_t = -1; std::deque<Order> in; bm_cmd cur{}; double cur_t = -1; bool have = false; long rejected = 0, over = 0, nanout = 0; double i_peak = 0;
  // Joint law for controllers without one (Revision E, ideal). Same stiffness law and time-out as the bought drive's own.
  dc D{}; bool checks = false; double dv[3] = {}, bias = 0; bool dvon = false; int dcfault = 0; bool shorts = false; double volts_lim = 1e9; int vhigh = 0; double dc_t = -1; bool own_shorts = false;
  Track tr; double ang = 0; uint32_t last = 0; bool seen = false; double kp = 0, kd = 0, fv = 200, timeout = .02, tmax = 0, watch = 0, zero = 0, asked = 0; double Tideal = 0;
  double N() const { return P.me.N; }
  double conv(int l, double amps, double temp) { double u = (b.csa_bias_v / b.adc_vref) * full + (amps * (1 + ge[l] + gtc[l] * (temp - 25)) + off[l] + otc[l] * (temp - 25)) / apc;
    if (inl != 0) u += inl * std::sin(TAU * 5 * u / full + 1.3 * l); u += noise * rn[l].g(); if (stuck[l] >= 0) u = stuck[l]; return std::clamp(std::floor(u + .5), 0., full - 1.); }

  void load(const J &c, uint64_t seed) {
    kind = c.str("kind", "ideal"); const bool ideal = kind == "ideal";
    { const J &j = c.at("motor"); auto &m = P.m; m.pp = (int)j.num("pole_pairs", 7); m.R = j.num("r_ohm", m.R); m.Ld = m.Lq = j.num("l_h", m.Ld); m.flux = j.num("kt_nm_a", .08) / (1.5 * m.pp); P.the0 = j.num("theta_e0_rad", 0); j.num("theta0_rad", 0); }
    { const J &j = c.at("bridge"); j.vec("rds_ohm", P.br.rds, 3); P.br.c = j.num("coss_f", 0); j.vec("prop_on_s", pon, 3); j.vec("prop_off_s", poff, 3); }
    { const J &j = c.at("mech"); auto &m = P.me; m.Jm = j.num("rotor_j", 3e-4); m.geared = true; m.N = j.num("ratio", 8); m.eta = 1; m.lash = j.num("backlash_rad", 0); m.K = j.num("k_nm_rad", 1e4); m.D = j.num("d_nm_s_rad", 0); m.f0 = j.num("fric_fixed_nm", 0); m.f1 = j.num("fric_load", 0); m.Jl = HUGE_J;
      for (auto &e : j.arr("cogging")) { m.cog_k.push_back(e.a[0].n); m.cog_a.push_back(e.a[1].n); m.cog_p.push_back(e.a[2].n); }
      m.bk.fc = m.bk.fs = j.num("brake_nm", 0) / m.N; m.bk.pre = 2e-3; m.bk_out = false; m.bk_on = true; }
    { const J &j = c.at("bus"); P.bus.vs = j.num("v", 36); P.bus.rs = j.num("r_ohm", .05); P.bus.c = j.num("c_f", 470e-6); }
    kp = c.num("kp", 0); kd = c.num("kd", 0); fv = c.num("fv_hz", 200); timeout = c.num("timeout_s", .02); tmax = c.num("i_max_a", 30) * 1.5 * P.m.pp * P.m.flux; watch = c.num("watch_s", 0); const double ck_speed = c.num("check_speed", 0), ck_emf = c.num("check_emf", 0), ck_sum = c.num("check_sum_a", 0), ck_dead = c.num("check_dead_v", 0); checks = ck_speed > 0; shorts = c.num("check_shorts", 0) > 0; volts_lim = c.num("check_volts", 1e9); const double ck_rtol = c.num("check_r_tol", 0), ck_mid = c.num("check_r_mid", 1); own_shorts = c.num("check_own_shorts", 0) > 0;
    enc.load(c.at("encoder"), seed, 5); g.pole_pairs = P.m.pp;
    const J &s = c.at("sense"), &jc = c.at("config"); const std::string so = c.str("so", "");
    g.flux_wb = P.m.flux * (1 + jc.num("kt_err", 0)); g.kt_nm_a = 1.5 * g.pole_pairs * g.flux_wb;
    if (ideal) { c.has("options"); if (auto *x = c.find("options")) for (auto &y : x->o) y.second.used = true; s.vec("offset_a", off, 3); s.vec("gain_err", ge, 3); s.vec("offset_tc_a_k", otc, 3); s.vec("gain_tc_1_k", gtc, 3); s.num("inl_codes", 0); s.num("noise_codes", 0); s.num("cal_samples", 0); for (const char *n : {"r_err", "l_err", "elec_offset_err_rad", "current_bw_hz"}) jc.num(n, 0); c.at("bridge").num("deadtime_s", 0); c.has("board"); if (auto *x = c.find("board")) for (auto &y : x->o) y.second.used = true; half = 1. / 120000; P.init(P.bus.vs); return; }
    void *h = dlopen(so.c_str(), RTLD_NOW | RTLD_LOCAL); if (!h) throw std::runtime_error(dlerror()); auto get = (const bm_api *(*)())dlsym(h, "bm_get_api"); if (!get) throw std::runtime_error("no bm_get_api"); api = get(); if (api->abi != BM_ABI) throw std::runtime_error("adapter ABI");
    for (auto &x : c.at("options").o) { x.second.used = true; if (api->set_option(x.first.c_str(), x.second.n) != 0) throw std::runtime_error("option refused: " + x.first); }
    api->board(&b); { const J &j = c.at("board"); b.shunt_ohm = j.num("shunt_ohm", b.shunt_ohm); } dead = c.at("bridge").num("deadtime_s", b.deadtime_s); half = .5 / b.pwm_hz; CH = b.control_halves; LH = b.latch_halves; if (!b.sense_mask) b.sense_mask = (1 << b.current_channels) - 1;
    P.se.low = b.low_side_sense; full = 1 << b.adc_bits; apc = b.adc_vref / full / (b.shunt_ohm * b.csa_gain); s.vec("offset_a", off, 3); s.vec("gain_err", ge, 3); s.vec("offset_tc_a_k", otc, 3); s.vec("gain_tc_1_k", gtc, 3); inl = s.num("inl_codes", 0); noise = s.num("noise_codes", 0);
    for (int i = 0; i < 3; ++i) rn[i].seed(seed, i); rv.seed(seed, 3);
    g.r_ohm = (P.m.R + (P.br.rds[0] + P.br.rds[1] + P.br.rds[2]) / 3) * (1 + jc.num("r_err", 0)); g.l_h = P.m.Ld * (1 + jc.num("l_err", 0)); g.vbus_nominal = P.bus.vs; g.i_max_a = c.num("i_max_a", 30); g.v_max_v = P.bus.vs + 12; g.current_bw_hz = jc.num("current_bw_hz", 1100);
    g.enc_cpr = enc.cpr; g.enc_sign = 1; g.enc_elec_offset_rad = std::remainder(P.the0 - P.m.pp * enc.mount + jc.num("elec_offset_err_rad", 0), TAU); g.kp_nm_rad = kp; g.kd_nm_s_rad = kd; g.watchdog_s = timeout;
    { int n = (int)s.num("cal_samples", 4096); for (int l = 0; l < 3; ++l) { double z = 0; for (int i = 0; i < n; ++i) z += conv(l, 0, 25); g.adc_offset_code[l] = n ? z / n : b.csa_bias_v / b.adc_vref * full; } }
    P.init(P.bus.vs); int rc = api->init(&b, &g); if (rc) throw std::runtime_error("controller refused set-up, code " + std::to_string(rc));
    if (checks) { dc_cfg d{}; d.dt = (float)(CH * half); d.max_speed = (float)ck_speed; d.r = (float)(g.r_ohm * ck_mid); d.l = (float)g.l_h; d.flux = (float)g.flux_wb; d.pp = g.pole_pairs; d.r_tol = (float)ck_rtol; d.v_dead = (float)(ck_dead * dead * b.pwm_hz * P.bus.vs); /* volts one phase loses to dead time, known to whoever designed the board */ d.emf_lim = (float)ck_emf; d.sum_lim = (float)ck_sum; d.three = b.current_channels == 3; d.jump_n = 10; d.emf_n = (int)(2e-3 / d.dt); d.sum_n = 10; dc_init(&D, &d); }
    auto ge2 = (const bm_ext *(*)())dlsym(h, "bm_get_ext"); if (ge2) ext = ge2(); sbuf.resize(ext ? 3 * ext->n_samples : 3);
    while (ns * CH * half + b.sample_offset_s - (ext ? (ext->n_samples - 1) * ext->spacing_s : 0) < 0) ++ns; nst = ns; }

  double gear() const { double tw = P.th / P.me.N - P.thl, z = tw > .5 * P.me.lash ? tw - .5 * P.me.lash : tw < -.5 * P.me.lash ? tw + .5 * P.me.lash : 0; if (z == 0) return 0; double r = P.me.K * z + P.me.D * (P.w / P.me.N - P.wl); return r * z < 0 ? 0 : r; }
  double spring() const { double tw = P.th / P.me.N - P.thl, z = std::max(0., std::fabs(tw) - .5 * P.me.lash); return .5 * P.me.K * z * z; }
  // What a stiffness law on this joint asks for, rotor side. Position target runs on at the commanded speed until the time-out, then holds.
  double want(double now, double pos, double vel) { if (!have || cur.mode == BM_STOP) return 0; double age = now - cur_t, lim = std::min(age, timeout), v = age < timeout ? cur.vel_rad_s : 0;
    return asked = std::clamp(cur.kp_nm_rad * (cur.pos_rad + cur.vel_rad_s * lim - pos) + cur.kd_nm_s_rad * (v - vel) + cur.ff_nm + bias, -tmax, tmax); }
  void take(double now) { bool got = false; bm_cmd o_{}; while (!in.empty() && in.front().t <= now + 1e-12) { cur = in.front().c; cur_t = in.front().t; have = got = true; in.pop_front(); } if (got && kind == "moteus" && api->command(&(o_ = cur, o_.ff_nm += bias, o_)) != 0) ++rejected; }
  void push(int l, double tt, int lvl) { auto &v = q[l]; double a = tt + poff[l], z = std::max(a, tt + pon[l] + dead); while (!v.empty() && v.back().t >= a - 1e-15) v.pop_back(); v.push_back({a, OFF}); if (lvl) v.push_back({z, lvl}); }
  void apply(const bm_out &x, double now) { bool e = x.enable != 0; for (double d : x.duty) if (e && !std::isfinite(d)) { ++nanout; e = false; } brk = e && x.brake;
    for (int l = 0; l < 3; ++l) { if (e && !brk && x.duty[l] > b.max_duty + 1e-9) ++over; duty[l] = e && !brk ? std::clamp(x.duty[l], 0., 1.) : 0; }
    if (e != en && !gate_stop) for (int l = 0; l < 3; ++l) { if (!e) push(l, now, 0); else lev[l] = -1; } en = e; }
  void freeze(double now, int full_v) { hang = true; hang_t = now; if (!full_v || !api) return;                                      // full_v: +-1, 95 % voltage 90 degrees ahead of or behind the magnet
    pend.clear(); bm_out z{}; z.enable = 1; double a = P.elec(P.th), v = full_v * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9; for (int l = 0; l < 3; ++l) { double x[2] = {0, v}; p[l] = Plant::rot(x, a, l); lo = std::min(lo, p[l]); hi = std::max(hi, p[l]); }
    for (int l = 0; l < 3; ++l) z.duty[l] = std::min(b.max_duty, .5 + p[l] - .5 * (hi + lo)); apply(z, now); }
  void stop_gates(double when) { if (!gate_stop) off_due = std::min(off_due, when); }
  bool powered() const { return !gate_stop && (kind == "ideal" || en); }

  void sample() { for (int l = 0; l < 3; ++l) sbuf[3 * sk + l] = (b.sense_mask >> l & 1) ? (int32_t)conv(l, P.ys[l] + P.kick[l], P.Th) : 0; if (ext && ++sk < ext->n_samples) return;
    const int32_t *z = sbuf.data() + (ext ? 3 * (ext->n_samples - 1) : 0); for (int l = 0; l < 3; ++l) obs.adc_i[l] = z[l]; sk = 0; obs.seq = (uint32_t)ns; obs.adc_vbus = (int32_t)std::clamp(std::floor(P.vt / b.vbus_scale / b.adc_vref * full + .5), 0., full - 1.);
    obs.enc = enc.read(P.th); obs.enc_ok = 1; obs.temp_fet_c = std::max({P.Tf[0], P.Tf[1], P.Tf[2]}); obs.temp_motor_c = P.Tw; ++ns; }
  void control() { const long n = nst++; if (hang || dead_mcu) { if (watch > 0 && hang && t - hang_t > watch) stop_gates(t + 2e-6); return; }
    take(t); if (kind == "reve") { if (seen) ang += std::remainder((double)obs.enc - (double)last, (double)enc.cpr) * TAU / enc.cpr; last = obs.enc; seen = true; const double T = CH * half; tr.put(ang, T, fv);
      bm_cmd c{}; c.mode = have && cur.mode != BM_STOP ? BM_CURRENT : BM_STOP; c.iq_a = std::clamp(want(t, ang + zero, tr.v) / g.kt_nm_a, -.999 * g.i_max_a, .999 * g.i_max_a); /* the pinned controller latches a fault on any request above its ceiling */ if (api->command(&c) != 0) ++rejected; if (ext) ext->samples((const int32_t(*)[3])sbuf.data(), ext->n_samples); }
    if (checks && dvon && !dcfault && !gate_stop) { float i_[3], v_[3]; const double vb = obs.adc_vbus * b.adc_vref / full * b.vbus_scale, m = (dv[0] + dv[1] + dv[2]) / 3; for (int l = 0; l < 3; ++l) { i_[l] = (float)((obs.adc_i[l] - g.adc_offset_code[l]) * apc); v_[l] = (float)((dv[l] - m) * vb); } if (b.current_channels < 3) i_[2] = -i_[0] - i_[1];
      vhigh = vb > volts_lim ? vhigh + 1 : 0; if (vhigh >= 5) D.fault = DC_VOLTS;      // supply far above the battery: the falling load is driving us. Shorting the windings also stops that
      if (D.fault || dc_step(&D, (float)(obs.enc * TAU / enc.cpr), (float)g.enc_elec_offset_rad, i_, v_)) { dcfault = D.fault; dc_t = t; if (!shorts) stop_gates(t + 2e-6); } }
    bm_out x{}; api->step(&obs, &x); if (own_shorts && dvon && !dcfault && !gate_stop) { bm_tele z{}; api->telemetry(&z); if (kind == "reve" ? z.fault >> 16 : z.fault) { dcfault = DC_OWN; dc_t = t; } }      // the drive's own firmware noticed first and would switch off: short the windings then too
    if (dcfault && shorts) { x.enable = x.brake = 1; if (t > dc_t + .06) stop_gates(t + 2e-6); }      // the drive found its own fault: short the windings, which brakes, until the mechanical brake holds
    dvon = x.enable && !x.brake; for (int l = 0; l < 3; ++l) dv[l] = x.duty[l]; const long at = n * CH + (x.latch_halves > 0 ? x.latch_halves : LH); while (!pend.empty() && pend.back().first >= at) pend.pop_back(); pend.push_back({at, x}); }

  void until(double te) {
    if (kind == "ideal") { while (t < te - EPS) { double h = std::min(1. / 240000, te - t); take(t); double T = hang ? Tideal : gate_stop || dead_mcu ? 0 : want(t, P.th, P.w); Tideal = T; if (off_due <= t) { gate_stop = true; off_t = off_due; off_due = 1e300; T = 0; } P.t = t; P.mech(h, T); P.tout_s += P.tout * h; t += h; } t = te; return; }
    for (;;) {
      if (!in_half) { ta = k * half; tb = (k + 1) * half; if (ta > te - EPS) { t = te; return; } while (!pend.empty() && pend.front().first <= k) { apply(pend.front().second, ta); pend.pop_front(); }
        const bool first = !(k & 1); for (int l = 0; l < 3; ++l) { edge[l] = 1e300; elev[l] = 0; if (!en || gate_stop) continue; int s = first ? duty[l] >= 1 : duty[l] > 0; if (s != lev[l]) { push(l, ta, s ? HI : LO); lev[l] = s; } if (duty[l] > 0 && duty[l] < 1) { edge[l] = first ? ta + (1 - duty[l]) * half : ta + duty[l] * half; elev[l] = first; } } in_half = true; }
      double tn = std::min(tb, te); for (int l = 0; l < 3; ++l) { tn = std::min(tn, edge[l]); if (!q[l].empty()) tn = std::min(tn, q[l].front().t); }
      const double th_ = ns * CH * half + b.sample_offset_s, tsub = ext ? th_ - (ext->n_samples - 1 - sk) * ext->spacing_s : th_; tn = std::min(tn, tsub); const double tstep = std::max(nst * CH * half, nst * CH * half + b.sample_offset_s); if (nst < ns) tn = std::min(tn, tstep); tn = std::min(tn, off_due);
      tn = std::max(tn, t); if (tn > t) { P.t = t; P.advance(tn - t); t = tn; i_peak = std::max({i_peak, std::fabs(P.iph(0)), std::fabs(P.iph(1)), std::fabs(P.iph(2))}); }
      if (off_due <= t + EPS) { off_due = 1e300; gate_stop = true; off_t = t; for (int l = 0; l < 3; ++l) { q[l].clear(); edge[l] = 1e300; P.set_gate(l, OFF); } continue; }
      if (tsub <= t + EPS) { sample(); continue; }
      if (nst < ns && tstep <= t + EPS) { control(); continue; }
      bool did = false; for (int l = 0; l < 3; ++l) { if (edge[l] <= t + EPS) { push(l, edge[l], elev[l] ? HI : LO); lev[l] = elev[l]; edge[l] = 1e300; did = true; } while (!q[l].empty() && q[l].front().t <= t + EPS) { P.set_gate(l, q[l].front().g); q[l].erase(q[l].begin()); did = true; } }
      if (did) continue;
      if (t >= tb - EPS) { P.warm(half); ++k; in_half = false; if (!dead_mcu && P.vt < 5) { dead_mcu = true; pend.clear(); bm_out z{}; apply(z, t); } if (!(std::fabs(P.w) < 1e6)) throw std::runtime_error("joint diverged"); }
      if (t >= te - EPS) return; } }
  // What the drive reports in a reply.
  void tell(double &pos, double &vel, double &tau, int &fault) const { if (kind == "moteus") { bm_tele z{}; api->telemetry(&z); pos = z.pos_rad; vel = z.vel_rad_s; tau = z.torque_nm; fault = z.fault; } else if (kind == "reve") { bm_tele z{}; api->telemetry(&z); pos = ang; vel = tr.v; tau = z.torque_nm; fault = z.fault >> 16; } else { pos = P.th; vel = P.w; tau = Tideal; fault = 0; } }
};
} // namespace cap
