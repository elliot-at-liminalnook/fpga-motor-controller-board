/* SPDX-License-Identifier: GPL-3.0-or-later
 * Host port for the unmodified VESC sources: STM32F405 register memory, a
 * deterministic coroutine scheduler on simulated time, GPIO and an SPI encoder.
 *
 * The register addresses are the vendor's own (CMSIS stm32f4xx.h). We map plain
 * zeroed memory there, so vendor writes to TIM1->CCR1 etc. are ordinary stores
 * that we read back. No peripheral reacts by itself; the reactions that matter
 * (COM event, UG event, preload, DMA request) are modelled in adapter.c. */
#define _GNU_SOURCE
#include "ch.h"
#include "hal.h"
#include "port.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <ucontext.h>

int port_map_registers(void) {
  static const struct { uintptr_t a; size_t n; } r[] = {
    { 0x1FFF0000u, 0x10000 },    /* unique id / system memory */
    { 0x40000000u, 0x80000 },    /* APB1, APB2, AHB1 */
    { 0x42000000u, 0x2000000 },  /* bit-band alias: writes land here and do nothing */
    { 0x50000000u, 0x70000 },    /* AHB2 */
    { 0xE0000000u, 0x100000 },   /* core peripherals: SCB, NVIC, DWT, DBGMCU */
  };
  for (unsigned i = 0; i < sizeof r / sizeof *r; i++) {
    void *p = mmap((void *)r[i].a, r[i].n, PROT_READ | PROT_WRITE,
        MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE | MAP_FIXED_NOREPLACE, -1, 0);
    if (p != (void *)r[i].a) {
      fprintf(stderr, "vesc port: cannot map %#lx\n", (unsigned long)r[i].a);
      return -1;
    }
  }
  return 0;
}

/* ---- scheduler -------------------------------------------------------- */
enum { T_FREE, T_READY, T_SLEEP, T_EVENT, T_JOIN, T_MUTEX, T_DONE };
#define NTHD 48
#define STK (256 * 1024)
static thread_t thd[NTHD];
static thread_t host_thread = { .p_name = "host", .motor_selected = 1 };
static thread_t *cur = &host_thread;
static ucontext_t sched_ctx;
static double now_s;
static uint64_t order_ctr, switches;

double port_now(void) { return now_s; }
uint64_t port_switches(void) { return switches; }
systime_t chVTGetSystemTimeX(void) { return (systime_t)(uint64_t)(now_s * CH_CFG_ST_FREQUENCY + 1e-6); }
thread_t *chThdGetSelfX(void) { return cur; }
void chRegSetThreadName(const char *n) { cur->p_name = n; }

static void trampoline(void) {
  thread_t *t = cur;
  t->fn(t->arg);
  t->state = T_DONE;
  swapcontext(t->ctx, &sched_ctx);
}
static void yield_as(int st) {
  if (cur == &host_thread) {
    fprintf(stderr, "vesc port: blocking call outside a thread\n");
    abort();
  }
  cur->state = st;
  swapcontext(cur->ctx, &sched_ctx);
}
thread_t *chThdCreateStatic(void *wa, size_t size, tprio_t prio, tfunc_t f, void *arg) {
  (void)size;
  thread_t *t = NULL;
  for (int i = 0; i < NTHD && !t; i++) if (thd[i].wa == wa) t = &thd[i];
  for (int i = 0; i < NTHD && !t; i++) if (thd[i].state == T_FREE && !thd[i].wa) t = &thd[i];
  if (!t || (t->state != T_FREE && t->state != T_DONE)) {
    fprintf(stderr, "vesc port: thread table full or working area busy\n");
    abort();
  }
  void *stack = t->p_stklimit; ucontext_t *c = t->ctx;
  if (!stack) stack = malloc(STK);
  if (!c) c = malloc(sizeof *c);
  memset(t, 0, sizeof *t);
  t->p_stklimit = stack; t->ctx = c; t->wa = wa; t->fn = f; t->arg = arg;
  t->p_prio = prio; t->p_name = "noname"; t->order = ++order_ctr;
  thread_t *tp = t; CH_CFG_THREAD_INIT_HOOK(tp);
  getcontext(c);
  c->uc_stack.ss_sp = stack; c->uc_stack.ss_size = STK; c->uc_link = NULL;
  makecontext(c, trampoline, 0);
  t->state = T_READY;
  return t;
}
void chThdSleep(systime_t n) { cur->wake = chVTGetSystemTimeX() + n; yield_as(T_SLEEP); }
void chThdTerminate(thread_t *t) { t->term = true; }
bool chThdShouldTerminateX(void) { return cur->term; }
void chThdExit(msg_t m) { cur->ret = m; yield_as(T_DONE); }
msg_t chThdWait(thread_t *t) {
  while (t->state != T_DONE && t->state != T_FREE) { cur->arg = t; yield_as(T_JOIN); }
  return t->ret;
}
void chEvtSignal(thread_t *t, eventmask_t m) {
  if (!t) return;
  t->pend |= m;
  if (t->state == T_EVENT && (t->pend & t->want)) { t->state = T_READY; t->order = ++order_ctr; }
}
eventmask_t chEvtWaitAny(eventmask_t m) {
  while (!(cur->pend & m)) { cur->want = m; yield_as(T_EVENT); }
  eventmask_t r = cur->pend & m;
  cur->pend &= ~r;
  return r;
}
eventmask_t chEvtWaitAnyTimeout(eventmask_t m, systime_t n) {
  systime_t end = chVTGetSystemTimeX() + n;
  while (!(cur->pend & m)) {
    if ((int32_t)(chVTGetSystemTimeX() - end) >= 0) return 0;
    chThdSleep(1);
  }
  eventmask_t r = cur->pend & m;
  cur->pend &= ~r;
  return r;
}
void chMtxObjectInit(mutex_t *m) { m->owner = NULL; }
void chMtxLock(mutex_t *m) {
  while (m->owner && m->owner != cur) chThdSleep(1);
  m->owner = cur;
}
void chMtxUnlock(mutex_t *m) { m->owner = NULL; }

/* Run everything runnable now: highest priority first, then oldest. */
static void run_ready(void) {
  for (;;) {
    systime_t t = chVTGetSystemTimeX();
    thread_t *best = NULL;
    for (int i = 0; i < NTHD; i++) {
      thread_t *x = &thd[i];
      if (x->state == T_SLEEP && (int32_t)(t - x->wake) >= 0) { x->state = T_READY; x->order = ++order_ctr; }
      if (x->state == T_JOIN) {
        thread_t *j = x->arg;
        if (j->state == T_DONE || j->state == T_FREE) x->state = T_READY;
      }
      if (x->state == T_READY && (!best || x->p_prio > best->p_prio ||
          (x->p_prio == best->p_prio && x->order < best->order))) best = x;
    }
    if (!best) return;
    cur = best; switches++;
    swapcontext(&sched_ctx, best->ctx);
    cur = &host_thread;
    if (port_after_vendor) port_after_vendor();
  }
}
void (*port_after_vendor)(void);
/* driver/timer.c:26 TIMER_HZ 1.4e7, free-running */
static void tick_tim5(void) { TIM5->CNT = (uint32_t)(uint64_t)(now_s * 1.4e7); }
void port_run_until(double t_end) {
  run_ready();
  for (;;) {
    double next = ((double)chVTGetSystemTimeX() + 1.0) / CH_CFG_ST_FREQUENCY;
    if (next > t_end) break;
    now_s = next; tick_tim5();
    run_ready();
  }
  now_s = t_end; tick_tim5();
}

/* ---- GPIO: remembers writes; inputs with pull-ups read high --------------- */
static struct { void *port; int pad; uint32_t mode; int out; } pads[128];
static int npads;
static int pad_ix(void *p, int n) {
  for (int i = 0; i < npads; i++) if (pads[i].port == p && pads[i].pad == n) return i;
  if (npads == 128) abort();
  pads[npads].port = p; pads[npads].pad = n;
  return npads++;
}
void vesc_pad_mode(void *p, int n, uint32_t m) { pads[pad_ix(p, n)].mode = m; }
void vesc_pad_write(void *p, int n, int v) { pads[pad_ix(p, n)].out = v ? 1 : 0; }
int port_drv_fault;
int vesc_pad_read(void *p, int n) {
  if (p == (void *)GPIOB && n == 7) return !port_drv_fault;  /* IS_DRV_FAULT, hw_60_core.h:64 */
  int i = pad_ix(p, n);
  if ((pads[i].mode & 3) == PAL_STM32_MODE_OUTPUT) return pads[i].out;
  return (pads[i].mode & PAL_STM32_PUDR_PULLUP) ? 1 : 0;
}

/* ---- SPI: an MT6835 slave behind the vendor's enc_mt6835.c ----------------- */
SPIDriver SPID1, SPID2, SPID3;
I2CDriver I2CD1, I2CD2;
ICUDriver ICUD3, ICUD4;
SerialDriver SD1, SD2, SD3, SD4, SD5, SD6;
uint32_t port_enc21; int port_enc_ok = 1;
void spiStart(SPIDriver *d, const SPIConfig *c) { d->config = c; d->state = SPI_READY; }
void spiStop(SPIDriver *d) { d->state = SPI_STOP; }
void spiSelect(SPIDriver *d) { (void)d; }
void spiUnselect(SPIDriver *d) { (void)d; }
void spiExchange(SPIDriver *d, size_t n, const void *tx, void *rx) {
  (void)d; (void)tx;
  uint8_t *r = rx;
  memset(r, 0, n);
  if (n != 6) return;
  r[2] = port_enc21 >> 13; r[3] = port_enc21 >> 5; r[4] = (port_enc21 & 31) << 3;
  uint8_t c = 0;
  for (int i = 2; i < 5; i++) {
    c ^= r[i];
    for (int j = 0; j < 8; j++) c = c & 0x80 ? (c << 1) ^ 0x07 : c << 1;
  }
  r[5] = port_enc_ok ? c : (uint8_t)~c;
}
void spiStartReceiveI(SPIDriver *d, size_t n, void *rx) { (void)d; memset(rx, 0, n); }
uint16_t spiPolledExchange(SPIDriver *d, uint16_t f) { (void)d; (void)f; return 0; }

stm32_dma_stream_t vesc_dma_streams[16];
stm32_dmaisr_t port_adc_isr;
bool dmaStreamAllocate(const stm32_dma_stream_t *s, uint32_t prio, stm32_dmaisr_t f, void *p) {
  (void)prio; (void)p;
  if (s == STM32_DMA_STREAM(STM32_DMA_STREAM_ID(2, 4))) port_adc_isr = f;
  return false;
}
void dmaStreamRelease(const stm32_dma_stream_t *s) { (void)s; }

/* ---- stores to address 0 ------------------------------------------------------
 * mcpwm_foc_measure_inductance_current() calls mcpwm_foc_measure_inductance() with null
 * result pointers (mcpwm_foc.c:2078) and that routine writes through them
 * (mcpwm_foc.c:2048). On the STM32 address 0 aliases locked flash and the detection is known
 * to complete there. A PC would crash, so while a detection job runs we drop exactly that
 * instruction: a scalar float store whose address is below 4 KiB. Anything else still crashes. */
#include <signal.h>
int port_null_stores;
static struct sigaction old_segv;
static void on_segv(int sig, siginfo_t *si, void *uc) {
  (void)sig;
  ucontext_t *u = uc; const uint8_t *p = (const uint8_t *)u->uc_mcontext.gregs[REG_RIP]; int n = 0;
  if ((uintptr_t)si->si_addr < 4096 && p[0] == 0xF3) {
    n = 1; if ((p[n] & 0xF0) == 0x40) n++;                       /* optional REX prefix */
    if (p[n] == 0x0F && p[n + 1] == 0x11) {                      /* movss m32, xmm */
      uint8_t m = p[n + 2]; n += 3;
      if (m >> 6 != 3) {
        if ((m & 7) == 4) n++;                                   /* SIB byte */
        if (m >> 6 == 1) n += 1; else if (m >> 6 == 2) n += 4;
        u->uc_mcontext.gregs[REG_RIP] += n; port_null_stores++;
        return;
      }
    }
  }
  sigaction(SIGSEGV, &old_segv, NULL);                           /* re-fault with the old handler */
}
void port_null_guard(int on) {
  static int is_on;
  if (on && !is_on) {
    struct sigaction a = { 0 }; a.sa_sigaction = on_segv; a.sa_flags = SA_SIGINFO; sigaction(SIGSEGV, &a, &old_segv);
  } else if (!on && is_on) sigaction(SIGSEGV, &old_segv, NULL);
  is_on = on;
}
