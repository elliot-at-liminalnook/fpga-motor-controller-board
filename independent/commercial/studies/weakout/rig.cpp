// SPDX-License-Identifier: MIT
// One healthy drive on a motor that turns at a set speed, given hard current orders and supply jumps. The Joint is the one of the falling-joint study, monitor included.
// usage: rig case.json
#include <fstream>
#include <iostream>
#include <sstream>
#include "joint.hpp"
using namespace cap;
int main(int, char **a) { try { std::ifstream f(a[1]); std::stringstream b; b << f.rdbuf(); J c = J::parse(b.str()); Joint x; const uint64_t seed = (uint64_t)c.num("seed", 1); x.load(c.at("joint"), seed);
  x.P.me.bk_on = false; x.P.w = c.num("speed", 0); x.P.me.tconst = 0; struct Ev { double t, v; }; std::vector<Ev> cs, vs; for (auto &e : c.arr("orders")) cs.push_back({e.a[0].n, e.a[1].n}); for (auto &e : c.arr("supply")) vs.push_back({e.a[0].n, e.a[1].n});
  const double end = c.num("duration_s", .06), hold = 2e-3; size_t i = 0, k = 0; double iq = 0, next = 0, worst = 0; int fault = 0; double fault_t = -1; const bool rev = x.kind == "reve"; bm_cmd o{};
  for (double t = 0; t < end; t += 1. / 120000) {
    while (k < vs.size() && vs[k].t <= t) x.P.bus.vs = vs[k++].v; bool send = t >= next; while (i < cs.size() && cs[i].t <= t) { iq = cs[i++].v; send = true; }
    if (send) { next = t + hold; o.mode = t < .004 ? BM_STOP : rev ? BM_IMPEDANCE : BM_CURRENT; o.iq_a = iq; o.id_a = 0; o.ff_nm = iq * x.g.kt_nm_a; x.in.push_back({t, o}); }
    x.until(t + 1. / 120000); if (t > .02) worst = std::max(worst, std::fabs(iq)); if (!fault) { int z = x.own_fault(); if (z) { fault = z; fault_t = t; } } if (fault || x.mon_t >= 0) break; }
  std::cout << "{\"fault\":" << fault << ",\"fault_t\":" << fault_t << ",\"mon_why\":" << x.mon_why << ",\"mon_t\":" << x.mon_t << ",\"mon_n\":" << x.mon_n << ",\"i_peak\":" << x.i_peak << ",\"rejected\":" << x.rejected << ",\"speed\":" << x.P.w << ",\"asked\":" << worst << "}\n"; return 0; } catch (const std::exception &e) { std::cerr << e.what() << '\n'; return 1; } }
