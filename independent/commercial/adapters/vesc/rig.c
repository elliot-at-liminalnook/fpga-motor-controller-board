/* SPDX-License-Identifier: GPL-3.0-or-later
 * Small simulated motor bench for testing the VESC adapter. OUR SIMULATION, not a
 * measurement. It exists so that adapters/vesc can be tested without the shared
 * bench, and so that the vendor's own commissioning routines have a motor to detect.
 *
 * Model: three phases, star point free, one inductance (Ld = Lq = L), sinusoidal
 * back-EMF, ideal switches with zero drop, dead time as real gate intervals with
 * diode conduction, rigid rotor with viscous and Coulomb friction, stiff bus.
 * Left out: FET and diode drops, saturation, cogging, amplifier bandwidth, bus sag.
 * Current is positive into the motor. Electrical angle = pp*theta. */
#define _GNU_SOURCE
#include "bm_api.h"
#include "vesc_ext.h"
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define PI 3.14159265358979323846
#define S3 0.86602540378443864676

typedef struct {
  /* motor and load */
  double r, l, flux, j, b, tc, load; int pp; double vbus;
  /* sensor chain */
  double noise_lsb, off_code[3], gain_err[3]; uint32_t enc_cpr; int enc_sign; double enc_zero_rad; int phase_swap;
  double dead_s;            /* actual gate dead time */
  int locked;               /* 1: rotor held */
  double spin_rad_s;        /* locked==2: driven at this speed */
  int enc_ok, drv_fault; double temp_fet, temp_motor;
  double k_hold, d_hold;    /* external spring for stiffness tests, Nm/rad about hold_pos */
  double hold_pos;
} rig_par;

static rig_par P;
static double ia[3], th, w, t_sim, T_el;
static double duty_now[3]; static int st_now[3];
static uint64_t rs = 88172645463325252ull;
static void *so;
static const bm_api *(*get_api)(void); static const bm_api *A;
static double (*half_period)(void); static void (*phase_state)(int *); static void (*phase_volts)(const double *, double);
static void (*drv_fault)(int);
static bm_board B; static uint32_t seq; static bm_out out; static bm_obs obs;
/* running averages over a window, true values */
static double acc[8], acc_t; static double vfilt[3]; static double ipk; static double iq_true_s, id_true_s;
#define NLOG 12
static double *logv; static long logn, logcap; static int logdec = 1;

static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * 0x1p-53; }
static double gauss(void) { return sqrt(-2 * log(1 - rnd())) * cos(2 * PI * rnd()); }

/* phase x of the MOTOR is wired to controller output leg[x] */
static int leg(int x) { return P.phase_swap && x ? 3 - x : x; }
static void emf(double *e) {
  double a = P.pp * th, k = P.flux * P.pp * w;
  e[0] = -k * sin(a); e[1] = -k * sin(a - 2 * PI / 3); e[2] = -k * sin(a + 2 * PI / 3);
}
static double torque(void) {
  double a = P.pp * th;
  return -P.pp * P.flux * (ia[0] * sin(a) + ia[1] * sin(a - 2 * PI / 3) + ia[2] * sin(a + 2 * PI / 3));
}
static void dq(double *d, double *q) {
  double a = P.pp * th, al = (2 * ia[0] - ia[1] - ia[2]) / 3, be = (ia[1] - ia[2]) / (2 * S3);
  *d = al * cos(a) + be * sin(a); *q = be * cos(a) - al * sin(a);
}
/* g[x]: 0 low FET on, 1 high FET on, 2 both off */
static void sub(double h, const int *g, double *vt) {
  double e[3], v[3], di[3]; int on[3]; emf(e);
  for (int x = 0; x < 3; x++) {
    if (g[x] == 2) { on[x] = fabs(ia[x]) > 1e-9; v[x] = ia[x] > 0 ? 0 : P.vbus; }
    else { on[x] = 1; v[x] = g[x] ? P.vbus : 0; }
  }
  for (int pass = 0; pass < 4; pass++) {
    int n = on[0] + on[1] + on[2]; double vn = 0;
    if (n < 2) {                       /* at most one conducting leg: no path */
      double ref = n ? 0 : 0.5 * P.vbus;
      for (int x = 0; x < 3; x++) if (n && on[x]) ref = v[x] - e[x];
      int hit = 0;
      if (n == 0) { /* all open: conduct only if line EMF exceeds the bus */
        int hi = 0, lo = 0; for (int x = 1; x < 3; x++) { if (e[x] > e[hi]) hi = x; if (e[x] < e[lo]) lo = x; }
        if (e[hi] - e[lo] > P.vbus) { on[hi] = on[lo] = 1; v[hi] = P.vbus; v[lo] = 0; hit = 1; }
        ref = 0.5 * P.vbus - 0.5 * (e[hi] + e[lo]);
      } else for (int x = 0; x < 3; x++) if (!on[x]) {
        double u = ref + e[x];
        if (u > P.vbus + 1e-9) { on[x] = 1; v[x] = P.vbus; hit = 1; } else if (u < -1e-9) { on[x] = 1; v[x] = 0; hit = 1; }
      }
      if (hit) continue;
      for (int x = 0; x < 3; x++) { di[x] = 0; ia[x] = 0; if (!on[x]) v[x] = ref + e[x]; }
      goto apply;
    }
    for (int x = 0; x < 3; x++) if (on[x]) vn += (v[x] - e[x] - P.r * ia[x]) / n;
    int hit = 0;
    for (int x = 0; x < 3; x++) if (!on[x]) {
      double u = vn + e[x];
      if (u > P.vbus + 1e-9) { on[x] = 1; v[x] = P.vbus; hit = 1; } else if (u < -1e-9) { on[x] = 1; v[x] = 0; hit = 1; }
    }
    if (hit) continue;
    for (int x = 0; x < 3; x++) {
      if (on[x]) di[x] = (v[x] - vn - e[x] - P.r * ia[x]) / P.l;
      else { di[x] = 0; v[x] = vn + e[x]; }
    }
    goto apply;
  }
  for (int x = 0; x < 3; x++) di[x] = 0;
apply:
  /* a diode current stops at zero */
  for (int x = 0; x < 3; x++) if (g[x] == 2 && on[x] && fabs(ia[x]) > 1e-9 && ia[x] * (ia[x] + h * di[x]) <= 0) {
    double f = -ia[x] / (h * di[x]);   /* 0..1 of this substep */
    double hh = f * h;
    if (hh > 1e-12 && h - hh > 1e-12) { sub(hh, g, vt); ia[x] = 0; sub(h - hh, g, vt); return; }
  }
  double tau0 = torque();
  for (int x = 0; x < 3; x++) { ia[x] += h * di[x]; if (g[x] == 2 && !on[x]) ia[x] = 0; }
  double s = (ia[0] + ia[1] + ia[2]); int n = on[0] + on[1] + on[2];
  if (n) for (int x = 0; x < 3; x++) if (on[x]) ia[x] -= s / n;
  for (int x = 0; x < 3; x++) vt[x] += v[x] * h;
  double tau = 0.5 * (tau0 + torque()); T_el = tau;
  if (P.locked == 1) w = 0;
  else if (P.locked == 2) { w = P.spin_rad_s; th += h * w; }
  else {
    double ext = -P.load - P.b * w + (P.k_hold > 0 ? -P.k_hold * (th - P.hold_pos) - P.d_hold * w : 0);
    double net = tau + ext, wn = w + h * net / P.j;
    if (P.tc > 0) {                    /* Coulomb friction with stiction */
      double dv = h * P.tc / P.j; wn = wn > dv ? wn - dv : wn < -dv ? wn + dv : 0;
    }
    th += 0.5 * h * (w + wn); w = wn;
  }
  double d, q; dq(&d, &q);
  acc[0] += d * h; acc[1] += q * h; acc[2] += tau * h; acc[3] += th * h; acc[4] += w * h;
  acc[5] += ia[0] * h; acc[6] += ia[1] * h; acc[7] += ia[2] * h; acc_t += h;
  for (int x = 0; x < 3; x++) if (fabs(ia[x]) > ipk) ipk = fabs(ia[x]);
  t_sim += h;
}
/* One half period: rising (V0 centre -> V7 centre) or falling. */
static void half(double H, int falling) {
  double te[3], ev[16]; int ne = 0; double vt[3] = { 0, 0, 0 };
  for (int x = 0; x < 3; x++) {
    double d = duty_now[leg(x)]; te[x] = falling ? H * d : H * (1 - d);
    ev[ne++] = te[x]; ev[ne++] = te[x] + P.dead_s;
  }
  static double carry[3]; static int carry_g[3];   /* dead time running over the boundary */
  for (int x = 0; x < 3; x++) if (carry[x] > 0) ev[ne++] = carry[x];
  ev[ne++] = H;
  for (int i = 1; i < ne; i++) for (int k = i; k > 0 && ev[k] < ev[k - 1]; k--) { double s = ev[k]; ev[k] = ev[k - 1]; ev[k - 1] = s; }
  double t = 0;
  for (int i = 0; i < ne && t < H; i++) {
    double e = ev[i] > H ? H : ev[i]; if (e - t < 1e-13) continue;
    double m = 0.5 * (t + e); int g[3];
    for (int x = 0; x < 3; x++) {
      int s = st_now[leg(x)];
      if (s == VESC_OFF) { g[x] = 2; continue; }
      if (s == VESC_LOW) { g[x] = 0; continue; }
      int before = falling ? 1 : 0;
      double d = duty_now[leg(x)];
      if (d <= 0) { g[x] = 0; continue; }
      if (d >= 1) { g[x] = 1; continue; }
      g[x] = m < te[x] ? before : m < te[x] + P.dead_s ? 2 : !before;
      if (carry[x] > 0 && m < carry[x]) g[x] = 2;
    }
    double span = e - t; int k = (int)ceil(span / 1.5e-6); for (int n = 0; n < k; n++) sub(span / k, g, vt);
    t = e;
  }
  for (int x = 0; x < 3; x++) { double c = te[x] + P.dead_s - H; carry[x] = st_now[leg(x)] == VESC_PWM && c > 0 ? c : 0; carry_g[x] = 0; }
  (void)carry_g;
  /* board phase filter: average of the last period, as a first-order filter */
  for (int x = 0; x < 3; x++) vfilt[leg(x)] += (vt[x] / H - vfilt[leg(x)]) * (1 - exp(-H / 33e-6));
}
static int32_t adc(double v) { double c = floor(v / B.adc_vref * ((1 << B.adc_bits) - 1) + 0.5); int m = (1 << B.adc_bits) - 1; return c < 0 ? 0 : c > m ? m : (int32_t)c; }
static void sample(void) {
  double lsb = B.adc_vref / ((1 << B.adc_bits) - 1);
  obs.seq = seq;
  for (int x = 0; x < 3; x++) {
    int k = leg(x);
    double v = ia[x] * B.shunt_ohm * B.csa_gain * (1 + P.gain_err[k]) + P.off_code[k] * lsb + P.noise_lsb * lsb * gauss();
    obs.adc_i[k] = adc(v);
  }
  obs.adc_vbus = adc(P.vbus / B.vbus_scale);
  double a = P.enc_sign * th / (2 * PI) + P.enc_zero_rad / (2 * PI); a -= floor(a);
  obs.enc = (uint32_t)(a * P.enc_cpr); if (obs.enc >= P.enc_cpr) obs.enc = P.enc_cpr - 1;
  obs.enc_ok = P.enc_ok; obs.temp_fet_c = P.temp_fet; obs.temp_motor_c = P.temp_motor;
}

rig_par *rig_params(void) { return &P; }
int rig_load(const char *path) {
  P = (rig_par){ .r = 0.05, .l = 20e-6, .flux = 0.005, .j = 5e-5, .b = 1e-5, .pp = 7, .vbus = 24, .noise_lsb = 0.7,
    .off_code = { 2047.5, 2047.5, 2047.5 }, .enc_cpr = 1u << 17, .enc_sign = 1, .dead_s = 357e-9, .enc_ok = 1,
    .temp_fet = 25, .temp_motor = 25 };
  so = dlopen(path, RTLD_NOW | RTLD_LOCAL);
  if (!so) { fprintf(stderr, "%s\n", dlerror()); return -1; }
  get_api = (const bm_api *(*)(void))dlsym(so, "bm_get_api"); A = get_api();
  half_period = (double (*)(void))dlsym(so, "vesc_half_period");
  phase_state = (void (*)(int *))dlsym(so, "vesc_phase_state");
  phase_volts = (void (*)(const double *, double))dlsym(so, "vesc_phase_volts");
  drv_fault = (void (*)(int))dlsym(so, "vesc_drv_fault");
  A->board(&B); return 0;
}
void rig_board(bm_board *b) { A->board(&B); *b = B; }
int rig_option(const char *k, double v) { return A->set_option(k, v); }
int rig_init(const bm_config *c) { A->board(&B); return A->init(&B, c); }
int rig_begin(void) { A->board(&B); return ((int (*)(void))dlsym(so, "vesc_begin"))(); }
int rig_booted(void) { return ((int (*)(void))dlsym(so, "vesc_booted"))(); }
int rig_configure(const bm_config *c) { return ((int (*)(const bm_config *))dlsym(so, "vesc_configure"))(c); }
int rig_command(const bm_cmd *c) { return A->command(c); }
void rig_tele(bm_tele *t) { A->telemetry(t); }
double rig_get(const char *k) { return ((double (*)(const char *))dlsym(so, "vesc_get"))(k); }
int rig_job(const char *n, double a, double b) { return ((int (*)(const char *, double, double))dlsym(so, "vesc_job"))(n, a, b); }
int rig_job_done(double *r) { return ((int (*)(double *))dlsym(so, "vesc_job_done"))(r); }
void rig_verbose(int v) { ((void (*)(int))dlsym(so, "vesc_verbose"))(v); }
/* log: every logdec-th half period. Columns: t id iq T th w ia iq_ctl st0 enable duty0 codeA */
void rig_log(long cap, int dec) { free(logv); logv = cap ? malloc(sizeof(double) * NLOG * cap) : 0; logcap = cap; logn = 0; logdec = dec < 1 ? 1 : dec; }
const double *rig_logv(void) { return logv; }
long rig_logn(void) { return logn; }
void rig_avg(double *v) { for (int i = 0; i < 8; i++) v[i] = acc_t > 0 ? acc[i] / acc_t : 0; v[8] = acc_t; v[9] = ipk; memset(acc, 0, sizeof acc); acc_t = 0; ipk = 0; }
void rig_state(double *v) { double d, q; dq(&d, &q); v[0] = t_sim; v[1] = d; v[2] = q; v[3] = T_el; v[4] = th; v[5] = w; v[6] = ia[0]; v[7] = ia[1]; v[8] = ia[2]; }
void rig_set(double th0, double w0) { th = th0; w = w0; }
int rig_run(double seconds) {
  double end = t_sim + seconds; int (*step)(const bm_obs *, bm_out *) = A->step;
  static int raw = -1; int (*bstep)(const bm_obs *, bm_out *) = (int (*)(const bm_obs *, bm_out *))dlsym(so, "vesc_raw_step");
  (void)raw;
  while (t_sim < end - 1e-9) {
    double H = half_period();
    /* outputs that were computed during the last half period take effect now */
    phase_state(st_now); for (int i = 0; i < 3; i++) duty_now[i] = out.duty[i];
    sample(); phase_volts(vfilt, P.vbus); drv_fault(P.drv_fault);
    if (step(&obs, &out) && bstep(&obs, &out)) return -1;
    if (logv && seq % logdec == 0 && logn < logcap) {
      double *r = logv + NLOG * logn++, d, q; dq(&d, &q); bm_tele t; A->telemetry(&t);
      r[0] = t_sim; r[1] = d; r[2] = q; r[3] = T_el; r[4] = th; r[5] = w; r[6] = ia[0]; r[7] = t.iq_a;
      r[8] = st_now[0]; r[9] = out.enable; r[10] = duty_now[0]; r[11] = t.fault;
    }
    half(H, seq & 1); seq++;
  }
  return 0;
}
