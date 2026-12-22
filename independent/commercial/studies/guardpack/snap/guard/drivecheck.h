/* Checks added to the drive's own firmware, run in every control step. SPDX-License-Identifier: MIT
 * Inputs are only what the firmware already has: encoder angle, phase currents, supply voltage and the duties it last wrote.
 * What it cannot see: its own program being wrong in a self-consistent way, and a processor that has stopped (that needs a watchdog timer). */
#ifndef DRIVECHECK_H
#define DRIVECHECK_H
#ifdef __cplusplus
extern "C" {
#endif
enum { DC_OK, DC_JUMP, DC_EMF, DC_SUM, DC_VOLTS, DC_OWN };      /* DC_VOLTS is a plain comparison and lives with the caller. DC_OWN: the drive's own firmware found a fault first */
typedef struct { float dt, max_speed, r, l, flux, v_dead, emf_lim, r_tol, sum_lim; int pp, jump_n, emf_n, sum_n, three; } dc_cfg;   /* motor side; emf_lim: electrical rad/s the winding's own voltage may disagree by at no current;
  r_tol: how far the winding's resistance may be off, as a share of r. A wrong resistance shows as a gap that grows with current, so the room must too. v_dead: volts one phase loses to dead time */
typedef struct { dc_cfg c; float last, good, w, ia, ib, ea, eb, top_emf, top_sum, top_share; int have, n_jump, n_emf, n_sum, fault; } dc;
void dc_init(dc *s, const dc_cfg *c);
/* theta_e_offset: electrical zero. i, v: phase currents and the phase voltages the last duties asked for. Returns the fault, latched. */
int dc_step(dc *s, float enc_rad, float offset_e, const float i[3], const float v[3]);
int dc_judge(dc *s, float enc_rad, float emf_gap, float amps, float sum);
float dc_room(const dc_cfg *c, float amps);   /* largest gap allowed at this current */
/* dc_judge: the three decisions alone; the hour-counting model calls this with a modelled emf_gap */
#ifdef __cplusplus
}
#endif
#endif
