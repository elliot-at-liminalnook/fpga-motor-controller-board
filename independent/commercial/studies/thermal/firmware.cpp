// The maker's own junction estimator (vendor/moteus/fw/fet_thermal_model.h, compiled unmodified) closing the
// loop around our board model. The current-limit arithmetic is copied in form from bldc_servo_control.h:242-268
// and 1003-1034 and marked below as a reimplementation. SPDX-License-Identifier: Apache-2.0
#include "fw/fet_thermal_model.h"
#include <vector>
using namespace moteus;

static FetThermalParams X1() {                 // vendor/moteus/fw/moteus_hw.cc:627-661, transcribed; checked by a test
  FetThermalParams p;
  p.rds_on_25C_ohm = 1.06e-3f; p.rds_on_tempco_per_C = 0.0064f; p.gate_switch_charge_coulomb = 60e-9f;
  p.r_junction_pad_C_per_W = {4.284f, 3.956f, 4.117f, 3.472f, 4.15f, 4.098f};
  p.tau_junction_pad_s = {0.1286f, 0.1188f, 0.1236f, 0.1043f, 0.1246f, 0.1231f};
  p.g_pad_thermistor_W_per_K = {45.0f, 9e-06f, 0.03655f, 0.006089f, 0.001248f, 0.005491f};
  p.g_pad_ambient_W_per_K = {0.001791f, 0.02806f, 0.01595f, 0.006952f, 0.01484f, 0.01827f};
  p.c_pad_J_per_K = 0.646f; p.c_thermistor_J_per_K = 0.2996f; p.c_board_J_per_K = 0.7029f;
  p.g_thermistor_board_W_per_K = 0.1705f; p.g_thermistor_ambient_W_per_K = 0.005227f;
  p.g_board_ambient_W_per_K = 9.651e-05f; p.thermistor_lag_s = 0.8277f;
  p.g_pad_spreader_W_per_K = 0.3f; p.g_spreader_ambient_W_per_K = 2.0f; p.c_spreader_J_per_K = 10.0f;
  p.switching_loss_scale = 0.4194f; p.r_extra_ohm = 0.000605f;
  p.switching_energy_J_per_V = 4.51e-07f; p.switching_energy_J_per_V_A = 1.63e-08f;
  p.switching_energy_J_per_A2 = 1.834e-08f; p.deadtime_diode_V_s = 7e-07f; p.hard_switching_per_Hz = 4e-06f;
  p.network_couplings = 5; p.coupling_a = {0, 1, 2, 2, 4}; p.coupling_b = {1, 3, 3, 4, 5};
  p.coupling_W_per_K = {0.08442f, 0.04818f, 0.06422f, 0.1397f, 0.1203f};
  return p;
}
static FetThermalModel::Inputs In(const double* op, double amps, double therm, float dt) {
  // op: bus V, PWM Hz, electrical angle, path ohm, rotating flag, junction fault C, junction margin C
  FetThermalModel::Inputs in;
  in.dt_s = dt; in.thermistor_C = therm; in.bus_V = op[0]; in.pwm_rate_hz = op[1];
  float i[3], v[3];
  for (int k = 0; k < 3; k++) { i[k] = amps * std::cos(op[2] - k * 2 * M_PI / 3); v[k] = i[k] * op[3] / op[0]; }
  const float mid = .5f * (std::max({v[0], v[1], v[2]}) + std::min({v[0], v[1], v[2]}));
  in.SetPhases(true, true, i[0], i[1], i[2], .5f + v[0] - mid, .5f + v[1] - mid, .5f + v[2] - mid,
               op[4] ? 107.f : 0.f, 0.f, amps);
  if (!op[4]) for (int k = 0; k < 3; k++) { in.phase_A[k] = i[k]; in.duty[k] = .5f + v[k] - mid; }
  in.gate.hs_source_A = .30f; in.gate.hs_sink_A = .20f; in.gate.ls_source_A = .85f; in.gate.ls_sink_A = 1.20f;
  in.shunt_ohm = .0005f; in.junction_fault_C = op[5]; in.junction_margin_C = op[6]; in.hot_start = false;
  return in;
}
// Reimplementation of UpdateFetDerate and the temperature current limit, x1 defaults: 105 C, 15 C, 120 A, -20 A.
static double Limit(double therm, double frac, double bf) {
  const double b = (therm - (bf - 15.)) / 15.;
  if (frac >= 1. || b >= 1.) return 0.;      // the drive would latch a fault here
  const double f = std::max({0., b, std::isnan(frac) ? -1e9 : frac});
  return std::max(0., std::min(120., f * (-20. - 120.) + 120.));
}
extern "C" {
// Steady estimate for a constant load and constant thermistor reading. out: loss[6], junction[6]
void estimate(const double* op, double amps, double therm, double* out) {
  auto p = X1(); FetThermalModel m; FetThermalStatus s;
  auto in = In(op, amps, therm, .004f);
  for (int k = 0; k < 60000; k++) m.Update(p, in, &s);
  for (int i = 0; i < 6; i++) { out[i] = s.loss_W[i]; out[6 + i] = s.junction_C[i]; }
}
// Same estimator, but the thermistor follows one board-average curve that ignores which switch is working:
// therm(t) = t0 + (t1 - t0)(1 - exp(-t/tau)). This is the project's assumption in revc/junction.py timed().
void average_board(const double* op, double warm, double t0, double t1, double tau, int steps, double peak, double* trace) {
  auto p = X1(); FetThermalModel est; FetThermalStatus s;
  { auto in = In(op, warm, t0, .004f); for (int k = 0; k < 60000; k++) est.Update(p, in, &s); }
  double amps = warm, demand = warm;
  for (int k = 0; k < steps; k++) {
    const double therm = t0 + (t1 - t0) * (1 - std::exp(-k * .001 / tau));
    demand = std::min(peak, demand + 10.);
    est.Update(p, In(op, amps, therm, .001f), &s);
    amps = std::min(demand, Limit(therm, s.junction_derate_fraction, 105.));
    double* o = trace + 5 * k; o[0] = demand; o[1] = amps; o[2] = NAN; o[3] = s.max_junction_C; o[4] = therm;
  }
}
// Pulse from a warm start. F (n x n), H (n x 10) one-millisecond board steps; L (7 x n) six junctions + thermistor copper.
// lossp: true-loss diode term. Returns per step: demand, delivered, true hot junction, estimated hot junction, thermistor.
void pulse(int n, const double* F, const double* H, const double* L, double* x, const double* base, const double* op,
           double warm, double therm0, int steps, double peak, double aux, double board_fault, double diode, double scale, double* trace) {
  auto p = X1(); FetThermalModel est; FetThermalStatus s;
  auto truth = p; truth.deadtime_diode_V_s = diode;     // the maker raised 0.33 to 0.70 uV s only to read high
  { auto in = In(op, warm, therm0, .004f); for (int k = 0; k < 60000; k++) est.Update(p, in, &s); }
  double therm = therm0, demand = warm; std::vector<double> z(n);
  double j[6]; for (int i = 0; i < 6; i++) { j[i] = base[i]; for (int c = 0; c < n; c++) j[i] += L[i * n + c] * x[c]; }
  for (int k = 0; k < steps; k++) {
    demand = std::min(peak, demand + 10.);              // servo.max_current_desired_rate, 10,000 A/s
    est.Update(p, In(op, trace && k ? trace[(k - 1) * 5 + 1] : warm, therm, .001f), &s);
    const double amps = std::min(demand, Limit(therm, s.junction_derate_fraction, board_fault));
    // True loss at the true junction temperature, using the maker's fitted loss formula through one fresh call.
    double u[10] = {0};
    for (int i = 0; i < 6; i++) {
      FetThermalModel one; FetThermalStatus t; one.Update(truth, In(op, amps, j[i], .001f), &t); u[i] = t.loss_W[i];
    }
    for (int c = 0; c < 3; c++) {                       // the shunt's own heat goes to the shunt, not its switch
      auto in = In(op, amps, 25., .001f);
      const double w = op[4] ? .25 * amps * amps * .0005 : in.phase_A[c] * in.phase_A[c] * .0005 * (1 - in.duty[c]);
      u[2 * c + 1] -= w; u[6 + c] = w;
    }
    for (int i = 0; i < 9; i++) u[i] *= scale;
    u[9] = aux;
    for (int r = 0; r < n; r++) { z[r] = 0; for (int c = 0; c < n; c++) z[r] += F[r * n + c] * x[c];
      for (int c = 0; c < 10; c++) z[r] += H[r * 10 + c] * u[c]; }
    std::copy(z.begin(), z.end(), x);
    double hot = -1e9, cu = base[6];
    for (int i = 0; i < 6; i++) { j[i] = base[i]; for (int c = 0; c < n; c++) j[i] += L[i * n + c] * x[c]; hot = std::max(hot, j[i]); }
    for (int c = 0; c < n; c++) cu += L[6 * n + c] * x[c];
    therm += .001 / .8277 * (cu - therm);
    double* o = trace + 5 * k; o[0] = demand; o[1] = amps; o[2] = hot; o[3] = s.max_junction_C; o[4] = therm;
  }
}
}
