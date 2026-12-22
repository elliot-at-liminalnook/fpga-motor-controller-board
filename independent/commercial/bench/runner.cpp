// SPDX-License-Identifier: MIT
// One JSON case in, one JSON summary out, optional binary trace. One simulated
// device per process. Controllers receive bm_obs/bm_cmd/bm_config only.
#include <dlfcn.h>
#include <chrono>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <sstream>
#include "bm_ext.h"
#include "json.hpp"
#include "bm_sup.h"
#include "plant.hpp"
using namespace bm;
namespace {
[[noreturn]] void die(const std::string &s) { throw std::runtime_error(s); }
double wrap(double a) { return std::remainder(a, TAU); }

struct Encoder {
  uint32_t cpr = 16384; int sign = 1; double mount = 0, lat = 0, noise = 0, refresh = 0, drop = 0;
  std::vector<double> ek, ea, ep; bool on = true, frozen = false; double jump = 0;
  uint32_t word = 0, good = 0; double next = -1; Rng r; int bad = 0; bool silent = false;
  void load(const J &j, uint64_t seed, int stream) { cpr = (uint32_t)j.num("cpr", cpr); sign = j.num("sign", 1) < 0 ? -1 : 1; mount = j.num("mount_rad", 0);
    lat = j.num("latency_s", 0); noise = j.num("noise_rad", 0); refresh = j.num("refresh_s", 0); drop = j.num("drop_prob", 0);
    { std::string m = j.str("drop_word", "last"); const char *n[] = {"last", "ones", "zero", "random"}; bad = -1; for (int i = 0; i < 4; ++i) if (m == n[i]) bad = i; if (bad < 0) die("encoder.drop_word " + m); silent = j.num("drop_silent", 0); }
    for (auto &e : j.arr("ecc")) { if (e.a.size() != 3) die("ecc entries are [order, amplitude_rad, phase]"); ek.push_back(e.a[0].n); ea.push_back(e.a[1].n); ep.push_back(e.a[2].n); }
    r.seed(seed, stream); }
  bool read(double th, double now, uint32_t &out) {
    double n = r.g(), u = r.u(); // always consumed: twin runs keep identical noise
    if (now >= next && !frozen) { double a = sign * th + mount, s = a; for (size_t k = 0; k < ek.size(); ++k) s += ea[k] * std::sin(ek[k] * a + ep[k]);
      s = (s + jump + noise * n) / TAU; s -= std::floor(s); word = (uint32_t)(s * cpr); if (word >= cpr) word = 0;
      if (refresh > 0) next = now + refresh; }
    if (!(drop > 0 && u < drop)) { out = good = word; return true; }
    out = bad == 0 ? good : bad == 1 ? cpr - 1 : bad == 2 ? 0 : std::min(cpr - 1, (uint32_t)(u / drop * cpr)); return silent; }
};
struct Fault { double t, until; std::string type; int ch; double v; bool on = false, done = false; double at = -1, thl = 0, th = 0, far = 0, delay = 0, ang = NAN, prev = NAN; };
struct Rule { int sig, act; double hi, lo, hold, delay, since = -1, fired = -1; };
struct Cmd { double t; bm_cmd c; };
double *field(bm_cmd &c, const std::string &f) {
  if (f == "id_a") return &c.id_a; if (f == "iq_a") return &c.iq_a; if (f == "torque_nm") return &c.torque_nm; if (f == "pos_rad") return &c.pos_rad;
  if (f == "vel_rad_s") return &c.vel_rad_s; if (f == "ff_nm") return &c.ff_nm; die("modulate.field " + f); }
bm_cmd parse_cmd(const J &j) { bm_cmd c{}; std::string m = j.str("mode", "stop");
  const char *names[] = {"stop", "current", "torque", "position", "impedance", "velocity"}; c.mode = -1; for (int i = 0; i < 6; ++i) if (m == names[i]) c.mode = i;
  if (c.mode < 0) die("command mode " + m);
  c.id_a = j.num("id_a", 0); c.iq_a = j.num("iq_a", 0); c.torque_nm = j.num("torque_nm", 0); c.pos_rad = j.num("pos_rad", 0); c.vel_rad_s = j.num("vel_rad_s", 0);
  c.kp_nm_rad = j.num("kp_nm_rad", 0); c.kd_nm_s_rad = j.num("kd_nm_s_rad", 0); c.ff_nm = j.num("ff_nm", 0); c.max_torque_nm = j.num("max_torque_nm", 0); return c; }
struct Win { double t0, t1; std::string name; double T = 0, id = 0, iq = 0, tq = 0, to = 0, i2 = 0, iq2 = 0, ref = 0, lo = 1e300, hi = -1e300, pdc = 0, tele = 0; long n = 0; };
struct Tone { double hz, a, ph; };
std::vector<Tone> tones(const J &j) { std::vector<Tone> r; for (auto &x : j.arr("tones")) { if (x.a.size() < 2) die("tone [hz, amp, phase]"); r.push_back({x.a[0].n, x.a[1].n, x.a.size() > 2 ? x.a[2].n : 0}); } return r; }
double tone_sum(const std::vector<Tone> &v, double t) { double s = 0; for (auto &x : v) s += x.a * std::sin(TAU * x.hz * t + x.ph); return s; }
struct Out { std::ostringstream s; bool first = true; void key(const char *k) { s << (first ? "" : ",") << '"' << k << "\":"; first = false; }
  void num(const char *k, double v) { key(k); if (std::isfinite(v)) s << v; else s << "null"; }
  void str(const char *k, std::string v) { key(k); s << '"'; for (char c : v) { if (c == '"' || c == '\\') s << '\\'; if ((unsigned char)c >= 32) s << c; } s << '"'; } };
const char *COLS = "t,iq_ref,id,iq,torque,tout,th,w,thl,wl,force,vbus,t_latch,da,db,dc,enabled,tele_iq,tele_id,tele_fault,vq_ctrl,vq_inj,vd_ctrl,vd_inj,t_fet,t_wind,i_peak";
constexpr int NC = 27;
} // namespace

int run(const std::string &path, const std::string &outpath) {
  auto wall0 = std::chrono::steady_clock::now();
  std::ifstream f(path); if (!f) die("cannot open case"); std::stringstream ss; ss << f.rdbuf(); const J c = J::parse(ss.str());
  c.str("name", ""); c.has("meta"); if (auto *q = c.find("meta")) for (auto &x : q->o) x.second.used = true;
  const uint64_t seed = (uint64_t)c.num("seed", 1);
  void *h = dlopen(c.str("adapter", "").c_str(), RTLD_NOW | RTLD_LOCAL); if (!h) die(std::string("adapter: ") + dlerror());
  auto get = (const bm_api *(*)())dlsym(h, "bm_get_api"); if (!get) die("adapter lacks bm_get_api");
  const bm_api *api = get(); if (!api || api->abi != BM_ABI) die("adapter ABI version");
  auto gext = (const bm_ext *(*)())dlsym(h, "bm_get_ext"); const bm_ext *ext = nullptr;

  std::string refused_opts; for (auto &x : c.at("options").o) { x.second.used = true; if (!api->set_option || api->set_option(x.first.c_str(), x.second.n) != 0) refused_opts += (refused_opts.empty() ? "" : ",") + x.first; }
  bm_board b{}; api->board(&b);
  { const J &j = c.at("board"); b.pwm_hz = j.num("pwm_hz", b.pwm_hz); b.control_halves = (int)j.num("control_halves", b.control_halves); b.latch_halves = (int)j.num("latch_halves", b.latch_halves);
    b.sample_offset_s = j.num("sample_offset_s", b.sample_offset_s); b.shunt_ohm = j.num("shunt_ohm", b.shunt_ohm); b.csa_gain = j.num("csa_gain", b.csa_gain); b.adc_vref = j.num("adc_vref", b.adc_vref);
    b.csa_bias_v = j.num("csa_bias_v", b.csa_bias_v); b.adc_bits = (int)j.num("adc_bits", b.adc_bits); b.current_channels = (int)j.num("current_channels", b.current_channels);
    b.vbus_scale = j.num("vbus_scale", b.vbus_scale); b.deadtime_s = j.num("deadtime_s", b.deadtime_s); b.max_duty = j.num("max_duty", b.max_duty); b.low_side_sense = (int)j.num("low_side_sense", b.low_side_sense);
    b.sense_mask = (int)j.num("sense_mask", b.sense_mask); if (!b.sense_mask) b.sense_mask = (1 << b.current_channels) - 1; b.vphase_scale = j.num("vphase_scale", b.vphase_scale); }
  const double half = .5 / b.pwm_hz; const int CH = b.control_halves, LH = b.latch_halves;
  if (!(b.pwm_hz >= 1000 && b.pwm_hz <= 500000 && CH >= 1 && LH >= 1 && b.sample_offset_s < LH * half && std::fabs(b.sample_offset_s) < CH * half &&
        b.adc_bits >= 8 && b.adc_bits <= 20 && b.shunt_ohm > 0 && b.csa_gain > 0 && b.adc_vref > 0 && b.vbus_scale > 0 && b.deadtime_s >= 0 && b.deadtime_s < .5 * half)) die("board constants");

  Plant P; const J &jm = c.at("motor");
  { auto &m = P.m; m.pp = (int)jm.num("pole_pairs", m.pp); m.R = jm.num("r_ohm", m.R); double L = jm.num("l_h", 0); m.Ld = jm.num("ld_h", L > 0 ? L : m.Ld); m.Lq = jm.num("lq_h", L > 0 ? L : m.Lq);
    m.flux = jm.has("kt_nm_a") ? jm.num("kt_nm_a", 0) / (1.5 * m.pp) : jm.num("flux_wb", m.flux);
    jm.vec("emf_harm", m.h, 4); jm.vec("emf_phase", m.hp, 4); m.isat = jm.num("l_half_a", 0); m.iksat = jm.num("flux_half_a", 0); m.tc_r = jm.num("tc_r", m.tc_r); m.tc_m = jm.num("tc_flux", 0);
    for (auto &e : jm.arr("torque_curve")) { if (e.a.size() != 2) die("torque_curve entries are [peak phase amperes, fraction of kt kept]"); if (m.ci.empty()) { m.ci.push_back(0); m.ct.push_back(0); }
      if (!(e.a[0].n > m.ci.back() && e.a[1].n > 0)) die("torque_curve must rise in current"); m.ci.push_back(e.a[0].n); m.ct.push_back(e.a[0].n * e.a[1].n); }
    if (!m.ci.empty() && m.iksat > 0) die("use flux_half_a or torque_curve, not both");
    P.the0 = jm.num("theta_e0_rad", 0); P.th = jm.num("theta0_rad", 0); }
  { const J &j = c.at("bridge"); j.vec("rds_ohm", P.br.rds, 3); P.br.vf = j.num("vf_v", P.br.vf); P.br.rd = j.num("rd_ohm", P.br.rd); P.br.tc = j.num("rds_tc", P.br.tc); P.br.sw_s = j.num("switch_s", 0);
    P.br.c = j.num("coss_f", 0); P.br.curve = j.num("coss_curve", 0); P.br.coast = j.num("coss_coast_s", P.br.coast); if (!(P.br.c >= 0 && P.br.c < 1e-6 && P.br.curve >= 0 && P.br.curve <= .8)) die("coss_f or coss_curve"); }
  double pon[3] = {0, 0, 0}, poff[3] = {0, 0, 0}, dead = b.deadtime_s, minp = 0, tclk = 0;
  { const J &j = c.at("bridge"); j.vec("prop_on_s", pon, 3); j.vec("prop_off_s", poff, 3); dead = j.num("deadtime_s", dead); minp = j.num("min_pulse_s", 0); tclk = j.num("timer_hz", 0); }
  { const J &j = c.at("bus"); auto &u = P.bus; u.vs = j.num("v", 42); u.rs = j.num("r_ohm", u.rs); u.c = j.num("c_f", u.c); u.esr = j.num("esr_ohm", 0); u.refuse = j.num("refuse_regen", 0); u.stiff = j.num("stiff", 0);
    const J &k = j.at("clamp"); if (!k.o.empty()) { auto &q = P.cl; q.on = k.num("on_v", 0); q.off = k.num("off_v", q.on); q.r = k.num("r_ohm", 0); q.delay = k.num("delay_s", 0); if (!(q.r > 0 && q.on > 0 && q.off <= q.on && q.off > 0 && q.delay >= 0)) die("bus.clamp"); } }
  const double local_c = c.at("bus").num("local_c_f", 0);
  { const J &j = c.at("mech"); auto &m = P.me; std::string mode = j.str("mode", "free"); if (mode != "free" && mode != "imposed") die("mech.mode"); m.imposed = mode == "imposed";
    m.w0 = j.num("speed_rad_s", 0); m.acc = j.num("accel_rad_s2", 0); m.amp = j.num("speed_amp", 0); m.hz = j.num("speed_hz", 0); m.Jm = j.num("rotor_j", m.Jm);
    auto fr = [](const J &k, FricP &q) { q.fc = k.num("coulomb_nm", 0); q.fs = k.num("static_nm", q.fc); q.ws = k.num("stribeck_rad_s", q.ws); q.b = k.num("viscous", 0); q.pre = k.num("presliding_rad", q.pre); };
    fr(j.at("friction"), m.fm); for (auto &e : j.arr("cogging")) { if (e.a.size() != 3) die("cogging entries are [order, amplitude_nm, phase]"); m.cog_k.push_back(e.a[0].n); m.cog_a.push_back(e.a[1].n); m.cog_p.push_back(e.a[2].n); }
    if (!m.imposed) P.w = m.w0;
    const J &g = j.at("gear"); m.geared = !g.o.empty(); m.N = g.num("ratio", 1); m.eta = g.num("eff", 1); m.lash = g.num("backlash_rad", 0); m.K = g.num("k_nm_rad", m.K); m.D = g.num("d_nm_s_rad", 0);
    m.f0 = g.num("fric_fixed_nm", 0); m.f1 = g.num("fric_load", 0); for (auto &e : g.arr("ripple")) { if (e.a.size() != 4) die("gear.ripple entries are [order per output turn, nm, fraction of load, phase]"); m.rk.push_back(e.a[0].n); m.ra.push_back(e.a[1].n); m.rf.push_back(e.a[2].n); m.rp.push_back(e.a[3].n); }
    const J &bj = j.at("brake"); m.bk.fc = m.bk.fs = bj.num("torque_nm", 0); m.bk.pre = bj.num("presliding_rad", 2e-3); { std::string sd = bj.str("side", "rotor"); if (sd != "rotor" && sd != "output") die("mech.brake.side"); m.bk_out = sd == "output"; }
    const J &l = j.at("load"); m.Jl = l.num("j", 0); fr(l.at("friction"), m.fl); m.grav = l.num("gravity_nm", 0); m.grav0 = l.num("gravity_zero_rad", 0); m.tconst = l.num("torque_nm", 0);
    const J &w = l.at("wall"); m.wall = !w.o.empty(); m.wpos = w.num("pos_rad", 0); m.wk = w.num("k_n_m", 0); m.wc = w.num("c_n_s_m", 0); m.wr = w.num("arm_m", 1); m.wdir = w.num("dir", 1) < 0 ? -1 : 1;
    if (m.imposed && m.geared) { m.geared = false; } if (m.geared && !(m.Jl > 0 && m.N > 0 && m.eta > 0 && m.eta <= 1)) die("gear needs load inertia, ratio, efficiency"); if (!(m.Jm > 0)) die("rotor_j"); }
  { const J &j = c.at("thermal"); auto &q = P.ht; q.amb = j.num("ambient_c", 25); q.Cw = j.num("c_wind", q.Cw); q.Rwc = j.num("r_wc", q.Rwc); q.Cc = j.num("c_case", q.Cc); q.Rca = j.num("r_ca", q.Rca);
    q.Cf = j.num("c_fet", q.Cf); q.Rfh = j.num("r_fh", q.Rfh); q.Ch = j.num("c_sink", q.Ch); q.Rha = j.num("r_ha", q.Rha); }
  double off[3] = {0, 0, 0}, ge[3] = {0, 0, 0}, otc[3] = {0, 0, 0}, gtc[3] = {0, 0, 0}, inl = 0, inlk = 0, noise = 0, vge = 0, voff = 0, vnoise = 0;
  const J &js = c.at("sense");
  { js.vec("offset_a", off, 3); js.vec("gain_err", ge, 3); js.vec("offset_tc_a_k", otc, 3); js.vec("gain_tc_1_k", gtc, 3); inl = js.num("inl_codes", 0); inlk = js.num("inl_cycles", 5); noise = js.num("noise_codes", 0);
    vge = js.num("vbus_gain_err", 0); voff = js.num("vbus_offset_v", 0); vnoise = js.num("vbus_noise_codes", 0); { double z = js.num("vphase_bw_hz", 0); P.vtau = z > 0 ? 1 / (TAU * z) : 0; } double bw = js.num("bandwidth_hz", 0); P.se.tau = bw > 0 ? 1 / (TAU * bw) : 0; P.se.lead = js.num("shunt_lead_s", 0);
    P.se.cm_dc = js.num("cm_a_per_v", 0); P.se.cm_kick = js.num("edge_a_per_v", 0); P.se.cm_tau = js.num("edge_tau_s", 150e-9); P.se.low = b.low_side_sense; }
  const double pnoise = js.num("vphase_noise_codes", 0);
  if (P.se.lead > 0 && P.se.tau <= 0) die("shunt_lead_s needs bandwidth_hz");
  Rng rn[3], rv, rx, rp; rp.seed(seed, 8); for (int i = 0; i < 3; ++i) rn[i].seed(seed, i); rv.seed(seed, 3); rx.seed(seed, 4);
  const int full = 1 << b.adc_bits; const double apc = b.adc_vref / full / (b.shunt_ohm * b.csa_gain);
  double stuck[3] = {-1, -1, -1}, gstep[3] = {1, 1, 1};
  auto conv = [&](int l, double amps, double temp) { double u = (b.csa_bias_v / b.adc_vref) * full + (amps * (1 + ge[l] + gtc[l] * (temp - 25)) * gstep[l] + off[l] + otc[l] * (temp - 25)) / apc;
    if (inl) u += inl * std::sin(TAU * inlk * u / full + 1.3 * l); u += noise * rn[l].g(); if (stuck[l] >= 0) u = stuck[l];
    return (int32_t)std::clamp(std::floor(u + .5), 0., full - 1.); };
  Encoder e1, e2; e1.load(c.at("encoder"), seed, 5); e2.on = !c.at("encoder2").o.empty(); if (e2.on) e2.load(c.at("encoder2"), seed, 6);
  const J &jx = c.at("aux"); const bool aux = !jx.o.empty(); const double xscale = jx.num("n_per_code", .01), xbw = jx.num("bandwidth_hz", 0), xdel = jx.num("delay_s", 0), xn = jx.num("noise_n", 0), xoff = jx.num("offset_n", 0); double xf = 0;

  bm_config g{}; const J &jc = c.at("config");
  { const double vnom = jc.num("vbus_nominal", P.bus.vs), rb = jc.num("r_includes_bridge", 1) ? (P.br.rds[0] + P.br.rds[1] + P.br.rds[2]) / 3 : 0;
    g.pole_pairs = P.m.pp; g.r_ohm = (P.m.R + rb) * (1 + jc.num("r_err", 0)); g.l_h = .5 * (P.m.Ld + P.m.Lq) * (1 + jc.num("l_err", 0)); g.flux_wb = P.m.flux * (1 + jc.num("kt_err", 0)); g.kt_nm_a = 1.5 * g.pole_pairs * g.flux_wb;
    g.vbus_nominal = vnom; g.i_max_a = jc.num("i_max_a", 60); g.v_max_v = jc.num("v_max_v", vnom + 6); g.current_bw_hz = jc.num("current_bw_hz", 1100); g.enc_cpr = e1.cpr; g.enc_sign = e1.sign;
    g.enc_elec_offset_rad = wrap(P.the0 - e1.sign * P.m.pp * e1.mount + jc.num("elec_offset_err_rad", 0));
    bool sw = c.at("wiring").num("swap_vw", 0); if (sw) std::swap(P.perm[1], P.perm[2]); g.phase_swap = (int)jc.num("phase_swap", sw);
    g.kp_nm_rad = jc.num("kp_nm_rad", 0); g.kd_nm_s_rad = jc.num("kd_nm_s_rad", 0); g.watchdog_s = jc.num("watchdog_s", .1);
    // Zero-current calibration: what averaging real conversions would give, at the calibration temperature.
    int N = (int)js.num("cal_samples", 4096); double tcal = js.num("cal_temp_c", P.ht.amb); for (int l = 0; l < 3; ++l) { double s = 0; for (int k = 0; k < N; ++k) s += conv(l, 0, tcal); g.adc_offset_code[l] = N ? s / N : b.csa_bias_v / b.adc_vref * full; } }
  P.init(jm.num("vbus0", P.bus.vs));

  const double t_end = c.num("duration_s", .1); if (!(t_end > 0 && t_end <= 600)) die("duration_s");
  std::vector<Cmd> cmds; for (auto &x : c.arr("commands")) cmds.push_back({x.num("t", 0), parse_cmd(x)});
  for (size_t i = 1; i < cmds.size(); ++i) if (cmds[i].t < cmds[i - 1].t) die("commands out of order");
  const double host_hz = c.num("host_hz", 1000); const J &jmo = c.at("modulate"); auto mt = tones(jmo); const std::string mf = jmo.str("field", "iq_a"); const double m0 = jmo.num("t0", 0), mrate = jmo.num("rate_hz", 0);
  const J &ji = c.at("inject"); auto it = tones(ji); const bool inj_d = ji.str("axis", "q") == "d"; const double i0 = ji.num("t0", 0);
  std::vector<Fault> faults; for (auto &x : c.arr("faults")) { Fault q; q.t = x.num("t", 0); q.until = x.num("until", 1e300); q.type = x.str("type", ""); q.ch = (int)x.num("ch", 0); q.v = x.num("value", x.str("type", "") == "hang_full" ? 1 : 0); q.delay = x.num("delay_s", 0); q.ang = x.num("at_elec_rad", NAN);
    static const char *ok[] = {"adc_stuck", "adc_zero", "gain_step", "enc_freeze", "enc_jump", "enc_drop", "lead_swap", "open_phase", "bus_loss", "bus_refuse", "host_loss", "hang", "ext_torque",
      "hang_full", "ext_off", "supply_cut", "ext_brake", "sup_enc_freeze"};
    bool y = false; for (auto *k : ok) y |= q.type == k; if (!y || q.ch < 0 || q.ch > 2) die("fault " + q.type); if (!(q.delay >= 0)) die("fault delay_s"); faults.push_back(q); }
  // External supervisor: its own encoder, bus and supply-current readings, its own clock. Never sees the controller's data.
  const J &jsup = c.at("supervisor"); const bool sup = !jsup.o.empty(); const double sup_hz = jsup.num("rate_hz", 1000), sup_t0 = jsup.num("t0", 0), sup_win = jsup.num("speed_window_s", 5e-3); Encoder e3; bool e3_out = true; std::vector<Rule> rules;
  double sv[6] = {0, 0, 0, 0, 0, 0}; const bm_sup *sapi = nullptr;
  if (sup) { if (!(sup_hz > 0 && sup_hz <= 1e6 && sup_win > 0)) die("supervisor rate"); e3.load(jsup.at("encoder"), seed, 7); { std::string sd = jsup.at("encoder").str("side", "output"); if (sd != "output" && sd != "motor") die("supervisor.encoder.side"); e3_out = sd == "output"; }
    const J &a = jsup.at("vbus"), &q = jsup.at("supply"); sv[0] = a.num("gain_err", 0); sv[1] = a.num("offset_v", 0); sv[2] = a.num("lsb_v", 0); sv[3] = q.num("gain_err", 0); sv[4] = q.num("offset_a", 0); sv[5] = q.num("lsb_a", 0);
    static const char *sg[] = {"speed", "vbus", "supply_a", "heartbeat_age_s", "encoder_bad"}, *ac[] = {"ext_off", "supply_cut", "ext_brake"};
    for (auto &x : jsup.arr("rules")) { Rule u{-1, -1, x.num("above", INFINITY), x.num("below", -INFINITY), x.num("for_s", 0), x.num("delay_s", 0)}; std::string s1 = x.str("signal", ""), s2 = x.str("action", ""); for (int i = 0; i < 5; ++i) if (s1 == sg[i]) u.sig = i; for (int i = 0; i < 3; ++i) if (s2 == ac[i]) u.act = i;
      if (u.sig < 0 || u.act < 0 || !(u.delay >= 0) || (std::isinf(u.hi) && std::isinf(u.lo))) die("supervisor rule " + s1 + " -> " + s2); rules.push_back(u); }
    std::string so = jsup.str("so", ""); if (!so.empty()) { void *z = dlopen(so.c_str(), RTLD_NOW | RTLD_LOCAL); if (!z) die(std::string("supervisor: ") + dlerror()); auto g2 = (const bm_sup *(*)())dlsym(z, "bm_get_sup"); if (!g2) die("supervisor lacks bm_get_sup"); sapi = g2(); if (!sapi || sapi->abi != BM_SUP_ABI || !sapi->step) die("supervisor ABI"); if (sapi->init && sapi->init(sup_hz, e3.cpr) != 0) die("supervisor refused init"); }
    if (rules.empty() && !sapi) die("supervisor needs rules or so"); }
  std::vector<Win> wins; for (auto &x : c.arr("windows")) { Win q; q.t0 = x.num("t0", 0); q.t1 = x.num("t1", 0); q.name = x.str("name", ""); wins.push_back(q); }
  const std::string trace = c.at("trace").str("path", ""); const int dec = std::max(1, (int)c.at("trace").num("decimate", 1)); const double tr0 = c.at("trace").num("t0", 0);
  FILE *tf = nullptr; if (!trace.empty()) { tf = std::fopen(trace.c_str(), "wb"); if (!tf) die("trace path"); }

  Out o; o.s.precision(10); o.s << '{'; o.str("adapter", api->name); o.str("code_status", api->code_status); o.str("source_commit", api->source_commit); o.str("license", api->license);
  const bool opt_ok = c.num("allow_unknown_options", 0);
  std::string bad; c.unused("", bad); if (!bad.empty()) die("unused case keys:" + bad);
  if (!refused_opts.empty() && !opt_ok) die("adapter refused option " + refused_opts);
  int rc = api->init(&b, &g); o.num("init", rc);
  if (gext) { ext = gext(); if (ext && (ext->abi != BM_ABI || ext->n_samples < 1 || ext->n_samples > BM_EXT_MAX || !(ext->spacing_s > 0) || (ext->n_samples - 1) * ext->spacing_s > CH * half + 1e-12)) die("bm_ext description"); }

  std::vector<int32_t> sbuf(ext ? 3 * ext->n_samples : 3);
  bm_out act{}, last{}; std::deque<std::pair<long, bm_out>> pend; double duty[3] = {0, 0, 0}; bool en = false, brk = false; int lev[3] = {0, 0, 0};
  struct GE { double t; int g; }; std::vector<GE> ge_q[3]; double inj = 0, vqc = 0, vdc = 0, t_latch = 0;
  constexpr int RN = 8192; std::vector<double> ring(RN, P.th), ringl(RN, P.thl);
  bm_cmd cur{}; bool have = false; size_t ci = 0; double next_host = 0, next_mod = 0; bool host = true, hang = false; double hang_t = 0, wdt = 0; bool dead_mcu = rc != 0;
  bm_obs obs{}; long ns = 0, nst = 0, step_fail = 0, nan_out = 0, over = 0, cmd_rej = 0; while (ns * CH * half + b.sample_offset_s - (ext ? (ext->n_samples - 1) * ext->spacing_s : 0) < 0) ++ns; nst = ns;
  int sk = 0; const long KT = (long)std::ceil(t_end / half - 1e-9); double t = 0;
  double vmax = P.y[2], vmin = P.y[2], fpeak = 0, tcontact = -1, wmax = 0, tele_t = -1; int tele_f = 0; double t_dis = -1; bool was_en = false;
  // Protection acts at its own exact time, not on the controller's grid: 0 gates off, 1 source disconnected, 2 brake engaged.
  double due[3] = {1e300, 1e300, 1e300}, done[3] = {-1, -1, -1}; bool sto = false; auto request = [&](int a, double when) { if (done[a] < 0 || (a == 0 && !sto)) due[a] = std::min(due[a], when); };
  long nsup = 0, beats = 0, beat_seen = -1; double beat_t = 0, sup_qs = 0, sup_last = 0, sup_ang = 0; uint32_t sup_w = 0; bool sup_have = false; std::deque<std::pair<double, double>> sup_h; const double c_bus0 = P.bus.c;
  Quad q0 = P.tot; double tA = 0, toA = 0; double rec[NC] = {}; int rn_ = 0; double pkint = 0;
  const double e_init = P.field() + P.cap() + P.kinetic();
  auto push = [&](int l, double tt, int lvl) { auto &q = ge_q[l]; double a = tt + poff[l], z = std::max(a, tt + pon[l] + dead); while (!q.empty() && q.back().t >= a - 1e-15) q.pop_back(); q.push_back({a, OFF}); if (lvl) q.push_back({z, lvl}); };
  auto apply = [&](const bm_out &x, double now, long k) {
    bool e = x.enable != 0; for (double d : x.duty) if (e && !std::isfinite(d)) { ++nan_out; e = false; }
    brk = e && x.brake; double vb = P.vt, ta = now + .5 * CH * half, a = P.elec(P.th) + P.m.pp * P.w * (ta - now); if (tclk > 0) (void)k;
    double d[3]; for (int l = 0; l < 3; ++l) { d[l] = e && !brk ? x.duty[l] : 0; if (e && !brk && d[l] > b.max_duty + 1e-9) ++over; }
    double vd = 0, vq = 0; for (int l = 0; l < 3; ++l) { int m = P.perm[l]; double cc = std::cos(a) * PC[m] + std::sin(a) * PS[m], sn = std::sin(a) * PC[m] - std::cos(a) * PS[m]; vd += 2. / 3 * cc * d[l] * vb; vq -= 2. / 3 * sn * d[l] * vb; }
    vqc = vq; vdc = vd; inj = 0;
    if (!it.empty() && e && !brk && now >= i0) { inj = tone_sum(it, ta - i0); double v[2] = {inj_d ? inj : 0, inj_d ? 0 : inj}; for (int l = 0; l < 3; ++l) d[l] += Plant::rot(v, a, P.perm[l]) / vb; }
    for (int l = 0; l < 3; ++l) { d[l] = std::clamp(d[l], 0., 1.); if (tclk > 0) { double n = std::floor(tclk * half + 1e-6); d[l] = std::floor(d[l] * n + .5) / n; }
      if (minp > 0) { if (d[l] * 2 * half < minp) d[l] = 0; if ((1 - d[l]) * 2 * half < minp) d[l] = 1; } duty[l] = d[l]; }
    if (e != en && !sto) for (int l = 0; l < 3; ++l) { if (!e) push(l, now, 0); else lev[l] = -1; }
    en = e; act = x; t_latch = now; if (was_en && !e && t_dis < 0) t_dis = now; was_en = was_en || e; };
  auto lagged = [&](const std::vector<double> &r, double now_v, double w, double lat, long k) { if (lat <= 20e-6) return now_v - w * lat; double u = (t - lat) / half; if (u < 0) return r[0]; long i = (long)u; if (i >= k) return now_v - w * lat; if (k - i >= RN - 1) die("latency beyond history"); double z = u - i; return r[i % RN] * (1 - z) + r[(i + 1) % RN] * z; };

  for (long k = 0; k < KT; ++k) {
    const double ta = k * half, tb = (k + 1) * half; t = ta; P.t = ta;
    ring[k % RN] = P.th; ringl[k % RN] = P.thl;
    for (auto &q : faults) { bool on = ta >= q.t - 1e-12 && ta < q.until;
      if (on && !q.on && !q.done && std::isfinite(q.ang)) { double d = wrap(P.elec(P.th) - q.ang); bool hit = std::fabs(d) < 1e-3 || (std::isfinite(q.prev) && d * q.prev <= 0 && std::fabs(d) < 1.5); q.prev = d; if (!hit) on = false; }
      if (on && !q.on && !q.done) { q.on = true; q.at = ta; q.thl = P.thl; q.th = P.th;
        if (q.type == "adc_stuck") stuck[q.ch] = q.v; else if (q.type == "adc_zero") stuck[q.ch] = b.csa_bias_v / b.adc_vref * full; else if (q.type == "gain_step") gstep[q.ch] = q.v; else if (q.type == "enc_freeze") e1.frozen = true;
        else if (q.type == "enc_jump") e1.jump += q.v; else if (q.type == "enc_drop") e1.drop = 1; else if (q.type == "lead_swap") std::swap(P.perm[1], P.perm[2]); else if (q.type == "open_phase") P.cut[q.ch] = true;
        else if (q.type == "bus_loss") P.bus.open = true; else if (q.type == "bus_refuse") P.bus.refuse = true; else if (q.type == "host_loss") host = false; else if (q.type == "hang") { hang = true; hang_t = ta; wdt = q.v; } else if (q.type == "ext_torque") P.ext += q.v;
        else if (q.type == "hang_full") { hang = true; hang_t = ta; wdt = 0; pend.clear(); bm_out z{}; z.enable = 1; double a = P.elec(P.th), v = q.v * .95 / std::sqrt(3.), p[3], lo = 9, hi = -9; for (int l = 0; l < 3; ++l) { double x[2] = {0, v}; p[l] = Plant::rot(x, a, P.perm[l]); lo = std::min(lo, p[l]); hi = std::max(hi, p[l]); } for (int l = 0; l < 3; ++l) z.duty[l] = std::min(b.max_duty, .5 + p[l] - .5 * (hi + lo)); apply(z, ta, k); }
        else if (q.type == "ext_off") request(0, ta + q.delay); else if (q.type == "supply_cut") request(1, ta + q.delay); else if (q.type == "ext_brake") request(2, ta + q.delay); else if (q.type == "sup_enc_freeze") e3.frozen = true; }
      else if (!on && q.on && !q.done) { q.on = false; q.done = true; if (q.type == "adc_stuck" || q.type == "adc_zero") stuck[q.ch] = -1; else if (q.type == "gain_step") gstep[q.ch] = 1; else if (q.type == "enc_freeze") e1.frozen = false;
        else if (q.type == "enc_jump") e1.jump -= q.v; else if (q.type == "enc_drop") e1.drop = 0; else if (q.type == "lead_swap") std::swap(P.perm[1], P.perm[2]); else if (q.type == "open_phase") P.cut[q.ch] = false; else if (q.type == "bus_loss") P.bus.open = false;
        else if (q.type == "bus_refuse") P.bus.refuse = false; else if (q.type == "host_loss") host = true; else if (q.type == "hang") hang = false; else if (q.type == "ext_torque") P.ext -= q.v; else if (q.type == "hang_full") hang = false; else if (q.type == "sup_enc_freeze") e3.frozen = false;
        else if (q.type == "ext_off") { sto = false; due[0] = 1e300; for (int &x : lev) x = -1; } }
      if (q.at >= 0) q.far = std::max(q.far, std::fabs(P.thl - q.thl)); }
    if (hang && wdt > 0 && ta - hang_t >= wdt && !dead_mcu) { dead_mcu = true; pend.clear(); bm_out z{}; apply(z, ta, k); }
    if (k % CH == 0 && k > 0) { // close the true record of the finished control interval
      double T = ta - tA; Quad d = P.tot; d.add(q0, -1); q0 = P.tot; double ref = cur.mode == BM_CURRENT ? cur.iq_a : 0; bm_tele te{}; if (api->telemetry && !dead_mcu) api->telemetry(&te);
      if (te.fault && !tele_f) { tele_f = te.fault; tele_t = ta; }
      double to = (P.tout_s - toA) / T; toA = P.tout_s;
      for (auto &x : wins) if (tA >= x.t0 - 1e-9 && ta <= x.t1 + 1e-9) { x.T += T; x.id += d.id; x.iq += d.iq; x.tq += d.T; x.i2 += d.i2; double q = d.iq / T; x.iq2 += q * q * T; x.lo = std::min(x.lo, q); x.hi = std::max(x.hi, q); x.to += to * T; x.ref += ref * T; x.pdc += d.pdc; x.tele += te.iq_a * T; ++x.n; }
      if (tf && tA >= tr0 - 1e-12) { double v[NC] = {tA, ref, d.id / T, d.iq / T, d.T / T, to, P.th, P.w, P.thl, P.wl, P.force, P.vt, t_latch, act.duty[0], act.duty[1], act.duty[2], double(en), te.iq_a, te.id_a, double(te.fault), vqc, inj_d ? 0 : inj, vdc, inj_d ? inj : 0, std::max({P.Tf[0], P.Tf[1], P.Tf[2]}), P.Tw, pkint};
        if (!rn_) for (int i = 0; i < NC; ++i) rec[i] = v[i]; else { for (int i = 1; i < 6; ++i) rec[i] += v[i]; rec[10] = std::max(rec[10], v[10]); rec[11] = std::max(rec[11], v[11]); rec[26] = std::max(rec[26], v[26]); }
        if (++rn_ == dec) { for (int i = 1; i < 6; ++i) rec[i] /= dec; std::fwrite(rec, sizeof(double), NC, tf); rn_ = 0; } }
      tA = ta; pkint = 0; }
    while (!pend.empty() && pend.front().first <= k) { apply(pend.front().second, ta, k); pend.pop_front(); }
    double edge[3]; int elev[3]; const bool first = !(k & 1);
    for (int l = 0; l < 3; ++l) { edge[l] = 1e300; elev[l] = 0; if (!en || sto) continue; int s = first ? duty[l] >= 1 : duty[l] > 0;
      if (s != lev[l]) { push(l, ta, s ? HI : LO); lev[l] = s; }
      if (duty[l] > 0 && duty[l] < 1) { edge[l] = first ? ta + (1 - duty[l]) * half : ta + duty[l] * half; elev[l] = first; } }
    while (true) {
      double tn = tb; for (int l = 0; l < 3; ++l) { tn = std::min(tn, edge[l]); if (!ge_q[l].empty()) tn = std::min(tn, ge_q[l].front().t); }
      const double th_ = ns * CH * half + b.sample_offset_s, tsub = ext ? th_ - (ext->n_samples - 1 - sk) * ext->spacing_s : th_; tn = std::min(tn, tsub);
      const double tstep = std::max(nst * CH * half, nst * CH * half + b.sample_offset_s); if (nst < ns) tn = std::min(tn, tstep);
      for (double z : due) tn = std::min(tn, z); const double tsup = sup ? sup_t0 + nsup / sup_hz : 1e300; tn = std::min(tn, tsup);
      tn = std::max(tn, t); if (tn > t) { P.t = t; P.advance(tn - t); t = tn; pkint = std::max({pkint, std::fabs(P.iph(0)), std::fabs(P.iph(1)), std::fabs(P.iph(2))}); }
      constexpr double E = 1e-15;
      if (tsup <= t + E) { ++nsup; bm_sup_obs so{}; so.t_s = t; double T = t - sup_last, vq = P.vt * (1 + sv[0]) + sv[1], iq_ = T > 0 ? (P.tot.qs - sup_qs) / T : 0; sup_qs = P.tot.qs; sup_last = t; iq_ = iq_ * (1 + sv[3]) + sv[4];
        so.vbus_v = sv[2] > 0 ? sv[2] * std::round(vq / sv[2]) : vq; so.supply_a = sv[5] > 0 ? sv[5] * std::round(iq_ / sv[5]) : iq_; so.enc_ok = e3.read(e3_out ? lagged(ringl, P.thl, P.wl, e3.lat, k) : lagged(ring, P.th, P.w, e3.lat, k), t, so.enc); so.enc_cpr = e3.cpr;
        if (beats != beat_seen) { beat_seen = beats; beat_t = t; } so.heartbeat = (uint32_t)beats; so.heartbeat_age_s = t - beat_t;
        if (so.enc_ok) { if (sup_have) sup_ang += std::remainder(double(so.enc) - double(sup_w), double(e3.cpr)) * TAU / e3.cpr; sup_w = so.enc; sup_have = true; }
        sup_h.push_back({t, sup_ang}); while (sup_h.size() > 2 && t - sup_h[1].first >= sup_win - 1e-12) sup_h.pop_front(); so.speed_rad_s = t - sup_h[0].first >= sup_win - 1e-12 ? (sup_ang - sup_h[0].second) / (t - sup_h[0].first) : 0;
        double sig[5] = {std::fabs(so.speed_rad_s), so.vbus_v, so.supply_a, so.heartbeat_age_s, double(!so.enc_ok)};
        for (auto &u : rules) { bool x = sig[u.sig] > u.hi || sig[u.sig] < u.lo; if (!x) { u.since = -1; continue; } if (u.since < 0) u.since = t; if (u.fired < 0 && t - u.since >= u.hold - 1e-12) { u.fired = t; request(u.act, t + u.delay); } }
        if (sapi) { bm_sup_out o2{}; if (sapi->step(&so, &o2) == 0) { if (o2.ext_off) request(0, t + o2.delay_s); if (o2.supply_cut) request(1, t + o2.delay_s); if (o2.ext_brake) request(2, t + o2.delay_s); } }
        continue; }
      if (due[0] <= t + E) { due[0] = 1e300; sto = true; if (done[0] < 0) done[0] = t; for (int l = 0; l < 3; ++l) { ge_q[l].clear(); edge[l] = 1e300; P.set_gate(l, OFF); } continue; }
      if (due[1] <= t + E) { due[1] = 1e300; done[1] = t; P.bus.open = true; if (local_c > 0 && !P.bus.stiff) { P.Wcut += .5 * (P.bus.c - local_c) * P.y[2] * P.y[2]; P.bus.c = local_c; P.hmax = std::min(P.hmax, .2 * std::sqrt(std::min(P.m.Ld, P.m.Lq) * local_c)); if (P.cl.r > 0) P.hmax = std::min(P.hmax, .25 * P.cl.r * local_c); } continue; }
      if (due[2] <= t + E) { due[2] = 1e300; done[2] = t; P.me.bk_on = true; continue; }
      if (tsub <= t + E) { double tb_ = (P.Tf[0] + P.Tf[1] + P.Tf[2]) / 3; if (b.adc_bits && P.Th < tb_) tb_ = P.Th; // amplifier sits at board (sink) temperature
        for (int l = 0; l < 3; ++l) sbuf[3 * sk + l] = (b.sense_mask >> l & 1) ? conv(l, P.ys[l] + P.kick[l], P.Th) : 0;
        if (ext && ++sk < ext->n_samples) continue;
        const int32_t *z = sbuf.data() + (ext ? 3 * (ext->n_samples - 1) : 0); for (int l = 0; l < 3; ++l) obs.adc_i[l] = z[l];
        sk = 0; obs.seq = (uint32_t)ns; double vb = (P.vt * (1 + vge) + voff) / b.vbus_scale / b.adc_vref * full + vnoise * rv.g(); obs.adc_vbus = (int32_t)std::clamp(std::floor(vb + .5), 0., full - 1.);
        obs.enc_ok = e1.read(lagged(ring, P.th, P.w, e1.lat, k), t, obs.enc); if (e2.on) obs.enc2_ok = e2.read(lagged(ringl, P.thl, P.wl, e2.lat, k), t, obs.enc2);
        if (aux) { double x = P.force; if (xbw > 0) { xf += (x - xf) * -std::expm1(-TAU * xbw * CH * half); x = xf; } static std::deque<double> dl; dl.push_back(x); size_t nd = (size_t)std::lround(xdel / (CH * half)); double y = dl.size() > nd ? dl[dl.size() - 1 - nd] : 0; while (dl.size() > nd + 1) dl.pop_front(); obs.aux = (int32_t)std::lround((y + xoff + xn * rx.g()) / xscale); obs.aux_ok = 1; }
        obs.temp_fet_c = std::max({P.Tf[0], P.Tf[1], P.Tf[2]}); obs.temp_motor_c = P.Tw;
        if (b.vphase_scale > 0) { obs.adc_v_ok = 1; for (int l = 0; l < 3; ++l) obs.adc_v[l] = (int32_t)std::clamp(std::floor(P.yv[P.perm[l]] / b.vphase_scale / b.adc_vref * full + pnoise * rp.g() + .5), 0., full - 1.); }
        ++ns; continue; }
      if (nst < ns && tstep <= t + E) { const long n = nst++;
        if (!hang && !dead_mcu) {
          bool send = false; if (host) { while (ci < cmds.size() && cmds[ci].t <= t + 1e-12) { cur = cmds[ci++].c; have = true; send = true; } if (host_hz > 0 && t >= next_host) { send = send || have; next_host = t + 1 / host_hz; } }
          bm_cmd cc = cur; if (have && !mt.empty() && t >= m0 && host) { if (mrate <= 0 || t >= next_mod) { send = true; next_mod = mrate > 0 ? t + 1 / mrate : 0; } *field(cc, mf) += tone_sum(mt, t - m0); }
          if (send) { if (api->command(&cc) != 0) ++cmd_rej; }
          if (ext) ext->samples((const int32_t(*)[3])sbuf.data(), ext->n_samples);
          bm_out x{}; int r = api->step(&obs, &x); if (r != 0) ++step_fail; last = x; ++beats;
          if (x.latch_halves < 0 || (x.latch_halves > 0 && x.latch_halves * half <= b.sample_offset_s)) die("latch_halves from controller");
          const long at = n * CH + (x.latch_halves > 0 ? x.latch_halves : LH); while (!pend.empty() && pend.back().first >= at) pend.pop_back(); pend.push_back({at, x}); }
        continue; }
      bool did = false;
      for (int l = 0; l < 3; ++l) { if (edge[l] <= t + E) { push(l, edge[l], elev[l] ? HI : LO); lev[l] = elev[l]; edge[l] = 1e300; did = true; }
        while (!ge_q[l].empty() && ge_q[l].front().t <= t + E) { P.set_gate(l, ge_q[l].front().g); ge_q[l].erase(ge_q[l].begin()); did = true; } }
      if (!did && t >= tb - E) break;
    }
    P.warm(half); vmax = std::max(vmax, P.vt); vmin = std::min(vmin, P.vt); wmax = std::max(wmax, std::fabs(P.wl)); if (P.force > 0 && tcontact < 0) tcontact = tb; fpeak = std::max(fpeak, P.force);
    if (!(std::fabs(P.y[0]) < 1e5 && std::fabs(P.y[1]) < 1e5 && std::fabs(P.w) < 1e6)) die("plant state diverged");
  }
  if (tf) std::fclose(tf);
  // Energy ledger. Electrical: bus terminal -> copper, semiconductors, shaft work, field.
  double ps = P.tot.ps[0] + P.tot.ps[1] + P.tot.ps[2], ke = P.kinetic(), scale = std::fabs(P.tot.pdc) + P.dcu + ps + std::fabs(P.Wem) + 1e-12;
  o.num("steps_control", nst); o.num("sim_s", KT * half); o.num("control_hz", 1 / (CH * half)); o.num("refused_init", rc != 0); o.num("step_errors", step_fail); o.num("nan_outputs", nan_out); o.num("duty_over_limit", over); o.num("commands_rejected", cmd_rej); o.str("options_refused", refused_opts);
  o.num("tele_fault", tele_f); o.num("tele_fault_t", tele_t < 0 ? NAN : tele_t); o.num("disabled_t", t_dis < 0 ? NAN : t_dis); { double g = t_dis < 0 ? done[0] : done[0] < 0 ? t_dis : std::min(t_dis, done[0]); o.num("gates_off_t", g < 0 ? NAN : g); } o.num("ext_off_t", done[0] < 0 ? NAN : done[0]); o.num("supply_cut_t", done[1] < 0 ? NAN : done[1]); o.num("brake_t", done[2] < 0 ? NAN : done[2]);
  o.num("model_limit", P.limited); o.num("hard_switchings", P.hard_on); o.num("soft_switchings", P.soft_on); o.num("enabled_end", en); o.num("vbus_max", vmax); o.num("vbus_min", vmin); o.num("i_peak_a", P.peak); o.num("force_peak_n", fpeak); o.num("contact_t", tcontact < 0 ? NAN : tcontact);
  o.num("speed_max_out", wmax); o.num("theta_end", P.th); o.num("theta_out_end", P.thl); o.num("speed_end", P.w); o.num("t_wind_c", P.Tw); o.num("t_fet_c", std::max({P.Tf[0], P.Tf[1], P.Tf[2]}));
  if (P.cl.r > 0) { o.key("clamp"); Out e; e.s.precision(10); e.s << '{'; e.num("energy_j", P.cl.E); e.num("on_s", P.cl.t_on); e.num("peak_w", P.cl.peak); e.num("count", P.cl.n); e.num("on_at_end", P.cl.conducting); e.s << '}'; o.s << e.s.str(); }
  if (sup) { o.key("supervisor"); o.s << "{\"evaluations\":" << nsup << ",\"rule_fired_t\":["; bool z = true; for (auto &u : rules) { o.s << (z ? "" : ","); z = false; if (u.fired < 0) o.s << "null"; else o.s << u.fired; } o.s << "]}"; }
  o.key("energy"); { Out e; e.s.precision(12); e.s << '{'; e.num("bridge_in_j", P.tot.pdc); e.num("source_j", P.tot.src); e.num("esr_j", P.tot.esr); e.num("copper_j", P.dcu); e.num("semi_j", ps); e.num("switch_j", P.Wsw); e.num("node_charge_j", P.Whard); e.num("clamp_j", P.tot.cl); e.num("shaft_j", P.Wem); e.num("stored_delta_j", P.field() + P.cap() + ke - e_init); e.num("friction_j", P.Wfr);
    e.num("elec_residual_rel", (P.tot.pdc - P.dcu - ps - P.Wem - P.field() - P.Whard - P.ecap[0] - P.ecap[1] - P.ecap[2]) / scale); e.num("bus_residual_j", P.bus.stiff ? 0 : P.tot.src - P.tot.pdc - P.tot.esr - P.tot.cl - P.Wcut - (P.cap() - .5 * c_bus0 * jm.num("vbus0", P.bus.vs) * jm.num("vbus0", P.bus.vs))); e.s << '}'; o.s << e.s.str(); }
  o.key("windows"); o.s << '['; bool fw = true; for (auto &x : wins) { Out e; e.s.precision(10); e.s << '{'; e.str("name", x.name); e.num("n", x.n); double T = x.T > 0 ? x.T : NAN, m = x.iq / T; e.num("iq", m); e.num("id", x.id / T); e.num("iq_ref", x.ref / T); e.num("torque", x.tq / T); e.num("tout", x.to / T); e.num("iq_rms_dev", std::sqrt(std::max(0., x.iq2 / T - m * m))); e.num("iq_min", x.n ? x.lo : NAN); e.num("iq_max", x.n ? x.hi : NAN); e.num("i2", x.i2 / T); e.num("p_bridge", x.pdc / T); e.num("tele_iq", x.tele / T); e.s << '}'; o.s << (fw ? "" : ",") << e.s.str(); fw = false; } o.s << ']';
  o.key("faults"); o.s << '['; fw = true; for (auto &x : faults) { Out e; e.s.precision(10); e.s << '{'; e.str("type", x.type); e.num("at", x.at < 0 ? NAN : x.at); e.num("travel_out_rad", x.at < 0 ? NAN : x.far); e.num("travel_end_rad", x.at < 0 ? NAN : P.thl - x.thl); e.s << '}'; o.s << (fw ? "" : ",") << e.s.str(); fw = false; } o.s << ']';
  o.num("solver_steps", P.steps); o.num("zero_crossings", P.crossings); if (tf) o.str("trace_cols", COLS); o.num("wall_s", std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count()); o.s << "}\n";
  if (outpath.empty()) std::cout << o.s.str(); else { std::ofstream w(outpath); w << o.s.str(); if (!w) die("write summary"); }
  return 0;
}
int main(int argc, char **argv) {
  std::string cs, out; for (int i = 1; i < argc; ++i) { if (!std::strcmp(argv[i], "--out") && i + 1 < argc) out = argv[++i]; else cs = argv[i]; }
  if (cs.empty()) { std::cerr << "usage: bm_run case.json [--out summary.json]\n"; return 2; }
  try { return run(cs, out); } catch (const std::exception &e) { std::cerr << "bm_run: " << e.what() << '\n'; return 1; }
}
