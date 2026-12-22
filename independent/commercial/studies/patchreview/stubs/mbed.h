// Just enough of the processor for headers.cc. SPDX-License-Identifier: Apache-2.0
#pragma once
#include <cmath>
#include <cstdint>
struct DWT_Type { volatile uint32_t CYCCNT = 0; }; extern DWT_Type g_dwt;
#define DWT (&g_dwt)
struct FDCAN_GlobalTypeDef { volatile uint32_t RXF0S = 0; };
extern void (*g_before_disable)();  // an interrupt which comes at the worst moment
inline void __disable_irq() { if (g_before_disable) { g_before_disable(); } }
inline void __enable_irq() {}
