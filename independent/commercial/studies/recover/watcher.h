/* A supervisor for one robot limb of up to six joints. SPDX-License-Identifier: MIT
 * Plain C99, single precision, no heap, no maths library, no operating system. One call per tick (1 ms).
 * It sees only what a small separate board could see: its own angle sensor on each joint, the supply voltage and current, and the messages
 * it overhears on the limb's bus. It never sees a motor's true state. */
#ifndef WATCHER_H
#define WATCHER_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define WT_MAX 6
#define WT_RING 16
enum wt_why { WT_OK, WT_TRACK, WT_FAST, WT_OVER, WT_CROSS, WT_SILENT, WT_DRIVE, WT_VOLTS, WT_AMPS, WT_SENSOR, WT_LIMIT, WT_HOST, WT_NWHY };
/* Three ways to stop, by how much is known (see stop() in watcher.c). */
enum wt_kind { WT_NONE, WT_HOLD, WT_GRIP, WT_NOW };
typedef struct { float track, fast, over, cross, lo, hi; } wt_lim;       /* rad and rad/s at the joint output */
typedef struct {
  int joints, track_n, fast_n, over_n, cross_n, sensor_n, volts_n, amps_n; /* how many in a row: ticks, or replies for cross_n */
  float tick_s, coast_s;      /* coast_s: a command older than this is taken as a hold, as the drive's own time-out does */
  int silent_n;               /* questions in a row that a drive leaves without a reply showing a new control count */
  float host_s;               /* no question at all for this long: the host has stopped */
  float volts, amps;          /* limb supply limits */
  float grip_s, cut_s;        /* time allowed for the brakes to grip; supply cut this long after the reset */
  int always_cut;             /* 1: cut the supply after every reset. 0: only if the joint or the current shows the reset did not work */
  float calm_s;               /* after a pause has begun, `too fast` cannot turn it into a reset for this long: the host stops its plan quicker than the joint can follow. 0: old behaviour */
  float settle_s;             /* when, after a stop, nothing may move any more. 0: twice grip_s */
  wt_lim j[WT_MAX];
} wt_cfg;
typedef struct {
  int enc_ok; float enc;                                  /* own sensor: any whole turn, rad */
  int cmd_new; float cmd_pos, cmd_vel;                    /* overheard command */
  int rep_new; float rep_pos, rep_tau, rep_age_s; int fault; uint32_t count;   /* overheard reply: motor angle and torque in joint units, how old, fault code, control counter */
} wt_joint_in;
typedef struct { int poll; float volts, amps; wt_joint_in j[WT_MAX]; } wt_in;    /* poll: the host's question to all drives was heard this tick */
typedef struct { uint8_t reset[WT_MAX], brake, cut, kick; } wt_out;       /* kick: must keep toggling, or the hardware timer stops the limb */
typedef struct {
  float ang, raw, tau, ref, ref_v, ref_age, vel, ring[WT_RING], seen[5]; uint32_t count; int have, ref_ok, bad, n_track, n_fast, n_over, n_cross, n_lim, miss; float after;
} wt_joint;
typedef struct {
  wt_cfg c; wt_joint j[WT_MAX]; uint32_t tick; int armed, n_volts, n_amps, kind, why, joint, mask; uint32_t t_stop, t_reset; float poll_age, top_volts, top_amps; int top_miss, later; wt_out o;
} wt;                        /* later: the rule that made a stop stronger, or -1 when a joint still moved after it */
void wt_init(wt *w, const wt_cfg *c);
void wt_step(wt *w, const wt_in *in, wt_out *out);        /* outputs latch until wt_init */
#ifdef __cplusplus
}
#endif
#endif
