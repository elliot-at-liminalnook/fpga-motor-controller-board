// Host stand-ins for what our additions touch and the maker's bench shim leaves out. Included by the generated mbed.h. SPDX-License-Identifier: Apache-2.0
// Ordinary memory. No timer runs here: the 200 us guard and the two chip watchdogs do nothing in this library.
#pragma once
#define STM_PIN(p) (static_cast<uint32_t>(p) & 0xf)
inline void joint_mode(PinName p, uint32_t m) { auto& g = moteus_shim::gpio[STM_PORT(p)]; g.MODER = (g.MODER & ~(3u << (2 * STM_PIN(p)))) | (m << (2 * STM_PIN(p))); }
inline void gpio_init_out(gpio_t* g, PinName p) { g->pin = p; if (p != NC) { joint_mode(p, 1); } }
inline void gpio_init_in_ex(gpio_t* g, PinName p, PinMode) { g->pin = p; joint_mode(p, 0); }
struct RCC_TypeDef { shim_reg CSR; }; struct TAMP_TypeDef { shim_reg BKP0R; }; struct PWR_TypeDef { shim_reg CR1; }; struct DBG_TypeDef { shim_reg APB1FZR1; };
struct IWDG_TypeDef { shim_reg KR, PR, RLR, SR; }; struct WWDG_TypeDef { shim_reg CR, CFR, SR; };
namespace moteus_shim { inline RCC_TypeDef rcc; inline TAMP_TypeDef tamp; inline PWR_TypeDef pwr; inline DBG_TypeDef dbg; inline IWDG_TypeDef iwdg; inline WWDG_TypeDef wwdg; inline TIM_TypeDef tim6; }
#define RCC (&moteus_shim::rcc)
#define TAMP (&moteus_shim::tamp)
#define PWR (&moteus_shim::pwr)
#define DBGMCU (&moteus_shim::dbg)
#define IWDG (&moteus_shim::iwdg)
#define WWDG (&moteus_shim::wwdg)
#define TIM6 (&moteus_shim::tim6)
#define DMA2_Channel8 (&moteus_shim::dma[15])
#define DMAMUX1_Channel15 (&moteus_shim::dmamux[15])
#define __HAL_RCC_PWR_CLK_ENABLE() ((void)0)
#define __HAL_RCC_RTCAPB_CLK_ENABLE() ((void)0)
#define __HAL_RCC_TIM6_CLK_ENABLE() ((void)0)
#define __HAL_RCC_WWDG_CLK_ENABLE() ((void)0)
[[noreturn]] inline void NVIC_SystemReset() { moteus_shim::die("reset asked for"); }
enum : uint32_t { RCC_CSR_IWDGRSTF = 1u << 29, RCC_CSR_WWDGRSTF = 1u << 30, RCC_CSR_RMVF = 1u << 23, PWR_CR1_DBP = 1u << 8, DMA_REQUEST_TIM6_UP = 8, DMA_CCR_PL_Pos = 12,
  DBGMCU_APB1FZR1_DBG_IWDG_STOP = 1u << 12, DBGMCU_APB1FZR1_DBG_WWDG_STOP = 1u << 11, TIM_CR1_URS = 1u << 2, TIM_DIER_UDE = 1u << 8, WWDG_CR_WDGA = 1u << 7 };
