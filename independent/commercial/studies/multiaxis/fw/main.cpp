/* Bare program that times the control steps. SPDX-License-Identifier: Apache-2.0
 * mark(id) is a point the emulators look for. Results go to R[] and the program then spins. */
#include "kernel.hpp"
#ifndef MAXN
#define MAXN 16
#endif
extern "C" __attribute__((noinline, noclone, section(".mark"))) void mark(uint32_t id) { asm volatile("" : : "r"(id)); }
__attribute__((section(".results"))) volatile uint32_t R[256];
static Axis ax[MAXN]; static Raw raw[MAXN]; static Cmd cmd[MAXN]; static Out out[MAXN]; static uint32_t seed = 12345;
#ifdef USE_CORDIC
/* vendor class: starts the chip's sine/cosine block and waits for it */
static Cordic* trig; alignas(4) static char trig_mem[4];
#define TRIG (*trig)
#else
struct Soft { SinCos operator()(int32_t t) const { return sincos_soft(t); } }; static const Soft soft;
#define TRIG soft
#endif
__attribute__((noinline)) void run_joints(int n, uint32_t now) { for (int k = 0; k < n; ++k) joint_step(TRIG, ax[k], raw[k], cmd[k], out[k], now); }
__attribute__((noinline)) void run_brushed(int n, uint32_t now) { for (int k = 0; k < n; ++k) brushed_step(ax[k], raw[k], cmd[k], out[k], now); }
/* Only the mathematics usually meant by "an FOC step": angle to sin/cos, Park, two PIs, inverse Park. */
__attribute__((noinline)) void run_core(int n) { for (int k = 0; k < n; ++k) { Axis& a = ax[k];
  SinCos sc = TRIG(int32_t(raw[k].enc << 16)); DqTransform dq(sc, raw[k].adc[0] * .01f, raw[k].adc[1] * .01f, raw[k].adc[2] * .01f);
  float d = SimplePI(&a.pi, &a.d).Apply(dq.d, 0, kDt), q = SimplePI(&a.pi, &a.q).Apply(dq.q, 1.f, kDt);
  InverseDqTransform v(sc, d, q); a.id = v.a; a.iq = v.b; a.iq_ref = v.c; } }
#ifdef WITH_REVE
extern "C" void reve_init(void); extern "C" void reve_run(int kind, uint32_t* out);
#endif
#ifdef WITH_SFOC
void sfoc_init(); void sfoc_run(int n);
#endif
static void reset_all() { seed = 12345; for (int k = 0; k < MAXN; ++k) { axis_init(ax[k]); raw[k] = Raw{}; cmd[k] = Cmd{.02f, 0, .005f, .5f, .01f, 0}; } }
static void feed(int n, int t) { for (int k = 0; k < n; ++k) { make_raw(raw[k], seed, uint16_t(t + 1)); cmd[k].stamp = uint32_t(t); } }
#ifndef __arm__
#define main kernel_main
#endif
extern "C" int main() {
#ifdef USE_CORDIC
  trig = new (trig_mem) Cordic();
#endif
  int w = 0;
  mark(1); mark(2);                                   /* the cost of marking, subtracted later */
#ifdef __arm__
  /* Known answer: 100 adds at 1 cycle and 10 divides at 14 (Cortex-M4 manual) must read 240. */
  mark(600); asm volatile(".rept 100\n adds r3, r3, #1\n .endr\n .rept 10\n vdiv.f32 s0, s0, s1\n .endr" ::: "r3", "s0", "cc"); mark(2);
#endif
  for (int n : {1, 2, 4, 8, 16}) { reset_all();
    for (int t = 0; t < 20; ++t) { feed(n, t); mark(100 + n); run_joints(n, uint32_t(t)); mark(2); }
    uint32_t h = 0; for (int k = 0; k < n; ++k) for (int j = 0; j < 3; ++j) h = h * 31 + out[k].ccr[j]; R[w++] = h; R[w++] = out[0].enable; }
  for (int j = 0; j < 3; ++j) R[w++] = out[3].ccr[j];
  for (int n : {1, 4, 8, 16}) { reset_all();
    for (int t = 0; t < 20; ++t) { feed(n, t); mark(200 + n); run_brushed(n, uint32_t(t)); mark(2); } }
  R[w++] = out[1].ccr[0]; R[w++] = out[1].ccr[1];
  reset_all(); for (int n : {1, 8}) for (int t = 0; t < 20; ++t) { feed(n, t); mark(300 + n); run_core(n); mark(2); }
#ifdef WITH_REVE
  uint32_t ro[4]; reve_init(); for (int kind = 0; kind < 4; ++kind) for (int t = 0; t < 20; ++t) { mark(400 + kind); reve_run(kind, ro); mark(2); }
  for (uint32_t x : ro) R[w++] = x;
#endif
#ifdef WITH_SFOC
  sfoc_init(); for (int n : {1, 2, 4, 8}) for (int t = 0; t < 20; ++t) { mark(500 + n); sfoc_run(n); mark(2); }
#endif
  R[255] = uint32_t(w) | 0xD0E50000u; mark(999); return 0;
}
#ifdef __arm__
extern uint32_t _estack, _sidata, _sdata, _edata, _sbss, _ebss; extern "C" void (*__init_array_start[])(void); extern "C" void (*__init_array_end[])(void);
extern "C" __attribute__((naked, section(".start"), noreturn)) void Start() { asm volatile("ldr r0, =_estack\n mov sp, r0\n b Start2\n"); }
extern "C" __attribute__((used, noreturn, optimize("no-tree-loop-distribute-patterns"))) void Start2() {
  *reinterpret_cast<volatile uint32_t*>(0xE000ED88) |= 0xF << 20; asm volatile("dsb\n isb");   /* floating point on */
#ifdef IN_FLASH
  *reinterpret_cast<volatile uint32_t*>(0x40022000) = 0x704;   /* 4 wait states, prefetch and both caches on: needed at 170 MHz */
#endif
  for (uint32_t *s = &_sidata, *d = &_sdata; d < &_edata;) *d++ = *s++;
  for (uint32_t* d = &_sbss; d < &_ebss;) *d++ = 0;
  for (auto f = __init_array_start; f < __init_array_end; ++f) (*f)();
  main(); asm volatile("done: b.n done"); __builtin_unreachable();
}
extern "C" { void _exit(int) { for (;;) {} } void* _sbrk(int) { return (void*)-1; } int _write(int, char*, int n) { return n; } int _close(int) { return -1; }
int _fstat(int, void*) { return 0; } int _isatty(int) { return 1; } int _lseek(int, int, int) { return 0; } int _read(int, char*, int) { return 0; } int _kill(int, int) { return -1; } int _getpid() { return 1; }
void* __dso_handle; int __cxa_atexit(void (*)(void*), void*, void*) { return 0; } }
void operator delete(void*) noexcept {} void operator delete(void*, unsigned) noexcept {}
#endif
