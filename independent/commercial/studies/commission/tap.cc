// SPDX-License-Identifier: Apache-2.0
// The real moteus control code plus the ONLY door the identifier has to it:
// a 1 kHz host that plays a list of commands and logs drive telemetry.
//
// This file sees bm_obs, bm_tele-level status and nothing else, so it cannot
// leak plant truth. It also REPLACES the commissioning values the bench would
// hand over (bm_config is made from the true motor) by blank ones.
//
// Extra vendor modes used, all reachable on the real product: kVoltageFoc,
// kVoltageDq, kMeasureInductance, kBrake. The encoder sweep repeats the state
// machine of fw/board_debug.cc:253-390 (REIMPLEMENTATION, 1 ms steps).
#define bm_get_api bm_get_untapped_api
#include "../../adapters/moteus/adapter.cc"
#undef bm_get_api

namespace {
constexpr int NC = 20;             // columns, see client.py COLS
struct Row { double mode, pos, vel, kp, kd, tau, maxt, x; };
struct Host {
  std::vector<double> h; std::vector<Row> rows; std::vector<double> log; double next = 0, t = 0; long k = 0; bool begun = false, over = false;
  int abort = 0, tail = 0; double vd = 0, vq = 0; long nlog = 0;
  // encoder sweep
  int phase = 0; uint16_t cp = 0; int old = -1; long delta = 0; int count = 0;
  std::string out;
} H;
bool commission_over = false;

void load() { H = Host(); commission_over = false; const char *p = getenv("COMMISSION_PROG"), *l = getenv("COMMISSION_LOG"); if (!p || !l) return; H.out = l;
  FILE *f = fopen(p, "rb"); if (!f) return; double head[12]; if (fread(head, 8, 12, f) != 12) { fclose(f); return; } H.h.assign(head, head + 12);
  H.rows.resize((size_t)head[0]); if (fread(H.rows.data(), sizeof(Row), H.rows.size(), f) != H.rows.size()) H.rows.clear(); fclose(f); }
void finish() { if (H.over) return; H.over = commission_over = true; FILE *f = fopen(H.out.c_str(), "wb"); if (!f) return; double a = H.abort; fwrite(&a, 8, 1, f); fwrite(H.log.data(), 8, H.log.size(), f); fclose(f); }

void sweep(BldcServoCommandData &d, double volts, double speed) {     // board_debug.cc DoCalibration
  const auto &mp = dev->servo->motor_position(); const auto &src = mp.sources[0]; const uint64_t cpr = dev->servo->motor_position_config()->sources[0].cpr;
  const uint16_t raw = (uint16_t)std::min<uint64_t>(65535, ((uint64_t)(uint32_t)src.compensated_value * 65536ull) / cpr);
  if (H.old >= 0) H.delta += (int16_t)(raw - (uint16_t)H.old);
  H.old = raw; ++H.count; if (std::abs(H.delta) > 65536) { ++H.phase; H.delta = 0; }
  const int step = (int)(speed * 65536. / 1000.); if (H.phase == 1 || H.phase == 2) H.cp += (H.phase == 1 ? 1 : -1) * step;
  d.mode = kVoltageFoc; d.theta = H.cp / 65536.f * 2.f * kPi; d.voltage = volts; }

void host(const bm_obs *o) {
  if (H.rows.empty() || H.over) return;
  const auto &s = dev->servo->status(); auto &im = dev->impl();
  if (!H.begun) { H.begun = true; dev->servo->SetOutputPosition(H.h[1] / kTau); }
  if (H.k % 10 == 0) { H.vd = im.control_.d_V; H.vq = im.control_.q_V; }      // diagnostic channel servo_control, taken at 100 Hz only
  const long i = H.k; const bool last = i >= (long)H.rows.size(); const Row r = last ? H.rows.back() : H.rows[i];
  const double pos = s.position * kTau, vel = s.velocity * kTau;
  const bool sw = r.mode == 100;
  double row[NC] = {H.t, (double)s.mode, s.mode == kFault ? (double)s.fault : 0., pos, vel, s.torque_Nm, s.q_A, s.d_A, H.vq, H.vd, o->enc / (double)cfg.enc_cpr,
    o->enc2_ok ? o->enc2 / 65536. : -1., o->aux_ok ? (double)o->aux : NAN, s.filt_fet_temp_C, s.filt_bus_V, s.meas_ind_integrator, s.cur1_A, s.cur2_A, s.cur3_A,
    sw ? H.phase * 65536. + H.cp : 0.};
  H.log.insert(H.log.end(), row, row + NC);
  BldcServoCommandData d; d.timeout_s = kNan;
  if (H.abort) { d.mode = kBrake; dev->servo->Command(d); if (++H.tail > 30) finish(); H.t += 1e-3; return; }
  const bool watch = i > 5 && !sw;                 // host-side limits, judged on telemetry only
  if (s.mode == kFault) H.abort = 1;
  else if (watch && (pos < H.h[2] || pos > H.h[3])) H.abort = 2;
  else if (watch && (r.mode == 4) && s.mode == kPosition && std::fabs(pos - r.pos) > H.h[4]) H.abort = 3;
  else if (watch && std::fabs(vel) > H.h[5]) H.abort = 4;
  if (last && !sw) { finish(); return; }
  switch ((int)r.mode) {
    case 0: d.mode = kStopped; break;
    case 1: d.mode = kCurrent; d.i_d_A = r.x; d.i_q_A = r.tau; break;
    case 2: d.mode = kPosition; d.position = kNan; d.velocity = 0; d.kp_scale = d.kd_scale = d.ilimit_scale = 0; d.feedforward_Nm = r.tau; d.max_torque_Nm = r.maxt; d.accel_limit = d.velocity_limit = -1.f; break;
    case 4: d.mode = kPosition; d.position = r.pos / kTau; d.velocity = r.vel / kTau; d.feedforward_Nm = r.tau; d.max_torque_Nm = r.maxt; d.kp_scale = r.kp * kTau / kp_rev; d.kd_scale = r.kd * kTau / kd_rev; d.ilimit_scale = r.x; d.accel_limit = d.velocity_limit = -1.f; break;
    case 7: d.mode = kVoltageFoc; d.theta = r.pos; d.voltage = r.tau; d.theta_rate = r.vel; break;
    case 8: d.mode = kVoltageDq; d.d_V = r.x; d.q_V = r.tau; break;
    case 14: d.mode = kMeasureInductance; d.d_V = r.tau; d.meas_ind_period = (int8_t)r.pos; d.fixed_voltage_override = r.x; break;
    case 100: if (H.phase == 0) H.phase = 1; sweep(d, r.tau, r.vel); if (H.phase == 3) { H.phase = 4; d.mode = kStopped; finish(); } else if (H.count > r.x * 1000) { H.abort = 5; } break;
    default: d.mode = kStopped; }
  dev->servo->Command(d); if (!(sw && last)) ++H.k; H.t += 1e-3;
}
int t_init(const bm_board *b, const bm_config *c) {
  load(); H.next = .02; bm_config z = *c;     // the host starts 20 ms after power-up                        // blank everything the bench knows from truth
  z.pole_pairs = 1; z.r_ohm = .1; z.l_h = 30e-6; z.kt_nm_a = .0273; z.flux_wb = .0273 / 1.5; z.enc_sign = 1; z.enc_elec_offset_rad = 0; z.phase_swap = 1; z.current_bw_hz = 200; z.watchdog_s = 0; z.vbus_nominal = 24;
  for (double &x : z.adc_offset_code) x = 0;
  return init(b, &z); }
int t_command(const bm_cmd *) { return 0; }        // the bench's own host is ignored
int t_step(const bm_obs *o, bm_out *u) { if (have_cfg && t_s >= H.next) { H.next += 1e-3; host(o); } return step(o, u); }
const bm_api tapi = {BM_ABI, "moteus+tap", "vendor-code-executed", "dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5", "Apache-2.0", board, t_init, t_command, t_step, telemetry, set_option};
}
extern "C" __attribute__((visibility("default"))) const bm_api *bm_get_api(void) { return &tapi; }
extern "C" __attribute__((visibility("default"))) int bm_tap_over(void) { return commission_over; }
