// Added to moteus by an independent study; not part of the vendor firmware.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>

#include "mjlib/base/visitor.h"

namespace moteus {

/// Turns the motor off when the current does not do what the program asked.
///
/// Two separate rules. Each is off while its limit is 0.
///   error_A: the measured current is further than this from where the maker's
///            own current loop would have brought it by now.
///   error_V: the change of the measured current does not fit the voltage
///            the program believes it puts out.
/// Both need no extra part. Both use the same current and angle readings as
/// the current loop, so they are blind when those are wrong.
class ExtAsked {
 public:
  struct Config {
    float error_A = 0.0f;
    uint8_t steps = 10;          // in a row, for error_A
    float error_V = 0.0f;
    float error_ratio = 0.05f;   // error_V grows by this share of the magnet's voltage
    float filter_s = 0.0003f;    // for error_V
#ifdef EXT_ASKED_TEST
    float plant_share = 0.0f;    // only in the simulator: from this step on the program itself
    float plant_step = 0.0f;     // works out this share of full voltage, and believes it
#endif

    template <typename Archive>
    void Serialize(Archive* a) {
      a->Visit(MJ_NVP(error_A));
      a->Visit(MJ_NVP(steps));
      a->Visit(MJ_NVP(error_V));
      a->Visit(MJ_NVP(error_ratio));
      a->Visit(MJ_NVP(filter_s));
#ifdef EXT_ASKED_TEST
      a->Visit(MJ_NVP(plant_share));
      a->Visit(MJ_NVP(plant_step));
#endif
    }
  };

  struct Input {
    float d_A, q_A;              // measured in this step
    float ask_d_A, ask_q_A;      // asked for in the last step, after every limit
    float want_d_A, want_q_A;    // the same after the loop's own slope limit
    float feed_ohm;              // resistance times current_feedforward
    float d_V, q_V;              // put out in the last step, as the program believes
    float max_V;                 // the most it could have put out
    float omega;                 // electrical rad/s
    float flux, ohm, henry;      // motor settings
    float loop_w;                // current loop bandwidth, rad/s
    float period_s;
  };

  Config config;
#ifdef EXT_ASKED_TEST
  uint32_t step = 0;
#endif

  bool on() const { return config.error_A > 0.0f || config.error_V > 0.0f; }
  void Reset() { warm_ = 0; count_ = 0; rd_ = rq_ = 0.0f; }

  /// 0: fine. 1: error_A. 2: error_V.
  int ISR_Step(const Input& x) {
    if (warm_ < 4) {
      ++warm_;
      Remember(x);
      ref_d_ = x.d_A; ref_q_ = x.q_A;
      ref_d_V_ = x.ohm * x.d_A; ref_q_V_ = x.ohm * x.q_A;
      sum_d_ = ref_d_V_ - x.ask_d_A * x.feed_ohm; sum_q_ = ref_q_V_ - x.ask_q_A * x.feed_ohm;
      return 0;
    }
    const float t_l = x.period_s / x.henry;

    // Rule 1. The maker's current loop is run a second time, on a motor model:
    // same gains, same feedforward, same voltage limit, the measured speed.
    // Its current is what a healthy drive would carry now. The magnet's
    // voltage only counts against the voltage limit: the loop cancels it.
    ref_q_ += t_l * (ref_q_V_ - x.ohm * ref_q_);
    ref_d_ += t_l * (ref_d_V_ - x.ohm * ref_d_);
    const float back_q = x.omega * (x.flux + x.henry * ref_d_), back_d = -x.omega * x.henry * ref_q_;
    const float gain = x.loop_w * x.henry, slow = x.loop_w * x.ohm * x.period_s;
    Loop(x.want_d_A - ref_d_, x.ask_d_A * x.feed_ohm, gain, slow, -x.max_V - back_d, x.max_V - back_d, &sum_d_, &ref_d_V_);
    const float vd_all = ref_d_V_ + back_d;
    const float room = std::sqrt(std::max(0.0f, x.max_V * x.max_V - vd_all * vd_all));
    Loop(x.want_q_A - ref_q_, x.ask_q_A * x.feed_ohm, gain, slow, -room - back_q, room - back_q, &sum_q_, &ref_q_V_);
    const float ed = x.d_A - ref_d_, eq = x.q_A - ref_q_;
    const float limit = config.error_A;
    count_ = (limit > 0.0f && ed * ed + eq * eq > limit * limit) ? count_ + 1 : 0;

    // Rule 2. Voltage believed, less what current, its change and speed
    // take. Each voltage lasts from half a step after its reading to half a
    // step after the next, so both of the last two act between two readings.
    const float id = 0.5f * (x.d_A + old_d_A_), iq = 0.5f * (x.q_A + old_q_A_);
    const float vd = 0.5f * (x.d_V + old_d_V_) - x.ohm * id - (x.d_A - old_d_A_) / t_l + x.omega * x.henry * iq;
    const float vq = 0.5f * (x.q_V + old_q_V_) - x.ohm * iq - (x.q_A - old_q_A_) / t_l - x.omega * (x.flux + x.henry * id);
    const float b = std::min(1.0f, x.period_s / config.filter_s);
    rd_ += b * (vd - rd_); rq_ += b * (vq - rq_);
    Remember(x);

    if (limit > 0.0f && count_ >= std::max<int>(1, config.steps)) { return 1; }
    const float most = config.error_V + config.error_ratio * std::abs(x.omega) * x.flux;
    if (config.error_V > 0.0f && rd_ * rd_ + rq_ * rq_ > most * most) { return 2; }
    return 0;
  }

  float ref_d_ = 0.0f, ref_q_ = 0.0f, rd_ = 0.0f, rq_ = 0.0f;

 private:
  static float Between(float x, float lo, float hi) { return std::max(lo, std::min(hi, x)); }
  static void Loop(float error, float feed, float gain, float slow, float lo, float hi, float* sum, float* out) {
    *sum += slow * error;
    const float all = gain * error + *sum + feed;
    *out = Between(all, lo, hi);
    if (*out != all) { *sum = *out - gain * error - feed; }
  }
  void Remember(const Input& x) {
    old_d_A_ = x.d_A; old_q_A_ = x.q_A; old_d_V_ = x.d_V; old_q_V_ = x.q_V;
  }

  float sum_d_ = 0.0f, sum_q_ = 0.0f, ref_d_V_ = 0.0f, ref_q_V_ = 0.0f, old_d_A_ = 0.0f, old_q_A_ = 0.0f, old_d_V_ = 0.0f, old_q_V_ = 0.0f;
  int count_ = 0;
  uint8_t warm_ = 0;
};

}
