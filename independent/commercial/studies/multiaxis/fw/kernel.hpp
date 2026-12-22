/* One joint's control step for a processor that drives N small motors.
 * SPDX-License-Identifier: Apache-2.0
 * Transforms and the PI regulator are the vendor's own headers (moteus fw/foc.h,
 * fw/simple_pi.h at the pin). The rest is ours: scaling, angle and speed tracking,
 * joint stiffness/damping, voltage limit, switch timings and checks. */
#pragma once
#include <cstdint>
#include "fw/foc.h"
#include "fw/simple_pi.h"
using namespace moteus;

constexpr float kDt = 1.0f / 20000.0f;
constexpr int kTop = 4250;                       /* 170 MHz / 20 kHz / 2, centre aligned */

struct Raw { uint16_t adc[3], bus, enc, tick; };  /* as DMA (hardware copying) leaves them */
struct Cmd { float pos, vel, ff, kp, kd; uint32_t stamp; };
struct Axis {
  uint16_t zero[3]; float amps_per_code, volts_per_code, i_max, i_trip, v_min, v_max, ke, inv_kt;
  uint32_t pole_q32, offset_q32; float comp[65];  /* position sensor correction table, turns */
  SimplePI::Config pi; SimplePI::State d, q;
  int32_t turn_raw; uint16_t last_enc, last_tick; float pll_pos, pll_vel, pll_kp, pll_ki;
  int32_t multi; uint32_t fault; float id, iq, iq_ref, pos;
};
struct Out { uint32_t ccr[3]; uint32_t enable; };

#ifndef SINCOS
#define SINCOS cordic_
#endif
static inline float clampf(float x, float lo, float hi) { return x < lo ? lo : (x > hi ? hi : x); }

/* Sine and cosine without the STM32G4's hardware block: quarter-turn folding and the usual series. */
static inline SinCos sincos_soft(int32_t q31) {
  uint32_t u = static_cast<uint32_t>(q31) + 0x20000000u; uint32_t quad = u >> 30;
  float x = static_cast<float>(static_cast<int32_t>(u & 0x3fffffffu) - 0x20000000) * (kPi / 2147483648.0f), t = x * x;
  float c = 1.f + t * (-.5f + t * (1.f / 24.f + t * (-1.f / 720.f + t * (1.f / 40320.f))));
  float s = x * (1.f + t * (-1.f / 6.f + t * (1.f / 120.f + t * (-1.f / 5040.f))));
  switch (quad) { case 0: return {s, c}; case 1: return {c, -s}; case 2: return {-s, -c}; default: return {-c, s}; }
}

template <class Trig>
static inline __attribute__((always_inline)) void joint_step(const Trig& trig, Axis& a, const Raw& r, const Cmd& c, Out& o, uint32_t now) {
  /* 1. currents and supply */
  float ia = (int(r.adc[0]) - a.zero[0]) * a.amps_per_code, ib = (int(r.adc[1]) - a.zero[1]) * a.amps_per_code,
        ic = (int(r.adc[2]) - a.zero[2]) * a.amps_per_code, vbus = r.bus * a.volts_per_code;
  uint32_t bad = a.fault;
  if (std::fabs(ia) > a.i_trip || std::fabs(ib) > a.i_trip || std::fabs(ic) > a.i_trip) bad |= 1;
  if (!(vbus > a.v_min && vbus < a.v_max)) bad |= 2;
  if (r.tick == a.last_tick) bad |= 4;                          /* sensor stopped answering */
  if (now - c.stamp > 2000u) bad |= 8;                          /* no command for 100 ms */
  /* 2. angle: count turns, correct with a 64-entry table, track speed */
  int16_t step = static_cast<int16_t>(r.enc - a.last_enc); a.last_enc = r.enc; a.last_tick = r.tick; a.multi += step;
  uint32_t k = r.enc >> 10; float f = (r.enc & 1023) * (1.f / 1024.f);
  float corr = a.comp[k] + f * (a.comp[k + 1] - a.comp[k]);
  float meas = a.multi * (1.f / 65536.f) + corr;
  float pred = a.pll_pos + a.pll_vel * kDt, e = meas - pred;
  a.pll_pos = pred + a.pll_kp * e; a.pll_vel += a.pll_ki * e; a.pos = meas;
  int32_t theta = static_cast<int32_t>(((static_cast<uint32_t>(r.enc) << 16) + static_cast<uint32_t>(static_cast<int32_t>(corr * 4294967296.f))) * a.pole_q32 + a.offset_q32);
  /* 3. joint stiffness and damping give the wanted current */
  float torque = c.ff + c.kp * (c.pos - a.pos) + c.kd * (c.vel - a.pll_vel);
  a.iq_ref = clampf(torque * a.inv_kt, -a.i_max, a.i_max);
  /* 4. current regulators, vendor code */
  SinCos sc = trig(theta); DqTransform dq(sc, ia, ib, ic); a.id = dq.d; a.iq = dq.q;
  float id_i = a.d.integral, iq_i = a.q.integral;
  float vd = SimplePI(&a.pi, &a.d).Apply(dq.d, 0.f, kDt), vq = SimplePI(&a.pi, &a.q).Apply(dq.q, a.iq_ref, kDt) + a.ke * a.pll_vel;
  float lim = vbus * 0.55f, m2 = vd * vd + vq * vq;
  if (m2 > lim * lim) { float s = lim / std::sqrt(m2); vd *= s; vq *= s; a.d.integral = id_i; a.q.integral = iq_i; }
  /* 5. switch timings, with the common shift that uses the full supply */
  InverseDqTransform v(sc, vd, vq);
  float hi = std::max(v.a, std::max(v.b, v.c)), lo = std::min(v.a, std::min(v.b, v.c)), mid = .5f * (hi + lo), g = kTop / vbus;
  const float half = .5f * kTop;
  o.ccr[0] = static_cast<uint32_t>(clampf(half + (v.a - mid) * g, 100.f, kTop - 100.f));
  o.ccr[1] = static_cast<uint32_t>(clampf(half + (v.b - mid) * g, 100.f, kTop - 100.f));
  o.ccr[2] = static_cast<uint32_t>(clampf(half + (v.c - mid) * g, 100.f, kTop - 100.f));
  a.fault = bad; o.enable = bad == 0;
}

/* The same joint with an ordinary brushed motor: one current, one regulator, two switch timings. */
static inline __attribute__((always_inline)) void brushed_step(Axis& a, const Raw& r, const Cmd& c, Out& o, uint32_t now) {
  float i = (int(r.adc[0]) - a.zero[0]) * a.amps_per_code, vbus = r.bus * a.volts_per_code; uint32_t bad = a.fault;
  if (std::fabs(i) > a.i_trip) bad |= 1;
  if (!(vbus > a.v_min && vbus < a.v_max)) bad |= 2;
  if (r.tick == a.last_tick) bad |= 4;
  if (now - c.stamp > 2000u) bad |= 8;
  int16_t step = static_cast<int16_t>(r.enc - a.last_enc); a.last_enc = r.enc; a.last_tick = r.tick; a.multi += step;
  float meas = a.multi * (1.f / 65536.f), pred = a.pll_pos + a.pll_vel * kDt, e = meas - pred;
  a.pll_pos = pred + a.pll_kp * e; a.pll_vel += a.pll_ki * e; a.pos = meas;
  a.iq_ref = clampf((c.ff + c.kp * (c.pos - a.pos) + c.kd * (c.vel - a.pll_vel)) * a.inv_kt, -a.i_max, a.i_max);
  float keep = a.q.integral, v = SimplePI(&a.pi, &a.q).Apply(i, a.iq_ref, kDt) + a.ke * a.pll_vel;
  float lim = .95f * vbus; if (std::fabs(v) > lim) { v = clampf(v, -lim, lim); a.q.integral = keep; }
  float d = v * (2 * kTop) / vbus;
  o.ccr[0] = d > 0 ? static_cast<uint32_t>(d) : 0; o.ccr[1] = d > 0 ? 0 : static_cast<uint32_t>(-d);
  a.fault = bad; o.enable = bad == 0;
}

static inline void axis_init(Axis& a) {
  a = Axis{}; a.zero[0] = 2050; a.zero[1] = 2046; a.zero[2] = 2049; a.amps_per_code = 10.f / 4096; a.volts_per_code = 30.f / 4096;
  a.i_max = 2.f; a.i_trip = 4.f; a.v_min = 8; a.v_max = 28; a.ke = .02f; a.inv_kt = 1 / .02f; a.pole_q32 = 7; a.offset_q32 = 0x12345678u;
  for (int k = 0; k < 65; ++k) a.comp[k] = .0005f * ((k * 13) % 17 - 8) / 8;
  a.pi.kp = 1.5f; a.pi.ki = 6000.f; a.pll_kp = .1f; a.pll_ki = 50.f;
}
/* Repeatable inputs: a small generator, so the PC and the emulated chip see the same numbers. */
static inline uint32_t rng(uint32_t& s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
static inline void make_raw(Raw& r, uint32_t& s, uint16_t n) {
  for (auto& x : r.adc) x = 2048 + int(rng(s) % 1000) - 500;
  r.bus = 1600 + rng(s) % 200; r.enc = uint16_t(r.enc + 40 + rng(s) % 16); r.tick = n;
}
