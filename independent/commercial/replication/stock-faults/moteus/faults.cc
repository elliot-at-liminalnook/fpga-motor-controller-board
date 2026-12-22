// Runs the unmodified moteus controller headers against moteus's own motor
// model (fw/test/simulation_fixture.h) and injects faults.
// Vendor code Apache-2.0. Only Step() below is ours: it is the vendor's
// StepSimulation() with the sensor values replaced on the way in.
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include "fw/test/simulation_fixture.h"
#include "mjlib/base/assert.h"
namespace moteus { volatile uint8_t g_measured_hw_family = 0; volatile uint8_t g_measured_hw_rev = 8; }
using namespace moteus; using namespace moteus::test;

static int fails = 0;
static void Check(const char* name, double got, double want, double tol) {
  const bool ok = std::abs(got - want) <= tol;
  if (!ok) { fails++; }
  printf("%s %-58s got %10.4f  hand %10.4f  tol %g\n", ok ? "ok  " : "FAIL", name, got, want, tol);
}
static void Note(const char* name, double v, const char* unit) { printf("     %-58s %10.4f %s\n", name, v, unit); }
static constexpr int kCpr = 16384;

struct Rig : SimulationContext {
  // Fault switches.
  bool freeze = false;          // value stops changing but every read "succeeds"
  bool dead_line = false;       // reads return all zeros and "succeed"
  bool silent = false;          // no new reading arrives (checksum/UART type sensors)
  int slip_counts = 0;          // encoder magnet slips on the shaft
  float gain_a = 1.0f;          // phase A current channel gain
  bool lock_rotor = false;
  bool dual = false;            // second encoder on aux2 used for output
  uint32_t held = 0;
  float peak_a = 0.0f;
  bool same_pwm = false;        // last cycle wrote no new PWM although bridge still on

  uint32_t Counts() const {
    float r = motor_sim_.position_rev(); r -= std::floor(r);
    return (static_cast<uint32_t>(r * kCpr) + slip_counts) % kCpr;
  }
  void Freeze() { held = Counts(); freeze = true; }
  void Step(BldcServoCommandData* cmd) {
    const auto prior_pwm = last_pwm; const bool prior_hiz = hiz_pending_;
    const float dt = rate_config_.period_s;
    const int count0 = pwm_control_count;
    const uint32_t v = dead_line ? 0u : freeze ? held : Counts();
    if (!silent) { aux1_status_.spi.value = v; aux1_status_.spi.nonce++; }
    if (dual) {
      aux2_status_.spi.active = true;
      const int save = slip_counts; slip_counts = 0;
      aux2_status_.spi.value = Counts(); slip_counts = save;
      aux2_status_.spi.nonce++;
    }
    motor_position_.ISR_Update();
    status_.velocity_filt = position_.velocity;
    if (bus_resistance_ohm_ > 0.0f) {       // same bus model as the vendor fixture
      const auto c = motor_sim_.phase_currents();
      const float i = prior_hiz ? 0.0f : prior_pwm.a * c.a + prior_pwm.b * c.b + prior_pwm.c * c.c;
      float src = (bus_source_voltage_ - bus_voltage_) / bus_resistance_ohm_;
      if (diode && src < 0.0f) { src = 0.0f; }   // supply cannot absorb power
      bus_voltage_ += (src - i) * dt / bus_capacitance_F_;
      status_.bus_V = bus_voltage_;
    }
    const auto c = motor_sim_.phase_currents();
    peak_a = std::max({peak_a, std::abs(c.a), std::abs(c.b), std::abs(c.c)});
    status_.cur1_A = c.a * gain_a; status_.cur2_A = c.b; status_.cur3_A = c.c;
    const SinCos sc = ISR_CalculateDerivedQuantities(c.a * gain_a, c.b, c.c, cmd->synthetic_theta);
    ISR_DoControl(sc, cmd);
    status_.position = position_.position; status_.velocity = position_.velocity;
    same_pwm = !hiz_pending_ && pwm_control_count == count0;
    if (prior_hiz) { motor_sim_.StepHiz(dt, external_torque_); } else { Plant(prior_pwm, dt); }
    if (lock_rotor) { Lock(); }
  }
  // Processor hang: the timer keeps repeating the last duty, no firmware runs.
  void Hang() {
    if (hiz_pending_) { motor_sim_.StepHiz(rate_config_.period_s, external_torque_); }
    else { Plant(last_pwm, rate_config_.period_s); }
    const auto c = motor_sim_.phase_currents();
    peak_a = std::max({peak_a, std::abs(c.a), std::abs(c.b), std::abs(c.c)});
  }
  float Kp() const { return pid_d_config_.kp; }
  float Ki() const { return pid_q_config_.ki; }
  bool diode = false;
  double lock_e = 0.0;
  void Lock() {
    auto& s = motor_sim_.state();
    s.omega_mechanical = 0.0; s.theta_electrical = lock_e;
    s.theta_mechanical = lock_e / motor_sim_.params().pole_pairs;
  }
  void Plant(const Vec3& p, float dt) {
    const float a = p.a * bus_voltage_, b = p.b * bus_voltage_, c = p.c * bus_voltage_, n = (a + b + c) / 3.0f;
    motor_sim_.Step(dt, a - n, b - n, c - n, external_torque_);
  }
  float Speed() const { return motor_sim_.velocity_rev_s(); }
  // Real firmware copies the command timeout into status (bldc_servo.cc:896-900).
  void Send(BldcServoCommandData* cmd) { Command(cmd); status_.timeout_s = cmd->timeout_s; }
};
static int Run(Rig& r, BldcServoCommandData* c, double s) {
  const int n = static_cast<int>(s * 30000 + 0.5); for (int i = 0; i < n; i++) { r.Step(c); } return n;
}
// Cycles until pred, or -1.
static int Until(Rig& r, BldcServoCommandData* c, double s, const std::function<bool()>& pred) {
  const int n = static_cast<int>(s * 30000 + 0.5);
  for (int i = 1; i <= n; i++) { r.Step(c); if (pred()) { return i; } } return -1;
}
static BldcServoCommandData Pos(float v, float tmax = 0.5f) {
  auto c = MakePositionCommand(kNaN, v, tmax); c.timeout_s = kNaN; return c;
}

static void Defaults() {
  puts("== defaults read from the running vendor code");
  BldcServoConfig c;
  Check("default_timeout_s", c.default_timeout_s, 0.1, 1e-6);
  Check("timeout_mode (12 = zero velocity)", c.timeout_mode, 12, 0);
  Check("fault_position_error off (NaN)", std::isnan(c.fault_position_error), 1, 0);
  Check("fault_velocity_error off (NaN)", std::isnan(c.fault_velocity_error), 1, 0);
  Check("max_regen_power_W off (NaN)", std::isnan(c.max_regen_power_W), 1, 0);
  Check("cooldown_cycles", c.cooldown_cycles, 256, 0); Check("cooldown_brake", c.cooldown_brake, 64, 0);
}

static void HostSilence() {
  puts("== host goes silent (default 0.1 s timeout loaded once, then no commands for 1 s)");
  struct M { const char* n; BldcServoMode m; bool times_out; };
  const M ms[] = {{"pwm", kPwm, 0}, {"voltage", kVoltage, 0}, {"voltage_foc", kVoltageFoc, 0},
    {"voltage_dq", kVoltageDq, 0}, {"current", kCurrent, 0}, {"position", kPosition, 1},
    {"zero_velocity", kZeroVelocity, 0}, {"stay_within", kStayWithinBounds, 1},
    {"measure_inductance", kMeasureInductance, 0}, {"brake", kBrake, 0}};
  for (const auto& m : ms) {
    Rig r; r.Reset(); BldcServoCommandData c; c.mode = m.m; c.timeout_s = 0.0f; // 0 = use default
    c.pwm = Vec3{0.52f, 0.5f, 0.5f}; c.phase_v = Vec3{0.2f, 0.0f, 0.0f}; c.voltage = 0.2f; c.q_V = 1.0f; c.d_V = m.m == kMeasureInductance ? 0.2f : 0.0f;
    c.i_q_A = 0.5f; c.velocity = 2.0f; c.position = kNaN; c.max_torque_Nm = 0.3f;
    c.bounds_min = kNaN; c.bounds_max = kNaN;
    r.Send(&c);
    const int n = Until(r, &c, 1.0, [&] { return r.status_.mode != m.m; });
    std::string s = std::string(m.n) + ": cycles to leave mode (-1 = never)";
    Check(s.c_str(), n, m.times_out ? 3000 : -1, m.times_out ? 2 : 0);
    if (m.times_out) { Check("   new mode is position_timeout (11)", r.status_.mode, kPositionTimeout, 0); }
    if (m.m == kCurrent || m.m == kVoltageDq) { Note("   free motor speed 1 s after last command", r.Speed(), "rev/s"); }
  }
  for (float kd : {1.0f, 0.0f}) {
    Rig r; r.Reset(); auto c = Pos(10.0f); c.kd_scale = kd; if (kd == 0) { c.kp_scale = 0; c.feedforward_Nm = 0.02f; c.velocity = 0; } r.Send(&c); Run(r, &c, 0.5);
    r.status_.timeout_s = 0.1f; Run(r, &c, 0.1); const float v0 = r.Speed(); Run(r, &c, 0.5);
    printf("     timeout reached at %.2f rev/s with last kd_scale %.0f; 0.5 s later %.3f rev/s, mode %d\n", v0, kd, r.Speed(), r.status_.mode);
    if (kd == 1.0f) { Check("   zero-velocity fallback stops the free rotor", r.Speed(), 0, 0.05); }
    else { // coast against model damping only: tau = J/B
      Check("   last kd_scale=0: only friction slows it", r.Speed() / v0, std::exp(-0.5 * 3e-5 / 5.6e-5), 0.02); }
  }
}

static void Frozen() {
  puts("== encoder value freezes, each read still 'succeeds'");
  { Rig r; r.Reset(); auto c = Pos(5.0f); r.Send(&c); Run(r, &c, 0.5); Check("moving 5 rev/s before the fault", r.Speed(), 5, 0.1);
    r.Freeze(); const int n = Until(r, &c, 2.0, [&] { return r.status_.mode != kPosition; });
    Check("default, position mode: cycles to any fault in 2 s", n, -1, 0);
    Note("   true speed", r.Speed(), "rev/s"); Note("   commanded q current still flowing", r.status_.q_A, "A"); Note("   reported speed", r.status_.velocity, "rev/s"); }
  { Rig r; r.Reset(); r.config_.fault_position_error = 0.1f; auto c = Pos(5.0f); r.Send(&c); Run(r, &c, 0.5);
    r.Freeze(); const int n = Until(r, &c, 2.0, [&] { return r.status_.mode == kFault; });
    Check("fault_position_error 0.1 rev: ms to fault = 0.1/5", n / 30.0, 20.0, 1.5); Check("   fault code", int(r.status_.fault), 49, 0); }
  { Rig r; r.Reset(); r.config_.fault_velocity_error = 2.0f; auto c = Pos(5.0f); r.Send(&c); Run(r, &c, 0.5);
    r.Freeze(); const int n = Until(r, &c, 2.0, [&] { return r.status_.mode == kFault; });
    Note("fault_velocity_error 2 rev/s: ms to fault", n / 30.0, "ms"); Check("   fault code", int(r.status_.fault), 50, 0); }
  { Rig r; r.Reset(); r.config_.fault_position_error = 0.1f; r.config_.fault_velocity_error = 2.0f;
    auto c = MakeCurrentCommand(0, 2.0f); r.external_torque_ = -0.04f; r.Send(&c); Run(r, &c, 0.2);
    r.Freeze(); const int n = Until(r, &c, 2.0, [&] { return r.status_.mode != kCurrent; });
    Check("current mode, both checks ON: cycles to fault in 2 s", n, -1, 0); Note("   q current still flowing", r.status_.q_A, "A"); }
  { Rig r; r.Reset(); r.config_.fault_position_error = 0.05f; r.config_.fault_velocity_error = 1.0f; auto c = Pos(0.0f); r.Send(&c); Run(r, &c, 0.3);
    const float p0 = r.motor_sim_.position_rev(); r.Freeze(); r.external_torque_ = 0.05f;
    const int n = Until(r, &c, 1.0, [&] { return r.status_.mode != kPosition; });
    Check("at rest then pushed 0.05 Nm, both checks ON: cycles to fault", n, -1, 0);
    Note("   true shaft movement", r.motor_sim_.position_rev() - p0, "rev"); Note("   firmware's reported movement", r.status_.position - p0, "rev"); }
}

static void Slip() {
  puts("== encoder slips half an electrical turn (1170 of 16384 counts at 7 pole pairs)");
  const int half = kCpr / 14;
  for (int moving = 0; moving < 2; moving++) for (int guard = 0; guard < 2; guard++) {
    Rig r; r.Reset(); if (guard) { r.config_.fault_position_error = 0.1f; r.config_.fault_velocity_error = 2.0f; }
    auto c = Pos(moving ? 5.0f : 0.0f); r.Send(&c); Run(r, &c, 0.5);
    r.slip_counts = half; float vmax = 0; int n = -1;
    for (int i = 1; i <= 30000; i++) { r.Step(&c); vmax = std::max(vmax, std::abs(r.Speed())); if (r.status_.mode == kFault && n < 0) { n = i; } }
    printf("     %s, checks %s: fault after %.2f ms (code %d), peak true speed %.1f rev/s, speed at 1 s %.1f, mode %d\n",
      moving ? "moving 5 rev/s" : "at rest", guard ? "ON (0.1 rev, 2 rev/s)" : "off (default)", n < 0 ? -1.0 : n / 30.0, int(r.status_.fault), vmax, r.Speed(), r.status_.mode);
    if (!guard) { Check("   default: no fault in 1 s", n, -1, 0); } else { Check("   checks on: faulted", n > 0, 1, 0); }
  }
  for (int which = 0; which < 2; which++) { Rig r; r.Reset(); if (which) { r.config_.fault_velocity_error = 2.0f; } else { r.config_.fault_position_error = 0.1f; }
    auto c = Pos(0.0f); r.Send(&c); Run(r, &c, 0.5); const float p0 = r.motor_sim_.position_rev(); r.slip_counts = half; float vm = 0; int n = -1; float moved = 0;
    for (int i = 1; i <= 30000; i++) { r.Step(&c); vm = std::max(vm, std::abs(r.Speed())); if (n < 0) { moved = r.motor_sim_.position_rev() - p0; if (r.status_.mode == kFault) { n = i; } } }
    printf("     at rest, only %s: fault after %.2f ms, true movement by then %.3f rev, peak speed %.1f rev/s\n", which ? "velocity check 2 rev/s" : "position check 0.1 rev", n / 30.0, moved, vm); Check("   faulted", n > 0, 1, 0); }
  { Rig r; r.Reset(); auto c = MakeCurrentCommand(0, 2.0f); r.lock_rotor = true; r.lock_e = 1.0; r.Lock(); r.Send(&c); Run(r, &c, 0.1);
    const double t0 = r.motor_sim_.state().i_q; r.slip_counts = half; Run(r, &c, 0.1);
    Check("current mode: true q current sign after slip (ratio)", r.motor_sim_.state().i_q / t0, -1.0, 0.03); Check("   mode still current", r.status_.mode, kCurrent, 0); }
}

static void Dead() {
  puts("== encoder line dies");
  { Rig r; r.Reset(); auto c = Pos(5.0f); r.Send(&c); Run(r, &c, 0.5); r.dead_line = true;
    const int n = Until(r, &c, 2.0, [&] { return r.status_.mode != kPosition; });
    Check("plain SPI sensor reading all zeros: cycles to fault in 2 s", n, -1, 0); Note("   q current", r.status_.q_A, "A"); }
  for (auto m : {kPosition, kCurrent}) {
    Rig r; r.Reset(); auto c = m == kPosition ? Pos(5.0f) : MakeCurrentCommand(0, 2.0f); if (m == kCurrent) { r.external_torque_ = -0.05f; }
    r.Send(&c); Run(r, &c, 0.3); r.silent = true; const float v0 = r.Speed();
    const int n = Until(r, &c, 2.0, [&] { return r.status_.mode == kFault; });
    printf("     checksum-type sensor stops, mode %d, speed at loss %.2f rev/s, at fault %.2f\n", m, v0, r.Speed());
    Check("   ms to fault = 200 ms source timeout", n / 30.0, 200.0, 0.2); Note("   fault code", int(r.status_.fault), "");
    // How long does the bridge keep repeating the last duty before going Hi-Z?
    int stuck = 0; const auto p0 = r.last_pwm; bool changed = false;
    for (int i = 0; i < 1000 && !r.hiz_pending_; i++) { r.Step(&c); if (!r.hiz_pending_) { stuck++; } if (!r.hiz_pending_ && (r.last_pwm.a != p0.a || r.last_pwm.b != p0.b)) { changed = true; } }
    Check("   cycles after fault with bridge still on", stuck, 192, 2); Check("   duty rewritten in that time", changed, 0, 0);
    Note("   = ms at 30 kHz", stuck / 30.0, "ms"); Note("   duty left on the bridge, max-min", std::max({p0.a, p0.b, p0.c}) - std::min({p0.a, p0.b, p0.c}), "");
  }
  { // reference: a fault with a good angle regulates current to zero instead
    Rig r; r.Reset(); auto c = Pos(5.0f); r.external_torque_ = -0.1f; r.Send(&c); Run(r, &c, 0.3); r.fault_state = true; int w = 0, on = 0; r.Step(&c);
    for (int i = 0; i < 1000 && !r.hiz_pending_; i++) { const int k = r.pwm_control_count; r.Step(&c); if (!r.hiz_pending_) { on++; w += r.pwm_control_count > k; } }
    Check("driver fault, good angle: cycles actively driven to 0 A", w, 192, 2); Check("   all of them rewrote the duty", on - w, 0, 0); }
  for (auto m : {kPosition, kCurrent}) { // separate commutation and output encoders
    Rig r; r.dual = true; auto* mc = r.motor_position_.config();
    mc->sources[1] = mc->sources[0]; mc->sources[1].aux_number = 2; mc->sources[1].reference = MotorPosition::SourceConfig::kOutput; mc->output.source = 1; mc->commutation_source = 0;
    r.aux2_status_.spi.active = true; r.ReconfigureMotorPosition(); r.Reset();
    auto c = m == kPosition ? Pos(5.0f) : MakeCurrentCommand(0, 2.0f); if (m == kCurrent) { r.external_torque_ = -0.05f; }
    r.Send(&c); Run(r, &c, 0.5); const float v0 = r.Speed(); r.silent = true;
    const int n = Until(r, &c, 2.0, [&] { return r.status_.mode == kFault; });
    printf("     two encoders, commutation one stops, mode %d: before %.2f rev/s, after 2 s %.2f, q reported %.2f A\n", m, v0, r.Speed(), r.status_.q_A);
    Check("   commutation source marked inactive", r.position_.sources[0].active_theta, 0, 0);
    Check("   yet theta_valid stays true", r.position_.theta_valid, 1, 0); Check("   cycles to fault in 2 s", n, -1, 0);
  }
}

static void Currents() {
  puts("== phase A current channel wrong; locked rotor, current mode, 5 A along phase A (theta = -90 deg)");
  for (float g : {1.0f, 0.5f, 0.0f}) {
    Rig r; r.Reset(); r.lock_rotor = true; r.lock_e = 1.5 * M_PI; r.Lock(); r.gain_a = g;
    auto c = MakeCurrentCommand(0, 5.0f); r.Send(&c); Run(r, &c, 0.2);
    const auto i = r.motor_sim_.phase_currents(); const double al = (2.0 / 3.0) * (i.a - 0.5 * i.b - 0.5 * i.c), be = (i.b - i.c) / std::sqrt(3.0);
    const double want = 5.0 / ((2.0 * g + 1.0) / 3.0); // alpha seen = (2g+1)/3 of true
    printf("     channel gain %.1f: reported q %.3f A, sum of the three readings %.2f A\n", g, r.status_.q_A, r.status_.cur1_A + r.status_.cur2_A + r.status_.cur3_A);
    Check("   true current vector", std::hypot(al, be), want, 0.15); Check("   mode still current, no fault", r.status_.mode, kCurrent, 0);
  }
  for (float g : {0.5f, 0.0f}) { Rig r; r.Reset(); auto c = Pos(5.0f); r.external_torque_ = -0.1f; r.Send(&c); Run(r, &c, 0.3); r.gain_a = g; r.peak_a = 0;
    const int n = Until(r, &c, 1.0, [&] { return r.status_.mode != kPosition; }); printf("     moving 5 rev/s under 0.1 Nm, gain %.1f: true peak phase current %.1f A, speed %.2f rev/s\n", g, r.peak_a, r.Speed()); Check("   cycles to fault in 1 s", n, -1, 0); }
}

static void Hang() {
  puts("== processor hangs with timers still running (no watchdog in moteus): last duty repeats");
  for (float v : {2.0f, 10.0f}) {
    Rig r; r.Reset(); auto c = Pos(v); r.external_torque_ = -0.1f; r.Send(&c); Run(r, &c, 0.5); r.peak_a = 0;
    const auto p = r.last_pwm; const float a = p.a * 24, b = p.b * 24, d = p.c * 24, n = (a + b + d) / 3; const double V = std::sqrt((2.0 / 3.0) * ((a - n) * (a - n) + (b - n) * (b - n) + (d - n) * (d - n)));
    double t10 = 0; for (int i = 1; i <= 30000; i++) { r.Hang(); if (i == 528) { t10 = r.peak_a; } }
    printf("     from %.0f rev/s, 0.1 Nm load: peak phase current in first 17.6 ms %.1f A, in 1 s %.1f A, speed after 1 s %.2f rev/s\n", v, t10, r.peak_a, r.Speed());
    const auto& s = r.motor_sim_.state(); Check("   final current vector = V/R", std::hypot(s.i_d, s.i_q), V / 0.047, 0.03 * V / 0.047);
  }
}

static void Bus() {
  puts("== bus voltage rises");
  { // After any fault the firmware "drives to zero current" for 192 cycles, but
    // ISR_ClearPid empties the current loop's integrator every cycle, so only the
    // proportional gain opposes the motor's own voltage: I = E / (R + kp).
    Rig r; r.Reset(); auto c = Pos(29.0f); r.Send(&c); Run(r, &c, 1.0); r.fault_state = true; Run(r, &c, 0.004);
    const auto& s = r.motor_sim_.state(); const auto& p = r.motor_sim_.params();
    const double w = s.omega_mechanical * p.pole_pairs, kp = r.Kp(), z = p.R + kp; // one-axis part, plus coupling w*L
    Note("current loop kp", kp, "ohm"); Note("speed 4 ms after the fault", r.Speed(), "rev/s");
    Check("4 ms after a fault: braking current, not zero", std::hypot(s.i_d, s.i_q), w * p.lambda_m / std::hypot(z, w * p.L), 0.1 * w * p.lambda_m / z);
    Check("   integrator holds one cycle only: ki*I_q/30000", std::abs(r.status_.pid_q.integral), r.Ki() * std::abs(s.i_q) / 30000, 0.005); }
  { Rig r; r.Reset(); auto c = Pos(5.0f); r.Send(&c); Run(r, &c, 0.3); r.SetBusVoltage(r.config_.max_voltage + 0.1f);
    const int n = Until(r, &c, 0.1, [&] { return r.status_.mode == kFault; }); Note("max_voltage in this build (family 0)", r.config_.max_voltage, "V");
    Check("cycles over max_voltage to fault", n, 1, 0); Check("   fault code", int(r.status_.fault), 34, 0); }
  for (auto m : {kPosition, kCurrent}) { Rig r; r.Reset(); r.flux_brake_min_voltage_ = r.config_.max_voltage - r.config_.flux_brake_margin_voltage; r.lock_rotor = true; r.lock_e = 0.5; r.Lock();
    auto c = m == kPosition ? Pos(0.0f) : MakeCurrentCommand(0, 0.0f); r.Send(&c); r.SetBusVoltage(r.flux_brake_min_voltage_ + 0.2f); Run(r, &c, 0.1);
    Check(m == kPosition ? "position mode: flux-brake |d current| 0.2 V over = 0.2/0.025" : "current mode: flux-brake |d current|", std::abs(r.motor_sim_.state().i_d), m == kPosition ? 8.0 : 0.0, 0.3); }
  for (int brake = 0; brake < 2; brake++) { Rig r; r.Reset(); r.SetBusModel(24, 0.05f, 500e-6f); r.diode = true;
    r.config_.max_voltage = 30.0f; r.flux_brake_min_voltage_ = brake ? 27.0f : 100.0f;
    auto c = Pos(40.0f, 0.5f); r.Send(&c); Run(r, &c, 0.6); const float v0 = r.Speed(); auto s = Pos(0.0f, 0.5f); r.Send(&s); float pk = 0; int n = -1;
    for (int i = 1; i <= 15000; i++) { r.Step(&s); pk = std::max(pk, r.bus_voltage_); if (r.status_.mode == kFault && n < 0) { n = i; } }
    printf("     hard stop from %.1f rev/s on 500 uF, supply cannot absorb, limit 30 V, flux braking %s: peak bus %.1f V, fault %s (code %d) at %.2f ms, speed after 0.5 s %.1f\n", v0, brake ? "on (default)" : "off", pk, n > 0 ? "yes" : "no", int(r.status_.fault), n / 30.0, r.Speed());
    // Hand bound: the bus cannot gain more than the rotor's kinetic energy.
    const double w = v0 * 2 * M_PI, vb = std::sqrt(24.0 * 24.0 + 5.6e-5 * w * w / 500e-6);
    Check("   peak bus below the all-kinetic-energy bound", pk < vb, 1, 0); Note("   bound", vb, "V"); }
}

int main() {
  Defaults(); HostSilence(); Frozen(); Slip(); Dead(); Currents(); Hang(); Bus();
  printf("%s: %d failed\n", fails ? "FAIL" : "PASS", fails); return fails != 0;
}
