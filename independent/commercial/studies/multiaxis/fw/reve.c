/* Runs the project's Revision E controller functions, unmodified, from commit e77d0b5. */
#include <stdint.h>
#include "current.h"
static ECalibration cal; static EDrive drive[4]; static EHistory hist[4]; static EAction act; static unsigned seq[4];
void reve_init(void) {
  cal.rail = 2048; for (int k = 0; k < 3; ++k) { cal.zero[k] = 1.5f; cal.amperes[k] = .02f; }
  for (int k = 0; k < 4; ++k) { EDrive d = {0, 3, 1400, 30, .8f, .1f, 10.f, 20.f, 40.f, 60.f, 10.f, 50.f}; d.mode = k & 1 ? E_SPIN | E_CARRY | E_ADVANCE | E_DECOUPLE : 0; drive[k] = d; }
}
/* kind 0: 2 readings, plain. 1: 2 readings, all four extras. 2: 75 readings, plain. 3: 75 readings, extras, motion-weighted. */
void reve_run(int kind, uint32_t* out) {
  EIntegral in; e_begin(&in); cal.count = kind < 2 ? 2 : 75;
  for (unsigned n = 0; n < cal.count; ++n) { int code[3] = {120 + (int)n, -70, -45}; e_measure(&in, &cal, code); }
  EFrame f; f.sequence = ++seq[kind]; f.permit = 1; f.bus = 24.f; f.request = 2.f; f.turn = .05f; f.age = .7f; f.axis = e_rot(.6f);
  f.observed = e_average(&cal, &in, f.axis, f.turn, kind == 3, &f.current);
  unsigned bad = e_control(&drive[kind], &f, &hist[kind], &act);
  out[kind] = bad << 24 | act.width[0][0];
}
