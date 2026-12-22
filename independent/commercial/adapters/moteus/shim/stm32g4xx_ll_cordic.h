// SPDX-License-Identifier: Apache-2.0
// Host stand-in for the STM32G4 CORDIC block: exact cosine and sine rounded to
// q31. The real block at 5 cycles is less exact; that error is NOT modelled.
#pragma once
#include <cmath>
#include "mbed.h"
namespace moteus_shim { inline int32_t cordic_out[2]; inline int cordic_n = 0;
inline int32_t q31(double x) { double v = std::nearbyint(x * 2147483648.0);
  return v > 2147483647.0 ? 2147483647 : static_cast<int32_t>(v); } }
struct CORDIC_TypeDef {}; inline CORDIC_TypeDef shim_cordic;
#define CORDIC (&shim_cordic)
#define __HAL_RCC_CORDIC_CLK_ENABLE() ((void)0)
#define LL_CORDIC_Config(...) ((void)0)
inline void LL_CORDIC_WriteData(CORDIC_TypeDef*, uint32_t theta) {
  const double a = static_cast<int32_t>(theta) * (3.14159265358979323846 / 2147483648.0);
  moteus_shim::cordic_out[0] = moteus_shim::q31(std::cos(a));
  moteus_shim::cordic_out[1] = moteus_shim::q31(std::sin(a)); moteus_shim::cordic_n = 0; }
inline uint32_t LL_CORDIC_ReadData(CORDIC_TypeDef*) {
  return static_cast<uint32_t>(moteus_shim::cordic_out[moteus_shim::cordic_n++ & 1]); }
