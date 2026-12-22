// The headers of our own patches, compiled for this computer and put in the situations of the review.
// SPDX-License-Identifier: Apache-2.0
// c++ -std=c++20 -I STUBS -I TREE headers.cc && ./a.out   prints one JSON object. TREE holds fw/ext_*.h of one patch set.
#include <cstdio>
#include <cstring>
#include "mbed.h"
#include "fw/ext_reflex.h"
#include "fw/ext_sync.h"
#include "fw/ext_torque.h"
#if __has_include("fw/ext_supervisor.h")
#include "fw/ext_supervisor.h"
#endif
#include "fw/ext_deadtime.h"
using namespace moteus;

DWT_Type g_dwt; void (*g_before_disable)() = nullptr;
static ExtReflex* g_reflex; static float g_analog[16];
static const float kStep = 1.0f / 30000.0f;
static void number(const char* name, double x, bool last = false) { if (std::isfinite(x)) printf("\"%s\":%.6g%s", name, x, last ? "" : ","); else printf("\"%s\":null%s", name, last ? "" : ","); }

/// A free joint, no command, pushed by hand to 1 rev/s: where is it after 5 s?
static double friction(double coulomb_set, double coulomb_real) {
  ExtTorque t; t.config.coulomb_Nm = coulomb_set; t.Update(kStep);
  const double J = 0.01; double w = 1;  // kg m^2 and rev/s
  for (int i = 0; i < 150000; i++) {
    const double push = t.ISR_Friction(0.0f, w, 0.0f);
    const double drag = w > 0 ? coulomb_real : -coulomb_real;
    const double next = w + (push - drag) / J / (2 * M_PI) * kStep;
    if (next * w <= 0 && std::abs(push) <= coulomb_real) { w = 0; } else { w = next; }
  }
  return w;
}

/// How long does the current really go backwards? The trip comes after 30 ms; `after`: the host goes on sending after it.
static double retreat(bool require, bool counts, bool after) {
  ExtReflex r; r.config.velocity_limit = 1; r.config.retreat_A = 3; r.config.retreat_s = 0.05f; r.config.require_lease = require; r.Update(kStep);
  int steps = 0; uint32_t token = 1;
  for (int i = 0; i < 6000; i++) {
    if (i % 30 == 0 && (i <= 900 || after)) { if (counts || i < 900) { token++; } r.Arm(token << 16 | 20); }
    r.ISR_Update(g_analog, i == 900 ? 5.0f : 0.0f); steps += r.ISR_Current(7.0f) == -3.0f;
  }
  return 1e3 * steps * kStep;
}

int main() {
  printf("{");
  {  // a push in the last instant before the lease renewal shuts out the interrupt
    ExtReflex r; g_reflex = &r; r.config.velocity_limit = 1; r.Update(kStep); r.Arm(1 << 16 | 20);
    g_before_disable = +[] { g_reflex->ISR_Update(g_analog, 5.0f); };
    r.Arm(1 << 16 | 20); g_before_disable = nullptr;
    r.ISR_Update(g_analog, 0.0f); number("race_trips", r.trips()); number("race_stopped", r.stopped());
  }
  {  // a host which counts up in every frame, during a retreat of 50 ms
    ExtReflex r; r.config.velocity_limit = 1; r.config.retreat_A = 3; r.config.retreat_s = 0.05f; r.config.require_lease = true; r.Update(kStep); r.Arm(1 << 16 | 200);
    r.ISR_Update(g_analog, 5.0f); number("retreat_first_A", r.ISR_Current(7.0f));
    r.Arm(2 << 16 | 200); r.ISR_Update(g_analog, 0.0f); number("retreat_after_next_frame_A", r.ISR_Current(7.0f));
  }
  // milliseconds of a 50 ms retreat really made, by a host that sends a permission of 20 ms each millisecond
  number("retreat_counting_host_ms", retreat(true, true, true)); number("retreat_repeating_host_ms", retreat(true, false, true)); number("retreat_host_gone_ms", retreat(true, true, false));
  {  // a retreat was set but no permission is asked for, and none is sent: the owner must learn that it cannot work
    ExtReflex r; r.config.velocity_limit = 1; r.config.retreat_A = 3; r.config.retreat_s = 0.05f; r.Update(kStep); r.ISR_Update(g_analog, 0.0f); number("retreat_without_permission_before_A", r.ISR_Current(7.0f));
    r.ISR_Update(g_analog, 5.0f); number("retreat_without_permission_at_trip_A", r.ISR_Current(7.0f));
  }
  {  // aux2 has five inputs; pin 9 is far outside, where something else lies in memory
    ExtReflex r; std::memset(g_analog, 0, sizeof g_analog); g_analog[9] = 0.5f; r.config.force_pin = 9; r.config.force_limit_N = 40; r.Update(kStep);
    r.Arm(1 << 16 | 20); r.ISR_Update(g_analog, 0.0f); number("pin9_current_A", r.ISR_Current(7.0f));
  }
  {  // a force input which was set, with no limit
    ExtReflex r; g_analog[0] = 1.0f; r.config.force_pin = 0; r.Update(kStep); r.Arm(1 << 16 | 20); r.ISR_Update(g_analog, 0.0f); number("no_limit_current_A", r.ISR_Current(7.0f));
  }
  {  // two clock frames 60 us apart, the second noticed 30 us late
    FDCAN_GlobalTypeDef can{}; ExtSync s; s.Start(&can); s.Update(kStep);
    auto frame = [&](uint32_t cycles, int32_t host) { DWT->CYCCNT = cycles; can.RXF0S = 1; s.ISR_Update(); can.RXF0S = 0; s.FrameRead(); s.HostTime(host); s.ISR_Update(); };
    frame(170 * 1000, 1000); frame(170 * 1090, 1060); number("clock_rate", s.rate());
    uint32_t due = 0; const bool taken = s.ToCycles(51060, &due);
    number("due_ms", taken ? static_cast<int32_t>(due - DWT->CYCCNT) / 170e3 : NAN);
    ExtSync good; good.Start(&can); good.Update(kStep);
    auto ok = [&](uint32_t cycles, int32_t host) { DWT->CYCCNT = cycles; can.RXF0S = 1; good.ISR_Update(); can.RXF0S = 0; good.FrameRead(); good.HostTime(host); good.ISR_Update(); };
    for (int i = 0; i < 200; i++) { ok(static_cast<uint32_t>(i * 170000 * 1.01), i * 1000); }
    number("good_clock_rate", good.rate());
  }
  number("friction_too_big_rev_s", friction(0.15, 0.10)); number("friction_too_small_rev_s", friction(0.08, 0.10));
  {
    ExtTorque t; t.config.coulomb_Nm = 1; t.Update(kStep); number("friction_after_nan_Nm", (t.ISR_Friction(0, NAN, 0), t.ISR_Friction(0, 0, 0)));
  }
#if __has_include("fw/ext_supervisor.h")
  {  // an angle sensor with more than 65536 steps, moving freely, and a requested self test
    for (uint32_t cpr : {16384u, 131072u}) {
      ExtSupervisor s; s.Update(kStep, 0.05f, 30e-6f, 0.1f, 7, cpr); s.RequestProbe(); int result = 0;
      ExtSupervisor::Inputs in{}; in.active = true;
      for (int i = 0; i < 1000 && !result; i++) { in.raw = i % 200 * (cpr / 16384); result = s.ISR_Update(in); }
      number(cpr == 16384 ? "probe_14_bit" : "probe_17_bit", result);
    }
  }
#endif
  {  // dead time correction: volts per ampere near zero, on 24 V at 30 kHz, set to 400 ns
    ExtDeadtime d; d.config.time_ns = 400; d.Update(30000); number("deadtime_ohm", d.ISR_Duty(0.1f) * 24 / 0.1f, true);
  }
  printf("}\n");
}
