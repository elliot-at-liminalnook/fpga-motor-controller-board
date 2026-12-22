/* SPDX-License-Identifier: GPL-3.0-or-later
 * Compiled together with VESC firmware (GPL-3.0-or-later), so this file is too.
 * Whole vendor files compiled: motor/foc_math.c, encoder/enc_as504x.c,
 * util/utils_math.c. Blocks from files that need the whole firmware are cut
 * out verbatim at build time (build/x_*.inc, see build.sh) and run here.
 * Assumed, not vendor code: the rotor moves at a prescribed speed, and the
 * back-EMF observer is perfect (best case for VESC). */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "ch.h"
#include "hal.h"
#include "stm32f4xx_conf.h"
#include "datatypes.h"
#include "foc_math.h"
#include "ema.h"
#include "utils_math.h"
#include "encoder/encoder_datatype.h"
#include "encoder/enc_as504x.h"

TIM_TypeDef tim5_shim;
static int fails;
static void check(const char *n, double got, double want, double tol) {
	int ok = fabs(got - want) <= tol; fails += !ok;
	printf("%s %-62s got %9.3f  hand %9.3f  tol %g\n", ok ? "ok  " : "FAIL", n, got, want, tol);
}

/* --- fault recorder and clocks --- */
static int fault = -1; static double now_ms;
static void mc_interface_fault_stop(mc_fault_code f, bool m2, bool isr) { (void)m2; (void)isr; if (fault < 0) fault = f; }
#define chVTGetSystemTime() ((systime_t)now_ms + 1)
#define chVTTimeElapsedSinceX(t) ((systime_t)now_ms + 1 - (t))
#define ST2MS(x) (x)
#define FOC_PROFILE_LINE_FINE()

/* --- encoder: verbatim blocks from encoder.c --- */
static motor_all_state_t M; static mc_configuration C; static AS504x_config_t encoder_cfg_as504x;
static float obs_deg, enc_deg;
static float mc_interface_get_rpm(void) { return RADPS2RPM_f(M.m_pll_speed); } /* as mcpwm_foc.c:1145-1146 */
static float mcpwm_foc_get_phase_observer(void) { return obs_deg; }
static float mcpwm_foc_get_phase_encoder(void) { return enc_deg; }
static void slip_check(mc_configuration *m_conf, bool is_second_motor) {
#include "x_slip.inc"
}
static void as504x_check(bool is_second_motor) {
#include "x_as504x.inc"
}
static void speed_est(motor_all_state_t *motor_now, float phase_for_speed_est, float fs) {
#include "x_speed.inc"
}

typedef struct { double trip_ms, erpm_at_end; bool used_at_end; double max_wrong; } res;
enum { NONE, FREEZE, SLIP };
/* erpm(t): starts at e0, fault at t=0.5 s, then linear ramp to e1 over 1 s, runs to 4 s. */
static res enc_run(int kind, float e0, float e1, bool bit0) {
	const float fs = 12500.0, dt = 1.0 / 12500.0; /* foc_f_zv 25000 * 0.5, foc_math.c:799-806 */ memset(&M, 0, sizeof M); memset(&C, 0, sizeof C);
	C.foc_openloop_rpm = 1500; C.foc_sl_erpm = 3500; C.foc_pll_kp = 2000; C.foc_pll_ki = 30000; C.l_additional_faults = bit0;
	M.m_conf = &C; M.m_using_encoder = true; M.p_alpha_speed_fast = ema_alpha(22.0, dt); /* foc_math.c:31,813 */
	/* Clear the vendor's static timer: at zero speed the block sets it to 0. Doing this with a speed loaded
	 * and a stale angle gap would START the timer instead (a harness bug we made and fixed). */
	slip_check(&(mc_configuration){.l_additional_faults = 1, .foc_openloop_rpm = 1500}, false); fault = -1;
	M.m_pll_speed = M.m_speed_est_fast = e0 * 2 * M_PI / 60;
	res r = {-1, 0, 0, 0}; double th = 0; float held = 0; bool have = false;
	for (int i = 0; i < 50000; i++) {
		double t = i / 12500.0 - 0.5; now_ms = i / 12.5;
		double e = t < 0 ? e0 : t < 1 ? e0 + (e1 - e0) * t : e1; th += e * 2 * M_PI / 60 * dt; if (th > M_PI) th -= 2 * M_PI;
		float obs = th, enc = th;
		if (kind == FREEZE && t >= 0) { if (!have) { held = th; have = true; } enc = held; }
		if (kind == SLIP && t >= 0) { enc = th + M_PI; utils_norm_angle_rad(&enc); }
		float ph = foc_correct_encoder(obs, enc, M.m_speed_est_fast, C.foc_sl_erpm, &M);
		foc_pll_run(ph, dt, &M.m_pll_phase, &M.m_pll_speed, &C); speed_est(&M, ph, fs); M.m_phase_before_speed_est = ph;
		obs_deg = obs * 180 / M_PI; enc_deg = enc * 180 / M_PI;
		if ((i % 25 == 0 || i % 25 == 13) && M.m_using_encoder) slip_check(&C, false); /* about 1 ms, gated as encoder.c:689-694 */
		if (fault >= 0 && r.trip_ms < 0) r.trip_ms = t * 1000;
	}
	r.erpm_at_end = mc_interface_get_rpm(); r.used_at_end = M.m_using_encoder; return r;
}

/* --- AS504x with a dead data line --- */
static uint16_t line; void spi_bb_init(spi_bb_state *s) { (void)s; } void spi_bb_deinit(spi_bb_state *s) { (void)s; }
void spi_bb_begin(spi_bb_state *s) { (void)s; } void spi_bb_end(spi_bb_state *s) { (void)s; }
void spi_bb_transfer_16(spi_bb_state *s, uint16_t *in, const uint16_t *out, int n) { (void)s; (void)out; for (int i = 0; in && i < n; i++) in[i] = line; }
#include "x_parity.inc"
float timer_seconds_elapsed_since(uint32_t t) { (void)t; return 1e-4; } /* 10 kHz routine, encoder.c:99 */
static double as504x_dead(uint16_t stuck, bool mosi) {
	static stm32_gpio_t pin; memset(&encoder_cfg_as504x, 0, sizeof encoder_cfg_as504x);
	encoder_cfg_as504x.sw_spi.mosi_gpio = mosi ? &pin : 0; enc_as504x_init(&encoder_cfg_as504x);
	encoder_cfg_as504x.state.sensor_diag.is_connected = 1; line = stuck; fault = -1;
	for (int i = 1; i <= 100000; i++) { enc_as504x_routine(&encoder_cfg_as504x); if (i % 10 == 0) as504x_check(false); if (fault >= 0) return i / 10.0; }
	return -1;
}

/* --- current unbalance and over-voltage: verbatim blocks from mc_interface.c --- */
typedef struct { mc_configuration m_conf; float m_motor_current_unbalance, m_motor_current_unbalance_error_rate; } mstate;
static float sum_counts; 
#define FAC 0.0805861f /* 3.3/4095/(0.0005*20): 0.5 mohm, gain 20, hw_60_core.h:207,213 */
#define MCCONF_MAX_CURRENT_UNBALANCE (FAC * 512)  /* hw.h:440-441 */
#define MCCONF_MAX_CURRENT_UNBALANCE_RATE 0.3     /* hw.h:443-444 */
static float mc_interface_get_abs_motor_current_unbalance(void) { return sum_counts * FAC; }
static void unbalance(mstate *motor, bool is_motor_1) {
	motor->m_motor_current_unbalance = mc_interface_get_abs_motor_current_unbalance(); /* line 2752 */
#include "x_unbalance.inc"
}
/* channel A reads gain*true; true phase current amplitude amp counts; hz electrical */
static double unbal_run(double gain, double amp, double hz) {
	mstate s; memset(&s, 0, sizeof s); fault = -1;
	for (int i = 0; i < 20000; i++) { double ia = amp * (hz > 0 ? cos(2 * M_PI * hz * i / 1000.0) : 1.0); sum_counts = -(1 - gain) * ia; unbalance(&s, true); if (fault >= 0) return i + 1; }
	return -1;
}
static float wrong_voltage_integrator;
static void volt(float input_voltage, const mc_configuration *conf_now, bool is_second_motor) {
#include "x_voltage.inc"
}
static int volt_run(float over) { mc_configuration c; memset(&c, 0, sizeof c); c.l_max_vin = 57; c.l_min_vin = 8; fault = -1; wrong_voltage_integrator = 0;
	for (int i = 1; i < 1000; i++) { volt(57 + over, &c, false); if (fault >= 0) return i; } return -1; }
static void clarke(bool full_clarke, float ia, float ib, float ic, float *al, float *be) {
	motor_state_t st, *state_now = &st;
#include "x_clarke.inc"
	*al = st.i_alpha; *be = st.i_beta;
}

int main(void) {
	puts("== VESC encoder freezes (well-formed constant value); optional slip check (l_additional_faults bit 0) ON");
	res r = enc_run(FREEZE, 2500, 2500, true); check("2500 ERPM: trip ms (-1 = never in 3.5 s)", r.trip_ms, -1, 0);
	/* hand: stuck phase makes the speed PLL decay at ki/kp = 15 rad/s; it is under the 1650 ERPM gate after ln(2500/1650)/15 = 28 ms < 500 ms */
	check("   reported ERPM at end (hand 0: the PLL follows the stuck angle)", r.erpm_at_end, 0, 1); check("   still commutating on the stuck encoder", r.used_at_end, 1, 0);
	r = enc_run(FREEZE, 5000, 5000, true); check("5000 ERPM: reported ERPM stays right (sensorless above 3675)", r.erpm_at_end, 5000, 30); check("   encoder in use", r.used_at_end, 0, 0); check("   trip ms", r.trip_ms, -1, 0);
	r = enc_run(FREEZE, 5000, 3000, true); check("5000 slowing to 3000 ERPM: hands back to the stuck encoder", r.used_at_end, 1, 0); check("   trip ms", r.trip_ms, -1, 0); check("   reported ERPM (true value 3000)", r.erpm_at_end, 0, 1);
	puts("== VESC encoder slips half an electrical turn");
	r = enc_run(SLIP, 2500, 2500, false); check("2500 ERPM, default settings: trip ms", r.trip_ms, -1, 0);
	r = enc_run(SLIP, 2500, 2500, true); check("2500 ERPM, slip check on: trip ms", r.trip_ms, 501, 3);
	r = enc_run(SLIP, 1000, 1000, true); check("1000 ERPM, slip check on (under 1650 gate): trip ms", r.trip_ms, -1, 0);
	r = enc_run(SLIP, 0, 0, true); check("standstill, slip check on: trip ms", r.trip_ms, -1, 0);
	/* Re-entry when the 22 Hz-filtered speed goes under 3325: ramp 5000->3000 in 1 s, 837.5 ms, + 501 ms, + filter lag 7 ms */
	r = enc_run(SLIP, 5000, 3000, true); check("5000 slowing to 3000, slip check on: trip ms", r.trip_ms, 837.5 + 7.2 + 501, 6);
	puts("== VESC AS5047 data line dead (10 kHz reads, 1 ms checks)");
	check("no MOSI wire, line stuck low (0x0000): trip ms in 10 s", as504x_dead(0x0000, false), -1, 0);
	check("no MOSI wire, line stuck high (0xFFFF): trip ms in 10 s", as504x_dead(0xFFFF, false), -1, 0);
	check("   firmware did mark it disconnected", encoder_cfg_as504x.state.sensor_diag.is_connected, 0, 0);
	/* with MOSI: 5 bad diagnostics, one per 100 samples = 500 samples = 50 ms; stuck high raises the error bit, so one per sample */
	check("with MOSI, stuck low: trip ms", as504x_dead(0x0000, true), 50, 1); check("with MOSI, stuck high: trip ms", as504x_dead(0xFFFF, true), 1, 0.01);
	puts("== VESC current channel wrong, three-shunt board");
	float al, be; clarke(true, 0, -0.5, -0.5, &al, &be); check("channel A = 0, full Clarke: seen/true alpha current", al, 1.0 / 3, 1e-5);
	clarke(true, 0.5, -0.5, -0.5, &al, &be); check("channel A = half: seen/true", al, 2.0 / 3, 1e-5);
	clarke(false, 0, -0.5, -0.5, &al, &be); check("channel A = 0, two-sensor Clarke: seen/true (0 = loop is blind)", al, 0, 1e-6);
	check("sum fault, channel 0, steady 600 counts: ms = 1000 ln(1/0.7)", unbal_run(0, 600, 0), 1000 * log(1 / 0.7), 2);
	check("   steady 500 counts (under 512): ms", unbal_run(0, 500, 0), -1, 0);
	double a; for (a = 500; a < 800 && unbal_run(0, a, 7.3) < 0; a += 1) {} check("   rotating, channel 0: least amplitude that trips, counts", a, 512 / sin(63 * M_PI / 180), 6);
	printf("       = %.1f A peak on a 0.5 mohm, gain 20 board (0.0806 A/count); 3x that on 75_300\n", a * FAC);
	for (a = 1000; a < 1500 && unbal_run(0.5, a, 7.3) < 0; a += 1) {} check("   rotating, channel half: least amplitude, counts", a, 1024 / sin(63 * M_PI / 180), 10);
	puts("== VESC bus over-voltage, limit 57 V: interrupts until the fault is raised");
	check("0.5 V over: ceil past 2.85/0.5", volt_run(0.5), 6, 0); check("1 V over", volt_run(1), 3, 0); check("3 V over", volt_run(3), 1, 0);
	puts("== VESC watchdog window, arithmetic only (timeout.c:51-80: reload 140, prescaler 4)");
	printf("       141*4/f: %.1f ms at 47 kHz, %.1f ms at 32 kHz, %.1f ms at 17 kHz\n", 564 / 47.0, 564 / 32.0, 564 / 17.0);
	printf("%s: %d failed\n", fails ? "FAIL" : "PASS", fails); return fails != 0;
}
