// SPDX-License-Identifier: MIT
// One leg of the bench plant through one dead time at (nearly) constant current, against the
// charge formula in Revision E's reve/lab/terminal.hpp at e77d0b5 (extracted into shape.inc).
#include <cstdio>
#include "plant.hpp"
namespace pinned {
#include "shape.inc"
}
int main(int argc, char **argv) {
  const double V = 42, td = 400e-9, vf = .8;
  double worst = 0;
  for (double curve : {0., .3, .6}) for (double C : {1e-9, 6e-9}) for (int hi : {0, 1}) for (double i : {-20., -2., -.7, -.3, -.05, .05, .3, .7, 2., 20.}) {
    bm::Plant p; p.bus.stiff = true; p.bus.vs = V; p.br.c = C; p.br.curve = curve; p.br.vf = vf; p.br.rd = 0; p.br.tc = 0;
    for (double &r : p.br.rds) r = 1e-9;
    p.m.Ld = p.m.Lq = .1; p.m.R = 1e-6; p.m.flux = 0; p.me.imposed = true; p.hmax = 2e-9;  // 0.1 H: the current cannot change
    p.init(V); for (int l = 0; l < 3; ++l) p.set_gate(l, l == 0 && hi ? bm::HI : bm::LO);
    p.y[0] = i; p.y[1] = 0; p.settle();                                                   // angle 0: iq = 0, phase A carries id
    p.t = 0; p.set_gate(0, bm::OFF);
    double area = 0; const int N = 400; for (int k = 0; k < N; ++k) { double a = p.pin(0); p.advance(td / N); area += .5 * (a + p.pin(0)) * td / N; }
    pinned::Shape s{C, curve, vf / V, .5}; double q = s.charge(hi), raw = s.move(q, i, td, V), want = V * s.integral(q, s.clamp(raw), raw) * td;
    double gap = std::fabs(area - want) / V; worst = std::max(worst, gap);
    if (argc > 1) std::printf("%g %g %d %g %.4e %.4e\n", curve, C, hi, i, area, want);
  }
  std::printf("%.3e\n", worst); }
