/* Benchmark contract between one physical plant and any motor controller.
 *
 * SPDX-License-Identifier: MIT
 *
 * WHAT CROSSES THIS LINE: raw converter codes, encoder words, configuration a
 * user could really enter, commands a host could really send, and duty values.
 * WHAT NEVER CROSSES IT: true current, true torque, true angle, fault schedule,
 * future events, or the perturbation applied to a device. A controller that
 * needs one of those must be reported as NOT EXECUTABLE, not helped.
 *
 * TIME. Centre-aligned PWM. Period k starts at t = k*T at the carrier VALLEY,
 * the middle of the all-low (V0) vector. Phase x is commanded high for d_x*T,
 * centred on the carrier PEAK at (k+1/2)*T. Half-periods are the scheduling unit.
 * On control event n the harness: (1) samples at event + sample_offset_s,
 * (2) calls step(), (3) latches the returned duty latch_halves half-periods
 * after the event. Declare what the real firmware/timer does; cite file:line.
 *
 * SIGNS. Phase current is positive INTO the motor. Torque positive = positive
 * mechanical angle. Phase current amplitude is PEAK (amplitude-invariant).
 *
 * ELECTRICAL ZERO. theta_e = 0 when the magnet north (d axis) points along phase
 * A. Magnet flux in phase A is flux*cos(theta_e), so the open-circuit voltage of
 * A is -flux*w_e*sin(theta_e). Positive iq is current 90 electrical degrees ahead.
 *
 * ORDER OF CALLS. set_option (every case option), board, init, bm_get_ext, then
 * per event command*, samples, step, telemetry. board() may therefore depend on
 * options. An option that needs a configured controller must return -1 before init.
 */
#ifndef BM_API_H
#define BM_API_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define BM_ABI 2u   /* 2: options before board(), phase-voltage codes, sense_mask, per-update latch */

typedef struct {            /* electronics of ONE purchasable or reference board */
  double pwm_hz;            /* carrier frequency */
  int control_halves;       /* half-periods between control events: 2 = every period */
  int latch_halves;         /* half-periods from event to new duty taking effect */
  double sample_offset_s;   /* ADC hold instant relative to the event (may be <0) */
  double shunt_ohm, csa_gain, adc_vref, csa_bias_v; int adc_bits;
  int current_channels;     /* 2 or 3 */
  double vbus_scale;        /* volts at terminal per ADC volt */
  double deadtime_s;        /* inserted by gate driver/timer */
  double max_duty;          /* largest phase duty the board can use while sensing */
  int low_side_sense;       /* 1: a phase reading is valid only while its low FET is on */
  int sense_mask;           /* bit k set: driver lead k has a current sensor. 0: leads 0..current_channels-1.
                               An unsensed lead reads code 0, not mid-scale. */
  double vphase_scale;      /* lead-voltage divider, volts at the lead per ADC volt. 0: not fitted */
} bm_board;

typedef struct {            /* what a user/commissioning would enter. NOT the truth. */
  int pole_pairs; double r_ohm, l_h, kt_nm_a, flux_wb;   /* phase-to-neutral. r_ohm is winding PLUS one
                               conducting transistor (what a drive measures on itself) unless the case says otherwise */
  double vbus_nominal, i_max_a, v_max_v;
  double current_bw_hz;     /* requested loop bandwidth; adapter maps to vendor gains */
  uint32_t enc_cpr;         /* absolute single-turn word */
  int enc_sign; double enc_elec_offset_rad;  /* from calibration */
  int phase_swap;           /* 1: driver leads V and W are exchanged in config */
  double kp_nm_rad, kd_nm_s_rad;   /* default position gains */
  double watchdog_s;        /* command expiry */
  double adc_offset_code[3];/* from a zero-current calibration done by the harness */
} bm_config;

typedef struct {
  uint32_t seq; int32_t adc_i[3]; int32_t adc_vbus;
  uint32_t enc; int enc_ok;                 /* motor encoder word as received */
  uint32_t enc2; int enc2_ok;               /* optional output-side encoder */
  int32_t aux; int aux_ok;                  /* optional force/torque sensor code */
  double temp_fet_c, temp_motor_c;
  int32_t adc_v[3]; int adc_v_ok;           /* lead voltage to bus negative at the hold instant; ok=0 if no divider.
                                               With no current flowing the dividers hold the lowest lead at 0 V. */
} bm_obs;   /* enc_ok = 0: the frame was missing or failed its check. enc then holds the LAST good word unless
               the case asks for all-ones, zero or random. A case may also corrupt the word with enc_ok = 1. */

enum { BM_STOP=0, BM_CURRENT=1, BM_TORQUE=2, BM_POSITION=3, BM_IMPEDANCE=4, BM_VELOCITY=5 };
typedef struct {            /* one host message, delivered at a simulated bus time */
  int mode; double id_a, iq_a, torque_nm, pos_rad, vel_rad_s;
  double kp_nm_rad, kd_nm_s_rad, ff_nm, max_torque_nm;
} bm_cmd;

typedef struct { double duty[3];
  int enable;               /* 0: all six transistors off, whatever brake says (motor coasts, diodes remain) */
  int brake;                /* with enable=1: all three LOW transistors on, duties ignored (motor shorted) */
  int latch_halves;         /* 0: board value. >0: this update takes effect that many half-periods after its event.
                               An update never overtakes a newer one: a newer one that lands first cancels it. */
} bm_out;
typedef struct {            /* what the CONTROLLER believes, for reporting only */
  double id_a, iq_a, torque_nm, pos_rad, vel_rad_s, vbus_v; int mode, fault; char note[64];
} bm_tele;

typedef struct {
  uint32_t abi; const char *name, *code_status, *source_commit, *license;
  /* code_status: "vendor-code-executed", "reimplementation" or "project-code" */
  void (*board)(bm_board *);                      /* real board constants, cited in README */
  int  (*init)(const bm_board *, const bm_config *);  /* 0 = ok; nonzero = refused */
  int  (*command)(const bm_cmd *);                /* 0 = accepted; -1 = mode unsupported */
  int  (*step)(const bm_obs *, bm_out *);
  void (*telemetry)(bm_tele *);
  int  (*set_option)(const char *key, double v);  /* vendor feature switches; -1 unknown. Called BEFORE board() */
} bm_api;

/* Every adapter is a shared object exporting this. One device per process:
 * vendor firmware uses file-scope state. */
const bm_api *bm_get_api(void);
#ifdef __cplusplus
}
#endif
#endif
