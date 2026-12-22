/* SPDX-License-Identifier: MIT. A made-up drive and a made-up physics engine, in plain C, to copy from. Not a model of any product.
   Both halves of the drive are here: what the host sends and reads, and a simulated drive that answers. Message: one letter, then float32.
   Compiled and run by tests/test_openstack_fast_example.py. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include "../fast.h"

/* --- 1. host side */
static void put(uint8_t *d, double v) { float f = (float)v; memcpy(d, &f, 4); }
static double get(const uint8_t *d) { float f; memcpy(&f, d, 4); return f; }
typedef struct { int id; } host;
static int note(void *p, char letter, int len, fast_frame *o) { memset(o, 0, sizeof *o); o->id = 0x8000 | ((host *)p)->id; o->len = len; o->data[0] = letter; return 0; }
static int h_command(void *p, int tag, const fast_command *c, fast_frame *o) { (void)tag; note(p, 'C', 32, o); const double v[7] = {c->pos, c->vel, c->ff, c->kp_scale, c->kd_scale, c->max_torque, c->timeout_s}; for (int i = 0; i < 7; ++i) put(o->data + 1 + 4 * i, v[i]); return 0; }
static int h_stop(void *p, int tag, fast_frame *o) { (void)tag; return note(p, 'S', 1, o); }
static int h_ask(void *p, int tag, fast_frame *o) { (void)tag; return note(p, 'A', 1, o); }
static int h_read(void *p, const fast_frame *f, fast_state *o) { (void)p; if (f->len != 16 || f->data[0] != 'R') return -1; const int on = f->data[1]; fast_state s = {get(f->data + 2), get(f->data + 6), get(f->data + 10), NAN, NAN, NAN, on, 0, on == 2 ? FAST_TIMEOUT : FAST_OK, on == 1 ? FAST_RUNNING : on ? FAST_OTHER : FAST_OFF, 0}; *o = s; return 0; }

/* --- 2. a simulated drive: a spring and a damper on a massless motor behind a rigid gear */
typedef struct { int id, on, due; double ratio, kp, kd, t, heard, q, qd, tau, back; fast_command c; } drive;
static int d_advance(void *p, double te, double q, double qd, double *tau) {
  drive *d = p; if (d->on == 1 && te - d->heard > d->c.timeout_s) d->on = 2; double m = 0;
  if (d->on == 1) m = d->c.kp_scale * d->kp * (d->c.pos + d->c.vel * (te - d->heard) - q * d->ratio) + d->c.kd_scale * d->kd * (d->c.vel - qd * d->ratio) + d->c.ff; else if (d->on == 2) m = -d->kd * qd * d->ratio;
  if (fabs(m) > d->c.max_torque) m = copysign(d->c.max_torque, m);
  d->q = q; d->qd = qd; d->tau = m; d->t = te; *tau = m * d->ratio; return 0; }
static int d_push(void *p, const fast_frame *f) { drive *d = p; if (f->data[0] == 'S') d->on = 0; else if (f->data[0] == 'C') { double *v = &d->c.pos; for (int i = 0; i < 7; ++i) v[i] = get(f->data + 1 + 4 * i); d->on = 1; d->heard = f->t; } else if (f->data[0] != 'A') return -1; d->due = 1; d->back = f->t + 1e-4; return 0; }
static int d_pop(void *p, double now, fast_frame *o) { drive *d = p; if (!d->due || d->back > now) return 0; d->due = 0; memset(o, 0, sizeof *o); o->t = d->back; o->id = (uint32_t)d->id << 8; o->len = 16; o->data[0] = 'R'; o->data[1] = (uint8_t)d->on; put(o->data + 2, d->q * d->ratio); put(o->data + 6, d->qd * d->ratio); put(o->data + 10, d->tau); return 1; }
static int d_fault(void *p, int kind, int on, double value) { (void)p, (void)kind, (void)on, (void)value; return -1; }      /* an honest "cannot" */
static void d_truth(void *p, double *o) { drive *d = p; for (int i = 0; i < FAST_TRUTH; ++i) o[i] = NAN; o[0] = d->q * d->ratio; o[1] = d->qd * d->ratio; o[3] = d->tau; o[4] = d->tau * d->ratio; o[9] = d->on; o[10] = 0; }

/* --- 3. a physics engine for one swinging link: J q'' = tau - (a sin q + b cos q) */
typedef struct { double q, qd, J, a, b; } link1;
static double pull(link1 *l, double q) { return l->a * sin(q) + l->b * cos(q); }
static int b_step(void *p, double h, const double *tau) { link1 *l = p; const double v = l->qd + h * (tau[0] - pull(l, l->q + h / 2 * l->qd)) / l->J; l->q += h * (l->qd + v) / 2; l->qd = v; return !(fabs(v) < 1e5); }
static int b_push(void *p, int i, const double *f, const double *at) { (void)p, (void)i, (void)f, (void)at; return -1; }
static int b_inverse(void *p, const double *q, const double *qd, const double *qdd, double *tau) { (void)qd; link1 *l = p; tau[0] = l->J * qdd[0] + pull(l, q[0]); return 0; }

void second_codec(int id, fast_codec *o) { host *h = calloc(1, sizeof *h); h->id = id; fast_codec c = {h, 1, h_command, h_stop, h_ask, h_read}; *o = c; }
void second_drive(int id, double ratio, double kp, double kd, double q0, fast_drive *o) { drive *d = calloc(1, sizeof *d); d->id = id; d->ratio = ratio; d->kp = kp; d->kd = kd; d->q = q0; fast_drive v = {d, d_advance, d_push, d_pop, d_fault, d_truth, 0, 0}; *o = v; }
void second_body(double J, double a, double b, double q0, fast_body *o) { link1 *l = calloc(1, sizeof *l); l->J = J; l->a = a; l->b = b; l->q = q0; fast_body v = {l, &l->q, &l->qd, b_step, b_push, 0, 0, b_inverse}; *o = v; }
