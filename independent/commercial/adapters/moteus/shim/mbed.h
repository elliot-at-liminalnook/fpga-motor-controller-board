// SPDX-License-Identifier: Apache-2.0
// Host stand-in for mbed.h / the STM32G4 register file.
//
// The vendor's bldc_servo.cc, drv8323.cc and moteus_hw.cc are compiled
// unmodified on top of this. Every peripheral is ordinary memory; the adapter
// writes the ADC results before calling the vendor ISR and reads the timer
// compare registers and gate-driver pins after it. Nothing here models time.
#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <optional>
#include "PinNames.h"

typedef volatile uint32_t shim_reg;
struct TIM_TypeDef { shim_reg CR1, CR2, SMCR, DIER, SR, EGR, CCMR1, CCMR2, CCER, CNT, PSC, ARR, CCR1, CCR2, CCR3, CCR4; };
struct ADC_TypeDef { shim_reg ISR, IER, CR, CFGR, CFGR2, SMPR1, SMPR2, SQR1, DR, JSQR, JDR1, JDR2, JDR3, JDR4, CALFACT, DIFSEL; };
struct ADC_Common_TypeDef { shim_reg CSR, CCR; };
struct GPIO_TypeDef { shim_reg MODER, OTYPER, PUPDR, IDR, ODR, BSRR, BRR; };
struct LPTIM_TypeDef { shim_reg ISR, ICR, CR, ARR, CMP; };
struct DMA_Channel_TypeDef { shim_reg CCR, CNDTR, CPAR, CMAR; };
struct DMAMUX_Channel_TypeDef { shim_reg CCR; };
struct USART_TypeDef { shim_reg CR1, CR2, CR3, BRR, ISR, ICR, TDR, RDR; };
struct DAC_TypeDef { shim_reg DHR12R1; };
struct SCB_Type { shim_reg ICSR; };

namespace moteus_shim {
inline TIM_TypeDef tim[6]; inline ADC_TypeDef adc[5]; inline ADC_Common_TypeDef adc_common[2];
inline GPIO_TypeDef gpio[6]; inline LPTIM_TypeDef lptim1; inline DMA_Channel_TypeDef dma[16];
inline DMAMUX_Channel_TypeDef dmamux[16]; inline USART_TypeDef usart[4]; inline DAC_TypeDef dac; inline SCB_Type scb;
inline TIM_TypeDef us_timer; inline uint32_t now_us = 0, busy_us = 0;
// Busy-waits read the microsecond counter in a loop; let each read take 1 us.
inline TIM_TypeDef* mst() { us_timer.CNT = now_us + ++busy_us; return &us_timer; }

// The gate driver as an SPI slave with eight 11-bit registers (SPI mode 1).
struct DrvSpi { uint16_t regs[8] = {}; PinName cs = NC, sck = NC, mosi = NC, miso = NC, nfault = NC;
  int cs_v = 1, sck_v = 0, mosi_v = 0, miso_v = 0, n = 0; uint32_t in = 0; bool fault = false;
  int addr = 0;
  void write(PinName p, int v) {
    if (p == mosi) mosi_v = v;
    else if (p == cs) { if (cs_v && !v) { n = 0; in = 0; addr = 0; }
      if (!cs_v && v && n == 16 && !(in & 0x8000)) { int a = (in >> 11) & 0xf; if (a >= 2 && a < 8) regs[a] = in & 0x7ff; } cs_v = v; }
    else if (p == sck && !cs_v) {
      if (!sck_v && v) { if (n == 5) addr = in & 7; miso_v = n >= 5 ? (regs[addr] >> (15 - n)) & 1 : 0; }  // rising: shift out
      if (sck_v && !v) { in = (in << 1) | (mosi_v & 1); ++n; }                                               // falling: capture
    }
    if (p == sck) sck_v = v; }
  int read(PinName p) const { if (p == miso) return miso_v; if (p == nfault) return fault ? 0 : 1; return 0; }
}; inline DrvSpi drv;
[[noreturn]] inline void die(const char* w) { std::fprintf(stderr, "moteus shim: %s\n", w); std::abort(); }
}

#define TIM1 (&moteus_shim::tim[1])
#define TIM2 (&moteus_shim::tim[2])
#define TIM3 (&moteus_shim::tim[3])
#define TIM4 (&moteus_shim::tim[4])
#define TIM5 (&moteus_shim::tim[5])
#define ADC1 (&moteus_shim::adc[0])
#define ADC2 (&moteus_shim::adc[1])
#define ADC3 (&moteus_shim::adc[2])
#define ADC4 (&moteus_shim::adc[3])
#define ADC5 (&moteus_shim::adc[4])
#define ADC12_COMMON (&moteus_shim::adc_common[0])
#define ADC345_COMMON (&moteus_shim::adc_common[1])
#define GPIOA_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[0]))
#define GPIOB_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[1]))
#define GPIOC_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[2]))
#define GPIOD_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[3]))
#define GPIOE_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[4]))
#define GPIOF_BASE (reinterpret_cast<uintptr_t>(&moteus_shim::gpio[5]))
#define LPTIM1 (&moteus_shim::lptim1)
#define DAC (&moteus_shim::dac)
#define DAC1 (&moteus_shim::dac)
#define SCB (&moteus_shim::scb)
#define DMA1_Channel1 (&moteus_shim::dma[0])
#define DMA1_Channel2 (&moteus_shim::dma[1])
#define DMA2_Channel1 (&moteus_shim::dma[8])
#define DMA2_Channel2 (&moteus_shim::dma[9])
#define DMAMUX1_Channel0 (&moteus_shim::dmamux[0])
#define DMAMUX1_Channel1 (&moteus_shim::dmamux[1])
#define DMAMUX1_Channel6 (&moteus_shim::dmamux[6])
#define DMAMUX1_Channel7 (&moteus_shim::dmamux[7])
#define DMAMUX1_Channel8 (&moteus_shim::dmamux[8])

// Bit names. Only internal consistency matters on the host: the vendor code
// writes them and either the vendor code or the adapter reads them back.
enum : uint32_t {
  TIM_DIER_UIE = 1u << 0, TIM_DIER_CC4DE = 1u << 12, TIM_CR1_CEN = 1u << 0, TIM_CR1_DIR = 1u << 4, TIM_CR1_CMS_Pos = 5,
  TIM_CR1_ARPE = 1u << 7, TIM_SR_UIF = 1u << 0, TIM_EGR_UG = 1u << 0,
  ADC_ISR_EOSMP = 1u << 1, ADC_ISR_EOS = 1u << 3, ADC_CR_ADEN = 1u << 0, ADC_CR_ADDIS = 1u << 1, ADC_CR_JADSTART = 1u << 3, ADC_CR_ADSTART = 1u << 2, ADC_ISR_EOC = 1u << 2, ADC_CCR_PRESC_Pos = 18, ADC_SMPR2_SMP17_Pos = 21,
  ADC_CCR_CKMODE_Pos = 16, ADC_CCR_DUAL_Pos = 0, ADC_SQR1_L_Pos = 0, ADC_SQR1_SQ1_Pos = 6,
  ADC_JSQR_JL_Pos = 0, ADC_JSQR_JSQ1_Pos = 9, ADC_JSQR_JSQ2_Pos = 15, ADC_JSQR_JSQ3_Pos = 21, ADC_JSQR_JSQ4_Pos = 27,
  LPTIM_CR_ENABLE = 1u << 0, LPTIM_CR_SNGSTRT = 1u << 1, LPTIM_ICR_ARROKCF = 1u << 4, LPTIM_ICR_CMPOKCF = 1u << 3,
  LPTIM_ISR_ARROK = 1u << 4, LPTIM_ISR_CMPOK = 1u << 3,
  DMA_CCR_EN = 1u << 0, DMA_CCR_DIR = 1u << 4, DMA_CCR_CIRC = 1u << 5, DMA_CCR_PSIZE_Pos = 8, DMA_CCR_MSIZE_Pos = 10,
  SCB_ICSR_PENDSVSET_Msk = 1u << 28, SCB_ICSR_PENDSVCLR_Msk = 1u << 27 };

enum IRQn_Type { IRQ_NONE = 0, PendSV_IRQn = -2, TIM1_UP_TIM16_IRQn = 25, TIM2_IRQn = 28, TIM3_IRQn = 29, TIM4_IRQn = 30, TIM5_IRQn = 50 };
inline void NVIC_SetVector(IRQn_Type, uint32_t) {}
inline void HAL_NVIC_SetPriority(IRQn_Type, uint32_t, uint32_t) {}
inline void NVIC_EnableIRQ(IRQn_Type) {}
inline void NVIC_DisableIRQ(IRQn_Type) {}
inline uint32_t NVIC_GetEnableIRQ(IRQn_Type) { return 1; }
inline void __disable_irq() {}
inline void __enable_irq() {}

constexpr uint32_t SystemCoreClock = 170000000;           // fw/moteus.cc clock setup
inline uint32_t HAL_RCC_GetPCLK1Freq() { return 85000000; } // fw/moteus.cc:78, HCLK/2
enum HAL_StatusTypeDef { HAL_OK = 0 };
struct RCC_PeriphCLKInitTypeDef { uint32_t PeriphClockSelection, Lptim1ClockSelection; };
enum { RCC_PERIPHCLK_LPTIM1, RCC_LPTIM1CLKSOURCE_PCLK1 };
inline HAL_StatusTypeDef HAL_RCCEx_PeriphCLKConfig(RCC_PeriphCLKInitTypeDef*) { return HAL_OK; }
struct LPTIM_HandleTypeDef { LPTIM_TypeDef* Instance; struct { struct { uint32_t Source, Prescaler; } Clock; struct { uint32_t Source; } Trigger;
  uint32_t OutputPolarity, UpdateMode, CounterSource, Input1Source, Input2Source; } Init; };
enum { LPTIM_CLOCKSOURCE_APBCLOCK_LPOSC, LPTIM_PRESCALER_DIV4, LPTIM_TRIGSOURCE_SOFTWARE, LPTIM_OUTPUTPOLARITY_HIGH,
  LPTIM_UPDATE_IMMEDIATE, LPTIM_COUNTERSOURCE_INTERNAL, LPTIM_INPUT1SOURCE_GPIO, LPTIM_INPUT2SOURCE_GPIO };
inline HAL_StatusTypeDef HAL_LPTIM_Init(LPTIM_HandleTypeDef*) { return HAL_OK; }
struct TIM_HandleTypeDef { TIM_TypeDef* Instance; struct { uint32_t Period, Prescaler, ClockDivision, CounterMode, RepetitionCounter; } Init; };
enum { TIM_COUNTERMODE_UP };
inline HAL_StatusTypeDef HAL_TIM_Base_Init(TIM_HandleTypeDef*) { return HAL_OK; }
#define TIM_MST (moteus_shim::mst())
#define TIM_MST_BIT_WIDTH 32
#define TIM_MST_RCC ((void)0)
#define __HAL_RCC_ADC12_CLK_ENABLE() ((void)0)
#define __HAL_RCC_ADC345_CLK_ENABLE() ((void)0)
#define __HAL_RCC_LPTIM1_FORCE_RESET() ((void)0)
#define __HAL_RCC_LPTIM1_RELEASE_RESET() ((void)0)
#define __HAL_RCC_LPTIM1_CLK_ENABLE() ((void)0)
#define __HAL_RCC_DMA1_CLK_ENABLE() ((void)0)
#define __HAL_RCC_DMA2_CLK_ENABLE() ((void)0)
#define __HAL_RCC_DMAMUX1_CLK_ENABLE() ((void)0)

// Pin tables. The three PWM pins are channels 1-3 of one timer; every analog
// pin gets a unique channel number so the adapter can see which one ADC5 is on.
struct PinMap { int kind; };
inline const PinMap PinMap_PWM[1] = {{0}}, PinMap_ADC[1] = {{1}}, PinMap_UART_TX[1] = {{2}};
inline uintptr_t pinmap_peripheral(PinName, const PinMap* m) { return m->kind == 0 ? reinterpret_cast<uintptr_t>(TIM2) : reinterpret_cast<uintptr_t>(&moteus_shim::usart[0]); }
inline uint32_t pinmap_function(PinName p, const PinMap* m) { return m->kind == 0 ? (static_cast<uint32_t>(p) & 0xf) + 1 : (static_cast<uint32_t>(p) & 0xff); }
#define STM_PIN_CHANNEL(f) (f)
#define STM_PIN_INVERTED(f) false

enum PinMode { PullNone, PullUp, PullDown };
inline void pin_mode(PinName, PinMode) {}
struct gpio_t { PinName pin; };
inline void gpio_init_out(gpio_t* g, PinName p) { g->pin = p; }
inline void gpio_write(gpio_t*, int) {}
struct DigitalOut { PinName p; DigitalOut(PinName pin, int v = 0) : p(pin) { write(v); }
  void write(int v) { moteus_shim::drv.write(p, v); } void operator=(int v) { write(v); } };
struct DigitalIn { PinName p; DigitalIn(PinName pin, PinMode = PullNone) : p(pin) {} int read() { return moteus_shim::drv.read(p); } };
struct PwmOut { PwmOut(PinName) {} };
struct AnalogIn { AnalogIn(PinName) {} };
struct AnalogOut { AnalogOut(PinName) {} };
[[noreturn]] inline void mbed_die() { moteus_shim::die("mbed_die"); }
