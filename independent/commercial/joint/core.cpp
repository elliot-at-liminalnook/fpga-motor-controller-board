// SPDX-License-Identifier: MIT (a drive library loaded at run time keeps its own licence: moteus is Apache-2.0)
// Level 1 for the one-joint simulation. The bench motor, bridge, gear and the maker's control code are ../openstack/twin/twin.cpp and
// ../studies/capstone/joint.hpp, INCLUDED and unchanged. Added here: a supply voltage, a brake torque and a reset line that come from outside
// at every exchange, what the health wire would do, and an energy account.
#include "../openstack/twin/twin.cpp"
namespace {
// Modes in which studies/faultwire/patches/0002-health-wire.patch lets the health wire change: making commanded torque, no fault.
constexpr bool healthy(int m) { return m == 9 || m == 10 || m == 12 || m == 13; }
struct Port final { Switched s; double edge = -1, gearwork = 0, supply = 0;
  explicit Port(const J &j) : s(j) {} };
}
extern "C" {
void *jc_open(const char *json) { return guard([&]() -> void * { const J j = J::parse(json); auto p = std::make_unique<Port>(j); std::string bad; j.unused("", bad); if (!bad.empty()) throw std::runtime_error("unknown key:" + bad); return p.release(); }, nullptr); }
void jc_close(void *p) { delete (Port *)p; }
void jc_place(void *p, double q, double tau) { ((Port *)p)->s.place(q, tau); }
void jc_command(void *p, const double *c) { tw::Cmd x; x.t = c[0]; x.mode = (int)c[1]; x.pos = c[2]; x.vel = c[3]; x.ff = c[4]; x.kps = c[5]; x.kds = c[6]; x.tmax = c[7]; x.timeout = c[8]; ((Port *)p)->s.command(x); }
int jc_fault(void *p, int k, int on, double v) { return guard([&] { return ((Port *)p)->s.fault(k, on, v) ? 0 : -1; }, -1); }
void jc_watch(void *p, double s) { ((Port *)p)->s.j.watch = s; }                 // the repaired image's guard: outputs off this long after the program froze
void jc_reset(void *p, double when) { auto &j = ((Port *)p)->s.j; j.stop_gates(when); }
void jc_report(void *p, double *o) { ((Port *)p)->s.report(o); }
void jc_truth(void *p, double *o) { ((Port *)p)->s.truth(o); }
// in: link angle at the start, mean link speed over the step, branch volts, brake N.m on the motor shaft, lead connected
// out: mean gear N.m on the link, mean branch A, own capacitor volts, last change on the health wire, transistors able to switch, mode, fault, peak phase A
int jc_advance(void *vp, double te, const double *in, double *out) { return guard([&] { auto &p = *(Port *)vp; auto &j = p.s.j; auto &P = j.P; const double t0 = j.t, h = te - t0, q0 = P.tot.qs;
    P.bus.vs = in[2]; P.bus.open = in[4] == 0; auto &b = P.me.bk; if (in[3] > 0) { if (!P.me.bk_on) b.z = 0; P.me.bk_on = true; P.me.bk_out = false; b.fc = b.fs = in[3]; } else { P.me.bk_on = false; b.z = 0; }
    out[0] = p.s.advance(te, in[0], in[1]); out[1] = (P.tot.qs - q0) / h; out[2] = P.vt; p.gearwork += out[0] * in[1] * h; p.supply += in[2] * out[1] * h;
    bm_tele z{}; j.api->telemetry(&z); const bool lives = !j.hang && !j.dead_mcu && !j.gate_stop; if (lives && healthy(z.mode)) p.edge = std::max(p.edge, std::min(te, (j.nst - 1) * j.CH * j.half));
    out[3] = p.edge; out[4] = j.powered(); out[5] = lives ? z.mode : -1; out[6] = lives ? z.fault : 0; out[7] = j.i_peak; return 0; }, -1); }
// J since the start: branch volts x A, lead loss, copper, bridge, friction and brake (one number), cogging, gear work done on the link, work lost in the gear spring's damper,
// then what is stored now: capacitor, winding, rotor, gear spring. Last: into the bridge, motor torque x speed
void jc_energy(void *vp, double *o) { auto &p = *(Port *)vp; auto &P = p.s.j.P; double br = P.Whard + P.Wsw; for (double x : P.tot.ps) br += x; const double sp = p.s.j.spring();
  double r[14] = {p.supply, p.supply - P.tot.src, P.dcu + 1.5 * P.R * P.half.i2, br, P.Wfr, P.Wcog, p.gearwork, P.Wgear - sp, P.cap(), P.field(), .5 * P.me.Jm * P.w * P.w, sp, P.tot.pdc, P.Wem}; std::copy(r, r + 14, o); }
}
