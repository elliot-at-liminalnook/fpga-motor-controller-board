// SPDX-License-Identifier: MIT (a drive library loaded at run time keeps its own licence: moteus is Apache-2.0)
// C interface to both fast levels, plus one test arm (a single link) that treats both levels exactly alike.
//   level 1 "switch": the maker's compiled control source on the switched bench motor, studies/capstone/joint.hpp, included not copied
//   level 2 "joint":  joint.hpp
#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>
#include <memory>
#include "../../studies/capstone/joint.hpp"
#include "joint.hpp"
namespace {
thread_local std::string why;
enum Fault { ENC_FREEZE, ENC_JUMP, HANG, GATE_OFF, SUPPLY_CUT, PHASE_DEAD, SILENT };
struct Drive { virtual ~Drive() = default; virtual double advance(double te, double q, double qd) = 0; virtual void command(const tw::Cmd &c) = 0; virtual bool fault(int k, int on, double v) = 0; virtual void report(double *o) = 0; virtual void truth(double *o) = 0; virtual void place(double q, double tau) = 0; virtual double rotor() = 0; };

struct Quick final : Drive { tw::Short s;
  explicit Quick(const J &j) { s.load(j); }
  double advance(double te, double q, double qd) override { return s.advance(te, q, qd); }
  void command(const tw::Cmd &c) override { s.in.push_back(c); }
  bool fault(int k, int on, double v) override { switch (k) { case ENC_FREEZE: s.frozen = on; return true; case ENC_JUMP: s.jump += on ? v : -v; return true; case HANG: s.hung = on; return true; case GATE_OFF: s.off = on; return true; case SUPPLY_CUT: s.cut = on; return true; default: return false; } }
  void report(double *o) override { const bool live = s.mode == tw::POSITION || (s.mode == tw::TIMEOUT && s.tmode); double r[8] = {(double)s.mode, (double)(s.mode == tw::FAULT ? s.fault : 0), s.pos(), s.vint, live ? s.ktm * s.miq : 0, s.miq, s.fb, s.Th}; std::copy(r, r + 8, o); }
  void truth(double *o) override { const bool on = s.now.kind != 0 && !s.off; double r[11] = {s.th, s.w, s.si, s.sT, s.sg, s.vb, s.sb, s.Tw, s.Tf, (double)on, (double)(s.mode == tw::FAULT ? s.fault : 0)}; std::copy(r, r + 11, o); }
  void place(double q, double tau) override { s.th = s.N * (q + tau / s.K + (tau > 0 ? 1 : tau < 0 ? -1 : 0) * .5 * s.lash); }
  double rotor() override { return s.th; } };

struct Switched final : Drive { cap::Joint j; double iq = 0, T = 0, g = 0, ib = 0; long lim0 = 0;
  explicit Switched(const J &c) { j.load(c, (uint64_t)c.num("seed", 1)); const J &x = c.at("extra"); j.P.m.iksat = x.num("flux_half_a", 0); j.P.me.fm.b = x.num("viscous", 0); j.P.me.fm.fc = j.P.me.fm.fs = x.num("coulomb_nm", 0); auto &h = j.P.ht; h.amb = x.num("ambient_c", 25); h.Cw = x.num("c_wind", h.Cw); h.Rwc = x.num("r_wc", h.Rwc); h.Cc = x.num("c_case", h.Cc); h.Rca = x.num("r_ca", h.Rca);
    j.P.Tw = x.num("winding0_c", h.amb); j.P.Tc = x.num("case0_c", h.amb); for (double &f : j.P.Tf) f = h.amb; j.P.Th = h.amb; j.P.m.tc_m = x.num("tc_flux", 0); j.P.m.tc_r = x.num("tc_r", j.P.m.tc_r); j.P.heat_params(); j.P.me.bk_on = false; }
  double advance(double te, double q, double qd) override { auto &P = j.P; const double h = te - j.t, g0 = P.tout_s, i0 = P.tot.iq, T0 = P.tot.T, p0 = P.tot.pdc; P.thl = q; P.wl = qd; P.al = 0; j.until(te); g = (P.tout_s - g0) / h; iq = (P.tot.iq - i0) / h; T = (P.tot.T - T0) / h; ib = (P.tot.pdc - p0) / h / std::max(1., P.vt); return g; }
  void command(const tw::Cmd &c) override { cap::Order o{c.t, {}}; o.c.mode = c.mode ? BM_IMPEDANCE : BM_STOP; o.c.pos_rad = c.pos; o.c.vel_rad_s = c.vel; o.c.ff_nm = c.ff; o.c.kp_nm_rad = c.kps * j.kp; o.c.kd_nm_s_rad = c.kds * j.kd; o.c.max_torque_nm = c.tmax; j.in.push_back(o); }
  bool fault(int k, int on, double v) override { switch (k) { case ENC_FREEZE: j.enc.frozen = on; return true; case ENC_JUMP: j.enc.jump += on ? v : -v; return true; case HANG: if (!on) return false; j.freeze(j.t, 0); return true; case GATE_OFF: if (!on) return false; j.stop_gates(j.t); return true; case SUPPLY_CUT: j.P.bus.open = on; return true;
      case PHASE_DEAD: j.stuck[(int)v] = on ? j.b.csa_bias_v / j.b.adc_vref * j.full : -1; return true; default: return false; } }
  void report(double *o) override { bm_tele z{}; j.api->telemetry(&z); double r[8] = {(double)z.mode, (double)z.fault, z.pos_rad, z.vel_rad_s, z.torque_nm, z.iq_a, z.vbus_v, j.P.Th}; std::copy(r, r + 8, o); }
  void truth(double *o) override { bm_tele z{}; j.api->telemetry(&z); double r[11] = {j.P.th, j.P.w, iq, T, g, j.P.vt, ib, j.P.Tw, std::max({j.P.Tf[0], j.P.Tf[1], j.P.Tf[2]}), (double)(j.powered()), (double)z.fault}; std::copy(r, r + 11, o); }
  void place(double q, double tau) override { auto &e = j.P.me; j.P.th = e.N * (q + tau / e.K + (tau > 0 ? 1 : tau < 0 ? -1 : 0) * .5 * e.lash); j.P.thl = q; }
  double rotor() override { return j.P.th; } };
template <class F> auto guard(F f, decltype(f()) bad) { try { return f(); } catch (const std::exception &e) { why = e.what(); return bad; } }
} // namespace
extern "C" {
const char *tw_error() { return why.c_str(); }
void *tw_open(int level, const char *json) { return guard([&]() -> void * { const J j = J::parse(json); std::unique_ptr<Drive> d; if (level == 1) d = std::make_unique<Switched>(j); else d = std::make_unique<Quick>(j); std::string bad; j.unused("", bad); if (!bad.empty()) throw std::runtime_error("unknown key:" + bad); return d.release(); }, nullptr); }
void tw_close(void *d) { delete (Drive *)d; }
int tw_advance(void **d, int n, double te, const double *q, const double *qd, double *tau) { return guard([&] { for (int i = 0; i < n; ++i) tau[i] = ((Drive *)d[i])->advance(te, q[i], qd[i]); return 0; }, -1); }
void tw_place(void *d, double q, double tau) { ((Drive *)d)->place(q, tau); }
void tw_command(void *d, const double *c) { tw::Cmd x; x.t = c[0]; x.mode = (int)c[1]; x.pos = c[2]; x.vel = c[3]; x.ff = c[4]; x.kps = c[5]; x.kds = c[6]; x.tmax = c[7]; x.timeout = c[8]; ((Drive *)d)->command(x); }
int tw_fault(void *d, int k, int on, double v) { return ((Drive *)d)->fault(k, on, v) ? 0 : -1; }
void tw_report(void *d, double *o) { ((Drive *)d)->report(o); }
void tw_truth(void *d, double *o) { ((Drive *)d)->truth(o); }
void tw_limited(void *d, double *o) { auto *s = dynamic_cast<Quick *>((Drive *)d); for (int i = 0; i < 5; ++i) o[i] = s ? (double)s->s.seen_[i] : 0; }

// One drive on one link. link: J, friction N.m.s/rad, gravity N.m (times cos q), wall position, wall stiffness N.m/rad, wall damping, gear ratio, q0, encoder mounting angle, time the clamp on the link opens
// cmds: rows of 9 as tw_command, positions and speeds at the JOINT, relative to nothing: the test arm is told the drive's zero, as after homing.
// ev: rows t, kind, on, value. kind < 100 as Fault, 100 = outside torque on the link set to value. trace: rows t q qd tau wall + 11 truth + 8 report
int tw_run(void *dv, const double *link, const double *cmds, int nc, const double *ev, int ne, double T, double h, double *trace, int every) {
  return guard([&] { auto &d = *(Drive *)dv; const double Jl = link[0], b = link[1], G = link[2], wp = link[3], wk = link[4], wc = link[5]; double q = link[7], qd = 0, ext = 0, r[8], tau, zero = 0; bool homed = false; int ic = 0, ie = 0, row = 0; const long n = std::lround(T / h); const double N = link[6];
    const double free_t = link[9]; d.place(q, G * std::cos(q));
    for (long k = 0; k < n; ++k) { const double t = k * h; if (!homed && k > 4) { d.report(r); zero = r[2] - d.rotor(); homed = true; zero = bm::TAU * std::round((zero - link[8]) / bm::TAU) + link[8]; }
      while (ie < ne && ev[4 * ie] <= t + 1e-12) { const double *e = ev + 4 * ie++; if (e[1] >= 100) ext = e[3]; else if (!d.fault((int)e[1], (int)e[2], e[3])) throw std::runtime_error("this level cannot do that fault"); }
      while (homed && ic < nc && cmds[9 * ic] < t + h) { const double *c = cmds + 9 * ic++; tw::Cmd x; x.t = std::max(t, c[0]); x.mode = (int)c[1]; x.pos = c[2] * N + zero; x.vel = c[3] * N; x.ff = c[4]; x.kps = c[5]; x.kds = c[6]; x.tmax = c[7]; x.timeout = c[8]; d.command(x); }
      tau = d.advance((k + 1) * h, q, qd); double f = 0; if (wk > 0 && q > wp) f = std::max(0., wk * (q - wp) + wc * qd); if (t >= free_t) { qd += h * (tau - b * qd - G * std::cos(q) + ext - f) / Jl; q += h * qd; }
      if (trace && (k + 1) % every == 0) { double *o = trace + 24 * row++; o[0] = (k + 1) * h; o[1] = q; o[2] = qd; o[3] = tau; o[4] = f; d.truth(o + 5); d.report(o + 16); } }
    return row; }, -1); }
}
