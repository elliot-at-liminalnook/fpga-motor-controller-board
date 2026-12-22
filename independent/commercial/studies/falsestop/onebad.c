/* SPDX-License-Identifier: MIT for this file; it runs the project's own reader, tracker and current loop (snap/reve, commit e77d0b5) and our jump check (snap/guard/drivecheck.c).
 * What do they do with a few bad angle readings in a row? usage: onebad KIND LENGTH ERROR_RAD SPEED_RAD_S     KIND: angle (wrong value, good parity) | parity | flag | missing
 * 20,000 readings a second, as track.h says. Prints: code latched by Revision E's tracker, tick after the first bad reading; whether our jump check, at 15 kHz, fires. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "snap/reve/track.h"
#include "snap/guard/drivecheck.h"
#define TURN 6.283185307179586
static unsigned word(double th) { th -= TURN * floor(th / TURN); return (unsigned)(th / TURN * 16384) & 0x3fffu; }
int main(int n, char **a) { if (n < 5) return 2; const char *k = a[1]; const int len = atoi(a[2]); const double err = atof(a[3]), speed = atof(a[4]);
  static ETracker g; memset(&g, 0, sizeof g); g.kind = EA_AS5047; g.pairs = 7; g.transport_us = 1; g.algorithm = ET_QUADRATIC; g.encoder_sign = 1; g.phase_sign = 1; g.delay = -.02f; g.rate = .125f; g.max_step = .2f;      /* as adapters/reve/reve_adapter.c */
  if (!e_table_valid(&g)) { fprintf(stderr, "onebad: table refused\n"); return 3; } ETrackState s; memset(&s, 0, sizeof s); EEstimate e; int at = -1; unsigned why = 0; const int T0 = 1000;
  for (int t = 1; t < 3000 && at < 0; ++t) { const double th = speed * t * 5e-5; const int bad = t >= T0 && t < T0 + len; EAngleArrival w; memset(&w, 0, sizeof w); unsigned x = word(th + (bad && !strcmp(k, "angle") ? err : 0)); if (bad && !strcmp(k, "flag")) x |= 0x4000u; x |= e_odd16(x) << 15; if (bad && !strcmp(k, "parity")) x ^= 1;
    w.kind = EA_AS5047; w.serial = (unsigned)t; w.capture = 50u * (unsigned)t; w.received = w.capture + 1; w.length = 2; w.data[0] = (uint8_t)(x >> 8); w.data[1] = (uint8_t)x;
    why = e_track(&g, &s, bad && !strcmp(k, "missing") ? 0 : &w, 50u * (unsigned)t + 1, .5f, &e); if (why && why != ET_WARM) at = t - T0; }
  dc_cfg c = {.dt = 1 / 15000.f, .max_speed = 130, .r = .044f, .l = 16e-6f, .flux = .00762f, .emf_lim = 1e9f, .r_tol = 0, .sum_lim = 1e9f, .pp = 7, .jump_n = 10, .emf_n = 30, .sum_n = 10}; dc D; dc_init(&D, &c); int jump = 0;
  for (int t = 1; t < 3000; ++t) { const int bad = t >= T0 && t < T0 + len && !strcmp(k, "angle"); double x = word(speed * t / 15000. + (bad ? err : 0)) * TURN / 16384; if (x > TURN / 2) x -= TURN; jump |= dc_judge(&D, (float)x, 0, 0, 0) == DC_JUMP; }
  printf("{\"reve_code\":%u,\"reve_tick\":%d,\"jump_check\":%d}\n", at < 0 ? 0 : why, at, jump); return 0; }
