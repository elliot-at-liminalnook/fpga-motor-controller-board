/* SPDX-License-Identifier: GPL-3.0-or-later
 * Host stand-in for ChibiOS/RT "ch.h". Threads are coroutines on simulated time.
 * Tick rate comes from the vendor chconf.h (CH_CFG_ST_FREQUENCY). */
#ifndef CH_H
#define CH_H
#define _CH_H_
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#ifndef TRUE
#define TRUE 1
#define FALSE 0
#endif
#include "chconf.h"

typedef uint32_t systime_t;
typedef uint32_t eventmask_t;
typedef int32_t msg_t;
typedef uint32_t tprio_t;
typedef uint64_t stkalign_t;
typedef void (*tfunc_t)(void *);
typedef struct vesc_thread {
  const char *p_name; stkalign_t *p_stklimit; tprio_t p_prio;
  int state; systime_t wake; eventmask_t pend, want; bool term; msg_t ret;
  tfunc_t fn; void *arg; void *wa; void *ctx; uint64_t order;
  CH_CFG_THREAD_EXTRA_FIELDS
} thread_t;
typedef struct { thread_t *owner; } mutex_t;
typedef struct { int cnt; } semaphore_t;
typedef struct { bool taken; } binary_semaphore_t;
typedef struct { int dummy; } virtual_timer_t;
typedef void (*vtfunc_t)(void *);
typedef struct { int dummy; } memory_heap_t;
struct port_intctx { uint32_t r[8]; };
static inline uintptr_t __get_PSP(void) { return (uintptr_t)__builtin_frame_address(0); }

#define MSG_OK 0
#define MSG_TIMEOUT (-1)
#define TIME_IMMEDIATE ((systime_t)0)
#define TIME_INFINITE ((systime_t)-1)
#define IDLEPRIO 1
#define LOWPRIO 2
#define NORMALPRIO 64
#define HIGHPRIO 127
#define ALL_EVENTS ((eventmask_t)-1)
#define EVENT_MASK(n) ((eventmask_t)1 << (n))

#define THD_WORKING_AREA(n, sz) stkalign_t n[(sz) / 8 + 8]
#define THD_FUNCTION(n, a) void n(void *a)
#define CH_IRQ_HANDLER(n) void n(void)
#define CH_IRQ_PROLOGUE()
#define CH_IRQ_EPILOGUE()

/* ChibiOS chvt.h rounding: ticks are rounded up. */
#define S2ST(s) ((systime_t)((uint32_t)(s) * (uint32_t)CH_CFG_ST_FREQUENCY))
#define MS2ST(ms) ((systime_t)((((uint32_t)(ms)) * ((uint32_t)CH_CFG_ST_FREQUENCY) + 999UL) / 1000UL))
#define US2ST(us) ((systime_t)((((uint32_t)(us)) * ((uint32_t)CH_CFG_ST_FREQUENCY) + 999999UL) / 1000000UL))
#define ST2MS(n) (((n) * 1000UL + CH_CFG_ST_FREQUENCY - 1UL) / CH_CFG_ST_FREQUENCY)
#define ST2US(n) (((n) * 1000000UL + CH_CFG_ST_FREQUENCY - 1UL) / CH_CFG_ST_FREQUENCY)
#define ST2S(n) (((n) + CH_CFG_ST_FREQUENCY - 1UL) / CH_CFG_ST_FREQUENCY)

thread_t *chThdCreateStatic(void *wa, size_t size, tprio_t prio, tfunc_t f, void *arg);
void chThdSleep(systime_t ticks);
#define chThdSleepMilliseconds(ms) chThdSleep(MS2ST(ms))
#define chThdSleepMicroseconds(us) chThdSleep(US2ST(us))
#define chThdSleepSeconds(s) chThdSleep(S2ST(s))
void chThdTerminate(thread_t *t);
msg_t chThdWait(thread_t *t);
bool chThdShouldTerminateX(void);
void chThdExit(msg_t m);
thread_t *chThdGetSelfX(void);
void chRegSetThreadName(const char *name);
systime_t chVTGetSystemTimeX(void);
#define chVTGetSystemTime() chVTGetSystemTimeX()
#define chVTTimeElapsedSinceX(s) ((systime_t)(chVTGetSystemTimeX() - (s)))
#define chVTTimeElapsedSince(s) chVTTimeElapsedSinceX(s)
void chEvtSignal(thread_t *t, eventmask_t m);
#define chEvtSignalI(t, m) chEvtSignal(t, m)
eventmask_t chEvtWaitAny(eventmask_t m);
eventmask_t chEvtWaitAnyTimeout(eventmask_t m, systime_t time);
void chMtxObjectInit(mutex_t *m);
void chMtxLock(mutex_t *m);
void chMtxUnlock(mutex_t *m);
#define chSysLock() ((void)0)
#define chSysUnlock() ((void)0)
#define chSysLockFromISR() ((void)0)
#define chSysUnlockFromISR() ((void)0)
#define chSysLockFromIsr() ((void)0)
#define chSysUnlockFromIsr() ((void)0)
#define chThdYield() chThdSleep(0)
#endif
