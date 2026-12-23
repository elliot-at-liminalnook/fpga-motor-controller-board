/* SPDX-License-Identifier: MIT */
#ifndef WATCHMORE_RULES_H
#define WATCHMORE_RULES_H
#define WM_RING 6
#define WM_SPAN 5
enum { WM_JUMP, WM_SAME, WM_TORQUE, WM_VOLTS, WM_FORCE, WM_GAP, WM_POWER, WM_RULES };
typedef struct {            /* all double, so that Python can fill it. Order: rules.py CFG */
  double ratio, rotor, ohm, period;                                 /* gears; motor inertia seen at the joint, kg m2; set-up resistance; s from one order number to the next. The same for every machine */
  double jump, same;                                                /* rad; orders in a row with the same number */
  double torque, torque_n, volts, volts_n, force, force_n;          /* N.m at the joint, answers in a row; V, answers; N.m, ms */
  double gap, gap_share, gap_acc, wrong_way, still, gap_sum;        /* room for friction: N.m, share of the load, kg m2; share of that room on the side friction cannot explain; rad/s at the joint; N.m s above the room */
  double power;                                                     /* W */
} wm_cfg;
typedef struct { double t, armed, volts, amps, neighbour_a, ang, force, force_age, order_new, order_t, order_q, order_v, order_ff, order_n, reply_new, mode, tau, iq, drive_v, speed; } wm_in;
typedef struct {
  wm_cfg c; double volt[WM_RING], ot, oq, ov, off, on, acc, tau, age, gap, lost, pow, fsum, mt[WM_SPAN + 1], mv[WM_SPAN + 1], mm[WM_SPAN + 1], mf[WM_SPAN + 1], near[WM_RULES];
  int ticks, span, fn, have_order, have_reply, n_same, n_torque, n_volts, n_force, n_power;
} wm;
void wm_init(wm *, const double *); int wm_step(wm *, const wm_in *); void wm_run(const double *, const wm_in *, int, int *, double *);
#endif
