// SPDX-License-Identifier: MIT. OUR SIMULATION.
// openstack/robot on the interface in fast.h. Included, not copied.
#include "../robot/body.cpp"
#include "fast.h"
namespace {
int own_step(void *p, double h, const double *tau) { return rb_step(p, h, tau, 2); }
int own_push(void *p, int link, const double *f, const double *at) { rb_push(p, link, f, at); return 0; }
int own_felt(void *p, double *f) { f[0] = f[1] = f[2] = 0; for (auto &h : ((Robot *)p)->hits) { f[0] += h.f.x; f[1] += h.f.y; f[2] += h.f.z; } return 0; }
void own_base(void *p, double *b) { double t[13]; rb_get(p, t); std::copy(t, t + 7, b); }
int own_inverse(void *p, const double *q, const double *qd, const double *qdd, double *tau) { double b[13], zero[6] = {}, w[6]; rb_get(p, b); rb_set(p, q, qd, b); rb_inverse(p, qdd, zero, 0, tau, w); return 0; }
}
extern "C" void fb_body(void *robot, int touching, fast_body *o) { *o = {robot, rb_q(robot), rb_qd(robot), own_step, own_push, touching ? own_felt : nullptr, own_base, own_inverse}; }
