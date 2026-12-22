/* SPDX-License-Identifier: MIT. Our short model of one moteus drive, motor and gear, 25 us steps. Stand-in for openstack/twin level "joint".
   Left out: bridge effects, bus voltage and its limit, heat, cogging, drive faults. In a wrong electrical angle only the lost torque is modelled. */
#include <math.h>
typedef struct {
  double N, K, D, lash, f0, f1, J, kt, R, L, pp, tmax, kp, kd, wc, wn;                 /* fixed */
  double th, w, p, v, cur, sum, goal, vel, ff, ks, ds, cap, dog, heard, jump, held, hung, gear, motor, mode, frozen, hang, dead, wake, line[4];
} S;
static double clip(double x, double a) { return x < -a ? -a : x > a ? a : x; }
void stub_step(S *s, double t, double dt, double q, double qd, double share, double *tau) {
  const double real = s->frozen ? s->held : s->th, lsb = 2 * M_PI / 16384, e = floor((real + s->jump) / lsb) * lsb - s->p;
  s->p += dt * (s->v + 2 * s->wn * e); s->v += dt * s->wn * s->wn * e;                 /* angle and speed filter, fw/motor_position.h:832 */
  if (s->mode == 3 && t >= s->wake) s->mode = 10;                                      /* the drive first measures its current sensors' zero, without torque */
  if (s->mode == 10 && t - s->heard > s->dog) s->mode = 11;
  const int on = s->mode == 10; if (on) s->goal += dt * s->vel;
  double want = on ? s->kp * s->ks * (s->goal - s->p) + s->kd * s->ds * (s->vel - s->v) + s->ff : s->mode == 11 ? -s->kd * s->ds * s->v : 0;   /* default time-out: hold zero speed, fw/bldc_servo_structs.h:654 */
  want = clip(want, s->cap);
  /* the maker's current loop: gains from pid_dq_hz (fw/bldc_servo_control.h:485), resistance and TARGET speed fed forward (:1171-1184) */
  const double ask = s->line[0] / s->kt, lag = ask - s->cur; s->line[0] = s->line[1]; s->line[1] = s->line[2]; s->line[2] = want;              /* 75 us from sample to voltage */
  s->sum += dt * s->wc * s->R * lag; s->cur += dt * (s->wc * s->L * lag + s->sum + s->R * lag - s->kt / 1.5 * (s->w - (on ? s->vel : 0))) / s->L;
  double tm = s->kt * s->cur * cos(s->pp * (real + s->jump - s->th));                  /* a wrong angle turns the current away from the magnet */
  if (s->hang) tm = s->hung * cos(s->pp * (s->th - s->held)) - s->kt * s->kt / 1.5 / s->R * s->w;                                              /* last voltages stay on: a fixed magnetic direction */
  if (s->dead) tm = 0;
  const double tw = s->th / s->N - q, z = tw - clip(tw, s->lash / 2); double f = s->K * z + s->D * (s->w / s->N - qd); if (f * z <= 0) f = 0;
  const double w = s->w + dt * (tm - f / s->N) / s->J, drag = dt * (s->f0 + s->f1 * fabs(f)) / s->N / s->J;
  s->w = fabs(w) <= drag ? 0 : w - copysign(drag, w); s->th += dt * s->w; s->motor = tm; *tau += f * share;
}
