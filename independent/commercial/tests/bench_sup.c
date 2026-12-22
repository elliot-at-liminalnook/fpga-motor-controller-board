/* SPDX-License-Identifier: MIT
 * Example supervisor: cuts the gates when speed from its own encoder exceeds 30 rad/s, or its bus reading 50 V. */
#include "bm_sup.h"
static int init(double hz, uint32_t cpr) { return hz > 0 && cpr > 1 ? 0 : -1; }
static int step(const bm_sup_obs *o, bm_sup_out *u) { u->ext_off = o->speed_rad_s > 30 || o->speed_rad_s < -30 || o->vbus_v > 50; u->delay_s = 1e-3; return 0; }
static const bm_sup S = {BM_SUP_ABI, init, step};
const bm_sup *bm_get_sup(void) { return &S; }
