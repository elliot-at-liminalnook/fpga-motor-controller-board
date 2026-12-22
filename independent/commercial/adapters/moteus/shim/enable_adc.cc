// SPDX-License-Identifier: Apache-2.0
// Replaces vendor fw/stm32g4_adc.cc, which waits on real converter hardware.
// Separate file: the vendor header places this function in section .ccmram.
#include "fw/stm32g4_adc.h"
namespace moteus { void EnableAdc(MillisecondTimer*, ADC_TypeDef*, int, int, AdcTriggerMode) {} }
