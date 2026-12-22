// SPDX-License-Identifier: Apache-2.0
// Shadows vendor fw/aux_port.h (SPI/I2C/UART drivers for encoders). Keeps the
// members bldc_servo.cc uses. The adapter supplies the word a driver would have
// returned from FinishSample(); value/nonce/active are set exactly as
// fw/aux_port.h:165-169 does for the AS5047.
#pragma once
#include "mbed.h"
#include "mjlib/base/inplace_function.h"
#include "fw/aux_common.h"
#include "fw/ccm.h"
#include "fw/millisecond_timer.h"
namespace moteus {
class AuxPort { public:
  using Config = aux::AuxConfig; using Status = aux::AuxStatus;
  Status status_; Config config_; uint32_t word_ = 0; bool present_ = false;
  const Status* status() const { return &status_; }
  const Config* config() const { return &config_; }
  USART_TypeDef* debug_uart() const { return nullptr; }
  void ISR_MaybeStartSample() {}
  void ISR_MaybeFinishSample() { if (!present_) return; status_.spi.active = true; status_.spi.value = word_; status_.spi.nonce += 1; }
  void ISR_EndAnalogSample() {}
}; }
