/* SPDX-License-Identifier: GPL-3.0-or-later
 * Replaces the ARM inline-assembly CMSIS header on the host. */
#ifndef VESC_SHIM_CMSIS_ASM
#define VESC_SHIM_CMSIS_ASM
#define __DSB() ((void)0)
#define __ISB() ((void)0)
#define __DMB() ((void)0)
#define __NOP() ((void)0)
#define __WFI() ((void)0)
#define __disable_irq() ((void)0)
#define __enable_irq() ((void)0)
#define __BKPT(x) ((void)0)
#endif
