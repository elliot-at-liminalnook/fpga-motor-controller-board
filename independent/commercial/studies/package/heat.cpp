// The maker's own junction estimator (vendor/moteus/fw/fet_thermal_model.h, compiled unmodified) with every board's constants, which
// heat.py copies out of vendor/moteus/fw/moteus_hw.cc by program into params.inc. The derating line is a REIMPLEMENTATION of
// bldc_servo_control.h:240-268 and :1007-1034. SPDX-License-Identifier: Apache-2.0
#include "fw/fet_thermal_model.h"
#include <vector>
using namespace moteus;
struct Board { FetThermalParams p; double imax, iend, board_fault, board_band, fet_fault; float hs_src, hs_snk, ls_src, ls_snk, shunt; };
static Board Get(int family) { Board b; FetThermalParams& q = b.p;
#include "params.inc"
  return b; }
static double Limit(const Board& b, double therm, double frac) {
  const double x = (therm - (b.board_fault - b.board_band)) / b.board_band; if (x >= 1. || frac >= 1.) return 0.;
  const double f = std::max({0., x, std::isnan(frac) ? 1. : frac}); return std::max(0., std::min(b.imax, b.imax + f * (b.iend - b.imax))); }
static FetThermalModel::Inputs In(const Board& b, double V, double hz, double path, double a, double th, double therm, float dt) {
  FetThermalModel::Inputs in; in.dt_s = dt; in.thermistor_C = therm; in.bus_V = V; in.pwm_rate_hz = hz; float v[3];
  for (int k = 0; k < 3; k++) { in.phase_A[k] = a * std::cos(th - k * 2 * M_PI / 3); v[k] = in.phase_A[k] * path / V; }
  const float mid = .5f * (std::max({v[0], v[1], v[2]}) + std::min({v[0], v[1], v[2]})); for (int k = 0; k < 3; k++) in.duty[k] = .5f + v[k] - mid;
  in.gate.hs_source_A = b.hs_src; in.gate.hs_sink_A = b.hs_snk; in.gate.ls_source_A = b.ls_src; in.gate.ls_sink_A = b.ls_snk; in.shunt_ohm = b.shunt;
  in.junction_fault_C = b.fet_fault; in.junction_margin_C = 25; in.hot_start = false; return in; }
// t0, t1: thermistor when settled at `hold` and at `peak`; tau: board time constant. Standing still at angle th. Returns the least current the
// drive would allow as a share of what was asked: first while holding for ever, then through `seconds` at `peak`. out[2] hottest estimate.
extern "C" int run(int family, double V, double hz, double path, double th, double hold, double peak, double t0, double t1, double tau, double seconds, double* out) {
  const Board b = Get(family); FetThermalModel m; FetThermalStatus s; if (!b.p.valid()) return 1;
  auto in = In(b, V, hz, path, hold, th, t0, .004f); for (int k = 0; k < 40000; k++) m.Update(b.p, in, &s);      // 160 s: longer than any board's slowest mode but the spreader's 50 s one settles to 4 %
  out[0] = hold > 0 ? Limit(b, t0, s.junction_derate_fraction) / hold : 9.; out[1] = 9.; out[2] = s.max_junction_C; double ask = hold, got = hold;
  for (int k = 0; k < std::lround(seconds * 1000); k++) { const double therm = t0 + (t1 - t0) * (1 - std::exp(-k * .001 / tau)); ask = std::min(peak, ask + 10.);
    m.Update(b.p, In(b, V, hz, path, got, th, therm, .001f), &s); const double top = Limit(b, therm, s.junction_derate_fraction); got = std::min(ask, top); out[1] = std::min(out[1], top / ask); out[2] = std::max(out[2], (double)s.max_junction_C); }
  return 0; }
