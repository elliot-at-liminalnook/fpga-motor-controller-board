/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct { int kind, n; uint8_t d[8]; } side_msg;
void side_setup(double ang_div, double kp, double ki, double kd, double kd_proc, double pll);   /* the vendor's position-loop settings, as VESC Tool would write them. pll: bandwidth of its speed estimator, rad/s, 0: as delivered */
void side_law_setup(double pole_pairs, double kt, double i_max, double speed_hz);
int side_law(double t, side_msg *out);
int side_status(int which, uint8_t *b);
int side_frame(double t, int kind, const uint8_t *d, int n, uint8_t *out);
#ifdef __cplusplus
}
#endif
