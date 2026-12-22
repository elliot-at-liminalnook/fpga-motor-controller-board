// SPDX-License-Identifier: MIT (each drive library loaded at run time keeps its own licence)
// An arm of up to four joints, each run by its own copy of a real controller library, plus a host computer, a shared
// supply and an independent supervisor. usage: arm case.json   -> summary JSON on stdout, optional binary trace.
// The host and supervisor see only encoder words, drive replies, load-cell readings and their own clock.
#include <array>
#include <cstring>
#include <fstream>
#include <iostream>
#include <memory>
#include <sstream>
#include "arm.hpp"
#include "joint.hpp"
using namespace cap;
constexpr double DT = 1. / 120000;                                           // every bridge half-period used here is a whole number of these
static double minjerk(double u) { u = std::clamp(u, 0., 1.); return u * u * u * (10 - 15 * u + 6 * u * u); }
static Links links(const J &j, int n) { Links L; L.n = n; j.vec("l", L.l, n); j.vec("m", L.m, n); j.vec("c", L.c, n); j.vec("i", L.I, n); L.tip = j.num("tip", 0); return L; }

struct Plan { struct Seg { double t, dur; bool line; double q0[MAXN], q1[MAXN], p0[3], p1[3]; }; std::vector<Seg> s; double q0[MAXN]; Links L; bool up = true;
  struct Lev { double t, ramp, F; }; std::vector<Lev> lev; double t_force = 1e300;
  void load(const J &j, const Links &m) { L = m; up = j.num("elbow_up", 1) > 0; double p[3]; j.vec("start", p, 3); if (!L.ik(p[0], p[1], p[2], up, q0)) throw std::runtime_error("start out of reach"); double a[MAXN]; std::copy(q0, q0 + L.n, a);
    for (auto &x : j.arr("moves")) { Seg z; z.t = x.num("t", 0); z.dur = x.num("dur", 1); z.line = x.num("line", 0) > 0; std::copy(p, p + 3, z.p0); x.vec("to", p, 3); std::copy(p, p + 3, z.p1); std::copy(a, a + L.n, z.q0); if (!L.ik(p[0], p[1], p[2], up, a)) throw std::runtime_error("target out of reach"); std::copy(a, a + L.n, z.q1); s.push_back(z); }
    for (auto &x : j.arr("force")) { lev.push_back({x.num("t", 0), x.num("ramp", .2), x.num("n", 0)}); } if (!lev.empty()) t_force = lev[0].t; }
  void at(double t, double *q) const { std::copy(q0, q0 + L.n, q); for (auto &z : s) { if (t < z.t) break; double u = z.line ? std::clamp((t - z.t) / z.dur, 0., 1.) : minjerk((t - z.t) / z.dur);
      if (z.line) { double p[3]; for (int i = 0; i < 3; ++i) p[i] = z.p0[i] + u * (z.p1[i] - z.p0[i]); L.ik(p[0], p[1], p[2], up, q); } else for (int i = 0; i < L.n; ++i) q[i] = z.q0[i] + u * (z.q1[i] - z.q0[i]); } }
  void full(double t, double *q, double *v, double *a) const { const double e = 1e-3; double p[MAXN], n[MAXN]; at(t, q); at(t - e, p); at(t + e, n); for (int i = 0; i < L.n; ++i) { v[i] = (n[i] - p[i]) / 2 / e; a[i] = (n[i] - 2 * q[i] + p[i]) / e / e; } }
  double force(double t, double *rate = nullptr) const { double F = 0, r = 0; for (auto &x : lev) { if (t < x.t) break; double u = std::clamp((t - x.t) / x.ramp, 0., 1.); r = u < 1 ? (x.F - F) / x.ramp : r; F += u * (x.F - F); } if (rate) *rate = r; return F; } };

struct Window { double pos[MAXN], vel[MAXN], over[MAXN], cross[MAXN]; };
static const char *WHY[] = {"", "position", "too fast for the command", "overspeed", "no reply", "drive reported a fault", "bus voltage", "host silent", "motor and output angles disagree"};

int run(const J &c) {
  const uint64_t seed = (uint64_t)c.num("seed", 1); const double t_end = c.num("duration_s", 1); auto &jj = c.arr("joints"); const int n = (int)jj.size(); if (n < 1 || n > MAXN) throw std::runtime_error("1 to 4 joints");
  Links real = links(c.at("links"), n), model = links(c.at("model"), n); std::vector<std::unique_ptr<Joint>> js; for (int i = 0; i < n; ++i) { js.push_back(std::make_unique<Joint>()); js.back()->load(jj[i], seed * 16 + i); }
  Wall wall; { const J &w = c.at("wall"); wall.on = !w.o.empty(); wall.x = w.num("x", 0); wall.k = w.num("k", wall.k); wall.c = w.num("c", wall.c); wall.t0 = w.num("t0", 0); }
  // Supply: one-way source, bank with a clamp resistor, one resistive branch per drive.
  const J &jb = c.at("bus"); const double Vs = jb.num("v", 36), Rs = jb.num("r_ohm", .03), Cb = jb.num("c_f", 1e-3), Con = jb.num("clamp_on_v", 0), Coff = jb.num("clamp_off_v", 0), Rc = jb.num("clamp_ohm", 1.5); double Vb = Vs, Vmax = Vs, Eclamp = 0; bool clampon = false, supply = true; double supply_t = -1;
  // Host
  const J &h = c.at("host"); const double hz = h.num("hz", 500), T = 1 / hz; Plan plan; plan.load(h.at("plan"), model); std::vector<double> eff[MAXN], snap[MAXN], back[MAXN];
  auto rows = [&](const char *k, std::vector<double> *o) { for (auto &r : h.arr(k)) for (int i = 0; i < n; ++i) o[i].push_back(r.a[i].n * 1e-6); if (o[0].empty()) throw std::runtime_error("host timing"); }; rows("effect_us", eff); rows("snapshot_us", snap); rows("back_us", back); const size_t ncyc = eff[0].size(); double emd[MAXN] = {}; h.vec("effect_typical_us", emd, n); double emed = 0; for (int i = 0; i < n; ++i) { emd[i] *= 1e-6; emed += emd[i] / n; }
  double f0h[MAXN] = {}, f1h[MAXN] = {}; h.vec("fric_fixed_nm", f0h, n); h.vec("fric_load", f1h, n); double kts[MAXN]; for (double &x : kts) x = 1; h.vec("torque_scale", kts, n);                // torque_scale: drive torque needed per torque wanted, from set-up
  const bool cells = h.num("cells", 0) > 0, cell_all = h.num("cell_all", 0) > 0; double cell_F = 0; const double ki = h.num("cell_ki", 0), kcf = h.num("force_damping", 1); double cbias[MAXN] = {}, cnoise = h.num("cell_noise_nm", .02); h.vec("cell_bias_nm", cbias, n);
  double thr_e[MAXN], thr_c[MAXN]; for (int i = 0; i < n; ++i) thr_e[i] = thr_c[i] = 1e9; h.vec("contact_pos_rad", thr_e, n); h.vec("contact_nm", thr_c, n); const double home = h.num("home_err_rad", 0), pause_t = h.num("pause_t", 1e9), pause_s = h.num("pause_s", 0), restart = h.num("restart_ramp_s", .1); const bool jump = h.num("resume_jump", 0) > 0; const double cut_t = h.num("comms_cut_t", 1e9); const int cut_from = (int)h.num("comms_cut_from", 99);
  // Supervisor
  const J &u = c.at("supervisor"); const bool sup = u.num("on", 0) > 0; Window win; for (int i = 0; i < n; ++i) win.pos[i] = win.vel[i] = win.over[i] = win.cross[i] = 1e9; u.vec("pos_rad", win.pos, n); u.vec("vel_rad_s", win.vel, n); u.vec("over_rad_s", win.over, n); u.vec("cross_rad", win.cross, n);
  const double d_gate = u.num("gate_s", 20e-6), d_brake = u.num("brake_s", .02), d_all = u.num("all_off_s", .025), v_hi = u.num("bus_v", 1e9), silent = u.num("silent_s", .06), sup_T = 1e-3; const int miss_n = (int)u.num("misses", 2); const bool dry = u.num("watch_only", 0) > 0; Enc se[MAXN]; { static const J none; auto &ea = u.arr("encoders"); for (int i = 0; i < n; ++i) se[i].load(ea.empty() ? none : ea[i], seed * 16 + i, 7); }
  // Faults
  struct F { std::string type; int j; double t, ang, v; bool done = false; double prev = NAN; }; std::vector<F> fs; for (auto &x : c.arr("faults")) fs.push_back({x.str("type", ""), (int)x.num("joint", 0), x.num("t", 0), x.num("at_elec_rad", NAN), x.num("value", 0)});
  const J &tj = c.at("trace"); const std::string tp = tj.str("path", ""); const int dec = std::max(1, (int)std::lround(1 / DT / tj.num("hz", 4000))); FILE *tf = tp.empty() ? nullptr : std::fopen(tp.c_str(), "wb");
  std::string bad; c.unused("", bad); if (!bad.empty()) throw std::runtime_error("unused case keys:" + bad);

  double q[MAXN], qd[MAXN] = {}, base[MAXN] = {}, tau0[MAXN], zero[MAXN] = {}; plan.at(0, q); { Links r = real; r.inverse(q, zero, zero, tau0); }
  for (int i = 0; i < n; ++i) { auto &P = js[i]->P; double s = tau0[i] > 0 ? 1 : -1; P.thl = q[i]; P.th = P.me.N * (q[i] + tau0[i] / P.me.K + s * .5 * P.me.lash); js[i]->off_due = 1e300; P.Wem = 0; }
  const double E0 = real.energy(q, qd); double Wjoint = 0, Wwall = 0, scale = 0, rot0 = 0; for (auto &x : js) { rot0 += .5 * x->P.me.Jm * x->P.w * x->P.w; }
  const double t_release = .12; bool released = false; double brake_due = 1e300, all_due = 1e300; double trip_t = -1; int trip_j = -1, trip_why = 0; double fpeak = 0, impulse = 0, t_fault = -1; double Vmax_f = 0;
  // host state
  double s = 0, rate = 1, rtarget = 1, rslew = 0; long cyc = 0; double next_cyc = 0; double qm[MAXN], cell[MAXN], cell_I[MAXN] = {}, last_dir[MAXN] = {}; plan.at(0, qm); std::copy(tau0, tau0 + n, cell); bool stopping = false, contact = false; double t_contact = -1; int ask = 0; double s_gap = 0; bool continue_ok = true; bool based = false; double he[MAXN] = {}, hc[MAXN] = {}; double qrefnow[MAXN], vrefnow[MAXN] = {}, tref = 0; plan.at(0, qrefnow); int fault_seen = 0; double fault_t = -1; bool paused = false;
  struct Rep { double ts, tb; int j; bool taken; double q, v; int fault; bool ok; double so = 0; }; std::deque<Rep> reps; int misses[MAXN] = {}; Rng rc; rc.seed(seed, 11);
  std::deque<std::array<double, MAXN>> ch; std::array<double, MAXN> cacc{}; double clast = 0; std::array<double, MAXN> chost{}; for (int i = 0; i < n; ++i) chost[i] = tau0[i];
  // supervisor state. crossed: replies in a row whose motor angle disagrees with the output encoder read at the same moment (off unless cross_rad is given)
  double sv[MAXN] = {}, so_c[MAXN] = {}; int crossed[MAXN] = {};
  long nsup = 0; double sang[MAXN], sref[MAXN], svel[MAXN] = {}, sref_t[MAXN]; uint32_t sw[MAXN]; std::deque<double> sh[MAXN]; double since[MAXN][3]; plan.at(0, sref); double so_p[MAXN], so_v[MAXN], so_o[MAXN]; for (int i = 0; i < n; ++i) { sw[i] = se[i].read(q[i]); sang[i] = q[i]; sref_t[i] = 0; since[i][0] = since[i][1] = since[i][2] = -1; so_p[i] = so_v[i] = so_o[i] = 0; } double vsince = -1;
  auto trip = [&](int j, int why, double t) { if (trip_t >= 0) return; trip_t = t; trip_j = j; trip_why = why; if (dry) return; if (j >= 0) js[j]->stop_gates(t + d_gate); brake_due = t + d_brake; all_due = t + d_all; };
  std::vector<double> rec; const long K = std::lround(t_end / DT); double gm[MAXN]; for (int i = 0; i < n; ++i) gm[i] = tau0[i];

  for (long k = 0; k < K; ++k) { const double t = k * DT;
    for (auto &f : fs) if (!f.done && t >= f.t) { auto &x = *js[f.j]; if (std::isfinite(f.ang)) { double d = std::remainder(x.P.elec(x.P.th) - f.ang, TAU); bool hit = std::fabs(d) < 1e-3 || (std::isfinite(f.prev) && d * f.prev <= 0 && std::fabs(d) < 1.5) || t > f.t + .12; f.prev = d; if (!hit) continue; }
        f.done = true; t_fault = t; fpeak = 0; if (f.type == "hang") x.freeze(t, 0); else if (f.type == "hang_full") x.freeze(t, f.v < 0 ? -1 : 1); else if (f.type == "enc_freeze") x.enc.frozen = true; else if (f.type == "enc_jump") x.enc.jump += f.v; else if (f.type == "branch_cut") x.P.bus.open = true; else if (f.type == "none") {} else throw std::runtime_error("fault " + f.type); }
    if (!released && t >= t_release) { released = true; for (auto &x : js) x->P.me.bk_on = false; }
    if (brake_due <= t) { brake_due = 1e300; for (auto &x : js) { x->P.me.bk_on = true; x->P.me.bk.z = 0; } }
    if (all_due <= t) { all_due = 1e300; for (auto &x : js) x->stop_gates(t); supply = false; supply_t = t; }
    // ---- host
    if (!based && t >= .1) { based = true; for (int i = 0; i < n; ++i) { double p, v, a; int f; js[i]->tell(p, v, a, f); base[i] = p - js[i]->P.th + js[i]->N() * home * (i % 2 ? -1 : 1); if (js[i]->kind == "reve") js[i]->zero = 0; } }   // homing: a small error remains
    if (t >= next_cyc - 1e-12) { const size_t z = cyc % ncyc; ++cyc; next_cyc = cyc * T; const bool was = paused; paused = t >= pause_t && t < pause_t + pause_s;
      if (!paused) {
        if (was) { if (jump || pause_s <= .02) s = t; else ask = 1; }
        for (int i = 0; i < n; ++i) { bool ok = !(t >= cut_t && i >= cut_from); reps.push_back({t + snap[i][z], t + back[i][z], i, false, 0, 0, 0, ok}); }
        if (trip_t >= 0 && t > trip_t + 1e-3 && !stopping && !dry) { stopping = true; rtarget = 0; rslew = 1 / .02; }
        // After a long silence: one cycle of questions only, then carry on from the point of the plan nearest to where the drives say they are.
        if (ask == 1) { ask = 2; s_gap = s; continue_ok = false; } else if (ask == 2) { ask = 0; double best = 1e9, at_ = s_gap; for (double z = s_gap - .01; z < s_gap + .1; z += .5e-3) { double a_[MAXN], e = 0; plan.at(z, a_); for (int i = 0; i < n; ++i) e += std::fabs(a_[i] - qm[i]); if (e < best) { best = e; at_ = z; } } s = at_; rate = 0; rtarget = 1; rslew = 1 / restart; continue_ok = true; }
        if (continue_ok) {
        double qr[MAXN], vr[MAXN], ar[MAXN], q2[MAXN], v2[MAXN], ff[MAXN]; double Frate = 0; const double sa = s + rate * emed, F = plan.force(sa, &Frate); const bool fm = sa >= plan.t_force; plan.full(sa, qr, vr, ar); for (int i = 0; i < n; ++i) { double a_[MAXN], b_[MAXN], c_[MAXN]; plan.full(s + rate * emd[i], a_, b_, c_); qr[i] = a_[i]; }
        if (!contact && !stopping && t > .15 && !fm) { double m[MAXN], z0[MAXN], z1[MAXN], z2[MAXN]; plan.full(s - T, z0, z1, z2); model.inverse(z0, z1, z2, m); for (int i = 0; i < n; ++i) { double e = std::fabs(z0[i] - qm[i]), r = std::fabs(chost[i] - m[i]); if (t_fault < 0 && trip_t < 0) { he[i] = std::max(he[i], e); hc[i] = std::max(hc[i], r); } if (e > thr_e[i] || (cells && r > thr_c[i])) { contact = true; t_contact = t; rate = 0; rtarget = -1; rslew = 1 / .02; break; } } }
        if (contact && t > t_contact + .15) rtarget = 0;
        double kscale = 1;
        if (fm) { double J_[2][MAXN]; Links::Pose p = model.pose(qm); double x = p.jx[n]; Links::Pose pr = model.pose(qr); double y = pr.jy[n], phi = pr.a[n - 1], qq[MAXN]; if (model.ik(x, y, phi, plan.up, qq)) std::copy(qq, qq + n, qr); std::fill(vr, vr + n, 0.); std::fill(ar, ar + n, 0.); model.inverse(qm, vr, ar, ff); double g0[MAXN]; std::copy(ff, ff + n, g0); model.jac(qm, J_);
          // Load cells correct the push only along the push. Correcting every joint torque (cell_all) also cancels the position hold in the free
          // direction: sensor bias then slides the hand along the wall. Found on confirmation unit 2, kept as a test.
          if (cells && !cell_all) { double a = 0, b = 0; for (int i = 0; i < n; ++i) { a += J_[0][i] * (chost[i] - g0[i]); b += J_[0][i] * J_[0][i]; } cell_F = std::clamp(cell_F + ki * T * (F - a / b), -30., 30.); }
          for (int i = 0; i < n; ++i) { ff[i] += J_[0][i] * (F + cell_F); double push = J_[0][i] * F, dr = J_[0][i] * Frate; if (dr != 0) last_dir[i] = dr > 0 ? 1 : -1; if (cells && cell_all) { cell_I[i] = std::clamp(cell_I[i] + ki * T * (g0[i] + push - chost[i]), -4., 4.); ff[i] += cell_I[i]; } ff[i] += last_dir[i] * (f0h[i] + f1h[i] * std::fabs(g0[i] + push)); } kscale = kcf; }
        else { plan.full(sa + .5 * rate * T, q2, v2, ar); double vv[MAXN], aa[MAXN]; for (int i = 0; i < n; ++i) { vv[i] = v2[i] * rate; aa[i] = ar[i] * rate * rate; } model.inverse(q2, vv, aa, ff); for (int i = 0; i < n; ++i) { last_dir[i] = std::tanh(vv[i] / .03); ff[i] += last_dir[i] * (f0h[i] + f1h[i] * std::fabs(ff[i])); vr[i] = vv[i]; } }
        for (int i = 0; i < n; ++i) { auto &x = *js[i]; const double N = x.N(); bm_cmd o{}; o.mode = t < .004 ? BM_STOP : BM_IMPEDANCE; o.pos_rad = qr[i] * N + base[i]; o.vel_rad_s = vr[i] * N; o.kp_nm_rad = x.kp; o.kd_nm_s_rad = x.kd * kscale; if (!based) { double p, v, a; int f; x.tell(p, v, a, f); o.pos_rad = p; o.vel_rad_s = 0; }
          o.ff_nm = (ff[i] / N + (fm ? 0 : x.P.me.Jm * N * ar[i] * rate * rate)) * kts[i];
          if (!(t >= cut_t && i >= cut_from)) { x.in.push_back({t + eff[i][z], o}); sref[i] = qr[i] + .0; svel[i] = vr[i]; sref_t[i] = t + eff[i][z]; } qrefnow[i] = qr[i]; vrefnow[i] = vr[i]; }
        tref = t; s += rate * T; if (rate != rtarget) { double d = rtarget - rate; rate += std::clamp(d, -rslew * T, rslew * T); } } } }
    for (auto &r : reps) { if (!r.taken && t >= r.ts) { r.taken = true; auto &x = *js[r.j]; r.ok = r.ok && !x.hang && !x.dead_mcu && !(x.gate_stop && x.kind == "moteus"); if (r.ok) { double p, v, a; x.tell(p, v, a, r.fault); r.q = (p - base[r.j]) / x.N(); r.v = v / x.N(); r.so = sang[r.j] + sv[r.j] * (t - (nsup - 1) * sup_T); if (x.gate_stop) r.fault = 1; } } }
    while (!reps.empty() && t >= reps.front().tb) { auto &r = reps.front(); if (r.ok) { if (based) qm[r.j] = r.q; misses[r.j] = 0; if (based && r.ts > .15) { const double d = std::fabs(r.q - r.so); if (t_fault < 0 && trip_t < 0) so_c[r.j] = std::max(so_c[r.j], d); crossed[r.j] = d > win.cross[r.j] ? crossed[r.j] + 1 : 0; if (crossed[r.j] >= 2 && sup) trip(r.j, 8, t); } if (r.fault && !fault_seen) { fault_seen = r.fault; fault_t = t; } if (r.fault && sup && t > .1) trip(r.j, 5, t); } else if (++misses[r.j] >= miss_n && sup && t > .1) trip(r.j, 4, t); reps.pop_front(); }
    // ---- load cells: 1 ms averages, used one sample late
    for (int i = 0; i < n; ++i) cacc[i] += gm[i] * DT; if (t - clast >= 1e-3 - 1e-9) { std::array<double, MAXN> a{}; for (int i = 0; i < n; ++i) { a[i] = cacc[i] / (t - clast) + cbias[i] + cnoise * rc.g(); cacc[i] = 0; } clast = t; ch.push_back(a); if (ch.size() > 1) { chost = ch.front(); ch.pop_front(); } }
    // ---- supervisor
    if (t >= nsup * sup_T - 1e-12) { ++nsup; for (int i = 0; i < n; ++i) { uint32_t w = se[i].read(q[i]); sang[i] += std::remainder((double)w - (double)sw[i], (double)se[i].cpr) * TAU / se[i].cpr; sw[i] = w; sh[i].push_back(sang[i]); if (sh[i].size() > 6) sh[i].pop_front(); double v = sh[i].size() == 6 ? (sang[i] - sh[i].front()) / (5 * sup_T) : 0, age = std::clamp(t - sref_t[i], -T, .02); sv[i] = v;
        const bool quiet = t - sref_t[i] > 2.5 * T; if (sup && t > .15 && t - sref_t[i] > silent) trip(-1, 7, t); double x[3] = {quiet ? 0 : std::fabs(sang[i] - sref[i] - svel[i] * age), std::fabs(v) - std::fabs(svel[i]), std::fabs(v)}, lim[3] = {win.pos[i], win.vel[i], win.over[i]}, hold[3] = {.5e-3, 1.5e-3, .5e-3}; if (t < .15) continue; if (t_fault < 0 && trip_t < 0) { so_p[i] = std::max(so_p[i], x[0]); so_v[i] = std::max(so_v[i], x[1]); so_o[i] = std::max(so_o[i], x[2]); }
        if (sup) for (int a = 0; a < 3; ++a) { if (!(x[a] > lim[a])) { since[i][a] = -1; continue; } if (since[i][a] < 0) since[i][a] = t; if (t - since[i][a] >= hold[a]) trip(i, a + 1, t); } }
      if (sup && t > .1) { if (Vb > v_hi) { if (vsince < 0) vsince = t; if (t - vsince >= .9e-3) trip(-1, 6, t); } else vsince = -1; } }
    // ---- physics, second order in DT: predict with the torque now, let each joint run, then finish the step with the torque it really gave
    double g0[MAXN], a0[MAXN], qh[MAXN], vh[MAXN], a1[MAXN], J_[2][MAXN]; for (int i = 0; i < n; ++i) g0[i] = js[i]->gear(); auto tipf = [&](const double *a, const double *v, double tt, double *vx) { real.jac(a, J_); double sx = 0; for (int i = 0; i < n; ++i) sx += J_[0][i] * v[i]; if (vx) *vx = sx; return wall.on ? wall.force(tt, real.pose(a).jx[n], sx) : 0.; };
    real.accel(q, qd, g0, -tipf(q, qd, t, nullptr), 0, a0); for (int i = 0; i < n; ++i) { auto &x = *js[i]; x.P.bus.vs = Vb; x.P.me.tconst = a0[i] * HUGE_J; double b0 = x.P.tout_s; x.until(t + DT); gm[i] = (x.P.tout_s - b0) / DT; qh[i] = q[i] + .5 * DT * qd[i]; vh[i] = qd[i] + .5 * DT * a0[i]; }
    double vx; const double Fm = tipf(qh, vh, t + .5 * DT, &vx); real.accel(qh, vh, gm, -Fm, 0, a1); double ii = 0;
    for (int i = 0; i < n; ++i) { double dq = DT * qd[i] + .5 * DT * DT * a1[i]; Wjoint += gm[i] * dq; scale += std::fabs(gm[i] * dq); q[i] += dq; qd[i] += DT * a1[i]; js[i]->P.thl = q[i]; js[i]->P.wl = qd[i]; if (js[i]->api) { static double q_[MAXN] = {}; ii += (js[i]->P.tot.qs - q_[i]) / DT; q_[i] = js[i]->P.tot.qs; } if (!(std::fabs(qd[i]) < 1e4)) throw std::runtime_error("arm diverged"); }
    Wwall += Fm * vx * DT; fpeak = std::max(fpeak, Fm); impulse += Fm * DT;
    { double ic = 0; if (Con > 0) { if (Vb > Con) clampon = true; if (Vb < Coff) clampon = false; if (clampon) { ic = Vb / Rc; Eclamp += Vb * ic * DT; } } double load = ii + ic; if (supply) { double vf = Vs - load * Rs, e = std::exp(-DT / Rs / Cb), v1 = vf + (Vb - vf) * e; if (Vb >= Vs && Vb - load * DT / Cb >= Vs) v1 = Vb - load * DT / Cb; Vb = v1; } else Vb = std::max(0., Vb - load * DT / Cb); Vmax = std::max(Vmax, Vb); for (auto &x : js) if (x->api) Vmax_f = std::max(Vmax_f, x->P.vt); }
    if (tf && k % dec == 0) { auto p = real.pose(q); double qp[MAXN]; plan.at(t, qp); auto pp = real.pose(qp); double Jt[2][MAXN]; real.jac(q, Jt); double tx = 0, ty = 0; for (int i = 0; i < n; ++i) { tx += Jt[0][i] * qd[i]; ty += Jt[1][i] * qd[i]; } double r[] = {t, p.jx[n], p.jy[n], tx, ty, pp.jx[n], pp.jy[n], Fm, Vb, s, plan.force(t)}; std::fwrite(r, 8, 11, tf);
      for (int i = 0; i < n; ++i) { auto &x = *js[i]; double r2[] = {q[i], qd[i], qrefnow[i] + vrefnow[i] * std::min(t - tref, .02), qp[i], gm[i], x.kind == "ideal" ? x.Tideal : x.P.y[1], x.P.th / x.N(), x.P.vt}; std::fwrite(r2, 8, 8, tf); } }
  }
  if (tf) std::fclose(tf);
  double Erot = 0, in_ = 0, fr = 0, gl = 0, elec = 0, escale = 1e-9; for (auto &x : js) { auto &P = x->P; Erot += .5 * P.me.Jm * P.w * P.w; in_ += P.Wem + P.Wcog; fr += P.Wfr; gl += P.Wgear; if (x->api) { double ps = P.tot.ps[0] + P.tot.ps[1] + P.tot.ps[2]; elec = std::max(elec, std::fabs(P.tot.pdc - P.dcu - ps - P.Wem - P.field() - P.Whard - P.ecap[0] - P.ecap[1] - P.ecap[2]) / (std::fabs(P.tot.pdc) + P.dcu + ps + 1e-9)); } escale += std::fabs(P.Wem) + P.Wfr; }
  std::ostringstream o; o.precision(9); auto vec = [&](const char *k, auto f) { o << ",\"" << k << "\":["; for (int i = 0; i < n; ++i) { double v = f(i); o << (i ? "," : ""); if (std::isfinite(v)) o << v; else o << "null"; } o << "]"; }; auto num = [&](const char *k, double v) { o << ",\"" << k << "\":"; if (std::isfinite(v)) o << v; else o << "null"; };
  o << "{\"ok\":1"; num("fault_t", t_fault < 0 ? NAN : t_fault); num("trip_t", trip_t < 0 ? NAN : trip_t); num("trip_joint", trip_t < 0 ? NAN : trip_j); o << ",\"trip_why\":\"" << (trip_t < 0 ? "" : WHY[trip_why]) << "\""; num("drive_fault", fault_seen); num("drive_fault_t", fault_t < 0 ? NAN : fault_t); num("contact_t", t_contact < 0 ? NAN : t_contact); num("force_peak_n", fpeak); num("impulse_ns", impulse); num("bus_max_v", Vmax); num("drive_v_max", Vmax_f); num("clamp_j", Eclamp); num("supply_cut_t", supply_t < 0 ? NAN : supply_t);
  num("arm_energy_residual_j", Wjoint - Wwall - (real.energy(q, qd) - E0)); num("joint_energy_residual_j", in_ - fr - gl - Wjoint - (Erot - rot0)); num("energy_scale_j", scale); num("shaft_scale_j", escale); num("electrical_residual_rel", elec); num("arm_energy_j", real.energy(q, qd) - E0);
  vec("window_pos_rad", [&](int i) { return so_p[i]; }); vec("window_vel_rad_s", [&](int i) { return so_v[i]; }); vec("window_over_rad_s", [&](int i) { return so_o[i]; }); vec("window_cross_rad", [&](int i) { return so_c[i]; }); vec("host_err_rad", [&](int i) { return he[i]; }); vec("host_residual_nm", [&](int i) { return hc[i]; }); vec("i_peak_a", [&](int i) { return js[i]->i_peak; }); vec("gates_off_t", [&](int i) { return js[i]->off_t < 0 ? NAN : js[i]->off_t; }); vec("rejected", [&](int i) { return (double)js[i]->rejected; }); vec("duty_over", [&](int i) { return (double)js[i]->over; }); vec("winding_c", [&](int i) { return js[i]->P.Tw; }); vec("q_end", [&](int i) { return q[i]; });
  std::cout << o.str() << "}\n"; return 0; }
int main(int argc, char **argv) { if (argc != 2) { std::cerr << "usage: arm case.json\n"; return 2; } try { std::ifstream f(argv[1]); std::stringstream b; b << f.rdbuf(); return run(J::parse(b.str())); } catch (const std::exception &e) { std::cerr << "arm: " << e.what() << '\n'; return 1; } }
