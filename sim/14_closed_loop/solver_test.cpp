// The circuit solver by itself, against four results that can be written down. Run by run.py.
#define SOLVER_ONLY
#include "sim.cpp"
int main() {
    // 1. A voltage step into a resistor and an inductor: i = V / R x (1 - exp(-t R / L)).
    { Board b; b.V("v", "a", "GND", 10); b.R("r", "a", "m", 0.117); int l = b.L("l", "m", "GND", 48e-6); b.s.finish();
      double tau = 48e-6 / 0.117; long n = std::lround(tau / H); for (long k = 0; k < n; k++) b.s.step();
      printf("rl %.6f %.6f\n", b.s.ind[l].i, 10 / 0.117 * (1 - std::exp(-n * H / tau))); }
    // 2. The board's fast current filter, 1 kohm and 1 nF: v = V x (1 - exp(-t / RC)).
    { Board b; b.V("v", "a", "GND", 3.3); b.R("r", "a", "m", 1e3); b.C("c", "m", "GND", 1e-9); b.s.finish();
      long n = 36; for (long k = 0; k < n; k++) b.s.step();
      printf("rc %.6f %.6f\n", b.s.v(b.s.node("m")), 3.3 * (1 - std::exp(-n * H / 1e-6))); }
    // 3. A switch opens on an inductor carrying current: the current must carry on through the diode, and the node
    //    sits one diode drop below ground: -(0.70 V + i x 2.2 mohm).
    { Board b; b.V("v", "bus", "GND", 50); b.fet("hi", "gh", "bus", "ph"); b.fet("lo", "gl", "ph", "GND"); b.R("r", "ph", "m", 0.05); int l = b.L("l", "m", "GND", 100e-6); b.s.finish();
      b.s.sw[0].on = true; for (long k = 0; k < 2000; k++) b.s.step();
      double before = b.s.ind[l].i; b.s.sw[0].on = false; b.s.step(); b.s.step();
      double i = b.s.ind[l].i;
      printf("diode %.6f %.6f %.6f %.6f\n", b.s.v(b.s.node("ph")), -(FET_DIODE_V + i * FET_DIODE_R), before, i); }
    // 4. Switch 65 completes a 1:1 divider. Cache entries for bits 0 and 64
    // must be distinct even though the other 63 switches are unchanged.
    { Board b; b.V("v", "a", "GND", 10); b.R("r", "a", "m", 1);
      int m = b.s.node("m");
      b.s.sw.assign(65, {m, -1, 0.5, false}); b.s.sw[64].g = 1;
      b.s.finish(); b.s.sw[0].on = true; b.s.step(); double first = b.s.v(m);
      b.s.sw[0].on = false; b.s.sw[64].on = true; b.s.step();
      printf("wide %.6f %.6f\n", first, b.s.v(m)); }
    return 0;
}
