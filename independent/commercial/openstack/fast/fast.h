/* SPDX-License-Identifier: MIT
   What a contributor implements to add a second drive or another physics engine to the compiled test runner.
   Plain C, SI units. A call that returns int returns 0 for "done" and anything else for "cannot" or "failed". Unused pointers may be null
   only where this file says so. docs/independent-commercial/topics/ENGINE.md explains each part. */
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

typedef struct { double t; uint32_t id; int32_t port, len; uint8_t data[64]; } fast_frame;      /* one bus message. t: when it was, or can be, on the wire */

/* Addresses follow the moteus: bits 0 to 6 of id say who a message is for, bits 8 to 14 who sent it, 0x8000 asks for a reply. A drive with
   other addresses translates them in its codec and its simulated half. */

/* --- 1. The host's side of one drive's messages. Everything at the MOTOR shaft: rad, rad/s, N.m. The runner does gear ratio, sign and zero. */
typedef struct { double pos, vel, ff, kp_scale, kd_scale, max_torque, timeout_s; } fast_command;
enum { FAST_OK, FAST_TIMEOUT, FAST_OVERTEMP, FAST_VOLTAGE, FAST_OVERCURRENT, FAST_ENCODER, FAST_DRIVER, FAST_OVERLOAD, FAST_CONFIG, FAST_MOTION, FAST_UNKNOWN };
enum { FAST_OFF = 0, FAST_RUNNING = 1, FAST_OTHER = 2 };
typedef struct { double pos, vel, torque, amps, volts, temp_c; int32_t mode, code, fault, run, tag; } fast_state;      /* mode, code: the drive's own numbers. fault, run: from the lists above. NaN: not told */
typedef struct fast_codec {
  void *self; int32_t tags;                                                                     /* how many different marks a request can carry and its reply shows, 1 if none */
  int (*command)(void *self, int tag, const fast_command *c, fast_frame *out);
  int (*stop)(void *self, int tag, fast_frame *out);                                            /* transistors off, old fault cleared, reply wanted */
  int (*ask)(void *self, int tag, fast_frame *out);                                             /* no command, reply wanted */
  int (*read)(void *self, const fast_frame *in, fast_state *out);                               /* nonzero: damaged or not a reply */
} fast_codec;

/* --- 2. One simulated drive, motor and gear. Joint side, in the joint's own direction. */
enum { FAST_ENC_FREEZE, FAST_ENC_JUMP, FAST_HANG, FAST_GATE_OFF, FAST_SUPPLY_CUT, FAST_PHASE_DEAD };
#define FAST_TRUTH 11                      /* what is recorded and never shown to a script: rotor_rad rotor_rad_s iq_a motor_nm gear_nm bus_v bus_a winding_c fet_c enabled fault */
typedef struct { double lead_ohm, cap_f, load_a; } fast_power;                                  /* wire to the drive, its capacitor, mean current its bridge took in the last step */
typedef struct fast_drive {
  void *self;
  int (*advance)(void *self, double t_end, double q, double qd, double *tau);                   /* q, qd held for the step; tau is the MEAN gear torque over it */
  int (*push)(void *self, const fast_frame *in);                                                /* in->t may lie inside the coming step */
  int (*pop)(void *self, double now, fast_frame *out);                                          /* 1: one reply written, call again. 0: no more */
  int (*fault)(void *self, int kind, int on, double value);
  void (*truth)(void *self, double *out);
  int (*power)(void *self, fast_power *out);                                                    /* these two may be null: then no shared supply */
  int (*set_power)(void *self, double rail_v, double cap_v);                                    /* supply for the next step, and the drive's capacitor now */
} fast_drive;

/* --- 3. The bodies. Joints in URDF file order. q and qd must stay at the same address and always hold the present state. */
typedef struct fast_body {
  void *self; const double *q, *qd;
  int (*step)(void *self, double h, const double *tau);
  int (*push)(void *self, int link, const double *force, const double *point);                  /* world force, held until changed */
  int (*felt)(void *self, double *force);                                                       /* sum of contact forces in the last step. Null: nothing to touch */
  void (*base)(void *self, double *xyz_quat);                                                   /* 7 numbers, w last. Null as above */
  int (*inverse)(void *self, const double *q, const double *qd, const double *qdd, double *tau);      /* only the script's own model needs it */
} fast_body;
#ifdef __cplusplus
}
#endif
