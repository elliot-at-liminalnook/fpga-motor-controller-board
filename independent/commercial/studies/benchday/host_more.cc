// The joint's own level 1 drive library (joint/image/host.cc, maker's control source with our patches, Apache-2.0) with two more doors. SPDX-License-Identifier: Apache-2.0
// bd_volts: what the real drive answers to `tel get servo_control` (d_V, q_V) and to registers 0x007 (power) and 0x00d (the raw supply; the joint's own report gives the smoothed one). Nothing the real drive would not say.
// bd_swap:  two motor leads exchanged BETWEEN drive and motor. A planted fault: the program is not told.
#define bm_get_api bm_get_api_inner
#include "host.cc"
#undef bm_get_api
namespace { int bd_swapped = 0; bm_api bd_api; int (*bd_step)(const bm_obs*, bm_out*) = nullptr;
int bd_stepped(const bm_obs* o, bm_out* x) { if (!bd_swapped) return bd_step(o, x); bm_obs p = *o; std::swap(p.adc_i[1], p.adc_i[2]); const int r = bd_step(&p, x); std::swap(x->duty[1], x->duty[2]); return r; } }
extern "C" __attribute__((visibility("default"))) const bm_api* bm_get_api(void) { bd_api = *bm_get_api_inner(); if (!bd_step) { bd_step = bd_api.step; } bd_api.step = bd_stepped; return &bd_api; }
DOOR void bd_swap(int on) { bd_swapped = on; }
DOOR void bd_volts(double* o) { const auto& c = dev->impl().control_; const auto& s = dev->servo->status(); o[0] = c.d_V; o[1] = c.q_V; o[2] = s.power_W; o[3] = s.d_A; o[4] = s.q_A; o[5] = s.bus_V; }
