// SPDX-License-Identifier: GPL-3.0-or-later (combined with VESC firmware, see COPYING.md)
// One joint with a VESC on it, as a program of its own: vendor control code, switched bridge, motor and gear.
// The firmware fixes its registers at one address, so one process holds one drive. Two lines of JSON on standard input, then
// binary requests: 'A' advance, 'F' fault, 'T' truth, 'Q' quit. Physics: studies/capstone/joint.hpp, included unchanged.
#include <cstdio>
#include <cstring>
#include <iostream>
#include "../../../studies/capstone/joint.hpp"
#include "side.h"
extern "C" { double vesc_get(const char *); }
static bool get(void *p, size_t n) { return fread(p, 1, n, stdin) == n; }
static void put(const void *p, size_t n) { fwrite(p, 1, n, stdout); }
struct __attribute__((packed)) Msg { double t; uint8_t kind, n; uint8_t d[8]; };
int main() try {
  std::string a, b; if (!std::getline(std::cin, a) || !std::getline(std::cin, b)) return 1;
  const J c = J::parse(a), s = J::parse(b); cap::Joint j; j.load(c, (uint64_t)c.num("seed", 1)); std::string bad;
  { const J &x = c.at("extra"); j.P.m.iksat = x.num("flux_half_a", 0); j.P.me.fm.b = x.num("viscous", 0); auto &h = j.P.ht; h.amb = x.num("ambient_c", 25); j.P.Tw = j.P.Tc = j.P.Th = h.amb; for (double &f : j.P.Tf) f = h.amb; j.P.heat_params(); j.P.me.bk_on = false; }
  { auto &e = j.P.me; const double q = s.num("q0_rad", 0), tau = s.num("preload_nm", 0); j.P.th = e.N * (q + tau / e.K + (tau > 0 ? 1 : tau < 0 ? -1 : 0) * .5 * e.lash); j.P.thl = q; }
  const double status = s.num("status_s", .002), laws = s.num("law_s", 0); const bool law = laws > 0; const double every = law ? laws : status, phase = s.num("phase_s", 0); const long slow = (long)s.num("volts_every", 10);
  const double speed = s.num("speed_hz", 0);
  side_setup(s.num("ang_div", 1), s.num("p_kp", 0), s.num("p_ki", 0), s.num("p_kd", 0), s.num("p_kd_proc", 0), s.num("pll_rad_s", 0));
  if (law) side_law_setup(j.P.m.pp, 1.5 * j.P.m.pp * j.P.m.flux, c.num("i_max_a", 0), speed);
  c.unused("", bad); s.unused("", bad); if (!bad.empty()) throw std::runtime_error("unknown key:" + bad);
  long n = 0; double iq = 0, T = 0, g = 0, ib = 0; std::vector<Msg> out; auto &P = j.P;
  if (freopen(nullptr, "wb", stdout) == nullptr) return 1;
  put("ready\n", 6); fflush(stdout);
  for (char op; get(&op, 1);) {
    if (op == 'Q') break;
    if (op == 'A') { double x[3]; uint8_t k; if (!get(x, 24) || !get(&k, 1)) break; out.clear();
      for (int i = 0; i < k; ++i) { Msg m; if (!get(&m, sizeof m)) return 1; uint8_t r[8]; const int l = j.hang || j.dead_mcu ? 0 : side_frame(j.t, m.kind, m.d, m.n, r); if (l < 0) { fprintf(stderr, "vescjoint: message kind %d, %d bytes, is not one this drive takes\n", m.kind, m.n); return 1; } if (l > 0) { Msg o{j.t, 8, (uint8_t)l, {}}; memcpy(o.d, r, 8); out.push_back(o); } }
      while (n * every + phase < x[0] - 1e-9) { if (n * every + phase >= j.t - 1e-9 && !j.hang && !j.dead_mcu) { const double t = n * every + phase;
          if (t > j.t) { P.thl = x[1]; P.wl = x[2]; P.al = 0; }
          if (law) { side_msg z[2]; const int l = side_law(t, z); for (int i = 0; i < l; ++i) { Msg o{t, (uint8_t)z[i].kind, (uint8_t)z[i].n, {}}; memcpy(o.d, z[i].d, 8); out.push_back(o); } }
          else for (int w : {1, 4, 5}) { if (w == 5 && n % slow) continue; Msg o{t, (uint8_t)(w == 1 ? 9 : w == 4 ? 16 : 27), 0, {}}; o.n = (uint8_t)side_status(w, o.d); out.push_back(o); } }
        ++n; }
      const double h = x[0] - j.t, g0 = P.tout_s, i0 = P.tot.iq, T0 = P.tot.T, p0 = P.tot.pdc; P.thl = x[1]; P.wl = x[2]; P.al = 0; j.until(x[0]);
      g = (P.tout_s - g0) / h; iq = (P.tot.iq - i0) / h; T = (P.tot.T - T0) / h; ib = (P.tot.pdc - p0) / h / std::max(1., P.vt);
      uint8_t m = (uint8_t)out.size(); put(&g, 8); put(&m, 1); for (auto &o : out) put(&o, sizeof o);
    } else if (op == 'F') { uint8_t k, on; double v; if (!get(&k, 1) || !get(&on, 1) || !get(&v, 8)) break; uint8_t ok = 1;
      switch (k) { case 0: j.enc.frozen = on; break; case 1: j.enc.jump += on ? v : -v; break; case 2: if (on) j.freeze(j.t, 0); else ok = 0; break; case 3: if (on) j.stop_gates(j.t); else ok = 0; break; case 4: P.bus.open = on; break;
        case 5: j.stuck[(int)v] = on ? j.b.csa_bias_v / j.b.adc_vref * j.full : -1; break; default: ok = 0; } put(&ok, 1);
    } else if (op == 'T') { double r[11] = {P.th, P.w, iq, T, g, P.vt, ib, P.Tw, std::max({P.Tf[0], P.Tf[1], P.Tf[2]}), (double)j.powered(), vesc_get("fault")}; put(r, sizeof r);
    } else return 1;
    fflush(stdout); }
  return 0;
} catch (const std::exception &e) { fprintf(stderr, "vescjoint: %s\n", e.what()); return 1; }
