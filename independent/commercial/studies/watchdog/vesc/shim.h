/* Everything vendor/bldc/timeout.c needs from ChibiOS, the STM32F4 library and the rest of VESC.
 * Compiled together with VESC source, so: SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
typedef uint32_t systime_t;
typedef void (*tfunc_t)(void *);
#define THD_WORKING_AREA(name, size) uint8_t name[size]
#define THD_FUNCTION(name, arg) void name(void *arg)
#define NORMALPRIO 64
#define MS2ST(ms) ((systime_t)((ms) * 10))  /* chconf.h: 10 kHz tick */
#define UTILS_AGE_S(x) ((float)(chVTGetSystemTimeX() - (x)) / 10000.0f)
systime_t chVTGetSystemTimeX(void);
#define chVTTimeElapsedSinceX(t) (chVTGetSystemTimeX() - (t))
void chThdSleepMilliseconds(uint32_t ms);
void chThdCreateStatic(void *wa, size_t size, int prio, tfunc_t f, void *arg);
#define chRegSetThreadName(n) (void)(n)
#define chSysLock()
#define chSysUnlock()
#define palReadPad(port, pad) 0
#define ADC_VOLTS(ch) 0.0f
typedef enum { KILL_SW_MODE_DISABLED = 0, KILL_SW_MODE_PPM_LOW, KILL_SW_MODE_PPM_HIGH, KILL_SW_MODE_ADC2_LOW,
  KILL_SW_MODE_ADC2_HIGH, KILL_SW_MODE_ADC3_LOW, KILL_SW_MODE_ADC3_HIGH, KILL_SW_MODE_SWDIO_LOW, KILL_SW_MODE_SWDIO_HIGH,
  KILL_SW_MODE_SWCLK_LOW, KILL_SW_MODE_SWCLK_HIGH } KILL_SW_MODE;
#define SHUTDOWN_SET_SAMPLING_DISABLED(x) (void)(x)
void mc_interface_release_motor_override(void);
void mc_interface_unlock(void);
void mc_interface_select_motor_thread(int m);
void mc_interface_set_brake_current(float a);
void mc_interface_ignore_input_both(int ms);
typedef struct { uint32_t IMR; } exti_t;
extern exti_t exti;
#define EXTI (&exti)
#define EXTI_Line16 (1u << 16)
typedef struct { uint32_t SR; } iwdg_t;
iwdg_t *iwdg_now(void);
#define IWDG (iwdg_now())
#define IWDG_SR_PVU 1u
#define IWDG_SR_RVU 2u
#define IWDG_WriteAccess_Enable 1
#define IWDG_Prescaler_4 0
#define IWDG_Prescaler_256 6
void IWDG_WriteAccessCmd(int on);
void IWDG_SetPrescaler(int p);
void IWDG_SetReload(int r);
void IWDG_ReloadCounter(void);
void IWDG_Enable(void);
#define RCC_CSR_WDGRSTF (1u << 29)
typedef struct { uint32_t reset_flags; } crash_info_t;
extern crash_info_t crash_info;
#define CAN_ENABLE 1
