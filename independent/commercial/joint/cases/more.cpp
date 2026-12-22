// SPDX-License-Identifier: MIT (a drive library loaded at run time keeps its own licence)
// More faults for level 1. core.cpp and everything it includes are compiled UNCHANGED except for the substitutions listed in level1.py.
#include "../core.cpp"
extern "C" int jx_fault(void *vp, int k, double v) { return guard([&] { auto &j = ((Port *)vp)->s.j; const int c = std::clamp((int)v, 0, 2); switch (k) {
  case 0: j.enc.noise = v; return 0;
  case 1: j.stuck[c] = j.obs.adc_i[c]; return 0;
  case 2: for (double &g : j.ge) g = (1 + g) * v - 1; return 0;
  case 3: j.off[0] += v; return 0;                                            // A, called every step by a drift
  case 4: j.wild = v; return 0;
  case 5: j.share = v; return 0;
  case 6: j.P.Tw = v; j.P.heat_params(); return 0;
  case 7: j.hang = true; j.hang_t = j.t; j.pend.clear(); for (int l = 0; l < 3; ++l) { j.duty[l] = j.lev[l] > 0; j.edge[l] = 1e300; } return 0;      // transistors stay as they are
  case 8: j.keep_on = v != 0; return 0;
  case 9: j.freeze(j.t, v < 0 ? -1 : 1); return 0;
  case 10: return j.api->set_option("ext_asked.plant_share", v) == 0 ? 0 : -1;
  default: return -1; } }, -1); }
