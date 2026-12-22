// SPDX-License-Identifier: MIT
// C interface to one joint of studies/capstone/joint.hpp: the maker's moteus control code on our switched bridge, motor and
// gear. Included, not copied. Stand-in until openstack/twin provides level "switch".
#include "../../studies/capstone/joint.hpp"
#include <cstring>
using namespace cap;
struct Box { Joint j; double iq = 0, T = 0, qs = 0, last[4] = {}; std::string err; };
template <class F> static int guard(Box *b, F f) { try { f(); return 0; } catch (const std::exception &e) { b->err = e.what(); return -1; } }
extern "C" {
const char *bx_error(Box *b) { return b->err.c_str(); }
Box *bx_new() { return new Box; }
void bx_free(Box *b) { delete b; }
int bx_load(Box *b, const char *text, uint64_t seed, double q0, double tau0) { return guard(b, [&] {
  J c = J::parse(text); b->j.load(c, seed); std::string u; c.unused("", u); if (!u.empty()) throw std::runtime_error("unused:" + u);
  auto &P = b->j.P; P.me.bk_on = false; P.thl = q0; P.th = P.me.N * (q0 + tau0 / P.me.K + (tau0 > 0 ? .5 : tau0 < 0 ? -.5 : 0) * P.me.lash); }); }
void bx_command(Box *b, double t, int mode, double pos, double vel, double ff, double kp, double kd, double most) {
  bm_cmd c{}; c.mode = mode; c.pos_rad = pos; c.vel_rad_s = vel; c.ff_nm = c.torque_nm = ff; c.kp_nm_rad = kp; c.kd_nm_s_rad = kd; c.max_torque_nm = most; b->j.in.push_back({t, c}); }
// The link angle runs on at speed qd inside the step. tau: mean gear torque, joint side.
int bx_advance(Box *b, double te, double q, double qd, double *tau) { return guard(b, [&] {
  auto &j = b->j; auto &P = j.P; P.thl = q; P.wl = qd; const double t0 = b->last[0], s = P.tout_s, a = P.tot.iq, e = P.tot.T, c = P.tot.qs; j.until(te); const double h = te - t0; b->last[0] = te;
  *tau = b->last[1] = (P.tout_s - s) / h; b->iq = (P.tot.iq - a) / h; b->T = (P.tot.T - e) / h; b->qs = (P.tot.qs - c) / h; }); }
int bx_report(Box *b, double *o) { auto &j = b->j; if (j.hang || j.dead_mcu || j.gate_stop) return 0; bm_tele z{}; j.api->telemetry(&z);
  double v[] = {(double)z.mode, (double)z.fault, z.pos_rad, z.vel_rad_s, z.torque_nm, z.iq_a, z.vbus_v, j.obs.temp_fet_c}; std::memcpy(o, v, sizeof v); return 1; }
void bx_truth(Box *b, double *o) { auto &j = b->j; auto &P = j.P; bm_tele z{}; j.api->telemetry(&z);
  double v[] = {P.th, P.w, b->iq, b->T, b->last[1], P.vt, b->qs, P.Tw, P.Tf[0], (double)j.powered(), (double)z.fault}; std::memcpy(o, v, sizeof v); }
int bx_fault(Box *b, int kind, int on, double v, double t) { auto &j = b->j; switch (kind) {
  case 0: j.enc.frozen = on; return 0; case 1: j.enc.jump = on ? v : 0; return 0; case 2: if (!on) return -1; j.freeze(t, 0); return 0;
  case 3: if (!on) return -1; j.stop_gates(t); return 0; case 4: j.P.bus.open = on; return 0; case 5: j.stuck[(int)v % 3] = on ? 2048 : -1; return 0; } return -1; }
}
