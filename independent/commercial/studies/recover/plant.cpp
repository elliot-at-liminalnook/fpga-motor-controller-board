// SPDX-License-Identifier: MIT
// The recommended parts on the 24-joint robot. OUR SIMULATION. Included, not copied: openstack/robot/body.cpp (bodies, floor), openstack/twin/joint.hpp
// (drive, motor, gear), studies/watcher/watcher.c (the supervisor of WATCHER.md). New here: one shared supply with a branch per limb, the host's plan and
// messages, brakes, reset leads. The supply follows studies/regen/bus.c, but each joint's power comes from its own simulated drive.
// COPY of studies/robotpack/pack.cpp, sha256 a0ecfffd, 2026-12-22. Additions are marked RECOVER: the drive and the card each take out a sensor step nothing could
// make, both legs follow one agreed stopping path when a limb's bus is lost, and more faults can be planted (slow slips, the card's own sensor).
#include <array>
#include <memory>
#include <random>
#include <stdexcept>
#include "../../openstack/robot/body.cpp"
#include "joint.hpp"
#include "watcher.h"
namespace {
constexpr int MB = 4;
struct Bus {                                                                  // battery - rb, lb - main node c0 - rh, lh - branch node (all its drives)
  double vs, rb, lb, c0, rh, lh, on, off, delay, vbr, rd, own_vbr, own_rd;    // on/off: clamp volts. vbr, rd: added surge diodes. own_: the ones already on each board
  double c[MB], ohm[MB], tvs[MB], own[MB];                                    // per branch: farad, clamp resistor (0: dead), number of diodes
  double v0, ib, v[MB], i[MB]; bool open, cut[MB], want[MB], act[MB]; double when[MB];
  double top[MB], low[MB], clampJ[MB], tvsJ[MB], imax[MB], i1[MB], i1max[MB], back1max[MB], battJ, inJ, outJ, ib1, ibmax, ibmin, clampW, sum2[MB], tsum;
  void start() { v0 = vs; ib = 0; open = false; for (int k = 0; k < MB; ++k) { v[k] = vs; i[k] = 0; cut[k] = want[k] = act[k] = false; when[k] = 0; } zero(); }
  void zero() { battJ = inJ = outJ = clampW = tsum = 0; ib1 = ib; ibmax = -1e9; ibmin = 1e9; for (int k = 0; k < MB; ++k) { top[k] = 0; low[k] = 1e9; clampJ[k] = tvsJ[k] = imax[k] = i1max[k] = back1max[k] = sum2[k] = 0; i1[k] = -i[k]; } }
  void step(double t, double h, const double *P) {                            // P: watts each branch's drives return, negative when they draw
    const int n = 100; const double d = h / n; for (int s = 0; s < n; ++s, t += d) {
      if (!open) ib += d / lb * (vs - rb * ib - v0); else ib = 0;
      double q0 = ib; battJ += ib * vs * d; ib1 += d / 1e-3 * (ib - ib1); ibmax = std::max(ibmax, ib1); ibmin = std::min(ibmin, ib1); tsum += d;
      for (int k = 0; k < MB; ++k) {
        i[k] += d / lh * (v[k] - v0 - rh * i[k]); if (cut[k] && i[k] < 0) i[k] = 0; q0 += i[k];      // positive towards the main node. A cut branch can still give back, through the diode of WATCHER.md
        const bool a = ohm[k] > 0 && (want[k] ? v[k] > off : v[k] > on); if (a != want[k]) { want[k] = a; when[k] = t + delay; } if (t >= when[k]) act[k] = want[k];
        const double ic = act[k] ? v[k] / ohm[k] : 0, it = tvs[k] > 0 && v[k] > vbr ? tvs[k] * (v[k] - vbr) / rd : 0, io = own[k] > 0 && v[k] > own_vbr ? own[k] * (v[k] - own_vbr) / own_rd : 0;
        clampJ[k] += ic * v[k] * d; clampW = std::max(clampW, ic * v[k]); tvsJ[k] += (it + io) * v[k] * d; (P[k] > 0 ? inJ : outJ) += std::fabs(P[k]) * d;
        v[k] = std::max(.5, v[k] + d / c[k] * (P[k] / std::max(1., v[k]) - ic - it - io - i[k]));
        top[k] = std::max(top[k], v[k]); low[k] = std::min(low[k], v[k]); imax[k] = std::max(imax[k], std::fabs(i[k])); i1[k] += d / 1e-3 * (-i[k] - i1[k]); i1max[k] = std::max(i1max[k], i1[k]); back1max[k] = std::max(back1max[k], -i1[k]); sum2[k] += i[k] * i[k] * d; }
      v0 += d / c0 * q0; } }
};
struct Msg { double t; int j; double q, qd, ff; };
struct Rep { double due, snap, pos, tau; int fault; uint32_t count; bool full = false; };
enum { OFF, SHORT, HUNG, JUMP, FROZEN, BUSLOST, OPEN, CLAMPDEAD, LIMP, FREEPLAN, OWNJUMP, OWNFROZEN };
struct Event { double t; int kind, j; double v; };
struct Seen { double tau = 0, iq = 0, err = 0, err2 = 0, spd = 0, back = 0, ph[3] = {0, 0, 0}, over = 0, iqsum = 0; };

struct Sim {
  Robot b; std::vector<tw::Short> d; Bus bus; std::vector<int> limb; std::vector<double> brake, fc0; double h, dt; long n = 0; std::mt19937_64 rng; std::vector<Event> ev; size_t ne = 0;
  std::vector<double> plan; double pdt = 1e-3, s = 0, rate = 1, slow = .1; bool loop = false, stopping = false; int react = 1; int wired = 1; size_t rows = 0;       // plan: rows x joints x (angle, speed, extra torque)
  double host, slot, fw0, fw1, loss; int per = 6; std::vector<Msg> wire; std::vector<Rep> rep; std::vector<Msg> last; bool lost[MB] = {}; std::vector<int> miss; std::vector<uint32_t> count;
  wt w[MB]; bool watch[MB] = {}; wt_in in[MB]; double t_brake[MB]; bool gripped[MB] = {}, told[MB] = {}; double t_poll[MB]; double brake_s = .02; std::vector<double> t_off;
  std::vector<double> tau, P, Nb, off, soft; std::vector<Seen> st; double push_t = 1e9, push_d = .1; V push_f; double push_z = 0; double t0 = 0, down = -1, tilt_max = 0, slip = 0; int foot[2]; bool fixed = false; std::vector<double> *log = nullptr; int every = 20; double why_t = -1; V f0[2];
  double tmo = .05, olim = 0; int lostn = 3, lostdo = 0, slipdo = 0; std::vector<double> dec, ojump, ofix, oraw, ovel, oreal; double ki = 0; std::vector<double> corr; std::vector<char> level; std::vector<char> ofroz, slipt; double slip_s = 0;       // RECOVER. lostdo: 0 as before, 1 brake everything at once, 2 ride the agreed path, 3 ride and then brake
  struct Past { double t; std::vector<double> q, v, f; }; std::array<Past, 64> hist; Past last_heard; long nt = 0, answered[MB] = {0, 0, 0, 0}; int ride = -1; double ride_t = -1, slip_t = -1;
  double t() const { return n * h; }
  double u(double a, double c) { return std::uniform_real_distribution<double>(a, c)(rng); }
  double tilt() const { return std::acos(std::clamp(1 - 2 * (b.quat[0] * b.quat[0] + b.quat[1] * b.quat[1]), -1., 1.)); }
  void at(double x, int j, double *o) const { const size_t nj = d.size(); const double T = (rows - 1) * pdt; if (loop) x = std::fmod(x, T); x = std::clamp(x, 0., T); const size_t k = std::min((size_t)(x / pdt), rows - 2); const double f = x / pdt - k; for (int c = 0; c < 3; ++c) o[c] = (1 - f) * plan[(k * nj + j) * 3 + c] + f * plan[((k + 1) * nj + j) * 3 + c]; }
  void tick() {                                                               // the host: one message to every drive, aimed at the moment the drive will act (FLEET.md, "centred")
    if (stopping) rate = std::max(0., rate - dt / slow);
    for (size_t j = 0; j < d.size(); ++j) { const double w0 = host + slot * (j % per) / std::max(1, per - 1); double o[3]; at(s + rate * (w0 + .5 * (fw0 + fw1)), (int)j, o); if (++miss[j] > (lostdo ? lostn : 3) && react) halt();
      if (ki > 0 && ride < 0 && level[j]) { double z[3]; at(s, (int)j, z); const double e = z[0] - z[2] * soft[j] - in[limb[j]].j[j % per].enc; if (!told[limb[j]]) corr[j] = std::clamp(corr[j] + dt * (ki * e - corr[j]), -.05, .05); o[0] += corr[j]; }      // the joint's true angle, seen by the card behind the gear, slowly steers the command
      if (ride >= 0) { const Past &p = last_heard; agreed((int)j, t() + w0 + .5 * (fw0 + fw1) - p.t, p.q[j], p.v[j], o); o[2] = p.f[j]; }        // exactly what the unreachable drives do by themselves
      { Past &p = hist[nt % 64]; if (j == 0) { p.t = t() + host + .5 * slot + .5 * (fw0 + fw1); p.q.resize(d.size()); p.v.resize(d.size()); p.f.resize(d.size()); } p.q[j] = o[0]; p.v[j] = ride >= 0 ? o[1] : o[1] * rate; p.f[j] = o[2]; } if (!lost[limb[j]] && !(loss > 0 && u(0, 1) < loss)) wire.push_back({t() + w0 + u(fw0, fw1), (int)j, o[0], ride >= 0 ? o[1] : o[1] * rate, o[2]}); }
    if (lostdo && ride < 0 && ride_t < 0) for (int k = 0; k < MB; ++k) { bool all = true; for (size_t j = 0; j < d.size(); ++j) if (limb[j] == k && (miss[j] <= lostn || rep[j].count == 0)) all = false; if (all) { ride_t = t(); if (lostdo >= 2) { ride = (int)answered[k]; last_heard = hist[ride % 64]; } if (lostdo != 2) shut(lostdo == 3 ? tmo + .05 : 0); break; } }
    ++nt;
    for (int k = 0; k < MB; ++k) if (!lost[k]) t_poll[k] = t() + host + slot + .1e-3;
    s += dt * rate; }
  // where a drive goes by itself x seconds after its last command: on at that speed until the timeout, then slowing down evenly
  void agreed(int j, double x, double q, double v, double *o) const { const double a = std::max(0., x - tmo), e = std::fabs(v) / dec[j], y = std::min(a, e); o[0] = q + v * std::min(x, tmo) + v * y - std::copysign(.5 * dec[j] * y * y, v); o[1] = a >= e ? 0 : v - std::copysign(dec[j] * a, v); }
  void shut(double wait) { for (int m = 0; m < MB; ++m) if (!told[m]) { told[m] = true; t_brake[m] = t() + brake_s + wait; } }
  void halt() { if (!stopping) { stopping = true; why_t = t(); } }
  void deliver() { for (size_t k = 0; k < wire.size();) { Msg &x = wire[k]; if (x.t > t() + h) { ++k; continue; } auto &a = d[x.j]; const double N = Nb[x.j], o0 = off[x.j]; tw::Cmd c;        // N: the ratio the host BELIEVES. The gear itself uses a.N
      c.t = std::max(x.t, a.t); c.mode = tw::POSITION; c.pos = x.q * N + o0; c.vel = x.qd * N; c.ff = x.ff / N; c.timeout = tmo; a.in.push_back(c); last[x.j] = x;
      wt_joint_in &g = in[limb[x.j]].j[x.j % per]; g.cmd_new = 1; g.cmd_pos = (float)x.q; g.cmd_vel = (float)x.qd;
      if (!a.hung && !a.off && !a.dead) { rep[x.j] = {x.t + 1e-3, x.t, (a.pos() - o0) / N, a.ktm * a.miq * N, a.mode == tw::FAULT ? a.fault : 0, ++count[x.j], true}; }
      wire[k] = wire.back(); wire.pop_back(); } }
  void supervise() {                                                          // once a millisecond on every limb's card: its own angle sensors, the overheard bus, its branch's volts and amps.
    // soft: the twist rule. The card takes reported torque x measured gear softness (rad/N.m) off the drive's angle before watcher.c compares the two sensors. 0: the rule as WATCHER.md has it
    for (int k = 0; k < MB; ++k) { wt_in &x = in[k]; x.poll = t_poll[k] > 0 && t() >= t_poll[k]; if (x.poll) t_poll[k] = -1; x.volts = (float)bus.v[k]; x.amps = (float)std::fabs(bus.i1[k]);
      for (int j = 0; j < (int)d.size(); ++j) if (limb[j] == k) { wt_joint_in &g = x.j[j % per]; g.enc_ok = 1; if (lostdo >= 2 && !g.cmd_new && t() - last[j].t > 1.5 * dt) { double o[2]; agreed(j, t() - last[j].t, last[j].q, last[j].qd, o); g.cmd_new = 1; g.cmd_pos = (float)o[0]; g.cmd_vel = (float)o[1]; }      // RECOVER: a card that hears nothing knows the agreed path too
        double e_ = std::floor((b.q[j] + ojump[j] + 1e-4 * std::normal_distribution<double>()(rng)) / tw::TAU * 16384) / 16384 * tw::TAU; if (ofroz[j]) e_ = oreal[j]; oreal[j] = e_;
        if (olim > 0 && n > 0) { const double q_ = e_ - oraw[j] - ovel[j] * 1e-3; if (std::fabs(q_) > olim) { ofix[j] -= q_; slipt[j] |= 2; if (slip_t < 0) slip_t = t(); } else ovel[j] += .2 * ((e_ - oraw[j]) / 1e-3 - ovel[j]); } oraw[j] = e_; g.enc = (float)(e_ + ofix[j]); Rep &r = rep[j]; g.rep_new = r.full && t() >= r.due; if (g.rep_new) { r.full = false; miss[j] = 0; answered[k] = nt - 1; if (d[j].slipped && !(slipt[j] & 1)) { slipt[j] |= 1; if (slip_t < 0) slip_t = t(); } if (slipdo == 1 && slip_t >= 0) halt(); g.rep_pos = (float)(r.pos - r.tau * soft[j]); g.rep_tau = (float)r.tau; g.rep_age_s = (float)(t() - r.snap); g.fault = r.fault; g.count = r.count; if (r.fault && react) halt(); } }
      if (watch[k]) { wt_out o; wt_step(&w[k], &x, &o); if (o.brake && !told[k]) { told[k] = true; t_brake[k] = t() + brake_s; if (react && wired) halt(); if (react == 2) for (int m = 0; m < MB; ++m) if (!told[m]) { told[m] = true; t_brake[m] = t_brake[k]; } } for (int j = 0; j < (int)d.size(); ++j) if (limb[j] == k && o.reset[j % per] && t_off[j] < 0) t_off[j] = t() + 61e-6; if (o.cut) bus.cut[k] = true; }
      for (auto &g : x.j) g.cmd_new = g.rep_new = 0; }
    for (int k = 0; k < MB; ++k) if (told[k] && !gripped[k] && t() >= t_brake[k] - 1e-9) grip(k); }
  void grip(int k) { gripped[k] = true; for (size_t j = 0; j < d.size(); ++j) if (limb[j] == k) d[j].fm.fc = d[j].fm.fs = fc0[j] + brake[j] / d[j].N; }
  void fault(const Event &e) { auto one = [&](int j) { auto &a = d[j]; switch (e.kind) { case OFF: a.off = true; break; case SHORT: a.hung = true; a.nn = 0; a.now.kind = 2; break; case HUNG: a.hung = true; break; case JUMP: a.slip_left += e.v; a.slip_rate = slip_s > 0 ? std::fabs(e.v) / slip_s : 0; break; case OWNJUMP: ojump[j] += e.v; break; case OWNFROZEN: ofroz[j] = 1; break; case FROZEN: a.frozen = true; break; } };
    if (e.kind == BUSLOST) lost[e.j] = true; else if (e.kind == OPEN) bus.open = true; else if (e.kind == CLAMPDEAD) bus.ohm[e.j] = 0; else if (e.kind == FREEPLAN) { rate = 0; stopping = true; } else if (e.kind == LIMP) { for (size_t j = 0; j < d.size(); ++j) if (limb[j] == e.j) d[j].off = true; } else one(e.j); }
  void step() {
    while (ne < ev.size() && ev[ne].t <= t() + 1e-9) fault(ev[ne++]);
    if (n % std::lround(dt / h) == 0) tick(); deliver(); if (n % std::lround(1e-3 / h) == 0) supervise();
    b.pushes.clear(); if (t() >= push_t - 1e-9 && t() < push_t + push_d - 1e-9) b.pushes.push_back({0, push_f, {0, 0, push_z}});
    double Pb[MB] = {}; const double te = t() + h; for (size_t j = 0; j < d.size(); ++j) { auto &a = d[j]; if (t_off[j] >= 0 && t() >= t_off[j]) a.off = true; a.Vs = bus.v[limb[j]]; tau[j] = a.advance(te, b.q[j], b.qd[j]); P[j] = -a.sb * a.vb; Pb[limb[j]] += P[j];
      Seen &z = st[j]; z.tau = std::max(z.tau, std::fabs(tau[j])); z.iq = std::max(z.iq, std::hypot(a.iq, a.id)); z.spd = std::max(z.spd, std::fabs(b.qd[j])); z.back = std::max(z.back, P[j]); z.iqsum += std::fabs(a.iq) * h; if (a.capped) z.over += h;
      const double e = b.q[j] - last[j].q - last[j].qd * std::min(t() - last[j].t, 1.5 * dt);      // no guessing on when messages have stopped
      z.err = std::max(z.err, std::fabs(e)); z.err2 += e * e * h; const double an = a.pp * a.th + a.the0, c = std::cos(an), k = std::sin(an); for (int x = 0; x < 3; ++x) { const double i = (c * bm::PC[x] + k * bm::PS[x]) * a.id - (k * bm::PC[x] - c * bm::PS[x]) * a.iq; z.ph[x] += i * i * h; } }
    bus.step(t(), h, Pb); if (b.step(h, tau.data(), 2)) throw std::runtime_error("body diverged"); ++n;
    if (!fixed) { tilt_max = std::max(tilt_max, tilt()); for (auto &x : b.hits) if (down < 0 && x.link != foot[0] && x.link != foot[1]) down = t(); if (down < 0 && (tilt() > .6 || b.o.z < .3)) down = t(); for (int f = 0; f < 2; ++f) slip = std::max(slip, std::hypot(b.L[foot[f]].o.x - f0[f].x, b.L[foot[f]].o.y - f0[f].y)); }
    if (log && n % every == 0) row(); }
  void row() { auto &o = *log; V c, p; double m = 0; for (auto &l : b.L) { m += l.m; c = c + l.m * (l.o + l.R * l.c); } c = (1 / m) * c; double fz = 0; for (auto &x : b.hits) fz += x.f.z; o.insert(o.end(), {t(), b.o.x, b.o.y, b.o.z, tilt(), c.x, c.y, c.z, fz, bus.v0, bus.ib}); for (int k = 0; k < MB; ++k) o.push_back(bus.v[k]); for (int k = 0; k < MB; ++k) o.push_back(-bus.i[k]); for (size_t j = 0; j < d.size(); ++j) o.insert(o.end(), {b.q[j], last[j].q + last[j].qd * std::min(t() - last[j].t, 1.5 * dt), d[j].iq, tau[j], P[j]}); }
  void zero() { t0 = t(); bus.zero(); for (auto &x : st) x = Seen{}; for (auto &x : d) { x.xsum = 0; x.xn = 0; } tilt_max = 0; slip = 0; for (int f = 0; f < 2; ++f) f0[f] = b.L[foot[f]].o; }
};
struct Setup { Sim s; std::unique_ptr<Sim> snap; std::vector<double> trace; };
thread_local std::string why;
}  // namespace
extern "C" {
const char *rp_error() { return why.c_str(); }
// bus_: the 13 numbers at the head of Bus, then 4 x (c, ohm, tvs, own). link: host, slot, fw0, fw1, loss. cfg: 4 wt_cfg or null
void *rp_new(void *body, int nj, const char **js, const int *limb, const double *brake, const double *q0, const double *bus_, const double *link, const wt_cfg *cfg, const int *foot, double h, double hz, unsigned long seed, int fixed, int react, double brake_s) {
  try { auto z = std::make_unique<Setup>(); Sim &s = z->s; s.b = *(Robot *)body; s.h = h; s.dt = 1 / hz; s.rng.seed(seed); s.fixed = fixed; s.react = react; s.brake_s = brake_s; std::memcpy(&s.bus, bus_, 13 * 8); for (int k = 0; k < MB; ++k) { s.bus.c[k] = bus_[13 + 4 * k]; s.bus.ohm[k] = bus_[14 + 4 * k]; s.bus.tvs[k] = bus_[15 + 4 * k]; s.bus.own[k] = bus_[16 + 4 * k]; } s.bus.start();
    for (int j = 0; j < nj; ++j) { tw::Short x; const J c = J::parse(js[j]); x.load(c); x.th = x.filt = x.word = x.N * q0[j]; x.seen = true; x.wrap0 = 0; x.Rs = 1e-3; x.Cb = 1e-9; x.vb = x.fb = x.fb1 = s.bus.vs; s.d.push_back(x); s.limb.push_back(limb[j]); s.brake.push_back(brake[j]); s.Nb.push_back(x.N); s.off.push_back(0); s.soft.push_back(0); s.fc0.push_back(x.fm.fc); s.last.push_back({0, j, q0[j], 0, 0}); }
    s.host = link[0]; s.slot = link[1]; s.fw0 = link[2]; s.fw1 = link[3]; s.loss = link[4]; s.tau.assign(nj, 0); s.P.assign(nj, 0); s.st.assign(nj, Seen{}); s.dec.assign(nj, 100); for (auto *x : {&s.ojump, &s.ofix, &s.oraw, &s.ovel, &s.oreal}) x->assign(nj, 0); s.ofroz.assign(nj, 0); s.corr.assign(nj, 0); s.level.assign(nj, 0); s.slipt.assign(nj, 0); s.miss.assign(nj, 0); s.count.assign(nj, 0); s.t_off.assign(nj, -1); s.rep.assign(nj, Rep{}); s.foot[0] = foot[0]; s.foot[1] = foot[1];
    std::memset(s.in, 0, sizeof s.in); for (int k = 0; k < MB; ++k) { s.t_poll[k] = -1; s.t_brake[k] = 0; if (cfg) { s.watch[k] = true; wt_init(&s.w[k], cfg + k); } } s.zero(); return z.release(); } catch (const std::exception &e) { why = e.what(); return nullptr; } }
void rp_free(void *p) { delete (Setup *)p; }
void rp_plan(void *p, const double *x, int rows, double pdt, int loop) { auto &s = ((Setup *)p)->s; s.plan.assign(x, x + (size_t)rows * s.d.size() * 3); s.rows = rows; s.pdt = pdt; s.loop = loop; }
void rp_event(void *p, double t, int kind, int j, double v) { ((Setup *)p)->s.ev.push_back({t, kind, j, v}); }
void rp_push(void *p, double t, double dur, const double *f, double z) { auto &s = ((Setup *)p)->s; s.push_t = t; s.push_d = dur; s.push_f = vec(f); s.push_z = z; }
int rp_run(void *p, double until, int stop) { auto &s = ((Setup *)p)->s; try { while (s.t() < until - 1e-9) { s.step(); if (stop && s.down >= 0) return 1; } return 0; } catch (const std::exception &e) { why = e.what(); return -1; } }
// ratio: what the host thinks each gear is. at: the joint angle at which motor and joint counts were lined up. soft: rad per N.m for the twist rule
void rp_believe(void *p, const double *ratio, const double *at, const double *soft) { auto &s = ((Setup *)p)->s; for (size_t j = 0; j < s.d.size(); ++j) { s.Nb[j] = ratio[j]; s.off[j] = (s.d[j].N - ratio[j]) * at[j]; s.soft[j] = soft[j]; } }
// RECOVER. o: timeout, step limit of the drive's sensor (rotor rad), of the card's sensor (joint rad), missed replies, what to do on a lost limb, on a slip, keep the extra torque, seconds a slip takes. dec: rad/s2 at each joint after the timeout
void rp_rules(void *p, const double *o, const double *dec) { auto &s = ((Setup *)p)->s; s.tmo = o[0]; s.olim = o[2]; s.lostn = (int)o[3]; s.lostdo = (int)o[4]; s.slipdo = (int)o[5]; s.slip_s = o[7]; for (size_t j = 0; j < s.d.size(); ++j) { s.d[j].jlim = o[1]; s.d[j].keepff = o[6] > 0; s.d[j].vote = o[8]; s.d[j].vmin = o[9]; s.ki = o[10]; s.level[j] = s.brake[j] > 20; s.d[j].rerr = dec[24 + j]; s.d[j].verr = dec[48 + j]; s.dec[j] = dec[j]; s.d[j].accel = dec[j] * s.d[j].N; s.d[j].vote2 = o[11]; s.d[j].hold = o[12]; s.d[j].oa = dec[72 + j]; s.d[j].ob = dec[96 + j]; } }
void rp_seen(void *p, double *o) { auto &s = ((Setup *)p)->s; o[0] = s.ride_t; o[1] = s.slip_t; for (size_t j = 0; j < s.d.size(); ++j) { o[2 + 2 * j] = s.d[j].fix; o[3 + 2 * j] = s.ofix[j]; o[50 + j] = s.d[j].xtop; o[74 + j] = s.d[j].xn ? s.d[j].xsum / s.d[j].xn : 0; o[98 + j] = s.d[j].xn * s.d[j].T; } }
void rp_zero(void *p) { ((Setup *)p)->s.zero(); }
void rp_save(void *p) { auto z = (Setup *)p; z->snap = std::make_unique<Sim>(z->s); }
void rp_back(void *p) { auto z = (Setup *)p; z->s = *z->snap; }
void rp_trace(void *p, int every) { auto z = (Setup *)p; z->trace.clear(); z->s.every = every; z->s.log = every ? &z->trace : nullptr; }
long rp_rows(void *p, double *o) { auto z = (Setup *)p; if (o) std::copy(z->trace.begin(), z->trace.end(), o); return (long)z->trace.size(); }
void rp_joint(void *p, int j, double *o) { auto &s = ((Setup *)p)->s; const Seen &z = s.st[j]; const auto &a = s.d[j]; const double T = std::max(1e-9, s.t() - s.t0); double x[] = {z.tau, z.iq, z.err, std::sqrt(z.err2 / T), z.spd, z.back, z.ph[0] / T, z.ph[1] / T, z.ph[2] / T, z.over, z.iqsum / T, (double)a.mode, (double)a.fault, (double)a.off, s.b.q[j], s.b.qd[j], a.pos()}; std::memcpy(o, x, sizeof x); }
void rp_bus(void *p, double *o) { auto &s = ((Setup *)p)->s; auto &b = s.bus; double x[] = {b.battJ, b.inJ, b.outJ, b.clampW, b.ibmax, b.ibmin, b.tsum}; std::memcpy(o, x, sizeof x); o += 7; for (int k = 0; k < MB; ++k) { double y[] = {b.top[k], b.low[k], b.clampJ[k], b.tvsJ[k], b.imax[k], b.i1max[k], b.back1max[k], std::sqrt(b.sum2[k] / std::max(1e-9, b.tsum)), b.v[k]}; std::memcpy(o + 9 * k, y, sizeof y); } }
void rp_state(void *p, double *o) { auto &s = ((Setup *)p)->s; double x[] = {s.t(), s.down, s.tilt(), s.tilt_max, s.slip, s.b.o.x, s.b.o.y, s.b.o.z, s.why_t, s.rate, norm(s.b.v)}; std::memcpy(o, x, sizeof x); }
// per limb: kind, why, joint, tick it stopped (s), later, reset mask, cut; then its largest readings per joint (track fast over cross bad)
void rp_watch(void *p, int k, double *o) { auto &s = ((Setup *)p)->s; const wt &w = s.w[k]; int m = 0; for (int j = 0; j < 6; ++j) m |= w.o.reset[j] << j; double x[] = {(double)w.kind, (double)w.why, (double)w.joint, w.kind ? (w.t_stop - 1) * 1e-3 : -1, (double)w.later, (double)m, (double)w.o.cut}; std::memcpy(o, x, sizeof x); for (int j = 0; j < 6; ++j) for (int i = 0; i < 5; ++i) o[7 + 5 * j + i] = w.j[j].seen[i]; }
// the supply alone, for the test against studies/regen/bus.c: constant watts per branch
void rp_bus_only(const double *bus_, const double *P, double t_open, double tend, double *out) { Bus b; std::memcpy(&b, bus_, 13 * 8); for (int k = 0; k < MB; ++k) { b.c[k] = bus_[13 + 4 * k]; b.ohm[k] = bus_[14 + 4 * k]; b.tvs[k] = bus_[15 + 4 * k]; b.own[k] = bus_[16 + 4 * k]; } b.start(); const double h = 50e-6; for (double t = 0; t < tend; t += h) { b.open = t >= t_open - 1e-9; b.step(t, h, P); } for (int k = 0; k < MB; ++k) { out[2 * k] = b.top[k]; out[2 * k + 1] = b.clampJ[k]; } }
int rp_cfg_size() { return sizeof(wt_cfg); }
}
