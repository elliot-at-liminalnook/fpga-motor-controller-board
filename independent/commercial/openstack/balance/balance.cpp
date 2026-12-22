// SPDX-License-Identifier: MIT
// OUR SIMULATION: robot/body.cpp (moving bodies, floor) + twin/joint.hpp (drive, motor, gear) + a body sensor + message delays + controller.hpp.
// The first two are included, not copied. The controller gets a bal::Sense and nothing else.
#include <array>
#include <memory>
#include <random>
#include <stdexcept>
#include "../robot/body.cpp"
#include "../twin/joint.hpp"
#include "controller.hpp"
namespace {
using bal::Ask;
struct Imu { double bg[3], ba[3], sg[3], sa[3], mis[3], ng, na[3], fg, fa, late, at[3]; };      // zero offsets, scale errors, mounting error (rad), noise per root hertz, filter corner (Hz), age when read (s), place on the trunk
struct Link_ { double host, slot, fw0, fw1, loss, per_bus; };               // seconds: computing, spread of one bus's drives, drive firmware least and most. loss: share of frames
struct Err { double gain, off, noise, late; };                              // drive torque errors: share, N.m, N.m rms per command, extra delay s
struct Event { double t; int kind, j; double v; };                          // 0 off, 1 windings shorted, 2 brake (N.m at rotor), 3 processor hung, 4 encoder jump (rad at rotor), 5 encoder frozen, 6 host stops balancing and holds stiffly
struct Two { double x1 = 0, x2 = 0, b0 = 0, a1 = 0, a2 = 0, y = 0; void corner(double f, double fs) { const double k = std::tan(M_PI * f / fs), n = 1 / (1 + std::sqrt(2.) * k + k * k); b0 = k * k * n; a1 = 2 * (k * k - 1) * n; a2 = (1 - std::sqrt(2.) * k + k * k) * n; } double y1 = 0, y2 = 0; double step(double x) { y = b0 * (x + 2 * x1 + x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };
struct Wire { double t; int j; Ask a; bool stop; };

struct Sim {
  Robot b; std::vector<tw::Short> d; bal::Balance ctl; Imu im{}; Link_ li{}; Err er{}; std::vector<double> gain, off, zero; double h = 50e-6, dt = .002; long n = 0; std::mt19937_64 rng; std::vector<Event> ev; size_t ne = 0;
  std::vector<double> tau; std::vector<Wire> wire; bal::Sense seen, next; std::vector<Ask> ask; Two flt[6]; V vlast; std::deque<std::pair<double, std::array<double, 6>>> raw; std::vector<char> gone; int trunk_push = 0; double P0 = 0, pt = 1e9, pd = .1; V pf; V jc, p0; double e0 = 0; double fell = -1, hit = 0, slip = 0, tq = 0, top_tilt = 0, far = 0; long ktick = 0; std::vector<double> *log = nullptr, *talk = nullptr; int every = 40; V cop; double fz = 0;
  double g(double s = 1) { return std::normal_distribution<double>(0, s)(rng); }
  double u(double a, double c) { return std::uniform_real_distribution<double>(a, c)(rng); }
  double t() const { return n * h; }
  double tilt() const { return std::acos(std::clamp(1 - 2 * (b.quat[0] * b.quat[0] + b.quat[1] * b.quat[1]), -1., 1.)); }
  V com(V *vel = nullptr) const { V c, p; double m = 0; for (auto &l : b.L) { S6 z = l.I * l.vel; p = p + z.v; m += l.m; c = c + l.m * (l.o + l.R * l.c); } if (vel) *vel = (1 / m) * p; return (1 / m) * c; }

  void imu() {                                                              // what the chip would give, at 2000 samples a second
    const Link &l = b.L[0]; const V at{im.at[0], im.at[1], im.at[2]}, vp = l.vel.v + cross(l.vel.w, l.R * at); const double T = 5e-4; V acc{(vp.x - vlast.x) / T, (vp.y - vlast.y) / T, (vp.z - vlast.z) / T + G}; vlast = vp; if (n == 0) acc = {0, 0, G};
    const M back = tr(l.R); V w = back * l.vel.w, f = back * acc; const V e{im.mis[0], im.mis[1], im.mis[2]}; w = w - cross(e, w); f = f - cross(e, f); const double k = std::sqrt(1 / T / 2);
    double x[6] = {w.x, w.y, w.z, f.x, f.y, f.z}; std::array<double, 6> y; for (int i = 0; i < 3; ++i) { y[i] = flt[i].step(x[i] * (1 + im.sg[i]) + im.bg[i] + g(im.ng * k)); y[i + 3] = flt[i + 3].step(x[i + 3] * (1 + im.sa[i]) + im.ba[i] + g(im.na[i] * k)); }
    raw.push_back({t(), y}); while (raw.size() > 40) raw.pop_front(); }
  void tick() {                                                             // the host: read, think, send
    seen = next; for (auto &r : raw) if (r.first <= t() - im.late + 1e-9) { seen.gyro = {r.second[0], r.second[1], r.second[2]}; seen.acc = {r.second[3], r.second[4], r.second[5]}; }
    ctl.step(seen, ask); if (talk) { auto &o = *talk; o.insert(o.end(), seen.q.begin(), seen.q.end()); o.insert(o.end(), seen.qd.begin(), seen.qd.end()); for (double x : {seen.gyro.x, seen.gyro.y, seen.gyro.z, seen.acc.x, seen.acc.y, seen.acc.z}) o.push_back(x); for (auto &a : ask) o.insert(o.end(), {a.q, a.ff, a.ks, a.kd}); }
    for (size_t j = 0; j < d.size(); ++j) { if (gone[j]) continue; const bool lost = li.loss > 0 && u(0, 1) < li.loss; const double at = t() + li.host + li.slot * (j % (int)li.per_bus) / std::max(1., li.per_bus - 1) + u(li.fw0, li.fw1); if (!lost) wire.push_back({at, (int)j, ask[j], false}); }
    ++ktick; }
  void deliver() { for (size_t k = 0; k < wire.size();) { Wire &x = wire[k]; if (x.t > t() + h) { ++k; continue; } auto &s = d[x.j]; const double N = s.N; Ask a = x.a; a.ff = a.ff * (1 + gain[x.j]) + (a.ks < 1 ? off[x.j] + (er.noise > 0 ? g(er.noise) : 0) : 0);
      tw::Cmd c; c.t = std::max(x.t + er.late, s.t); c.mode = tw::POSITION; c.pos = (a.q - (zero.empty() ? 0. : zero[x.j])) * N; c.vel = a.qd * N; c.ff = a.ff / N; c.kps = a.ks; c.kds = a.kd; c.tmax = ctl.g.tmax / N; c.timeout = .1; s.in.push_back(c); next.q[x.j] = s.pos() / N + (zero.empty() ? 0. : zero[x.j]); next.qd[x.j] = s.vint / N; wire[k] = wire.back(); wire.pop_back(); } }
  void fault(const Event &e) { auto one = [&](int j) { auto &s = d[j]; switch (e.kind) { case 0: s.off = true; gone[j] = 1; break; case 1: s.hung = true; s.off = false; s.nn = 0; s.now.kind = 2; gone[j] = 1; break; case 2: s.off = true; s.fm.fc = s.fm.fs = e.v; gone[j] = 1; break; case 3: s.hung = true; break; case 4: s.jump += e.v; break; case 5: s.frozen = true; break; } };
    if (e.kind == 6) ctl.freeze(next); else if (e.j >= 0) one(e.j); else for (size_t j = 0; j < d.size(); ++j) one((int)j); }
  void step() {
    while (ne < ev.size() && ev[ne].t <= t() + 1e-9) fault(ev[ne++]);
    if (n % std::lround(5e-4 / h) == 0) imu(); if (n % std::lround(dt / h) == 0) tick(); deliver();
    const bool on = t() >= pt - 1e-9 && t() < pt + pd - 1e-9; b.pushes.clear(); if (on) b.pushes.push_back({0, pf, {0, 0, P0}});
    const double te = t() + h; for (size_t j = 0; j < d.size(); ++j) { tau[j] = d[j].advance(te, b.q[j], b.qd[j]); }
    if (b.step(h, tau.data(), 2)) throw std::runtime_error("body diverged"); ++n;
    cop = {}; fz = 0; for (auto &x : b.hits) { jc = jc + h * x.f; fz += x.f.z; cop = cop + x.f.z * x.p; if (fell < 0 && x.link != ctl.foot[0] && x.link != ctl.foot[1]) { hit = std::max(hit, norm(b.L[x.link].vel.v)); fell = t(); } } if (fz > 0) cop = (1 / fz) * cop;
    top_tilt = std::max(top_tilt, tilt()); if (log && n % every == 0) row(); }
  bool down() const { return fell >= 0 || tilt() > 1. || b.o.z < .45; }
  void row() { V v; const V c = com(&v); double k = 0; for (int f : ctl.foot) k += tau[b.L[b.L[f].up].iq]; const auto &q = b.quat; const double rx = std::atan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])), ry = std::asin(std::clamp(2 * (q[3] * q[1] - q[2] * q[0]), -1., 1.));
    const V fm = .5 * (b.L[ctl.foot[0]].o + b.L[ctl.foot[1]].o); double z[] = {t(), rx, ry, ctl.up.x, ctl.up.y, c.x, c.y, c.z, v.x, v.y, ctl.c.x, ctl.c.y, ctl.v.x, ctl.v.y, ctl.pc[0], ctl.pc[1], cop.x, cop.y, fz, k, fm.x, fm.y, ctl.xi[0], ctl.xi[1], ctl.Mx, ctl.My}; log->insert(log->end(), z, z + 26); }
};
struct Setup { Sim s; std::unique_ptr<Sim> snap; std::vector<double> trace, talk; };
thread_local std::string why;
bal::V bv(const double *p) { return {p[0], p[1], p[2]}; }
void setup(bal::Balance &c, int nj, int np, const double *parts, const double *qref, const double *mark, const int *foot, const double *shape, const double *gains, double hz) {
  for (int i = 0; i < np; ++i) { const double *p = parts + 18 * i; bal::Part l; l.up = (int)p[0]; l.iq = (int)p[1]; l.R = {{p[2], p[5], p[8]}, {p[3], p[6], p[9]}, {p[4], p[7], p[10]}}; l.at = bv(p + 11); l.axis = bv(p + 14); l.m = p[17]; l.c = bv(parts + 18 * np + 3 * i); c.P.push_back(l); }
  c.foot[0] = foot[0]; c.foot[1] = foot[1]; c.fx0 = shape[0]; c.fx1 = shape[1]; c.fy = shape[2]; c.sole = shape[3]; std::memcpy(&c.g, gains, sizeof(bal::Gains)); c.dt = 1 / hz;
  for (int j = 0; j < nj; ++j) { c.qref.push_back(qref[j]); c.leg.push_back(mark[j] > 0); c.ankle.push_back(mark[j] > 1); c.roll.push_back(mark[j] == .5 ? -1 : mark[j] == 2.5 ? 1 : 0); }}          // mark: 0 arm, 1 leg, 2 ankle; .5 hip roll, 2.5 ankle roll
}  // namespace
extern "C" {
const char *bl_error() { return why.c_str(); }
// The controller alone, for a script or a real robot. No simulator is attached.
void *bl_ctl(int nj, int np, const double *parts, const double *qref, const double *mark, const int *foot, const double *shape, const double *gains, double hz) { auto *c = new bal::Balance; setup(*c, nj, np, parts, qref, mark, foot, shape, gains, hz); return c; }
void bl_ctl_free(void *p) { delete (bal::Balance *)p; }
void bl_ctl_step(void *p, const double *q, const double *qd, const double *body, double *out) { auto &c = *(bal::Balance *)p; const size_t n = c.qref.size(); bal::Sense s; s.q.assign(q, q + n); s.qd.assign(qd, qd + n); s.gyro = bv(body); s.acc = bv(body + 3); std::vector<Ask> a; c.step(s, a); for (size_t j = 0; j < n; ++j) { out[4 * j] = a[j].q; out[4 * j + 1] = a[j].ff; out[4 * j + 2] = a[j].ks; out[4 * j + 3] = a[j].kd; } }
void bl_talk(void *p, int on) { auto z = (Setup *)p; z->talk.clear(); z->s.talk = on ? &z->talk : nullptr; }
int bl_said(void *p, double *o) { auto z = (Setup *)p; if (o) std::copy(z->talk.begin(), z->talk.end(), o); return (int)z->talk.size(); }
// body: a robot from the same body.cpp. js: one twin/joint.hpp description per drive. parts: per link up, iq, R (9, rows), at 3, axis 3, m, c 3
void *bl_new(void *body, int nj, const char **js, int np, const double *parts, const double *qref, const double *mark, const int *foot, const double *shape, const double *gains, const double *imu, const double *link, const double *err, double h, double hz, unsigned long seed, int ne, const double *ev) {
  try { auto z = std::make_unique<Setup>(); Sim &s = z->s; s.b = *(Robot *)body; s.h = h; s.dt = 1 / hz; s.rng.seed(seed); s.tau.assign(nj, 0.); s.gone.assign(nj, 0);
    for (int j = 0; j < nj; ++j) { tw::Short x; const J c = J::parse(js[j]); x.load(c); x.th = x.N * qref[j]; s.d.push_back(x); }
    setup(s.ctl, nj, np, parts, qref, mark, foot, shape, gains, hz); std::memcpy((void *)&s.im, imu, sizeof(Imu)); std::memcpy(&s.li, link, sizeof(Link_)); std::memcpy(&s.er, err, sizeof(Err));
    for (int j = 0; j < nj; ++j) { s.gain.push_back(s.er.gain * s.g()); s.off.push_back(s.er.off * s.g()); } s.next.q = s.ctl.qref; s.next.qd.assign(nj, 0.); s.seen = s.next;
    for (int i = 0; i < 6; ++i) { s.flt[i].corner(i < 3 ? s.im.fg : s.im.fa, 2000); if (i == 5) { auto &f = s.flt[5]; f.x1 = f.x2 = f.y1 = f.y2 = G; } }
    for (int i = 0; i < ne; ++i) s.ev.push_back({ev[4 * i], (int)ev[4 * i + 1], (int)ev[4 * i + 2], ev[4 * i + 3]}); s.p0 = s.com(); return z.release(); } catch (const std::exception &e) { why = e.what(); return nullptr; } }
void bl_free(void *p) { delete (Setup *)p; }
// stop 1: end when down. 2: also end as soon as the answer is clear. Lost: true capture point 0.25 m from the middle of the feet, twice the foot. Safe: within 40 mm and slower than 0.05 m/s for 0.4 s.
int bl_run(void *p, double until, int stop) { auto &s = ((Setup *)p)->s; try { int calm = 0; while (s.t() < until - 1e-9) { s.step(); if (stop && s.down()) return 1;
    if (stop == 2 && s.n % 100 == 0 && s.t() > s.pt + s.pd) { V v; const V c = s.com(&v), f = .5 * (s.b.L[s.ctl.foot[0]].o + s.b.L[s.ctl.foot[1]].o); const double w = std::sqrt(G / c.z), x = c.x - f.x + v.x / w, y = c.y - f.y + v.y / w; if (std::hypot(x, y) > .25) return 1; calm = std::hypot(x, y) < .04 && std::hypot(v.x, v.y) < .05 && s.tilt() < .15 ? calm + 1 : 0; if (calm * 100 * s.h >= .4) return 0; } } return 0; } catch (const std::exception &e) { why = e.what(); return -1; } }
// joint zeros set wrong by z radians: the drive, and so the controller, reads z too much and holds z too little
void bl_zero(void *p, const double *z) { auto &s = ((Setup *)p)->s; s.zero.assign(z, z + s.d.size()); for (size_t j = 0; j < s.d.size(); ++j) s.next.q[j] += z[j]; s.seen = s.next; }
void bl_save(void *p) { auto z = (Setup *)p; z->snap = std::make_unique<Sim>(z->s); }
void bl_back(void *p) { auto z = (Setup *)p; z->s = *z->snap; z->trace.clear(); }
void bl_push(void *p, double t, double d, const double *f, double height) { auto &s = ((Setup *)p)->s; s.pt = t; s.pd = d; s.pf = vec(f); s.P0 = height; }
void bl_event(void *p, double t, int kind, int j, double v) { auto &s = ((Setup *)p)->s; s.ev.push_back({t, kind, j, v}); }
void bl_aim(void *p, double x0, double y0) { auto &g = ((Setup *)p)->s.ctl.g; g.x0 = x0; g.y0 = y0; }
void bl_trace(void *p, int every) { auto z = (Setup *)p; z->s.every = every; z->s.log = every ? &z->trace : nullptr; z->trace.clear(); }
int bl_rows(void *p, double *o, int cap) { auto z = (Setup *)p; const int n = (int)z->trace.size(); if (o) std::copy(z->trace.begin(), z->trace.begin() + std::min(n, cap), o); return n; }
// true end state: t, down, time of first touch, speed there, tilt, highest tilt, com 3, com speed 3, contact impulse 3, kinetic, potential, work joints pushes contact bearings, mid-feet x y, base z
void bl_state(void *p, double *o) { auto &s = ((Setup *)p)->s; V v; const V c = s.com(&v); double K[12]; rb_sums(&s.b, K); const V f = .5 * (s.b.L[s.ctl.foot[0]].o + s.b.L[s.ctl.foot[1]].o); double z[] = {s.t(), (double)s.down(), s.fell, s.hit, s.tilt(), s.top_tilt, c.x, c.y, c.z, v.x, v.y, v.z, s.jc.x, s.jc.y, s.jc.z, K[0], K[1], s.b.work[0], s.b.work[1], s.b.work[2], s.b.work[3], f.x, f.y, s.b.o.z}; std::memcpy(o, z, sizeof z); }
}
