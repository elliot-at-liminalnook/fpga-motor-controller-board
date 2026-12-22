/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef VESC_STUBS_H
#define VESC_STUBS_H
#include "datatypes.h"
extern int stub_verbose, stub_fault_count;
extern mc_fault_code stub_last_fault;
void stub_app_defaults(void);
#endif
