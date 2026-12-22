/* VESC with its "battery regen cutoff" set (l_battery_regen_cut_start/end; ships at 1000/1100 V, so off).
 * SPDX-License-Identifier: GPL-3.0-or-later (compiled against VESC firmware headers)
 * Loads the unmodified adapter library and changes the vendor's own settings object, as VESC Tool would. */
#include "ch.h"
#include "hal.h"
#include "datatypes.h"
#include "bm_api.h"
#include <dlfcn.h>
#include <string.h>
static void *lib; static bm_api api; static const bm_api *real; static double cut0 = 1000, cut1 = 1100;
static int set_option(const char *k, double v) {
  if (!strcmp(k, "regen_cut_start")) { cut0 = v; return 0; } if (!strcmp(k, "regen_cut_end")) { cut1 = v; return 0; }
  return real->set_option(k, v); }
static int init(const bm_board *b, const bm_config *c) {
  int r = real->init(b, c); if (r) return r;
  const volatile mc_configuration *(*get)(void) = (const volatile mc_configuration *(*)(void))dlsym(lib, "mc_interface_get_configuration"); if (!get) return -20;
  mc_configuration *m = (mc_configuration *)get(); if (m->l_battery_regen_cut_start != 1000.0f || m->l_battery_regen_cut_end != 1100.0f) return -21;   /* wrong layout or default */
  m->l_battery_regen_cut_start = (float)cut0; m->l_battery_regen_cut_end = (float)cut1; return 0; }
__attribute__((visibility("default"))) const bm_api *bm_get_api(void) {
  lib = dlopen(VESC_LIB, RTLD_NOW | RTLD_LOCAL); if (!lib) return 0;
  real = ((const bm_api *(*)(void))dlsym(lib, "bm_get_api"))(); api = *real; api.set_option = set_option; api.init = init; return &api; }
