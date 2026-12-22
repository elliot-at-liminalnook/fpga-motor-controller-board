// SPDX-License-Identifier: MIT. OUR SIMULATION.
// The compiled test runner. A port of interface/world.py (World), interface/bot.py (Bot), interface/run.py (cycle_loop) and the four test
// scripts, in that order. Names and rules are theirs; change them there first. It knows drives and bodies only through fast.h.
#include <time.h>
#include <algorithm>
#include <charconv>
#include <cmath>
#include <cstring>
#include <deque>
#include <limits>
#include <memory>
#include <queue>
#include <string>
#include <vector>
#include "fast.h"
namespace {
using std::string; using std::vector;
constexpr double NaN = std::numeric_limits<double>::quiet_NaN(), INF = std::numeric_limits<double>::infinity(), PI2 = 2 * M_PI;
template <class... A> string say(const char *f, A... a) { char b[400]; std::snprintf(b, sizeof b, f, a...); return b; }
string num(double x) { char b[40]; auto r = std::to_chars(b, b + 40, x); return string(b, r.ptr); }
enum { SILENT = 6, DROP = 7, PUSH = 8, CUT_ALL = 9, DRIVE_LOST = 10 };      // after the FAST_ faults of one drive
struct Halt { int word; string why; };
enum { FINISHED, ERROR, STALE, FAULT, REFUSED, ABORTED, BROKEN };           // BROKEN: the simulator itself failed
struct Joint { string name; int port, id; double sign, gear, torque, velocity, lo, hi, timeout, q0; fast_codec codec; fast_drive drive; };
struct Fault { double t; int on, kind, target; double value, f[3], p[3]; };
struct Late { double t; long n; fast_frame f; bool operator<(const Late &o) const { return t != o.t ? t > o.t : n > o.n; } };
struct Supply { bool on = false, open = false; double volts, ohm, farad, clamp_v, clamp_ohm; int returns; double v, amps = 0, burnt = 0, book[3] = {}; };

struct World {
  vector<Joint> js; fast_body body{}; double h = 50e-6; long n = 0, count = 0; int every = 20, bus = 0; double host_send = 0, host_gap = 0, host_recv = 0, wire[65] = {}; vector<double> freeat, drop, tau, rng; size_t draw = 0; bool silent = false; vector<char> lost;
  vector<Fault> plan; size_t next = 0; std::priority_queue<Late> queue, inbox; vector<double> rows, felt; double push[3] = {}; long pushes = 0; Supply s; string error; vector<fast_frame> got; vector<double> cap;
  double t() const { return n * h; }
  int broken(const string &w) { error = w; return -1; }
  double onwire(int port, double at, int len) { if (!bus) return at; const double a = std::max(at, freeat[port]); return freeat[port] = a + wire[len]; }
  bool gone(int port) { if (!(drop[port] > 0)) return false; if (draw >= rng.size()) { error = "ran out of random numbers"; return true; } return rng[draw++] < drop[port]; }
  void send(const vector<fast_frame> &fs) { const double t0 = t() + host_send; vector<double> ready(freeat.size(), 0.);
    for (auto &f : fs) { if (silent) continue; const double a = onwire(f.port, std::max(t0, ready[f.port]), f.len); ready[f.port] = a + host_gap; if (!gone(f.port)) queue.push({a, ++count, f}); } }
  bool poll(fast_frame &f) { if (inbox.empty() || inbox.top().t > t() + 1e-12) return false; f = inbox.top().f; f.t = inbox.top().t; inbox.pop(); return true; }
  int strike(const Fault &f) { static const double zero[3] = {}; int bad = 0;
    if (f.kind == SILENT) silent = f.on; else if (f.kind == DROP) drop[f.target] = f.on ? f.value : 0; else if (f.kind == DRIVE_LOST) lost[f.target] = f.on;
    else if (f.kind == PUSH) bad = body.push(body.self, f.target, f.on ? f.f : zero, f.p);
    else if (f.kind == CUT_ALL && s.on) s.open = f.on;             // a shared supply opens at the source. The drives stay joined
    else if (s.on && f.kind == FAST_SUPPLY_CUT) return broken("one drive cannot be cut from a shared supply here");
    else for (size_t j = 0; j < js.size(); ++j) if (f.kind == CUT_ALL || (int)j == f.target) bad |= js[j].drive.fault(js[j].drive.self, f.kind == CUT_ALL ? (int)FAST_SUPPLY_CUT : f.kind, f.on, f.value);
    return bad ? broken("this drive or body cannot do that fault") : 0; }
  // One battery, one capacitor, every drive on its own wire. Backward Euler with each bridge's mean current held, so charge adds up exactly.
  // The drive's own guess of its capacitor's voltage inside the step is overwritten, never used: using it counted the step's charge twice (test_no_charge_is_lost).
  int share() { const double g0 = s.farad / h; double G = g0, I = g0 * s.v; vector<fast_power> P(js.size());
    for (size_t j = 0; j < js.size(); ++j) { auto &d = js[j].drive; auto &p = P[j]; if (!d.power || d.power(d.self, &p)) return broken(js[j].name + ": this drive cannot join a shared supply"); if (cap.size() <= j) cap.push_back(s.volts); const double g = 1 / p.lead_ohm, c = p.cap_f / h, k = c + g; G += g - g * g / k; I += g * (c * cap[j] - p.load_a) / k; s.book[1] += p.load_a * h; }
    double v = 0; int r = 0; for (; r < 4; ++r) {                            // source joined or not, clamp conducting or not: one of the four fits
      const bool src = !(r & 1), cl = r & 2; double g = G, i = I; if ((cl && !(s.clamp_ohm > 0)) || (s.open && src)) continue; if (src) g += 1 / s.ohm, i += s.volts / s.ohm; if (cl) g += 1 / s.clamp_ohm, i += s.clamp_v / s.clamp_ohm; v = i / g;
      if (!s.open && !(s.returns ? src : src ? v <= s.volts : v > s.volts - 1e-9)) continue; if (s.clamp_ohm > 0 && cl != (v > s.clamp_v)) continue;
      s.amps = src ? (s.volts - v) / s.ohm : 0; s.burnt = cl ? (v - s.clamp_v) / s.clamp_ohm : 0; break; }
    if (r == 4) return broken("shared supply: no answer");
    s.book[0] += s.amps * h; s.book[2] += s.burnt * h; s.v = v;
    for (size_t j = 0; j < js.size(); ++j) { auto &p = P[j]; const double g = 1 / p.lead_ohm, c = p.cap_f / h; cap[j] = (c * cap[j] + g * v - p.load_a) / (c + g); if (js[j].drive.set_power(js[j].drive.self, v, cap[j])) return broken("this drive cannot join a shared supply"); }
    return 0; }
  int advance(double until) {
    while (t() < until - 1e-9) {
      while (next < plan.size() && plan[next].t <= t() + 1e-9) if (strike(plan[next++])) return -1;
      const double end = (n + 1) * h;
      while (!queue.empty() && queue.top().t < end) { Late a = queue.top(); queue.pop(); a.f.t = a.t; for (size_t j = 0; j < js.size(); ++j) if (js[j].port == a.f.port && js[j].id == (int)(a.f.id & 0x7f) && !lost[j] && js[j].drive.push(js[j].drive.self, &a.f)) return broken(js[j].name + ": the drive refused a message"); }
      for (size_t j = 0; j < js.size(); ++j) if (js[j].drive.advance(js[j].drive.self, end, body.q[j], body.qd[j], &tau[j])) return broken(js[j].name + ": the simulated drive failed");
      if (s.on && share()) return -1;
      if (body.step(body.self, h, tau.data())) return broken("the body's speed ran away");
      ++n; if (body.felt) { double f[3]; body.felt(body.self, f); for (int k = 0; k < 3; ++k) push[k] += f[k]; } ++pushes;
      got.clear(); fast_frame f{}; for (size_t j = 0; j < js.size(); ++j) while (js[j].drive.pop(js[j].drive.self, end, &f)) if (!lost[j]) { f.port = js[j].port; got.push_back(f); }
      std::stable_sort(got.begin(), got.end(), [](auto &a, auto &b) { return a.t < b.t; });
      for (auto &g : got) { const double a = onwire(g.port, g.t, g.len) + host_recv; if (!gone(g.port)) inbox.push({a, ++count, g}); }
      if (!error.empty()) return -1;
      if (n % every == 0) record(); }
    return 0; }
  void record() { for (size_t j = 0; j < js.size(); ++j) { rows.push_back(body.q[j]); rows.push_back(body.qd[j]); rows.resize(rows.size() + FAST_TRUTH); js[j].drive.truth(js[j].drive.self, &rows[rows.size() - FAST_TRUTH]); }
    double b[7] = {0, 0, 0, 0, 0, 0, 1}; if (body.base) body.base(body.self, b); const double m = std::max(1L, pushes); double o[9] = {push[0] / m, push[1] / m, push[2] / m, b[0], b[1], b[2], std::acos(std::clamp(1 - 2 * (b[3] * b[3] + b[4] * b[4]), -1., 1.)), s.on ? s.v : NaN, s.on ? s.amps : NaN}; felt.insert(felt.end(), o, o + 9); push[0] = push[1] = push[2] = 0; pushes = 0; }
};

struct Seen { double t = -INF; fast_state s{}; bool any = false; };
struct Bot {
  World &w; double dt, t0, t = 0, span; vector<Joint> &js; size_t N; vector<Seen> last; vector<double> zero, aim; vector<char> have_aim, up, on; vector<int> tag; struct Asked { double t; int tag; }; vector<std::deque<Asked>> asked; vector<fast_frame> fresh; vector<char> has; bool homed = false; double ended = NaN; vector<long> clamped, lost; long bad = 0; vector<fast_frame> out; vector<std::pair<char, fast_frame>> *tape = nullptr;
  Bot(World &w_, double hz) : w(w_), dt(1 / hz), t0(w_.t()), span(dt), js(w_.js), N(js.size()), last(N), zero(N), aim(N, NaN), have_aim(N), up(N), on(N), tag(N), asked(N), fresh(N), has(N), clamped(N), lost(N) {}
  double now() const { return t0 + t; }
  double age(size_t i) const { return last[i].any ? now() - last[i].t : INF; }
  bool old(size_t i) const { return !(last[i].any && age(i) <= js[i].timeout + 1e-9); }
  double pos(size_t i) const { if (old(i)) throw Halt{STALE, say("%s: last answer is %.3f s old, too old to read its position", js[i].name.c_str(), age(i))}; return last[i].s.pos; }
  double last_ask(size_t i) const { return have_aim[i] ? aim[i] : pos(i); }
  void put(size_t i, const fast_frame &f) { fresh[i] = f; fresh[i].port = js[i].port; has[i] = 1; }
  void stop() { for (size_t i = 0; i < N; ++i) { fast_frame f; js[i].codec.stop(js[i].codec.self, tag[i], &f); put(i, f); up[i] = on[i] = 0; } }
  void command(size_t i, double q, double v, double tau, double ks, double kd) {
    const Joint &j = js[i]; const char *n = j.name.c_str(); auto real = [&](double x, const char *who, const char *w) { if (!std::isfinite(x)) throw Halt{ERROR, string("ValueError: ") + who + w + (std::isnan(x) ? " is nan" : x > 0 ? " is inf" : " is -inf")}; };
    real(v, n, " velocity"); real(tau, n, " torque"); real(ks, "", "stiffness"); real(kd, "", "damping");
    if (!homed) throw Halt{REFUSED, "call 'yield from bot.start()' first"}; if (ks < 0 || kd < 0) throw Halt{REFUSED, say("%s: negative stiffness or damping", n)}; if (!ks && !kd) throw Halt{REFUSED, "torque alone is not in the compiled runner"};
    if (old(i)) throw Halt{STALE, say("%s: last answer is %.3f s old, limit %s s", n, age(i), num(j.timeout).c_str())};
    const fast_state &s = last[i].s; static const char *what[] = {"none", "timeout", "overtemp", "voltage", "overcurrent", "encoder", "driver", "overload", "config", "motion", "unknown"};
    if (s.fault != FAST_OK) throw Halt{FAULT, say("%s: drive reports %s, code %d, mode %d", n, what[s.fault], s.code, s.mode)};
    if (up[i] && s.run == FAST_OFF) throw Halt{FAULT, say("%s: drive is switched off although nobody stopped it. Did it restart?", n)};
    const double step = std::fabs(q - (have_aim[i] ? aim[i] : s.pos)), most = j.velocity * span * 1.001 + 1e-9;
    real(q, n, " position");
    const string hint = std::fabs(q) > M_PI / 2 && std::fabs(q * (M_PI / 180)) < j.hi - j.lo ? say(" %g rad is %.0f degrees; for %g degrees write deg(%g).", q, q * (180 / M_PI), q, q) : "";
    if (!(j.lo - 1e-9 <= q && q <= j.hi + 1e-9)) throw Halt{REFUSED, say("%s: target %.4g rad is outside %s..%s.%s", n, q, num(j.lo).c_str(), num(j.hi).c_str(), hint.c_str())};
    if (step > most) throw Halt{REFUSED, say("%s: target jumps %.4g rad in %s, the speed limit allows %.4g.%s", n, step, span < 1.5 * dt ? "one cycle" : say("%.3g ms", span * 1000).c_str(), most, hint.c_str())};
    aim[i] = q; have_aim[i] = 1; clamped[i] += std::fabs(v) > j.velocity || std::fabs(tau) > j.torque;
    const double a = std::min(std::max(q, j.lo), j.hi), f = std::min(std::max(tau, -j.torque), j.torque); double b = std::min(std::max(v, -j.velocity), j.velocity); b = std::min(std::max(b, (j.lo - a) / j.timeout), (j.hi - a) / j.timeout);      // the target itself moves on at v until the time-out
    const fast_command c{j.sign * (a + zero[i]) * j.gear, j.sign * b * j.gear, j.sign * f / j.gear, ks, kd, j.torque / j.gear, j.timeout}; fast_frame o; if (j.codec.command(j.codec.self, tag[i], &c, &o)) throw Halt{ERROR, "the message could not be written"}; put(i, o); }
  void tick() { const double x = w.t() - t0; span = std::min(std::max(x - t, dt), 10 * dt); t = x; fast_frame f;
    while (w.poll(f)) { if (tape) tape->push_back({'R', f}); size_t i = 0; while (i < N && !(js[i].port == f.port && js[i].id == (int)(f.id >> 8 & 0x7f))) ++i; if (i == N) { ++bad; continue; }
      fast_state s{}; const Joint &j = js[i]; auto &q = asked[i]; if (j.codec.read(j.codec.self, &f, &s) || std::isnan(s.pos) || std::isnan(s.vel) || std::none_of(q.begin(), q.end(), [&](auto &a) { return a.tag == s.tag; })) { ++bad; continue; }
      while (q.front().tag != s.tag) { q.pop_front(); ++lost[i]; }
      s.pos = j.sign * s.pos / j.gear - zero[i]; s.vel = j.sign * s.vel / j.gear; s.torque = j.sign * s.torque * j.gear; s.amps *= j.sign; last[i] = {q.front().t, s, true}; q.pop_front(); if (s.run == FAST_RUNNING) up[i] = 1; } }
  void row(vector<double> &o) const { for (size_t i = 0; i < N; ++i) { const fast_state &s = last[i].s; const bool x = old(i); double r[8] = {have_aim[i] ? aim[i] : NaN, homed && !x ? s.pos : NaN, x ? NaN : s.vel, x ? NaN : s.torque, x ? NaN : s.amps, x ? NaN : s.volts, x ? -1. : s.fault == FAST_OK ? 0. : s.fault == FAST_TIMEOUT ? 11. : s.code ? (double)s.code : -2., age(i)}; o.insert(o.end(), r, r + 8); } }
  void flush() { out.clear(); for (size_t i = 0; i < N; ++i) { const Joint &j = js[i]; fast_frame f; if (has[i]) f = fresh[i]; else { j.codec.ask(j.codec.self, tag[i], &f); f.port = j.port; } has[i] = 0; out.push_back(f); auto &q = asked[i]; q.push_back({now(), tag[i]});
      for (int k = 1; k < j.codec.tags; ++k) { const int x = (tag[i] + k) % j.codec.tags; if (std::none_of(q.begin(), q.end(), [&](auto &a) { return a.tag == x; })) { tag[i] = x; break; } } }
    if (tape) for (auto &f : out) tape->push_back({'S', f}); w.send(out); }
};

// --- the test scripts, as interface/scripts/*.py, demo/scripts/move.py and fast/scripts/carry_on.py
struct Move { size_t joint; double s, d, to; };
struct Args { int script; double a[4]; vector<double> stiff; vector<Move> moves; fast_body model; };
struct Script {
  const Args &g; vector<double> q0, x, v, a, tau; vector<vector<Move>> mv; vector<char> given_up; double t0 = 0; int phase = 0; double since = 0;
  Script(const Args &g_, size_t N) : g(g_), q0(N), x(N), v(N), a(N), tau(N), mv(N), given_up(N) { for (auto &m : g.moves) mv[m.joint].push_back(m); }
  void weight() { g.model.inverse(g.model.self, x.data(), v.data(), a.data(), tau.data()); }
  void guard(Bot &b, size_t i, double off, double most) { if (std::fabs(off) > most) throw Halt{ABORTED, say("%s is %+.3f rad from its target", b.js[i].name.c_str(), off)}; }
  bool cycle(Bot &b) {                                                      // false: finished by itself
    const size_t N = b.N;
    if (phase == 0) { string miss; for (size_t i = 0; i < N; ++i) if (!b.last[i].any) miss += (miss.empty() ? "" : ", ") + b.js[i].name; if (!miss.empty()) { if (b.t - since > .5) throw Halt{STALE, "no reply from " + miss}; return true; }
      for (size_t i = 0; i < N; ++i) { b.zero[i] += b.last[i].s.pos - b.js[i].q0; b.last[i].s.pos = b.js[i].q0; fast_frame f; b.js[i].codec.stop(b.js[i].codec.self, b.tag[i], &f); b.put(i, f); } b.homed = true; std::fill(b.have_aim.begin(), b.have_aim.end(), 0); phase = 1; return true; }
    if (phase == 1) { since = b.t; phase = 2; }
    if (phase == 2) { string miss; for (size_t i = 0; i < N; ++i) if (!b.up[i]) miss += (miss.empty() ? "" : ", ") + b.js[i].name; if (!miss.empty()) { if (b.t - since > .5) throw Halt{FAULT, "did not switch on: " + miss}; for (size_t i = 0; i < N; ++i) b.command(i, b.have_aim[i] ? b.aim[i] : b.last[i].s.pos, 0, 0, 1, 1); return true; }
      phase = 3; for (size_t i = 0; i < N; ++i) q0[i] = b.pos(i); t0 = b.t; }
    switch (g.script) { case 0: return hello(b); case 1: return hold(b); case 2: return swing(b); default: return move(b); } }
  bool hello(Bot &b) { if (!(b.t < t0 + .5)) return false; const double s = (1 - std::cos(PI2 * 2 * (b.t - t0))) / 2; b.command(0, 20 * (M_PI / 180) * s + q0[0], 0, 0, 1, 1); return true; }
  bool hold(Bot &b) { x = q0; weight(); for (size_t i = 0; i < b.N; ++i) { guard(b, i, b.age(i) < .05 ? b.pos(i) - q0[i] : 0, g.a[0]); b.command(i, q0[i], 0, tau[i], 1, 1); } return true; }
  bool swing(Bot &b) { const double am = g.a[1], w = PI2 * g.a[2], z = w * (b.t - t0), up = am * (1 - std::cos(z)), sp = am * w * std::sin(z), ac = am * w * w * std::cos(z); for (size_t i = 0; i < b.N; ++i) x[i] = q0[i] + up, a[i] = ac; if (g.a[3]) weight();
    for (size_t i = 0; i < b.N; ++i) { guard(b, i, b.last_ask(i) - b.pos(i), g.a[0]); b.command(i, q0[i] + up, sp, tau[i], 1, 1); } return true; }
  bool move(Bot &b) {
    for (size_t i = 0; i < b.N; ++i) { double q = q0[i], vv = 0, aa = 0; for (auto &m : mv[i]) { if (b.t < m.s) break; const double u = std::min(1., (b.t - m.s) / m.d), h = m.to - q; if (u >= 1) q = m.to, vv = aa = 0; else { vv = h * 30 * std::pow(u * (1 - u), 2.) / m.d; aa = h * 60 * u * (1 - u) * (1 - 2 * u) / std::pow(m.d, 2.); q = q + h * std::pow(u, 3.) * (10 - 15 * u + 6 * u * u); } } x[i] = q; v[i] = vv; a[i] = aa; }
    if (g.a[1]) weight();
    for (size_t i = 0; i < b.N; ++i) {
      if (g.a[2]) { if (b.old(i) || b.last[i].s.fault != FAST_OK || b.last[i].s.run == FAST_OFF) given_up[i] = 1; if (given_up[i]) continue; }      // carry_on.py: leave a lost drive alone, keep the others working
      guard(b, i, b.last_ask(i) - b.pos(i), g.a[0]); b.command(i, x[i], v[i], tau[i], g.stiff[i], 1); }
    return true; }
};
double clock_ns(clockid_t c) { timespec t; clock_gettime(c, &t); return 1e9 * t.tv_sec + t.tv_nsec; }
struct Runner { World w; Args g{}; std::unique_ptr<Bot> bot; int status = FINISHED; string why; vector<double> times, rows, cpu, wall; vector<std::pair<char, fast_frame>> tape; };
} // namespace

extern "C" {
void *fe_new(int n, double h, int every, const double *host, const double *wire, int ports) { auto *r = new Runner; World &w = r->w; w.js.resize(n); w.tau.resize(n); w.lost.resize(n); w.h = h; w.every = every; if (host) { w.bus = 1; w.host_send = host[0]; w.host_gap = host[1]; w.host_recv = host[2]; std::copy(wire, wire + 65, w.wire); } w.freeat.resize(ports); w.drop.resize(ports); return r; }
void fe_free(void *p) { delete (Runner *)p; }
void fe_joint(void *p, int i, const char *name, int port, int id, const double *d, const fast_codec *c, const fast_drive *v) { ((Runner *)p)->w.js[i] = {name, port, id, d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7], *c, *v}; }
void fe_body(void *p, const fast_body *b, const fast_body *model) { auto &r = *(Runner *)p; r.w.body = *b; r.g.model = *model; }
void fe_supply(void *p, const double *d) { auto &s = ((Runner *)p)->w.s; s.on = true; s.volts = s.v = d[0]; s.ohm = d[1]; s.farad = d[2]; s.returns = (int)d[3]; s.clamp_v = d[4]; s.clamp_ohm = d[5]; }
void fe_fault(void *p, double t, int on, int kind, int target, const double *v) { Fault f{t, on, kind, target, v[0], {v[1], v[2], v[3]}, {v[4], v[5], v[6]}}; ((Runner *)p)->w.plan.push_back(f); }
void fe_random(void *p, const double *x, long n) { ((Runner *)p)->w.rng.assign(x, x + n); }
void fe_script(void *p, int script, const double *a, const double *stiff, const double *moves, int m) { auto &r = *(Runner *)p; const size_t n = r.w.js.size(); r.g.script = script; std::copy(a, a + 4, r.g.a); r.g.stiff.assign(stiff, stiff + n); for (int k = 0; k < m; ++k) r.g.moves.push_back({(size_t)moves[4 * k], moves[4 * k + 1], moves[4 * k + 2], moves[4 * k + 3]}); }
// the whole test: interface/run.py cycle_loop. Processor and clock time are taken from waking up to the last message handed over
int fe_run(void *p, double hz, double seconds, int taped) {
  auto &r = *(Runner *)p; World &w = r.w; w.record(); r.bot = std::make_unique<Bot>(w, hz); Bot &b = *r.bot; if (taped) b.tape = &r.tape; Script s(r.g, b.N); const long n = std::lrint(seconds * hz); bool live = true; long k = 0;
  while (true) {
    const double c0 = clock_ns(CLOCK_THREAD_CPUTIME_ID), w0 = clock_ns(CLOCK_MONOTONIC); b.tick();
    if (live) try { if (!s.cycle(b)) { live = false; b.stop(); b.ended = b.t; } } catch (const Halt &e) { live = false; r.status = e.word; r.why = e.why; b.ended = b.t; b.stop(); }
    b.row(r.rows); r.times.push_back(b.t); b.flush(); ++k; r.wall.push_back(clock_ns(CLOCK_MONOTONIC) - w0); r.cpu.push_back(clock_ns(CLOCK_THREAD_CPUTIME_ID) - c0);
    if (k > n) break; if (w.advance(b.t0 + k / hz)) { r.status = BROKEN; r.why = w.error; break; } }
  b.stop(); b.flush(); if (std::isnan(b.ended)) b.ended = b.t; return r.status; }
const char *fe_why(void *p) { return ((Runner *)p)->why.c_str(); }
double fe_ended(void *p) { return ((Runner *)p)->bot->ended; }
void fe_books(void *p, double *o) { auto &w = ((Runner *)p)->w; std::copy(w.s.book, w.s.book + 3, o); o[3] = w.s.v; }
// 0 truth rows, 1 felt rows, 2 cycle times, 3 seen rows, 4 processor ns, 5 clock ns
const double *fe_data(void *p, int what, long *n) { auto &r = *(Runner *)p; const vector<double> *v[] = {&r.w.rows, &r.w.felt, &r.times, &r.rows, &r.cpu, &r.wall}; *n = v[what]->size(); return v[what]->data(); }
void fe_counts(void *p, int64_t *o) { auto &b = *((Runner *)p)->bot; o[0] = b.bad; for (size_t i = 0; i < b.N; ++i) { o[1 + 2 * i] = b.clamped[i]; o[2 + 2 * i] = b.lost[i] + std::max<long>(0, (long)b.asked[i].size() - 2); } }
long fe_tape(void *p, char *kind, fast_frame *f) { auto &t = ((Runner *)p)->tape; if (kind) for (size_t i = 0; i < t.size(); ++i) kind[i] = t[i].first, f[i] = t[i].second; return t.size(); }
// the world alone, for a script written in Python: interface/bot.py on a compiled robot
double fe_now(void *p) { return ((Runner *)p)->w.t(); }
void fe_record(void *p) { ((Runner *)p)->w.record(); }
void fe_send(void *p, const fast_frame *f, int n) { ((Runner *)p)->w.send(vector<fast_frame>(f, f + n)); }
int fe_poll(void *p, fast_frame *f) { return ((Runner *)p)->w.poll(*f); }
int fe_advance(void *p, double t) { auto &r = *(Runner *)p; if (r.w.advance(t)) { r.why = r.w.error; return -1; } return 0; }
}
