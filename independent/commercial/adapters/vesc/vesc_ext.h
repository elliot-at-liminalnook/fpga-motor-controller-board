/* SPDX-License-Identifier: GPL-3.0-or-later
 * Extra entry points of libvesc*.so for our own rig and tests. NOT part of bm_api.h. */
#ifndef VESC_EXT_H
#define VESC_EXT_H
#include "bm_api.h"
enum { VESC_OFF = 0, VESC_LOW = 1, VESC_PWM = 2 };
/* Boot without the synthetic idle samples of init(): call begin, then step() until
 * booted() returns 1, then configure(). The rig uses this to run the vendor's own
 * offset calibration on its simulated amplifiers. */
int vesc_begin(void);
int vesc_booted(void);
int vesc_configure(const bm_config *);
double vesc_half_period(void);            /* seconds to the next zero vector (ARR may change) */
void vesc_phase_state(int s[3]);          /* per leg: VESC_OFF / LOW / PWM */
void vesc_phase_volts(const double v[3], double vbus); /* filtered phase voltages for the ADC_V_Lx channels */
/* Run a vendor blocking routine in a thread: "dc_cal" "res_ind" "flux" "encoder"
 * "detect_all". Poll vesc_job_done() while stepping; results in r[]. */
int vesc_job(const char *name, double a, double b);
int vesc_job_done(double r[8]);
double vesc_get(const char *what);        /* controller-side readback, NaN if unknown */
void vesc_verbose(int on);
void vesc_drv_fault(int on);              /* pull the DRV8301 nFAULT pin low */
#endif
