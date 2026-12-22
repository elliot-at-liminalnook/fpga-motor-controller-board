/* OPTIONAL bench extension, separate from bm_api.h and not required.
 * SPDX-License-Identifier: MIT
 *
 * Some controllers average many converter readings per control event. bm_obs
 * carries only one reading per phase. An adapter that needs more exports
 *     const bm_ext *bm_get_ext(void);
 * The harness then converts n_samples groups, equally spaced by spacing_s and
 * ENDING at the ordinary hold instant (event + sample_offset_s), and hands them
 * over immediately before step(). codes[n_samples-1] == bm_obs.adc_i.
 * Still raw converter codes only. Same amplifier, noise and faults. */
#ifndef BM_EXT_H
#define BM_EXT_H
#include "bm_api.h"
#ifdef __cplusplus
extern "C" {
#endif
#define BM_EXT_MAX 256
typedef struct {
  uint32_t abi;               /* BM_ABI */
  int n_samples; double spacing_s;
  void (*samples)(const int32_t (*codes)[3], int n);
} bm_ext;
const bm_ext *bm_get_ext(void);
#ifdef __cplusplus
}
#endif
#endif
