/* The external card's program for arrangements b, c, d, e and f of GUARD.md. SPDX-License-Identifier: MIT
 * Plain C99, no heap, no maths library. One call per millisecond. It sees only its own angle sensors, the messages it overhears on the limb's
 * bus, and one fault wire per drive. Its central question is not "is the joint where it was told to be" but "is the drive doing what it was
 * told". A push from outside changes the first and not the second. */
#ifndef GUARD_H
#define GUARD_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define GD_MAX 6
#define GD_RING 16
enum gd_why { GD_OK, GD_TRACK, GD_FAST, GD_OVER, GD_CROSS, GD_LAW, GD_SILENT, GD_DRIVE, GD_SENSOR, GD_LIMIT, GD_HOST, GD_WIRE, GD_NWHY };
#define GD_BIT(x) (1u << (x))
/* What the stop is doing. PAUSE: brakes closed, drive keeps holding. DOUBT: brakes closed, torque goes once they grip. OFF: torque removed. */
enum gd_state { GD_RUN, GD_PAUSE, GD_DOUBT, GD_OFF };
typedef struct { float track, fast, over, cross, law, lo, hi, kp, kd, twist, tmax; } gd_lim;  /* joint side: rad, rad/s, N.m; kp, kd: the drive's own gains; twist: rad per N.m of gear wind-up; tmax: largest drive torque */
typedef struct {
  int joints; uint32_t rules;     /* GD_BIT of each rule that is on */
  int graded;                     /* 1: remove torque only on proof plus a joint that still speeds up, or once the brake has gripped. 0: remove at once on proof */
  int vote;                       /* 1: the drive checks its own sensor too. If only the two angles disagree, blame neither: hold and brake, and remove torque only if the joint still moves */
  int track_n, fast_n, over_n, proof_n, sensor_n, silent_n, wire_n;
  float tick_s, coast_s, host_s, grip_s;
  gd_lim j[GD_MAX];
} gd_cfg;
typedef struct {
  int enc_ok; float enc; int cmd_new; float cmd_pos, cmd_vel, cmd_ff, cmd_age_s;
  int rep_new; float rep_pos, rep_vel, rep_tau, rep_age_s; int fault; uint32_t count; int wire;   /* cmd_age_s, rep_age_s: from the bus controller's time stamps. wire: fault wire low (also when cut or the drive is unpowered) */
} gd_joint_in;
typedef struct { int poll; gd_joint_in j[GD_MAX]; } gd_in;
typedef struct { uint8_t reset[GD_MAX], brake, alarm, kick; } gd_out;  /* alarm: a joint moved after the brakes closed although its drive is honest: a weak brake. The drive must keep holding. */
typedef struct {
  float ang, raw, vel, ref, ref_v, ff, ref_age, p_ref, p_v, p_ff, p_age, tau, v_stop, ring[GD_RING], after, seen[6]; uint32_t count;
  int have, ref_ok, bad, miss, n_track, n_fast, n_over, n_cross, n_law, n_lim, n_wire, n_fine, said;      /* n_fine: answers in a row that report no fault while the fault wire is low */
} gd_joint;
typedef struct { gd_cfg c; gd_joint j[GD_MAX]; uint32_t tick, t_stop, t_reset; int armed, state, why, joint, proof, doubt; float poll_age; gd_out o; } gd;
void gd_init(gd *w, const gd_cfg *c);
void gd_step(gd *w, const gd_in *in, gd_out *out);
/* What a healthy drive's torque must be at the moment it was asked, given what it was told and where it says it is. */
float gd_law(const gd_lim *l, float ref, float ref_v, float ff, float age, float coast, float pos, float vel);
#ifdef __cplusplus
}
#endif
#endif
