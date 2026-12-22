// Doors for ../level1.py, at the end of the generated host.cc. Planted faults are OURS and sit behind the program. SPDX-License-Identifier: Apache-2.0
#pragma once
namespace {
void joint_output(const bm_obs* o, bm_out* out) {
  auto& x = dev->impl().ext_asked_; if (x.on() && x.warm_ >= 4) { const auto& c = x.config; const double w = std::fabs(dev->impl().position_.velocity * kTau * cfg.pole_pairs) * dev->impl().lambda_m_, most = c.error_V + c.error_ratio * w + c.error_ohm * dev->impl().motor_.resistance_ohm * x.amps_;
    if (c.error_V > 0) { joint.worst_v = std::max(joint.worst_v, double(std::hypot(x.rd_, x.rq_) / most)); } if (c.error_A > 0) { joint.worst_a = std::max(joint.worst_a, double(std::hypot(dev->servo->status().d_A - x.ref_d_, dev->servo->status().q_A - x.ref_q_) / c.error_A)); } }
  if (!joint.wrong || !out->enable) { return; }
  // The bridge gives this share of the bus voltage, 90 degrees ahead of the magnet and turning with it, whatever the program wrote. The program still believes its own.
  // Angle: from the raw sensor word, one period on, because a new duty acts from half a period to one and a half after the sample.
  const double a = cfg.pole_pairs * (kTau * o->enc / cfg.enc_cpr + dev->servo->status().velocity * kTau / brd.pwm_hz) + cfg.enc_elec_offset_rad, v = joint.share * .95 / std::sqrt(3.);
  for (int l = 0; l < 3; ++l) { out->duty[l] = std::min(brd.max_duty, .5 - v * std::sin(a - l * kTau / 3)); } out->brake = 0; }
}
#define DOOR extern "C" __attribute__((visibility("default")))
DOOR void joint_stop_wire(int open) { joint.stop_open = open; }
DOOR void joint_permit(double ms) { joint.permit_ms = ms; }              // given with every order from now on. 0: orders without a permission
DOOR void joint_main(int stuck) { joint.main_stuck = stuck; }
DOOR void joint_wrong(int on, double share) { joint.wrong = on; joint.share = share; }
DOOR void joint_pins_free(int yes) { joint.pins_free = yes; }             // before the start only. 0: the stop pin has another job, so the motor must refuse to run
DOOR void joint_limit(double times) { dev->impl().config_.max_current_A *= times; }      // in memory only: nobody is told that a setting changed
DOOR void joint_reads(int code) { joint.reads = code; }                   // the current converter of phase A gives this code, whatever flows. -1: healthy
DOOR long joint_changes() { return joint.changes; }                      // level changes on the health wire since the start
DOOR void joint_near(double* o) { o[0] = joint.worst_v; o[1] = joint.worst_a; }
