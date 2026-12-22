/* A recorder that sits between the bench and any controller library and changes nothing.
 * SPDX-License-Identifier: MIT
 * It logs only what the drive's own processor holds: raw converter codes, encoder words, its duties, its own
 * estimates and the last command. No true value passes through here.
 *   BM_TAP_INNER  the controller library      BM_TAP_OUT  output file, float32 rows of the columns in COLS (faults.py) */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include "bm_api.h"
static const bm_api *in; static FILE *f; static bm_cmd cmd; static double n;
static int command(const bm_cmd *c) { cmd = *c; return in->command(c); }
static int step(const bm_obs *o, bm_out *u) {
  int r = in->step(o, u); bm_tele t = {0}; if (in->telemetry) in->telemetry(&t);
  float v[] = {(float)n++, o->adc_i[0], o->adc_i[1], o->adc_i[2], o->adc_vbus, o->enc, o->enc_ok, o->enc2, o->enc2_ok, o->aux,
    u->duty[0], u->duty[1], u->duty[2], u->enable, t.id_a, t.iq_a, t.torque_nm, t.pos_rad, t.vel_rad_s, t.vbus_v, t.mode, t.fault,
    o->temp_fet_c, o->temp_motor_c, cmd.pos_rad, cmd.vel_rad_s};
  if (f) fwrite(v, sizeof v, 1, f);
  return r; }
const bm_api *bm_get_api(void) {
  static bm_api a; void *h = dlopen(getenv("BM_TAP_INNER"), RTLD_NOW | RTLD_LOCAL); if (!h) { fprintf(stderr, "%s\n", dlerror()); return NULL; }
  const bm_api *(*g)(void) = (const bm_api *(*)(void))dlsym(h, "bm_get_api"); if (!g) return NULL;
  in = g(); a = *in; a.command = command; a.step = step; const char *p = getenv("BM_TAP_OUT"); f = p ? fopen(p, "wb") : NULL; return &a; }
