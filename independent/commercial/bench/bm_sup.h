/* External supervisor: a separate small processor with its OWN sensors.
 * SPDX-License-Identifier: MIT
 *
 * It sees only what is listed here. It never receives the controller's readings,
 * the true state or the fault schedule. It can only ask for three actions. Simple
 * limits need no code: use the case key supervisor.rules. */
#ifndef BM_SUP_H
#define BM_SUP_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define BM_SUP_ABI 1u
typedef struct {
  double t_s;                   /* its own clock, assumed perfect */
  uint32_t enc, enc_cpr; int enc_ok; double speed_rad_s;  /* own encoder; speed over speed_window_s, 0 until filled */
  double vbus_v, supply_a;      /* supply_a: mean source current since the previous evaluation, positive into the bridge */
  uint32_t heartbeat; double heartbeat_age_s;             /* counts control updates that really ran. It proves the
                                                             processor runs, not that its output is right */
} bm_sup_obs;
typedef struct { int ext_off, supply_cut, ext_brake; double delay_s; } bm_sup_out;  /* nonzero: act after delay_s */
typedef struct { uint32_t abi; int (*init)(double rate_hz, uint32_t enc_cpr); int (*step)(const bm_sup_obs *, bm_sup_out *); } bm_sup;
const bm_sup *bm_get_sup(void);
#ifdef __cplusplus
}
#endif
#endif
