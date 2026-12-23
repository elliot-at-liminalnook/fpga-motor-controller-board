/* stopboard.c with a door for Python. SPDX-License-Identifier: MIT */
#include <stddef.h>
#include "stopboard.c"
int sbh_size(void) { return (int)sizeof(sb); }
void sbh_sizes(int *n) { n[0] = (int)sizeof(sb_cfg); n[1] = (int)sizeof(sb_raw); n[2] = (int)sizeof(sb_out); n[3] = (int)sizeof(sb_dj); }
sb_dj *sbh_dj(sb *s, int i) { return &s->d[i]; }
sb_db *sbh_db(sb *s) { return &s->g; }
sb_watch *sbh_watch(sb *s, int i) { return &s->w[i]; }
/* everything it remembers, except where its limits lie: that address differs between machines */
uint32_t sbh_hashed(void) { return (uint32_t)(offsetof(sb, spare) + sizeof(uint16_t) - offsetof(sb, d)); }
uint32_t sbh_hash(sb *s) { return sb_crc(~0u, (const uint8_t *)s->d, sbh_hashed()); }
/* One wrong bit, for flips.py. mode 0: bit `bit` of the state is turned once. mode 1 or 2: bit `bit` of every raw reading is stuck at 0 or 1. mode 3: nothing wrong. Then the recorded readings run on.
 * at[0]: first step with the brake closed, at[1]: first step with it open, at[2]: first step with the drive in reset, at[3]: first step with the drive let go; -1 is never. Returns whether the step ran at all with the alive pin moving in every step. */
int sbh_flip(const sb *from, const sb_raw *r, int n, int mode, uint32_t bit, int *at) {
  static sb s; static sb_raw x; sb_out o; s = *from; at[0] = at[1] = at[2] = at[3] = -1; int ok = 1; if (mode == 0) { ((uint8_t *)&s)[offsetof(sb, d) + bit / 8] ^= (uint8_t)(1u << bit % 8); }
  uint8_t was = s.alive;
  for (int k = 0; k < n; ++k) {
    x = r[k]; if (mode == 1 || mode == 2) { uint8_t *b = &((uint8_t *)&x)[bit / 8]; const uint8_t m = (uint8_t)(1u << bit % 8); *b = (uint8_t)(mode == 1 ? *b & ~m : *b | m); } sb_step(&s, &x, &o); ok &= o.alive != was; was = o.alive;
    const int open = o.brake_hi[0] && o.brake_lo[0]; if (at[!open ? 0 : 1] < 0) { at[!open ? 0 : 1] = k; } if (at[o.reset[0] ? 2 : 3] < 0) { at[o.reset[0] ? 2 : 3] = k; } }
  return ok; }
