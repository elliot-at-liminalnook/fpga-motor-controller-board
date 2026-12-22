/* Force-included ahead of every vendor file. SPDX-License-Identifier: MIT
 * Replaces ARM instruction intrinsics so the vendor C++ compiles for a PC.
 * The vendor headers cmsis_gcc.h is skipped by predefining its guard. */
#ifndef ODRIVE_SHIM_PRELUDE_H
#define ODRIVE_SHIM_PRELUDE_H
#include <stdint.h>
#ifndef __CMSIS_GCC_H
#define __CMSIS_GCC_H
#endif
#define __ASM __asm__
#define __INLINE inline
#define __STATIC_INLINE static inline
#define __STATIC_FORCEINLINE static inline
#define __NO_RETURN __attribute__((noreturn))
#define __USED __attribute__((used))
#define __WEAK __attribute__((weak))
#define __ALIGNED(x) __attribute__((aligned(x)))
#define __RESTRICT __restrict
#define __UNALIGNED_UINT32(x) (*(uint32_t*)(x))
#ifdef __cplusplus
extern "C" {
#endif
extern uint32_t shim_primask;
static inline void __enable_irq(void) { shim_primask = 0; }
static inline void __disable_irq(void) { shim_primask = 1; }
static inline uint32_t __get_PRIMASK(void) { return shim_primask; }
static inline void __set_PRIMASK(uint32_t v) { shim_primask = v; }
static inline uint32_t __get_IPSR(void) { return 0; }
static inline uint32_t __get_CONTROL(void) { return 0; }
static inline void __set_MSP(uintptr_t v) { (void)v; }
static inline void __NOP(void) {}
static inline void __WFI(void) {}
static inline void __WFE(void) {}
static inline void __SEV(void) {}
static inline void __ISB(void) {}
static inline void __DSB(void) {}
static inline void __DMB(void) {}
static inline uint32_t __RBIT(uint32_t v) { uint32_t r = 0; for (int i = 0; i < 32; ++i) r |= ((v >> i) & 1u) << (31 - i); return r; }
static inline uint8_t __CLZ(uint32_t v) { return v ? (uint8_t)__builtin_clz(v) : 32; }
static inline uint32_t __REV(uint32_t v) { return __builtin_bswap32(v); }
static inline uint32_t __LDREXW(volatile uint32_t* a) { return *a; }
static inline uint32_t __STREXW(uint32_t v, volatile uint32_t* a) { *a = v; return 0; }
static inline void __CLREX(void) {}
/* named by unused fixed-point helpers in arm_math.h; declared only, so any real use fails to link */
uint32_t __SMUAD(uint32_t, uint32_t); uint64_t __SMLALD(uint32_t, uint32_t, uint64_t); int32_t __QADD(int32_t, int32_t);
int32_t __QSUB(int32_t, int32_t); int32_t shim_ssat(int32_t, uint32_t);
#define __SSAT(a, b) shim_ssat(a, b)
#ifdef __cplusplus
}
#endif
#endif
#ifdef __cplusplus
/* uint32_t is "unsigned long" on the ARM compiler and "unsigned int" here; the
 * vendor mixes the two in odrive_can.cpp's std::max call. Same arithmetic. */
namespace std { inline uint32_t max(uint32_t a, unsigned long b) { return a > b ? a : (uint32_t)b; } }
#endif
