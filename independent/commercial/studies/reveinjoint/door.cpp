// SPDX-License-Identifier: MIT
// Level 1 of the joint with Revision E inside: ../../joint/core.cpp and cases/more.cpp, included, with the substitutions of native.py.
#include "joint/cases/more.cpp"
extern "C" {
int rj_fault(void *vp, int k, double v) { return guard([&] { auto &j = ((Port *)vp)->s.j; switch (k) {
  case 0: j.plant(v); return 0;                                              // the program works out a wrong voltage and believes it
  case 1: j.stuck[0] = v; return 0;                                          // the current converter of phase A always gives this code
  case 2: j.limit(v); j.wide = v; j.tmax *= v; return 0;                     // the current limit in memory is v times too high
  case 3: j.deaf = v != 0; return 0;                                         // the part of the program that takes orders is stuck
  default: return -1; } }, -1); }
void rj_state(void *vp, double *o) { auto &j = ((Port *)vp)->s.j; o[0] = j.mon_why; o[1] = j.mon_t; o[2] = j.law_fault; o[3] = j.reve_lives(); bm_tele z{}; j.api->telemetry(&z); o[4] = z.fault >> 16; o[5] = j.ang; o[6] = j.tr.v; o[7] = (double)j.over; o[8] = (double)j.rejected; }
long rj_book(void *vp, uint8_t *o, long room) { auto &b = ((Port *)vp)->s.j.mon_book; if (o) memcpy(o, b.data(), std::min<long>(room, (long)b.size())); return (long)b.size(); }      // every packet the monitor judged, 24 bytes each
}
