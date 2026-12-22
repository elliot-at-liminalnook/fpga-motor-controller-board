// ODrive 0.5.6 with the settings its manual gives for a brake resistor (docs/getting-started.rst:328-355). SPDX-License-Identifier: MIT
// Loads the unmodified adapter library and changes the vendor's own settings object. The vendor code computes the resistor's duty.
#include "odrive_main.h"
#include "bm_api.h"
#include <dlfcn.h>
#include <cstdlib>
#include <cstring>
static void* lib; static bm_api api; static const bm_api* real; static ODrive* od; static float *amps, *volts; static bool* armed;
static double R = 2, start = 0, stop = 0, neg = -.01;
template <class T> static T* sym(const char* n) { void* p = dlsym(lib, n); if (!p) abort(); return (T*)p; }
static int set_option(const char* k, double v) {
  if (!strcmp(k, "brake_resistance")) { R = v; return 0; } if (!strcmp(k, "ramp_start")) { start = v; return 0; } if (!strcmp(k, "ramp_end")) { stop = v; return 0; }
  if (!strcmp(k, "dc_max_negative_current_a")) neg = v; return real->set_option(k, v); }
static bool done = false;
static void apply() { done = true;
  od->config_.brake_resistance = R; od->config_.enable_brake_resistor = true; od->config_.dc_max_negative_current = neg;
  if (stop > start) { od->config_.dc_bus_overvoltage_ramp_start = start; od->config_.dc_bus_overvoltage_ramp_end = stop; od->config_.enable_dc_bus_overvoltage_ramp = true; }
  ((void (*)())sym<void>("safety_critical_arm_brake_resistor"))(); }
static int step(const bm_obs* o, bm_out* u) { int r = real->step(o, u); if (!done) apply(); return r; }   // the first step boots the board
extern "C" __attribute__((visibility("default"))) const bm_api* bm_get_api(void) {
  lib = dlopen(ODRIVE_LIB, RTLD_NOW | RTLD_LOCAL); if (!lib) return nullptr;
  real = ((const bm_api* (*)())dlsym(lib, "bm_get_api"))(); api = *real; od = sym<ODrive>("odrv"); amps = sym<float>("brake_resistor_current"); volts = sym<float>("vbus_voltage"); armed = sym<bool>("brake_resistor_armed");
  api.set_option = set_option; api.step = step; return &api; }
// Average conductance across the bus = duty / R. Zero once the firmware has disarmed the resistor.
extern "C" __attribute__((visibility("default"))) double regen_brake_siemens() { return *armed && *volts > 1 && *amps > 0 ? *amps / *volts : 0; }
