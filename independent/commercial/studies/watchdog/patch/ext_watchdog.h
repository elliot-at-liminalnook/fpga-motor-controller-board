// Added to moteus by an independent study; not part of the vendor firmware.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#pragma once

#include "mbed.h"

#include "fw/ccm.h"

namespace moteus {

/// Three independent timers which must be told, by every control
/// interrupt, that the drive is still working.  Page numbers are
/// RM0440 Rev 9.
///
///  1. Gate guard. TIM6 counts microseconds; the interrupt rewinds it.
///     If it ever overflows, its DMA request writes the "all off" pin
///     low.  No instruction has to run, and nothing is reset.
///  2. WWDG, from the bus clock: resets the chip.
///  3. IWDG, from its own oscillator: resets the chip even when the
///     main clock has stopped (p. 1556).
///
/// The interrupt only does so while the main loop is making progress.
class ExtWatchdog {
 public:
  // Nominal times.  The control interrupt runs every 33 to 67 us.
  static constexpr uint32_t kGuardUs = 200;
  static constexpr uint32_t kWwdgCounts = 6;     // x 4096 / 85 MHz = 241-289 us
  static constexpr uint32_t kIwdgReload = 7;     // x 4 / 32 kHz = 0.88-1.0 ms
  // A healthy main loop is away for up to 16 ms while it formats 2 kB
  // of settings text ("conf enumerate").  5 ms stopped a good motor.
  // With the main loop stuck, motor control and its own command timeout
  // (0.1 s) still work, so this limit can wait.
  static constexpr float kMainFaultS = 0.030f;   // turn the motor off, report
  static constexpr float kMainResetS = 0.150f;   // give up and restart

  static constexpr uint32_t kUpdateMagic = 0xb007f1a5;

  /// Call first thing.  Notes why we started, and whether that was in
  /// order to update the firmware.
  void Boot() {
    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_RCC_RTCAPB_CLK_ENABLE();
    locked_ = (RCC->CSR & (RCC_CSR_IWDGRSTF | RCC_CSR_WWDGRSTF)) != 0;
    RCC->CSR |= RCC_CSR_RMVF;
    update_ = TAMP->BKP0R == kUpdateMagic;
    if (update_) {
      PWR->CR1 |= PWR_CR1_DBP;
      TAMP->BKP0R = 0;
    }
  }

  /// After a watchdog reset the drive has forgotten which turn it is on,
  /// and a host which noticed nothing is still sending positions.  Stay
  /// off, whatever is commanded, until the host sends a stop.
  bool locked() const { return locked_; }
  void Acknowledge() { locked_ = false; }

  bool update() const { return update_; }

  /// The bootloader never feeds a watchdog and none can be stopped
  /// (p. 1557, 1566), so it has to be entered from a fresh start.
  void RestartForUpdate() {
    PWR->CR1 |= PWR_CR1_DBP;
    TAMP->BKP0R = kUpdateMagic;
    (void) TAMP->BKP0R;
    NVIC_SystemReset();
  }

  /// Call once the control interrupt is running.
  void Start(PinName all_off) {
    // Do not reset while a debugger has the processor halted.
    DBGMCU->APB1FZR1 |=
        DBGMCU_APB1FZR1_DBG_IWDG_STOP | DBGMCU_APB1FZR1_DBG_WWDG_STOP |
        DBGMCU_APB1FZR1_DBG_TIM6_STOP;

    // DMA2 channels 6 to 8 are not used by the rest of the firmware.
    __HAL_RCC_DMA2_CLK_ENABLE();
    __HAL_RCC_DMAMUX1_CLK_ENABLE();
    GPIO_TypeDef* const port = reinterpret_cast<GPIO_TypeDef*>(
        GPIOA_BASE + (GPIOB_BASE - GPIOA_BASE) * STM_PORT(all_off));
    all_off_value_ = 1u << (STM_PIN(all_off) + 16);
    DMA2_Channel8->CCR = 0;
    DMAMUX1_Channel15->CCR = DMA_REQUEST_TIM6_UP;
    DMA2_Channel8->CPAR = reinterpret_cast<uint32_t>(&port->BSRR);
    DMA2_Channel8->CMAR = reinterpret_cast<uint32_t>(&all_off_value_);
    DMA2_Channel8->CNDTR = 1;
    DMA2_Channel8->CCR =
        DMA_CCR_CIRC | DMA_CCR_DIR | (3 << DMA_CCR_PL_Pos) |
        (2 << DMA_CCR_MSIZE_Pos) | (2 << DMA_CCR_PSIZE_Pos) | DMA_CCR_EN;

    __HAL_RCC_TIM6_CLK_ENABLE();
    TIM6->CR1 = TIM_CR1_URS;  // only an overflow requests DMA
    TIM6->PSC = SystemCoreClock / 1000000 - 1;
    TIM6->ARR = kGuardUs - 1;
    TIM6->EGR = TIM_EGR_UG;
    TIM6->SR = 0;
    TIM6->DIER = TIM_DIER_UDE;

    IWDG->KR = 0xcccc;
    IWDG->KR = 0x5555;
    IWDG->PR = 0;
    IWDG->RLR = kIwdgReload;
    while (IWDG->SR != 0) {}

    __HAL_RCC_WWDG_CLK_ENABLE();
    __disable_irq();
    WWDG->CFR = 0x7f;  // no closed window, divider 1
    Feed();
    TIM6->CR1 |= TIM_CR1_CEN;
    running_ = true;
    __enable_irq();
  }

  /// From the main loop, once a millisecond, after everything else.
  void MainProgress() { main_count_ = main_count_ + 1; }

  /// A flash erase or write stops the main loop for tens of
  /// milliseconds.  That is only allowed as long as kMainResetS.
  void FlashBusy(bool busy) {
    // Finishing counts as progress.  Otherwise the interrupt would see
    // the whole wait as a stall before the main loop comes round again.
    MainProgress();
    flash_busy_ = busy;
  }

  enum Result { kGood, kMainStalled, kGateGuard };

  /// At the start of the control calculation.
  __attribute__((always_inline))
  Result ISR_Check(float period_s) {
    if (!running_) { return kGood; }
    const uint32_t count = main_count_;
    if (count != seen_) {
      seen_ = count;
      age_s_ = 0.0f;
    } else {
      age_s_ += period_s;
    }
    if (TIM6->SR & TIM_SR_UIF) {
      TIM6->SR = 0;
      return kGateGuard;
    }
    return (age_s_ > kMainFaultS && !flash_busy_) ? kMainStalled : kGood;
  }

  /// When the control calculation is complete.
  __attribute__((always_inline))
  void ISR_Done() {
    if (running_ && age_s_ < kMainResetS) { Feed(); }
  }

 private:
  __attribute__((always_inline))
  static void Feed() {
    TIM6->CNT = 0;
    IWDG->KR = 0xaaaa;
    WWDG->CR = WWDG_CR_WDGA | (0x3f + kWwdgCounts);
  }

  volatile uint32_t main_count_ = 0;
  volatile bool running_ = false;
  volatile bool flash_busy_ = false;
  bool update_ = false;
  volatile bool locked_ = false;
  uint32_t all_off_value_ = 0;
  uint32_t seen_ = 0;
  float age_s_ = 0.0f;
};

extern ExtWatchdog g_ext_watchdog;

}
