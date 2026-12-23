// SPDX-License-Identifier: MIT
// One joint of the 24-joint robot is stopped by its protection. OUR SIMULATION. Included unchanged: studies/stepping/step.cpp (bodies, floor, drives, body sensor,
// messages, balance and stepping controller). New here: how a stop runs in time (brake coil, reset, branch cut, brake grip, energy left on a cut branch), what
// the other joints are told to do, and the score. Timing numbers come from the virtual joint, see __init__.py.
#include "../stepping/step.cpp"
namespace {
constexpr double NEVER = 1e9;
enum { GENTLE, FROZEN, LIMP };                                                // a planned stop or false alarm; a dead program; a drive that lets go unseen
enum { CARRY, BRAKE, HOLD, SETTLE };                                          // what the healthy joints do
struct One { double coil = NEVER, let = NEVER, a = .022, b = .028, nm = 0, f0 = 0; bool own = false, told = false, out = false, first = false; };      // coil: brake coil off. let: the drive lets go. a, b: s from there to first grip and to 90%. own: the drive holds by itself. out: no longer the host's
struct Stop : Sim {
  std::vector<One> s_; std::vector<int> br; double cutt[24], E[24], cap = 0, volts = 37.8, news = 2e-3, cut_after = 0, giveup = 0; int policy = CARRY, how = 2; bool heard = false, down = false, dead_br[24] = {}, reports = true, armff = true, drift = false; double t0 = NEVER, slow = .3, haste = 1, place_ = -1, lock = 0, since = -1; std::vector<double> lastq, qnow;
  // score, from the truth
  double hz0[2] = {}, hv = 0, hdown = 0, bv = 0, fv = 0, wpos = 0, reach = 0, hit = 0, zmin = 9, tq = 0, sink[2] = {}, late_hv = 0, slipped = 0, bvz = 0, still = -1; V mid0; int hand[2] = {-1, -1}; double q0f = 0; long after = 0; double hits_v = 0, thit = -1; V hp[2];
  void begin() { s_.assign(24, One{}); br.assign(24, 0); lastq.assign(24, 0); qnow.assign(24, 0); for (auto &x : cutt) x = NEVER; for (auto &x : E) x = 0; for (int j = 0; j < 24; ++j) { s_[j].f0 = d[j].fm.fc; } }
  void own(int j) { One &o = s_[j]; if (o.own) return; o.own = true; o.out = true; auto &s = d[j]; if (s.hung || s.off || s.dead) return; tw::Cmd c = s.c; c.t = s.t; c.mode = tw::POSITION; c.pos = s.pos(); c.vel = 0; c.kps = c.kds = 1; c.timeout = 1; s.in.clear(); s.in.push_back(c); gone[j] = 1; }      // the drive stays where it is, with its last torque, until it is let go
  void close(int j, double t) { One &o = s_[j]; if (o.coil >= NEVER) o.coil = t; }
  void cutbranch(int k) { if (cutt[k] < NEVER) return; cutt[k] = t(); E[k] = 0; for (int j = 0; j < 24; ++j) if (br[j] == k) { E[k] += .5 * cap * volts * volts; if (!s_[j].first) { close(j, t()); own(j); s_[j].let = std::min(s_[j].let, t() + .045); } } }
  void strike(int j, int kind) { One &o = s_[j]; const double t = this->t(); t0 = t; o.first = true; q0f = b.q[j]; gone[j] = 1;
    if (kind == GENTLE) { o.coil = t; own(j); o.let = t + .045; }
    if (kind == FROZEN) { d[j].hung = true; o.coil = t + .2e-3; o.let = t + 3.5e-3; if (cut_after > 0) cutq = {t + 13e-3, br[j]}; }
    if (kind == LIMP) { d[j].off = true; o.coil = t + 12e-3; o.let = t + 12e-3; if (cut_after > 0) cutq = {t + 21e-3, br[j]}; }
    o.out = true; for (int f = 0; f < 2; ++f) { hz0[f] = place(hand[f]).z; } mid0 = .5 * (sole(0) + sole(1)); }
  std::pair<double, int> cutq{NEVER, 0}; double when = NEVER; int which = 0, sort = 0;
  V place(int l) const { return b.L[l].o + b.L[l].R * V{0, 0, -.12}; }
  V speed(int l) const { const Link &k = b.L[l]; return k.vel.v + cross(k.vel.w, k.R * V{0, 0, -.12}); }
  void protect() {                                                            // brakes, resets, branches: every step
    const double t = this->t(); if (t >= when - 1e-9) { when = NEVER; strike(which, sort); } if (t >= cutq.first) { cutq.first = NEVER; cutbranch(cutq.second); }
    double first = NEVER; for (auto &o : s_) if (o.first) first = o.coil;
    if (policy == BRAKE && t >= first) for (int j = 0; j < 24; ++j) if (!s_[j].out) { close(j, t); own(j); s_[j].let = t + .045; }                // the shared brake wire of ROBOTPACK
    double P[24] = {}; for (int j = 0; j < 24; ++j) { One &o = s_[j]; const int k = br[j]; if (t >= o.let && !d[j].off) d[j].off = true, d[j].hung = false; if (o.coil < NEVER) { const double x = std::clamp(.9 * (t + .5 * h - o.coil - o.a) / (o.b - o.a), 0., 1.); d[j].fm.fc = d[j].fm.fs = o.f0 + x * o.nm / d[j].N; } if (cutt[k] < NEVER && !d[j].off) P[k] += drawn(d[j]); }
    for (int k = 0; k < 24; ++k) if (cutt[k] < NEVER && !dead_br[k]) { E[k] = std::min(E[k] - P[k] * h, 24 * cap * 900.); int n = 0; for (int j = 0; j < 24; ++j) n += br[j] == k; if (E[k] < n * .5 * cap * 64) { dead_br[k] = true; for (int j = 0; j < 24; ++j) if (br[j] == k) d[j].off = true; } } }                // below 8 V the drive is off (assumed in joint/)
  void tick2() {                                                              // Sim::tick with three additions: board news, the arms' own weight, the healthy joints' orders
    seen = next; std::fill(next.fresh.begin(), next.fresh.end(), 0); if (n == 0) std::fill(seen.fresh.begin(), seen.fresh.end(), 1);
    { V w, f; int k = 0; for (auto &r : raw) if (r.first <= t() - im.late + 1e-9 && r.first > t() - im.late - dt + 1e-9) { w = w + V{r.second[0], r.second[1], r.second[2]}; f = f + V{r.second[3], r.second[4], r.second[5]}; ++k; } if (k) { w = (1. / k) * w; f = (1. / k) * f; seen.gyro = {w.x, w.y, w.z}; seen.acc = {f.x, f.y, f.z}; } }
    double first = NEVER; for (int j = 0; j < 24; ++j) { One &o = s_[j]; if (o.first) first = o.coil; if (!o.told && o.coil < NEVER && t() >= o.coil + news) o.told = true; if (o.out && o.told) { seen.fresh[j] = 1; if (reports) seen.q[j] = qnow[j]; seen.qd[j] = 0; next.q[j] = seen.q[j]; } qnow[j] = std::floor((b.q[j] + g(1e-4)) / tw::TAU * 16384) / 16384 * tw::TAU + (zout.empty() ? zero[j] : zout[j]); }      // the stop board's own joint sensor, one cycle old
    if (!heard && t() >= first + news) { heard = true; if (policy == HOLD) { ctl.rule = 1; ctl.notice(seen); } if (policy == SETTLE) { ctl.gone = 0; ctl.noticed = ctl.t; if (steps) { ctl.rule = how; ctl.notice(seen); ctl.rate *= haste; if (place_ >= 0) ctl.g.place = place_; } else drift = true; } }
    if (lock > 0 && heard && !down) { if (ctl.rate != 0) since = -1; else if (since < 0) since = t(); else if (t() - since > lock) { down = true; for (int j = 0; j < 24; ++j) if (!s_[j].out) { close(j, t()); own(j); s_[j].let = t() + .045; } } }      // the plan has stopped with both feet down for `lock` seconds: close every brake
    if (drift) { ctl.rate = std::max(0., ctl.rate - dt / slow); }
    if (mute) return; good = ask; ctl.step(seen, ask); for (auto &x : ask) if (!std::isfinite(x.q + x.qd + x.ff)) mute = true; if (mute) { ask = good; return; }      // walk.hpp takes the root of the weight centre's height over the soles. On its back with the feet up that is below zero and every order becomes NaN. Then the program counts as crashed: no more orders
    const auto &c = ctl; if (armff && !c.frozen && !c.R.empty()) for (size_t i = c.P.size(); i-- > 1;) if (c.P[i].iq >= 12) { wk::V m{}, r{}; for (size_t k = i; k < c.P.size(); ++k) { int u = (int)k; while (u > (int)i) u = c.P[u].up; if (u != (int)i) continue; r = r + c.P[k].m * (c.o[k] + c.R[k] * c.P[k].c - c.o[i]); } m = wk::cross(r, wk::V{0, 0, -G}); const int j = c.P[i].iq; const double x = std::clamp(-wk::dot(c.a[i], m), -c.tmax[j], c.tmax[j]); ask[j].ff = x; ask[j].q += x / c.K[j]; armt[j - 12] = x; }
    if (c.frozen) for (int j = 12; j < 24; ++j) ask[j].ff = armt[j - 12];
    if (giveup > 0 && !down && t() > t0 && std::acos(std::clamp(ctl.u.z, -1., 1.)) > giveup) { down = true; for (int j = 0; j < 24; ++j) if (!s_[j].out) { close(j, t()); own(j); s_[j].let = t() + .045; } }
    for (int j = 0; j < 24; ++j) { if (gone[j] || s_[j].out) continue; const double at = t() + li.host + li.slot * (j % (int)li.per_bus) / std::max(1., li.per_bus - 1) + u(li.fw0, li.fw1); if (!(li.loss > 0 && u(0, 1) < li.loss)) wire.push_back({at, j, ask[j]}); } }
  double armt[12] = {}; bool steps = false, mute = false; std::vector<Ask> good;
  void step2() {
    protect(); if (n % std::lround(5e-4 / h) == 0) imu(); if (n % std::lround(dt / h) == 0) tick2(); for (auto &w : wire) if (s_[w.j].out) w.t = -1; wire.erase(std::remove_if(wire.begin(), wire.end(), [](const Wire &w) { return w.t < 0; }), wire.end()); deliver();
    b.pushes.clear(); if (t() >= pt - 1e-9 && t() < pt + pd - 1e-9) b.pushes.push_back({0, pf, {0, 0, pz}});
    const double te = t() + h; double P = 0; for (size_t j = 0; j < 24; ++j) { auto &a = d[j]; tau[j] = a.advance(te, b.q[j], b.qd[j]); P += drawn(a); if (a.mode == tw::FAULT && !trips[j] && !s_[j].out) trips[j] = a.fault; if (t() > t0 && !s_[j].out) { wpos += std::max(0., tau[j] * b.qd[j]) * h; if (j < 12) tq = std::max(tq, std::fabs(tau[j])); } }
    if (b.step(h, tau.data(), 2)) throw std::runtime_error("body diverged"); ++n; const bool was = fell >= 0; score(P); if (t() > t0) mark(was); if (log && n % every == 0) row2(); }
  void mark(bool was) { V v; com(&v); if (!was) { bv = std::max(bv, norm(v)); bvz = std::max(bvz, -v.z); } zmin = std::min(zmin, b.o.z); for (int f = 0; f < 2; ++f) { const V p = place(hand[f]), w = speed(hand[f]); hp[f] = p; if (!was) { hv = std::max(hv, norm(w)); hdown = std::max(hdown, -w.z); sink[f] = std::max(sink[f], hz0[f] - p.z); if (t() > t0 + .1) late_hv = std::max(late_hv, norm(w)); } reach = std::max(reach, std::hypot(p.x - mid0.x, p.y - mid0.y)); if (!was) fv = std::max(fv, norm(b.L[ctl.foot[f]].vel.v)); }
    const V top = b.o + b.L[0].R * V{0, 0, .6}, tv = b.L[0].vel.v + cross(b.L[0].vel.w, b.L[0].R * V{0, 0, .6}); reach = std::max(reach, std::hypot(top.x - mid0.x, top.y - mid0.y)); hits_v = std::max(hits_v, norm(tv)); for (int j = 0; j < 24; ++j) if (s_[j].first && t() > s_[j].coil + s_[j].b + .02) slipped = std::max(slipped, std::fabs(b.q[j] - qhold)); else if (s_[j].first) qhold = b.q[j];
    for (auto &x : b.hits) if (x.link != ctl.foot[0] && x.link != ctl.foot[1] && thit < 0) { thit = t(); hit = norm(b.L[x.link].vel.v); } }
  double qhold = 0;
  void row2() { V v; const V c = com(&v); double fz[2] = {}; for (auto &x : b.hits) for (int f = 0; f < 2; ++f) if (x.link == ctl.foot[f]) fz[f] += x.f.z; const V a = sole(0), z = sole(1); for (int f = 0; f < 2; ++f) hp[f] = place(hand[f]); const auto &q = b.quat; const double rx = std::atan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])), ry = std::asin(std::clamp(2 * (q[3] * q[1] - q[2] * q[0]), -1., 1.)); double br_ = 0; for (int k = 0; k < 24; ++k) br_ += cutt[k] < NEVER;
    log->insert(log->end(), {t(), ctl.s, rx, ry, b.o.x, b.o.y, b.o.z, c.x, c.y, c.z, norm(v), fz[0], fz[1], a.z, z.z, hp[0].z, hp[1].z, br_}); for (int j = 0; j < 24; ++j) log->insert(log->end(), {b.q[j], b.qd[j], tau[j], ask.empty() ? 0. : ask[j].q}); }
};
struct Box2 { Stop s; std::unique_ptr<Stop> snap; std::vector<double> trace; };
}  // namespace
extern "C" {
// p: a fresh st_new() object, used up here
void *rs_new(void *p, const double *nm, const double *ga, const double *gb, const int *hands, double cap, int steps) { auto *a = (Setup *)p; auto *z = new Box2; static_cast<Sim &>(z->s) = a->s; delete a; Stop &s = z->s; s.begin(); s.cap = cap; s.steps = steps; for (int j = 0; j < 24; ++j) { s.s_[j].nm = nm[j]; s.s_[j].a = ga[j]; s.s_[j].b = gb[j]; } s.hand[0] = hands[0]; s.hand[1] = hands[1]; return z; }
void rs_free(void *p) { delete (Box2 *)p; }
void rs_save(void *p) { auto z = (Box2 *)p; z->snap = std::make_unique<Stop>(z->s); }
void rs_back(void *p) { auto z = (Box2 *)p; z->s = *z->snap; z->trace.clear(); }
void rs_strike(void *p, double t, int j, int kind, int policy, int how, const int *branch, int cut, double giveup, int reports, double news, double slow, double haste, double place_, double lock) { auto &s = ((Box2 *)p)->s; s.when = t; s.which = j; s.sort = kind; s.policy = policy; s.how = how; s.br.assign(branch, branch + 24); s.cut_after = cut; s.giveup = giveup; s.reports = reports; s.news = news; s.slow = slow; s.haste = haste; s.place_ = place_; s.lock = lock; }
void rs_brake(void *p, int j, double nm, double a, double b) { auto &o = ((Box2 *)p)->s.s_[j]; o.nm = nm; o.a = a; o.b = b; }
int rs_run(void *p, double until, int stop) { auto &s = ((Box2 *)p)->s; try { while (s.t() < until - 1e-9) { s.step2(); if (stop && s.fell >= 0) return 1; } return 0; } catch (const std::exception &e) { why = e.what(); return -1; } }
void rs_plan(void *p, const double *plan, int rows, int keep) { auto &c = ((Box2 *)p)->s.ctl; c.plan.assign(plan, plan + (size_t)rows * wk::ROW); c.rows = rows; if (!keep) { c.s = 0; } c.rate = 1; c.sgoal = 1e9; c.marks.clear(); ((Box2 *)p)->s.drift = false; }
void rs_push(void *p, double t, double d, const double *f, double z) { auto &s = ((Box2 *)p)->s; s.pt = t; s.pd = d; s.pf = vec(f); s.pz = z; }
void rs_trace(void *p, int every) { auto z = (Box2 *)p; z->s.every = every; z->s.log = every ? &z->trace : nullptr; z->trace.clear(); }
int rs_rows(void *p, double *o) { auto z = (Box2 *)p; if (o) std::copy(z->trace.begin(), z->trace.end(), o); return (int)z->trace.size(); }
int rs_state(void *p, double *o) { auto &s = ((Box2 *)p)->s; V v; const V c = s.com(&v); int out = 0, trip = 0, dead = 0; for (int j = 0; j < 24; ++j) { out += s.s_[j].out; trip += s.trips[j] != 0; dead += s.dead_br[j]; } double x[] = {s.t(), s.fell, s.tilt(), s.top_tilt, s.ctl.s, s.ctl.rate, s.heard ? 1. : 0., (double)out, (double)trip, s.hv, s.hdown, std::max(s.sink[0], s.sink[1]), s.bv, s.bvz, s.fv, s.wpos, s.reach, s.hit, s.thit, s.hits_v, s.tq, s.slipped, s.zmin, c.x, c.y, c.z, norm(v), s.late_hv, (double)dead, (double)s.down, (double)s.lands[0], (double)s.lands[1], s.t0, s.b.o.z, (double)s.mute}; if (o) std::memcpy(o, x, sizeof x); return sizeof x / 8; }
void rs_q(void *p, double *q) { auto &s = ((Box2 *)p)->s; std::copy(s.b.q.begin(), s.b.q.end(), q); }
}
