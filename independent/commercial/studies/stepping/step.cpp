// SPDX-License-Identifier: MIT
// OUR SIMULATION: openstack/robot/body.cpp (moving bodies, floor) + openstack/twin/joint.hpp (drive, motor, gear), both included unchanged, + a body sensor + message
// delays + walk.hpp. The body sensor and message code are copied from openstack/balance/balance.cpp (hash in __init__.py). The controller gets a wk::Sense and nothing else.
#include <array>
#include <memory>
#include <random>
#include <stdexcept>
#include <string>
#include "../../openstack/robot/body.cpp"
#include "../../openstack/twin/joint.hpp"
#include "walk.hpp"
namespace {
using wk::Ask;
struct Imu { double bg[3], ba[3], sg[3], sa[3], mis[3], ng, na[3], fg, fa, late, at[3]; };
struct Link_ { double host, slot, fw0, fw1, loss, per_bus; };
struct Err { double amps, noise, late, after_gear, after_noise; };           // slow current error: A (random walk with 20 Hz corner), N.m rms per command, s, use the sensor after the gear?, its noise rad
struct Event { double t; int kind, j; double v; };                          // 0 off, 1 windings shorted, 2 brake, 3 processor hung (last voltage stays), 4 off the bus (the drive's own time-out rule acts)
struct Two { double x1 = 0, x2 = 0, b0 = 0, a1 = 0, a2 = 0, y1 = 0, y2 = 0; void corner(double f, double fs) { const double k = std::tan(M_PI * f / fs), n = 1 / (1 + std::sqrt(2.) * k + k * k); b0 = k * k * n; a1 = 2 * (k * k - 1) * n; a2 = (1 - std::sqrt(2.) * k + k * k) * n; } double step(double x) { const double y = b0 * (x + 2 * x1 + x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };
struct Wire { double t; int j; Ask a; };

struct Sim {
  Robot b; std::vector<tw::Short> d; wk::Walk ctl; Imu im{}; Link_ li{}; Err er{}; std::vector<double> gain, off, zero, wander; double h = 1e-4, dt = .004; long n = 0; std::mt19937_64 rng; std::vector<Event> ev; size_t ne = 0;
  std::vector<double> tau, sens; std::vector<Wire> wire; wk::Sense seen, next; std::vector<Ask> ask; std::vector<double> zout, amp, ph1, ph2;      // the second sensor, after the gear: its own zero error, and how crooked it reads over a turn (peak, two phases)
  Two flt[6]; V vlast; std::deque<std::pair<double, std::array<double, 6>>> raw; std::vector<char> gone;
  double fell = -1, top_tilt = 0, t_stop = 1e9, pt = 1e9, pd = .1, pz = 0; V pf; std::vector<double> *log = nullptr, *talk = nullptr; int every = 40;
  // score, from the truth, never shown to the controller
  double foot_top[2] = {}, air_t[2] = {}, land_t[2] = {-1, -1}, slip = 0, back_J = 0, in_J = 0, back_W = 0, p1 = 0, e_max[2] = {}, clear[2] = {}, cop_out = 0; int lands[2] = {}; bool air[2] = {}; std::vector<double> gmax, gland, imax, watts, over; std::vector<int> trips; std::vector<double> apex, impact; double lift[2] = {}, scrape = 0; V fpos[2];
  double jx = 0, jz = 0, fzsum = 0, legp[2] = {}, leg_W = 0, leg_J = 0, book = 0, one_W = 0; long nrms = 0; std::vector<double> rms;
  double g(double s = 1) { return std::normal_distribution<double>(0, s)(rng); }
  double u(double a, double c) { return std::uniform_real_distribution<double>(a, c)(rng); }
  double t() const { return n * h; }
  double bend(int j, double q) const { return amp.empty() ? 0 : amp[j] * (.8 * std::sin(q + ph1[j]) + .2 * std::sin(2 * q + ph2[j])); }      // once and twice a turn: a magnet off centre and tilted. The split is OUR CHOICE
  double tilt() const { return std::acos(std::clamp(1 - 2 * (b.quat[0] * b.quat[0] + b.quat[1] * b.quat[1]), -1., 1.)); }
  V com(V *vel = nullptr) const { V c, p; double m = 0; for (auto &l : b.L) { S6 z = l.I * l.vel; p = p + z.v; m += l.m; c = c + l.m * (l.o + l.R * l.c); } if (vel) *vel = (1 / m) * p; return (1 / m) * c; }
  V sole(int f) const { const Link &l = b.L[ctl.foot[f]]; return l.o + l.R * V{0, 0, ctl.sole}; }

  void imu() {
    const Link &l = b.L[0]; const V at{im.at[0], im.at[1], im.at[2]}, vp = l.vel.v + cross(l.vel.w, l.R * at); const double T = 5e-4; V acc{(vp.x - vlast.x) / T, (vp.y - vlast.y) / T, (vp.z - vlast.z) / T + G}; vlast = vp; if (n == 0) acc = {0, 0, G};
    const M back = tr(l.R); V w = back * l.vel.w, f = back * acc; const V e{im.mis[0], im.mis[1], im.mis[2]}; w = w - cross(e, w); f = f - cross(e, f); const double k = std::sqrt(1 / T / 2);
    double x[6] = {w.x, w.y, w.z, f.x, f.y, f.z}; std::array<double, 6> y; for (int i = 0; i < 3; ++i) { y[i] = flt[i].step(x[i] * (1 + im.sg[i]) + im.bg[i] + g(im.ng * k)); y[i + 3] = flt[i + 3].step(x[i + 3] * (1 + im.sa[i]) + im.ba[i] + g(im.na[i] * k)); }
    raw.push_back({t(), y}); while (raw.size() > 80) raw.pop_front(); }
  void tick() {
    seen = next; std::fill(next.fresh.begin(), next.fresh.end(), 0); if (n == 0) std::fill(seen.fresh.begin(), seen.fresh.end(), 1); { V w, f; int k = 0; for (auto &r : raw) if (r.first <= t() - im.late + 1e-9 && r.first > t() - im.late - dt + 1e-9) { w = w + V{r.second[0], r.second[1], r.second[2]}; f = f + V{r.second[3], r.second[4], r.second[5]}; ++k; } if (k) { w = (1. / k) * w; f = (1. / k) * f; seen.gyro = {w.x, w.y, w.z}; seen.acc = {f.x, f.y, f.z}; } }      // the mean of every sample since the last cycle: one sample a cycle turns shaking into false tilt
    ctl.step(seen, ask); if (talk) { auto &o = *talk; o.insert(o.end(), seen.q.begin(), seen.q.end()); o.insert(o.end(), seen.qd.begin(), seen.qd.end()); for (char c : seen.fresh) o.push_back(c); for (double x : {seen.gyro.x, seen.gyro.y, seen.gyro.z, seen.acc.x, seen.acc.y, seen.acc.z}) o.push_back(x); for (auto &a : ask) o.insert(o.end(), {a.q, a.qd, a.ff, a.ks, a.kd}); }
    const double rho = std::exp(-2 * M_PI * 20 * dt); for (size_t j = 0; j < d.size(); ++j) { wander[j] = rho * wander[j] + (er.amps > 0 ? g(er.amps * std::sqrt(1 - rho * rho)) : 0); if (gone[j]) continue; const bool lost = li.loss > 0 && u(0, 1) < li.loss; const double at = t() + li.host + li.slot * (j % (int)li.per_bus) / std::max(1., li.per_bus - 1) + u(li.fw0, li.fw1); if (!lost) wire.push_back({at, (int)j, ask[j]}); } }
  void deliver() { for (size_t k = 0; k < wire.size();) { Wire &x = wire[k]; if (x.t > t() + h) { ++k; continue; } auto &s = d[x.j]; const double N = s.N, z = zero[x.j];
      if (!s.hung && !s.off && !s.dead) { tw::Cmd c; c.t = std::max(x.t + er.late, s.t); c.mode = tw::POSITION; const double kt = s.ktm * N, bad = gain[x.j] * x.a.ff + off[x.j] + kt * wander[x.j] + (er.noise > 0 ? g(er.noise) : 0); c.pos = (x.a.q - z) * N; c.vel = x.a.qd * N; c.ff = (x.a.ff + bad) / N; c.kps = x.a.ks; c.kds = x.a.kd; c.tmax = ctl.tmax[x.j] / N; c.timeout = .05; s.in.push_back(c);
        next.q[x.j] = er.after_gear ? std::floor((b.q[x.j] + bend(x.j, b.q[x.j]) + (er.after_noise > 0 ? g(er.after_noise) : 0)) / tw::TAU * 16384) / 16384 * tw::TAU + (zout.empty() ? z : zout[x.j]) : s.pos() / N + z; next.qd[x.j] = s.vint / N; next.fresh[x.j] = 1; }
      wire[k] = wire.back(); wire.pop_back(); } }
  void fault(const Event &e) { auto &s = d[e.j]; switch (e.kind) { case 0: s.off = true; gone[e.j] = 1; break; case 1: s.hung = true; s.off = false; s.nn = 0; s.now.kind = 2; gone[e.j] = 1; break; case 2: s.off = true; s.fm.fc = s.fm.fs = e.v / s.N; gone[e.j] = 1; break; case 3: s.hung = true; gone[e.j] = 1; break; case 4: gone[e.j] = 1; break; case 5: ctl.r.clear(); break; case 6: s.tmode = (int)e.v; break; } }
  // Power one drive takes from the supply: copper and switch heat + shaft power. joint.hpp's own supply current is NOT used: it is worked out from the voltage before dead time takes its share,
  // so it charges the battery for volts that never reached the motor (about 110 W too much for this robot with the bought drives' dead time). See test_stepping.Supply.
  static double switching(const tw::Short &a) { const double i = std::hypot(a.id, a.iq); return i > 0 ? 6 / M_PI * a.diode * i + 3 * a.node : 0; }      // mean of |i| over three phases: 3 x 2/pi x peak
  static double drawn(const tw::Short &a) { return 1.5 * a.R * (a.id * a.id + a.iq * a.iq) + switching(a) + a.Tstep * a.w; }
  void step() {
    while (ne < ev.size() && ev[ne].t <= t() + 1e-9) fault(ev[ne++]);
    if (n % std::lround(5e-4 / h) == 0) imu(); if (n % std::lround(dt / h) == 0) tick(); deliver();
    b.pushes.clear(); if (t() >= pt - 1e-9 && t() < pt + pd - 1e-9) b.pushes.push_back({0, pf, {0, 0, pz}});
    const bool walked = ctl.s > .3 && fell < 0; nrms += walked; const double te = t() + h; double P = 0, Q[2] = {}; for (size_t j = 0; j < d.size(); ++j) { auto &a = d[j]; tau[j] = a.advance(te, b.q[j], b.qd[j]); const double w = drawn(a); P += w; book += (a.sb * a.vb + switching(a)) * h; if (walked) { rms[j] += tau[j] * tau[j]; if (w < 0) one_W = std::max(one_W, -w); } if (j < 12) Q[j / 6] += w; if (a.mode == tw::FAULT && !trips[j]) trips[j] = a.fault; if (a.capped) over[j] += h; }
    if (b.step(h, tau.data(), 2)) throw std::runtime_error("body diverged"); ++n; for (int f = 0; f < 2; ++f) { legp[f] += h / 1e-3 * (Q[f] - legp[f]); if (fell < 0) { leg_W = std::max(leg_W, -legp[f]); if (Q[f] < 0) leg_J -= Q[f] * h; } } score(P); if (log && n % every == 0) row(); }
  void score(double P) {
    if (P < 0) back_J -= P * h; else in_J += P * h; p1 += h / 1e-3 * (P - p1); back_W = std::max(back_W, -p1); if (n % 10 == 0) watts.push_back(p1);
    double fz[2] = {}; V cp[2]; for (auto &x : b.hits) { bool ok = false; for (int f = 0; f < 2; ++f) if (x.link == ctl.foot[f]) { fz[f] += x.f.z; ok = true; } if (!ok && fell < 0) fell = t(); jz += x.f.z * h; }
    const bool walking = ctl.s > .3 && fell < 0; for (int f = 0; f < 2; ++f) { const V p = sole(f); foot_top[f] = std::max(foot_top[f], fz[f]); if (walking) for (int j = 0; j < 6; ++j) { const int k = 6 * f + j; gmax[k] = std::max(gmax[k], std::fabs(tau[k])); imax[k] = std::max(imax[k], std::hypot(d[k].id, d[k].iq)); if (land_t[f] >= 0 && t() - land_t[f] < .05) gland[k] = std::max(gland[k], std::fabs(tau[k])); }
      if (land_t[f] >= 0 && t() - land_t[f] < .05 && !impact.empty()) lift[f] = std::max(lift[f], fz[f]);
      if (fz[f] < 1) { if (!air[f] && (air_t[f] += h) > .1) { air[f] = true; clear[f] = 0; } if (air[f]) clear[f] = std::max(clear[f], p.z); } else { if (air[f] && fz[f] > 20) { air[f] = false; ++lands[f]; land_t[f] = t(); apex.push_back(clear[f]); impact.push_back(norm(b.L[ctl.foot[f]].vel.v)); fpos[f] = p; } air_t[f] = 0; } }
    for (int i = 0; i < 2; ++i) if (walking) e_max[i] = std::max(e_max[i], std::fabs(ctl.e[i])); fzsum = fz[0] + fz[1];
    top_tilt = std::max(top_tilt, tilt()); if (fell < 0 && (tilt() > .6 || b.o.z < .5)) fell = t(); (void)cp; }
  void row() { V v; const V c = com(&v), a = sole(0), z = sole(1); const auto &q = b.quat; const double rx = std::atan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])), ry = std::asin(std::clamp(2 * (q[3] * q[1] - q[2] * q[0]), -1., 1.)); double fz[2] = {}; V cop; for (auto &x : b.hits) { for (int f = 0; f < 2; ++f) if (x.link == ctl.foot[f]) fz[f] += x.f.z; cop = cop + x.f.z * x.p; } const double s = fz[0] + fz[1]; if (s > 0) cop = (1 / s) * cop; const double *r = ctl.r.empty() ? nullptr : ctl.r.data() + 48; auto R = [&](int i) { return r ? r[i] : 0.; };
    double o[] = {t(), ctl.s, rx, ry, ctl.tx, ctl.ty, c.x, c.y, c.z, v.x, v.y, ctl.c.x, ctl.c.y, ctl.v.x, ctl.v.y, R(0), R(1), R(3), R(4), R(5), R(6), ctl.pc[0], ctl.pc[1], cop.x, cop.y, ctl.e[0], ctl.e[1], ctl.al, R(7), fz[0], fz[1], a.x, a.y, a.z, z.x, z.y, z.z, R(11), R(17), p1, ctl.Mx, ctl.My}; log->insert(log->end(), o, o + 42); for (int j = 0; j < 12; ++j) log->insert(log->end(), {b.q[j], ask[j].q, tau[j], ask[j].ff}); }
};
struct Setup { Sim s; std::unique_ptr<Sim> snap; std::vector<double> trace, talk; };
thread_local std::string why;
wk::V bv(const double *p) { return {p[0], p[1], p[2]}; }
void setup(wk::Walk &c, int np, const double *parts, const int *foot, const double *shape, const double *gains, double hz, const double *plan, int rows, double pdt, const double *K, const double *lash, const double *tmax, const double *marks, int nm, int rule, bool after) {
  for (int i = 0; i < np; ++i) { const double *p = parts + 18 * i; wk::Part l; l.up = (int)p[0]; l.iq = (int)p[1]; l.R = {{p[2], p[5], p[8]}, {p[3], p[6], p[9]}, {p[4], p[7], p[10]}}; l.at = bv(p + 11); l.axis = bv(p + 14); l.m = p[17]; l.c = bv(parts + 18 * np + 3 * i); c.P.push_back(l); }
  c.foot[0] = foot[0]; c.foot[1] = foot[1]; c.sole = shape[0]; c.mid = shape[1]; c.hx = shape[2]; c.hy = shape[3]; std::memcpy(&c.g, gains, sizeof(wk::Gains)); c.dt = 1 / hz; c.plan.assign(plan, plan + (size_t)rows * wk::ROW); c.rows = rows; c.pdt = pdt; c.K.assign(K, K + 24); c.lash.assign(lash, lash + 24); c.tmax.assign(tmax, tmax + 24); c.marks.assign(marks, marks + nm); c.rule = rule; c.sensed_after_gear = after; }
}  // namespace
extern "C" {
const char *st_error() { return why.c_str(); }
int st_gains() { return sizeof(wk::Gains) / 8; }
void *st_new(void *body, const char **js, int np, const double *parts, const int *foot, const double *shape, const double *gains, const double *plan, int rows, double pdt, const double *K, const double *lash, const double *tmax, const double *marks, int nm, int rule,
             const double *imu, const double *link, const double *err, const double *gain, const double *off, const double *zero, const double *q0, double h, double hz, unsigned long seed) {
  try { auto z = std::make_unique<Setup>(); Sim &s = z->s; const int nj = 24; s.b = *(Robot *)body; s.h = h; s.dt = 1 / hz; s.rng.seed(seed); s.tau.assign(nj, 0.); s.gone.assign(nj, 0); s.wander.assign(nj, 0.); for (auto *v : {&s.rms, &s.gmax, &s.gland, &s.imax, &s.over}) v->assign(nj, 0.); s.trips.assign(nj, 0);
    for (int j = 0; j < nj; ++j) { tw::Short x; x.load(J::parse(js[j])); x.th = x.filt = x.word = x.N * q0[j]; x.seen = true; x.wrap0 = 0; s.d.push_back(x); }
    std::memcpy((void *)&s.im, imu, sizeof(Imu)); std::memcpy(&s.li, link, sizeof(Link_)); std::memcpy(&s.er, err, sizeof(Err)); setup(s.ctl, np, parts, foot, shape, gains, hz, plan, rows, pdt, K, lash, tmax, marks, nm, rule, s.er.after_gear > 0);
    s.gain.assign(gain, gain + nj); s.off.assign(off, off + nj); s.zero.assign(zero, zero + nj); s.next.q.assign(q0, q0 + nj); for (int j = 0; j < nj; ++j) s.next.q[j] += zero[j]; s.next.qd.assign(nj, 0.); s.next.fresh.assign(nj, 1); s.next.acc = {0, 0, G}; s.seen = s.next;
    for (int i = 0; i < 6; ++i) { s.flt[i].corner(i < 3 ? s.im.fg : s.im.fa, 2000); if (i == 5) { auto &f = s.flt[5]; f.x1 = f.x2 = f.y1 = f.y2 = G; } } return z.release(); } catch (const std::exception &e) { why = e.what(); return nullptr; } }
void st_free(void *p) { delete (Setup *)p; }
int st_run(void *p, double until) { auto &s = ((Setup *)p)->s; try { while (s.t() < until - 1e-9) { s.step(); if (s.fell >= 0) return 1; } return 0; } catch (const std::exception &e) { why = e.what(); return -1; } }
// 24 values each: zero error of the sensor after the gear, peak of its bend, two phases. home: true if the zero was set in the starting pose, which takes the bend there out
void st_second(void *p, const double *zout, const double *amp, const double *p1, const double *p2, const double *q0, int home) { auto &s = ((Setup *)p)->s; s.amp.assign(amp, amp + 24); s.ph1.assign(p1, p1 + 24); s.ph2.assign(p2, p2 + 24); s.zout.assign(zout, zout + 24); for (int j = 0; j < 24; ++j) { const double at = s.bend(j, q0[j]); if (home) s.zout[j] -= at; if (s.er.after_gear > 0) s.next.q[j] = q0[j] + at + s.zout[j]; } s.seen = s.next; }
void st_event(void *p, double t, int kind, int j, double v) { ((Setup *)p)->s.ev.push_back({t, kind, j, v}); }
void st_push(void *p, double t, double d, const double *f, double z) { auto &s = ((Setup *)p)->s; s.pt = t; s.pd = d; s.pf = vec(f); s.pz = z; }
void st_save(void *p) { auto z = (Setup *)p; z->snap = std::make_unique<Sim>(z->s); }
void st_back(void *p) { auto z = (Setup *)p; z->s = *z->snap; z->trace.clear(); }
void st_rule(void *p, int r) { ((Setup *)p)->s.ctl.rule = r; }
void st_trace(void *p, int every) { auto z = (Setup *)p; z->s.every = every; z->s.log = every ? &z->trace : nullptr; z->trace.clear(); }
int st_rows(void *p, double *o) { auto z = (Setup *)p; if (o) std::copy(z->trace.begin(), z->trace.end(), o); return (int)z->trace.size(); }
void st_talk(void *p, int on) { auto z = (Setup *)p; z->talk.clear(); z->s.talk = on ? &z->talk : nullptr; }
int st_said(void *p, double *o) { auto z = (Setup *)p; if (o) std::copy(z->talk.begin(), z->talk.end(), o); return (int)z->talk.size(); }
int st_watts(void *p, double *o) { auto &w = ((Setup *)p)->s.watts; if (o) std::copy(w.begin(), w.end(), o); return (int)w.size(); }
int st_lands(void *p, double *o) { auto &s = ((Setup *)p)->s; if (o) for (size_t i = 0; i < s.apex.size(); ++i) { o[2 * i] = s.apex[i]; o[2 * i + 1] = s.impact[i]; } return (int)s.apex.size(); }
void st_state(void *p, double *o) { auto &s = ((Setup *)p)->s; V v; const V c = s.com(&v), a = s.sole(0), z = s.sole(1); double x[] = {s.t(), s.fell, s.tilt(), s.top_tilt, c.x, c.y, c.z, v.x, v.y, a.x, a.y, a.z, z.x, z.y, z.z, (double)s.lands[0], (double)s.lands[1], s.foot_top[0], s.foot_top[1], s.e_max[0], s.e_max[1], s.back_J, s.in_J, s.back_W, s.jz, s.ctl.s, s.ctl.noticed, (double)s.ctl.gone, s.fzsum, s.leg_W, s.leg_J, s.book, s.one_W}; std::memcpy(o, x, sizeof x); }
void st_joints(void *p, double *o) { auto &s = ((Setup *)p)->s; for (int j = 0; j < 24; ++j) { double x[] = {s.gmax[j], s.gland[j], s.imax[j], s.over[j], (double)s.trips[j], s.b.q[j], s.d[j].Tw, std::sqrt(s.rms[j] / std::max(1L, s.nrms))}; std::memcpy(o + 8 * j, x, sizeof x); } }
// the controller alone: no simulator attached
void *st_ctl(int np, const double *parts, const int *foot, const double *shape, const double *gains, double hz, const double *plan, int rows, double pdt, const double *K, const double *lash, const double *tmax, const double *marks, int nm, int rule, int after) { auto *c = new wk::Walk; setup(*c, np, parts, foot, shape, gains, hz, plan, rows, pdt, K, lash, tmax, marks, nm, rule, after); return c; }
void st_ctl_free(void *p) { delete (wk::Walk *)p; }
void st_ctl_step(void *p, const double *q, const double *qd, const double *fresh, const double *body, double *out) { auto &c = *(wk::Walk *)p; wk::Sense s; s.q.assign(q, q + 24); s.qd.assign(qd, qd + 24); s.fresh.resize(24); for (int j = 0; j < 24; ++j) s.fresh[j] = fresh[j] > 0; s.gyro = bv(body); s.acc = bv(body + 3); std::vector<Ask> a; c.step(s, a); for (int j = 0; j < 24; ++j) { double x[] = {a[j].q, a[j].qd, a[j].ff, a[j].ks, a[j].kd}; std::memcpy(out + 5 * j, x, sizeof x); } }
}
