/* The same control step on a PC, to check the emulated answers, and closed around a simple motor. */
#include <cstdio>
#define asm(...)
#include "main.cpp"
#include <cmath>
int check() { kernel_main(); for (int k = 0; k < 19; ++k) printf("R %d %u\n", k, unsigned(R[k])); return 0; }
/* One 12 mm finger motor (TIDUFG6B p. 4): 5.575 ohm and 110 uH per phase, held still, 24 V supply. The loop must reach the wanted current. */
void loop() { axis_init(ax[0]); Axis& a = ax[0]; a.v_max = 30; a.pi.kp = .00011f * 6283; a.pi.ki = 5.575f * 6283; a.ke = 0; a.inv_kt = 1 / .00495f; for (float& c : a.comp) c = 0;
  double i[3] = {0, 0, 0}; Raw r{}; r.enc = 20000; a.last_enc = 20000; a.multi = 20000; a.pll_pos = 20000 / 65536.f; Cmd c{0, 0, .00495f * .3f, 0, 0, 0}; Out o{};
  for (int t = 1; t <= 200; ++t) { for (int k = 0; k < 3; ++k) r.adc[k] = uint16_t(std::lround(i[k] / a.amps_per_code + a.zero[k])); r.bus = uint16_t(24 / a.volts_per_code); r.tick = uint16_t(t); c.stamp = uint32_t(t);
    joint_step(TRIG, a, r, c, o, uint32_t(t)); double v[3], m = 0; for (int k = 0; k < 3; ++k) m += (v[k] = 24. * o.ccr[k] / kTop) / 3;
    for (int k = 0; k < 3; ++k) { double w = v[k] - m; i[k] = w / 5.575 + (i[k] - w / 5.575) * std::exp(-kDt * 5.575 / 110e-6); }
    if (t == 5 || t == 200) printf("L %d %f %f %u %f\n", t, a.id, a.iq, o.enable, std::hypot(a.d.command, a.q.command)); } }
int run_host() { check(); loop(); return 0; }
#undef main
int main() { return run_host(); }
