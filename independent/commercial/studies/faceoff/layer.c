/* SPDX-License-Identifier: MIT
 * A thin layer around any bench adapter. The controller library inside is loaded
 * unmodified. The layer sees exactly what a firmware patch would see: raw codes,
 * the encoder word, the user's settings and the current command. Options:
 *   fx_os N      average N readings per control event (N-1 extra conversions,
 *                fx_os_ns apart, the last one at the board's own instant plus
 *                whatever sample_offset_s the case sets). The rounding remainder
 *                is carried to the next event, so no resolution is lost.
 *   fx_split N   PLANT-SIDE: lead 1 is converted N reading intervals after the other two
 *                (SimpleFOC on the G431 board reads its channels in sequence).
 *   fx_dt_ns     add back the pulse width lost to dead time, from the REQUESTED
 *                current, the encoder angle and fx_c_nf of node capacitance.
 *                Formula: reve/controller/commutation.h at e77d0b5, shape 2.
 *   fx_zfrac 1   move each calibrated zero to a whole code plus one half, so that
 *                firmware that rounds the zero down (moteus) errs alike on all three phases, which cancels.
 *   fx_zero_a/b/c, fx_zero_t   PLANT-SIDE test input, not a fix: a zero error
 *                (converter codes) that appears after the drive has started. */
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bm_ext.h"
#ifndef TARGET
#error give -DTARGET="path"
#endif
#define TAU 6.283185307179586
static const bm_api *in; static const bm_ext *ix; static bm_api me; static bm_ext mx;
static int os_n = 1, split; static double os_dt = 250e-9, dt_ns, c_nf, zero[3], zero_t = 1e9, frac_on, frac[3];
static bm_board B; static bm_config C; static bm_cmd K; static double carry[3], zc[3], t_s, w_e, th_prev; static int have_th;
static int32_t avg[3], fw[BM_EXT_MAX][3];

static void load(void) {
  if (in) return;
  void *h = dlopen(TARGET, RTLD_NOW | RTLD_LOCAL);
  if (!h) { fprintf(stderr, "layer: %s\n", dlerror()); exit(3); }
  const bm_api *(*g)(void) = (const bm_api *(*)(void))dlsym(h, "bm_get_api");
  const bm_ext *(*e)(void) = (const bm_ext *(*)(void))dlsym(h, "bm_get_ext");
  if (!g) exit(3);
  in = g(); ix = e ? e() : 0;
}
static int32_t shift(int32_t code, int k) {          /* adds a fractional zero error by carrying the remainder */
  double add = (t_s < zero_t ? 0 : zero[k]) + (frac_on ? frac[k] : 0);
  if (add == 0) return code;
  double x = code + add + zc[k], r = floor(x + .5); zc[k] = x - r; double top = ldexp(1, B.adc_bits) - 1;
  return (int32_t)fmin(fmax(r, 0), top);
}
static void samples(const int32_t (*c)[3], int n) {
  if (ix) { for (int j = 0; j < n; ++j) for (int k = 0; k < 3; ++k) fw[j][k] = shift(c[j][k], k); ix->samples((const int32_t (*)[3])fw, n); return; }
  for (int k = 0; k < 3; ++k) { double s = 0; const int j0 = k ? 0 : n - os_n; for (int j = 0; j < os_n; ++j) s += c[j0 + j][k]; s = s / os_n + carry[k]; avg[k] = (int32_t)floor(s + .5); carry[k] = os_n > 1 ? s - avg[k] : 0; }
}
static int init(const bm_board *b, const bm_config *c) {
  B = *b; C = *c; for (int k = 0; k < 3; ++k) frac[k] = floor(c->adc_offset_code[k]) + .5 - c->adc_offset_code[k]; t_s = 0; have_th = 0; w_e = 0; memset(&K, 0, sizeof K); memset(carry, 0, sizeof carry); memset(zc, 0, sizeof zc);
  return in->init(b, c);
}
static int command(const bm_cmd *k) { K = *k; return in->command(k); }
static double moved(double aid, double q, double gap) {  /* volt-seconds, as a fraction of the bus, gained while the gap lasts */
  if (aid <= 0) return 0;
  double x = aid * gap / q; return x < 1 ? .5 * x * gap : gap - .5 * gap / x;
}
static void correct(const bm_obs *o, bm_out *u) {
  double iq = K.mode == BM_TORQUE ? K.torque_nm / C.kt_nm_a : K.mode == BM_CURRENT ? K.iq_a : 0;
  double Tp = 1 / B.pwm_hz, h = B.control_halves * .5 * Tp, gap = dt_ns * 1e-9, bus = o->adc_vbus * B.adc_vref / ldexp(1, B.adc_bits) * B.vbus_scale;
  if (!(bus > 1) || C.vbus_nominal > 0) bus = C.vbus_nominal;   /* some adapters do not model the bus divider */
  double th = C.pole_pairs * C.enc_sign * TAU * (o->enc + .5) / C.enc_cpr + C.enc_elec_offset_rad;
  if (have_th) { double d = remainder(th - th_prev, TAU); w_e += (d / h - w_e) * fmin(1, h / 1e-3); }
  th_prev = th; have_th = 1;
  if (!u->enable || u->brake || !(gap > 0)) return;
  double mid = th + w_e * (B.latch_halves * .5 * Tp + .5 * h), d[3], area[3], q = fmax(c_nf * 1e-9 * bus, 1e-12);
  for (int k = 0; k < 3; ++k) d[k] = u->duty[k];
  for (int j = 0; j < 3; ++j) {
    int e = C.phase_swap && j ? 3 - j : j;              /* electrical phase carried by lead j */
    double now = iq * cos(mid + TAU / 4 - e * TAU / 3), m = 0;
    for (int k = 0; k < 3; ++k) { area[k] = .5 * (fmax(d[k] - d[j], 0) - d[k] * (1 - d[j])); m += area[k] / 3; }
    double ripple = (area[j] - m) * bus * Tp / C.l_h;   /* current above its mean when lead j switches on */
    double up = gap - moved(-(now + ripple), q, gap), down = gap - moved(now - ripple, q, gap);
    if (d[j] > 0 && d[j] < 1) u->duty[j] = fmin(fmax(d[j] + (up - down) / Tp, 0), 1);
  }
}
static int step(const bm_obs *o, bm_out *u) {
  bm_obs x = *o;
  for (int k = 0; k < 3; ++k) { if (!ix && os_n + split > 1) x.adc_i[k] = avg[k]; x.adc_i[k] = ix ? fw[ix->n_samples - 1][k] : shift(x.adc_i[k], k); }
  t_s += B.control_halves * .5 / B.pwm_hz;
  int r = in->step(&x, u); if (dt_ns > 0) correct(o, u); return r;
}
static int option(const char *k, double v) {
  if (!strcmp(k, "fx_os")) { if (v < 1 || v > BM_EXT_MAX) return -1; os_n = (int)v; return 0; }
  if (!strcmp(k, "fx_split")) { if (v < 0 || v > 64) return -1; split = (int)v; return 0; }
  if (!strcmp(k, "fx_os_ns")) { os_dt = v * 1e-9; return 0; }
  if (!strcmp(k, "fx_dt_ns")) { dt_ns = v; return 0; }
  if (!strcmp(k, "fx_c_nf")) { c_nf = v; return 0; }
  if (!strcmp(k, "fx_zfrac")) { frac_on = v; return 0; }
  if (!strcmp(k, "fx_zero_t")) { zero_t = v; return 0; }
  if (!strncmp(k, "fx_zero_", 8) && k[8] >= 'a' && k[8] <= 'c' && !k[9]) { zero[k[8] - 'a'] = v; return 0; }
  return in->set_option ? in->set_option(k, v) : -1;
}
const bm_api *bm_get_api(void) {
  load(); me = *in; me.init = init; me.command = command; me.step = step; me.set_option = option; return &me;
}
const bm_ext *bm_get_ext(void) { load(); mx = ix ? *ix : (bm_ext){BM_ABI, os_n + split, os_dt, 0}; mx.samples = samples; return &mx; }
