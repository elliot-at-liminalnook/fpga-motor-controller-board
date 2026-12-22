/* SPDX-License-Identifier: GPL-3.0-or-later
 * The CAN side of one VESC, for a simulated joint. The motor control behind it is unmodified vendor code (adapters/vesc).
 * OURS, written after vendor/bldc comm/comm_can.c, whose own threads need CAN hardware:
 *   SET_CURRENT, SET_POS            comm_can.c:1617-1650    STATUS_1, _4, _5   comm_can.c:1216-1263
 *   GET_VALUES_SELECTIVE, bits 15 (fault) and 21 (timed out)   commands.c:384-483, carried as in comm_can.c:443-453, 1779-1810
 * OUR ADDITION, not in the VESC firmware as delivered: side_law(), a stiffness law and its messages. It uses only calls that the
 * vendor offers to loadable programs (lispBM/c_libs/vesc_c_if.h: mc_get_pid_pos_now :466, mc_get_rpm :451, mc_set_current :440,
 * mc_get_fault :434, timeout_reset :538, can_set_eid_cb :401, sleep_ticks :648), so it needs no new firmware image. Untried on a board. */
#include "ch.h"
#include "hal.h"
#include "conf_general.h"
#include "mc_interface.h"
#include "timeout.h"
#include "buffer.h"
#include "side.h"
#include <math.h>
#include <string.h>
#define PI 3.14159265358979323846
#define DEG (PI / 180)
static mc_configuration mc;

void side_setup(double ang_div, double kp, double ki, double kd, double kd_proc, double pll) {
  mc = *(const mc_configuration *)mc_interface_get_configuration();
  mc.p_pid_ang_div = (float)ang_div; mc.p_pid_kp = (float)kp; mc.p_pid_ki = (float)ki; mc.p_pid_kd = (float)kd; mc.p_pid_kd_proc = (float)kd_proc;
  if (pll > 0) { mc.foc_pll_kp = (float)(2 * pll); mc.foc_pll_ki = (float)(pll * pll); }     /* critically damped, foc_math.c:228-243. As delivered 2000 and 30000 */
  mc_interface_set_configuration(&mc);
}

int side_status(int which, uint8_t *b) {
  int32_t n = 0;
  if (which == 1) {
    buffer_append_int32(b, (int32_t)mc_interface_get_rpm(), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_get_tot_current_filtered() * 1e1), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_get_duty_cycle_now() * 1e3), &n);
  } else if (which == 4) {
    buffer_append_int16(b, (int16_t)(mc_interface_temp_fet_filtered() * 1e1), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_temp_motor_filtered() * 1e1), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_get_tot_current_in_filtered() * 1e1), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_get_pid_pos_now() * 50.0), &n);
  } else {
    buffer_append_int32(b, mc_interface_get_tachometer_value(false), &n);
    buffer_append_int16(b, (int16_t)(mc_interface_get_input_voltage_filtered() * 1e1), &n);
    buffer_append_int16(b, 0, &n);
  }
  return n;
}

/* ---- our stiffness law. Message layout: ../openwire.py, which is the reference ------------------------------------ */
static struct { int on, state, mode, mark, ask, fault, slow; double pp, kt, pos, vel, ff, K, D, most, expiry, heard, turn, last, imax, then, x, v, hz; } L = { .state = 0, .expiry = .1 };
void side_law_setup(double pole_pairs, double kt, double i_max, double speed_hz) { L.hz = speed_hz; L.then = -1; L.on = 1; L.pp = pole_pairs; L.kt = kt; L.imax = i_max; L.last = mc_interface_get_pid_pos_now(); L.turn = L.last; L.x = L.turn * DEG; }
static double i24(const uint8_t *b) { int32_t v = b[0] << 16 | b[1] << 8 | b[2]; return v & 0x800000 ? v - 0x1000000 : v; }
static int i16(const uint8_t *b) { return (int16_t)(b[0] << 8 | b[1]); }
static int law_frame(double t, int kind, const uint8_t *d, int n) {
  if (kind == 0x71 && n == 8) { L.K = (d[0] << 8 | d[1]) * 1e-3; L.D = (d[2] << 8 | d[3]) * 2e-5; L.most = (d[4] << 8 | d[5]) * 1e-4; L.expiry = (d[6] << 8 | d[7]) * 1e-3; return 0; }
  if (kind != 0x70 || n != 8) return -1;
  int m = d[3] >> 2 & 3; L.mark = d[3] & 3; L.ask = 1;
  if (m == 2) return 0;                                                                     /* only asking */
  if (m == 0) { L.state = 0; L.mode = 0; return 0; }                                        /* stop: also clears a fault or an expiry */
  L.pos = i24(d) * 2e-5; L.vel = i16(d + 4) * .02; L.ff = i16(d + 6) * 1e-4; L.heard = t;
  if (L.state == 0 && mc_interface_get_fault() == FAULT_CODE_NONE) L.state = 1;
  return 0;
}
static int cap(double x, int most) { return x > most ? most : x < -most ? -most : (int)lrint(x); }
int side_law(double t, side_msg *out) {
  if (!L.on) return 0;
  double a = mc_interface_get_pid_pos_now(), w = mc_interface_get_rpm() / L.pp * PI / 30, T = 0;     /* the firmware's own speed: about 0.5 ms behind */ int k = 0;
  L.turn += remainder(a - L.last, 360); L.last = a;
  const double q = L.turn * DEG;
  if (L.hz > 0) { const double h = L.then < 0 ? 0 : t - L.then, r = exp(-2 * PI * L.hz / 2.48 * h), e = q - (L.x += L.v * h);        /* our own faster one: critically damped, half power at hz */
    L.x += (1 - r * r) * e; if (h > 0) L.v += (1 - r) * (1 - r) / h * e; w = L.v; }
  L.then = t;
  L.fault = mc_interface_get_fault(); if (L.fault && L.state) L.state = 3;
  if (L.state == 1 && t - L.heard > L.expiry) L.state = 2;
  if (L.state == 1) T = L.K * (L.pos + L.vel * (t - L.heard) - q) + L.D * (L.vel - w) + L.ff;
  if (L.state == 2) T = -L.D * w;                                                           /* after expiry: resist motion, as the other drive is set to do */
  T = fmin(fmax(T, -L.most), L.most);
  if (L.state == 1 || L.state == 2) { mc_interface_set_current((float)(T / L.kt)); timeout_reset(); } else if (L.mode != 9) { mc_interface_set_current(0); }
  if (L.ask) {
    double iq = mc_interface_get_tot_current_directional_filtered(); L.ask = 0;
    int p = cap(q / 2e-5, 0x7fffff), v = cap(w / .02, 32767), u = cap(iq * L.kt / 1e-4, 32767); uint8_t *d = out[k].d;
    d[0] = p >> 16; d[1] = p >> 8; d[2] = p; d[3] = L.mark | L.state << 2; d[4] = v >> 8; d[5] = v; d[6] = u >> 8; d[7] = u; out[k].kind = 0x72; out[k++].n = 8;
    if (L.slow++ % 10 == 0) { d = out[k].d; int c = cap(iq * 100, 32767), V = cap(mc_interface_get_input_voltage_filtered() * 100, 32767), h = cap(mc_interface_temp_fet_filtered() * 10, 32767);
      d[0] = c >> 8; d[1] = c; d[2] = V >> 8; d[3] = V; d[4] = h >> 8; d[5] = h; d[6] = 0; d[7] = L.fault; out[k].kind = 0x73; out[k++].n = 8; }
  }
  return k;
}

/* One message reaches this drive. Returns the length of an immediate answer in out, 0 for none, -1 for a message nobody here sends. */
int side_frame(double t, int kind, const uint8_t *d, int n, uint8_t *out) {
  int32_t i = 0;
  if (L.on) return law_frame(t, kind, d, n);
  if (kind == 1 && n == 4) { mc_interface_set_current(buffer_get_float32(d, 1e3, &i)); timeout_reset(); return 0; }
  if (kind == 4 && n == 4) { mc_interface_set_pid_pos(buffer_get_float32(d, 1e6, &i)); timeout_reset(); return 0; }
  if (kind == 8 && n == 7 && d[1] == 0 && d[2] == 50) {
    i = 3; const uint32_t all = buffer_get_uint32(d, &i), mask = all & 0x3fffff; if (mask != 1u << 15 && mask != 1u << 21) return -1;     /* bits 22 to 31 ask for nothing and come back unread: commands.c:393-396, 472-477. Our program marks its questions with them */
    memcpy(out + 2, d + 2, 5); out[1] = 1; out[7] = mask == 1u << 15 ? mc_interface_get_fault() : timeout_has_timeout() | timeout_kill_sw_active() << 1; return 8;
  }
  return -1;
}
