/* Runs VESC's own timeout.c, unmodified, against a simulated clock and independent watchdog.
 * SPDX-License-Identifier: GPL-3.0-or-later
 *   vesc_wd CASE LSI_HZ FAULT_TIME_S     prints seconds from the fault to the reset, or "none"
 * CASE: none chip foc can flash (a chip that stops while settings are written)
 */
#include <setjmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "timeout.h"
exti_t exti; crash_info_t crash_info;
static double now, fault_at, lsi, next_foc, next_can, expiry = 1e9, busy;
static int reload = 0xfff, prescale; static const char *what; static tfunc_t thread; static iwdg_t iwdg; static jmp_buf reset;
static double period(void) { return (4 << prescale) / lsi; }
static bool failed(const char *c) { return now >= fault_at && (!strcmp(what, c) || !strcmp(what, "chip") || !strcmp(what, "flash")); }
/* The other parts of VESC as they were read: the control interrupt feeds at its rate (25 kHz here,
 * mcpwm_foc.c:3004), the CAN thread at least every 10 ms (comm_can.c:1292). */
static void run_to(double end) {
  while (now < end) {
    double t = end;
    if (next_foc < t) t = next_foc;
    if (next_can < t) t = next_can;
    if (expiry < t) t = expiry;
    if (now < fault_at && fault_at < t) t = fault_at;
    now = t;
    if (now >= expiry) longjmp(reset, 1);
    if (now >= next_foc) { next_foc += 40e-6; if (!failed("foc")) timeout_feed_WDT(THREAD_MCPWM); }
    if (now >= next_can) { next_can += 10e-3; if (!failed("can")) timeout_feed_WDT(THREAD_CANBUS); }
    if (now >= fault_at && !strcmp(what, "flash") && now < 1e8) {
      timeout_configure_IWDT_slowest();
    }
    if ((!strcmp(what, "chip") || !strcmp(what, "flash")) && now >= fault_at) { now = expiry; longjmp(reset, 1); }
  }
}
systime_t chVTGetSystemTimeX(void) { return (systime_t)(now * 1e4); }
void chThdSleepMilliseconds(uint32_t ms) { if (now > fault_at + 60) longjmp(reset, 2); run_to(now + ms * 1e-3); timeout_reset(); }
void chThdCreateStatic(void *wa, size_t size, int prio, tfunc_t f, void *arg) { (void)wa; (void)size; (void)prio; (void)arg; thread = f; }
iwdg_t *iwdg_now(void) { if (now < busy) now += 20e-6; iwdg.SR = now < busy ? 3 : 0; return &iwdg; }
void IWDG_WriteAccessCmd(int on) { (void)on; }
void IWDG_SetPrescaler(int p) { prescale = p; busy = now + 5 / lsi; }
void IWDG_SetReload(int r) { reload = r; busy = now + 5 / lsi; }
/* Free running prescaler: the first count may be short. */
void IWDG_ReloadCounter(void) { double p = period(); expiry = ((long long)(now / p) + reload + 1) * p; }
void IWDG_Enable(void) { IWDG_ReloadCounter(); }
void mc_interface_release_motor_override(void) {}
void mc_interface_unlock(void) {}
void mc_interface_select_motor_thread(int m) { (void)m; }
void mc_interface_set_brake_current(float a) { (void)a; }
void mc_interface_ignore_input_both(int ms) { (void)ms; }
int main(int n, char **v) {
  if (n < 4) return 2;
  what = v[1]; lsi = atof(v[2]);
  for (int i = 3; i < n; i++) {
    now = 0; expiry = 1e9; reload = 0xfff; prescale = 0; busy = 0; next_foc = 13e-6; next_can = 3.7e-3; fault_at = atof(v[i]);
    int r = setjmp(reset);
    if (!r) { timeout_init(); thread(NULL); }
    if (r == 1) printf("%.7f\n", now - fault_at); else printf("none\n");
  }
  return 0;
}
