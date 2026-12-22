/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef VESC_PORT_H
#define VESC_PORT_H
#include <stdint.h>
#include "hal.h"
int port_map_registers(void);
double port_now(void);
uint64_t port_switches(void);
void port_run_until(double t);
void port_null_guard(int on);
extern int port_null_stores;
extern void (*port_after_vendor)(void);
extern int port_drv_fault, port_enc_ok;
extern uint32_t port_enc21;
extern stm32_dmaisr_t port_adc_isr;
#endif
