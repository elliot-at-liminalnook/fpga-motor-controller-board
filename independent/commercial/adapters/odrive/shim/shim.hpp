/* Private link between the shims and adapter.cpp. SPDX-License-Identifier: MIT */
#pragma once
#include <cstdint>
struct ShimState {
  uint32_t ms = 0;            /* simulated HAL tick */
  uint16_t enc14 = 0; bool enc_ok = true;  /* word the emulated SPI encoder returns */
  uint16_t drv_regs[2][4] = {}; uint16_t drv_addr[2] = {}; bool drv_fault = false;
};
extern ShimState shim;
void shim_run_threads();                    /* run every ready coroutine until all block */
bool shim_can_push(uint32_t id, const uint8_t* data, uint8_t len);
void shim_mid_cycle();                      /* called from uart_poll, see adapter.cpp */
void shim_user_config();                    /* called where the vendor starts board set-up */
