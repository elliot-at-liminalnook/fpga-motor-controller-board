/* SPDX-License-Identifier: MIT
 * Revision E's early control loop, exactly as in adapters/reve, plus one side door: the two numbers a monitor of this drive would be told.
 * The early loop has no estimate from its voltage. Its angle comes from the magnet sensor alone. */
#include "../../adapters/reve/reve_adapter.c"
/* angle of the q axis (rad, not wrapped) at the middle of the newest 75 readings; electrical rad per 50 us; 1 when the loop is driving */
void weak_peek(double *o) { o[0] = T.pos_rad * trk.pairs + trk.phi; o[1] = T.vel_rad_s * TICK * C.pole_pairs; o[2] = running && !fault && ts.count >= 20; o[3] = 0; }
