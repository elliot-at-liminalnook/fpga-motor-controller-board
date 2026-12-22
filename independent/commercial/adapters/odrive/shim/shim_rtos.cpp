/* FreeRTOS replacement: one coroutine per vendor thread. SPDX-License-Identifier: MIT
 * Substitution: cooperative switching at blocking calls instead of pre-emption, so a
 * thread never costs time. The control loop runs as an interrupt, as on the board. */
#include <ucontext.h>
#include <cstdlib>
#include <deque>
#include <vector>
#include "cmsis_os.h"
#include "shim.hpp"
struct shim_sem { int n; };
struct shim_queue { std::deque<uint32_t> q; };
struct shim_thread {
  ucontext_t ctx; os_pthread fn; void* arg; osPriority prio; int32_t signals = 0;
  int32_t wait_mask = 0; shim_sem* wait_sem = nullptr; bool timed = false, waiting = false, dead = false;
  uint32_t wake = 0; std::vector<char> stack;
  bool ready() const {
    if (dead) return false; if (!waiting) return true;
    if (wait_mask && (signals & wait_mask) == wait_mask) return true;
    if (wait_sem && wait_sem->n > 0) return true;
    return timed && (int32_t)(shim.ms - wake) >= 0;
  }
};
static std::vector<shim_thread*> threads; static shim_thread* cur; static ucontext_t sched;
static void entry(unsigned lo, unsigned hi) {
  auto* t = (shim_thread*)(((uintptr_t)hi << 32) | lo); t->fn(t->arg); t->dead = true; swapcontext(&t->ctx, &sched);
}
static void block(uint32_t ms) {
  cur->waiting = true; cur->timed = ms != osWaitForever; cur->wake = shim.ms + ms;
  swapcontext(&cur->ctx, &sched);
}
void shim_run_threads() {
  for (bool any = true; any;) { any = false; shim_thread* best = nullptr;
    for (auto* t : threads) if (t->ready() && (!best || t->prio > best->prio)) best = t;
    if (best) { any = true; cur = best; best->waiting = false; swapcontext(&sched, &best->ctx); cur = nullptr; } }
}
extern "C" {
osThreadId osThreadCreate(const osThreadDef_t* d, void* arg) {
  auto* t = new shim_thread; t->fn = d->pthread; t->arg = arg; t->prio = d->tpriority; t->stack.resize(512 * 1024);
  getcontext(&t->ctx); t->ctx.uc_stack.ss_sp = t->stack.data(); t->ctx.uc_stack.ss_size = t->stack.size(); t->ctx.uc_link = &sched;
  makecontext(&t->ctx, (void (*)())entry, 2, (unsigned)(uintptr_t)t, (unsigned)((uintptr_t)t >> 32));
  threads.push_back(t); return t;
}
osPriority osThreadGetPriority(osThreadId t) { return t ? t->prio : osPriorityError; }
osStatus osDelay(uint32_t ms) { if (cur) { cur->wait_mask = 0; cur->wait_sem = nullptr; block(ms); } return osOK; }
osStatus osKernelStart(void);   /* adapter.cpp: leaves the vendor main() */
uint32_t osKernelSysTick(void) { return shim.ms; }
int32_t osSignalSet(osThreadId t, int32_t s) { int32_t o = t->signals; t->signals |= s; return o; }
osEvent osSignalWait(int32_t mask, uint32_t ms) {
  osEvent e{}; if ((cur->signals & mask) != mask) { cur->wait_mask = mask; cur->wait_sem = nullptr; block(ms); }
  if ((cur->signals & mask) == mask) { e.status = osEventSignal; e.value.signals = cur->signals; cur->signals &= ~mask; } else e.status = osEventTimeout;
  cur->wait_mask = 0; return e;
}
osSemaphoreId osSemaphoreCreate(const osSemaphoreDef_t*, int32_t n) { return new shim_sem{n}; }
int32_t osSemaphoreWait(osSemaphoreId s, uint32_t ms) {
  if (s->n > 0) { --s->n; return 0; } if (!cur || !ms) return -1;
  cur->wait_mask = 0; cur->wait_sem = s; block(ms); cur->wait_sem = nullptr;
  if (s->n > 0) { --s->n; return 0; } return -1;
}
osStatus osSemaphoreRelease(osSemaphoreId s) { s->n = 1; return osOK; }
osMessageQId osMessageCreate(const osMessageQDef_t*, osThreadId) { return new shim_queue; }
osEvent osMessageGet(osMessageQId, uint32_t) { osEvent e{}; e.status = osEventTimeout; return e; }
osStatus osMessagePut(osMessageQId, uint32_t, uint32_t) { return osOK; }
void vTaskDelete(osThreadId) { cur->dead = true; swapcontext(&cur->ctx, &sched); }
uint32_t xTaskGetTickCount(void) { return shim.ms; }
uint32_t xPortGetMinimumEverFreeHeapSize(void) { return 0; }
uint32_t uxTaskGetStackHighWaterMark(osThreadId) { return 0; }
}
