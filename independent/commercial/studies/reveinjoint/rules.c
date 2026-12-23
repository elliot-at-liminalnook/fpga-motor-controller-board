// SPDX-License-Identifier: MIT
// Their rules alone (reve/controller/inspect.h, commit 00001f2e, unchanged), for the test that judges the monitor's stored packets a second time.
#include "controller/inspect.h"
// out[k]: the alarm bits of packet k. mask as in monitor.hpp; the first packet has no earlier reading to jump from.
void judge(const uint8_t *book, long n, unsigned mask, uint16_t *out) {
  EIProfile p; EIHistory h = {0}; for (unsigned i = 0; i < 256; ++i) { unsigned v = i; for (int k = 0; k < 8; ++k) v = v & 128 ? (v << 1 ^ 7) & 255 : v << 1; p.rem[i] = (uint8_t)v; }
  for (long k = 0; k < n; ++k) { EIPair x; for (int i = 0; i < 12; ++i) { x.a[i] = book[24 * k + i]; x.b[i] = book[24 * k + 12 + i]; } out[k] = (uint16_t)(ei_watch(&p, &x, &h) & mask); if (k == 0) out[k] &= (uint16_t)~256u; }
}
