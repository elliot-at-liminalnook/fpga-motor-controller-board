/* See drivecheck.h. SPDX-License-Identifier: MIT */
#include "drivecheck.h"
#include <math.h>
#define TURN 6.2831853f
static float wrap(float x) { while (x > .5f * TURN) x -= TURN; while (x < -.5f * TURN) x += TURN; return x; }
void dc_init(dc *s, const dc_cfg *c) { static const dc z; *s = z; s->c = *c; }
float dc_room(const dc_cfg *c, float amps) { return c->emf_lim + c->r_tol * c->r * fabsf(amps) / c->flux; }
int dc_judge(dc *s, float enc, float gap, float amps, float sum) {
  const dc_cfg *c = &s->c; if (!s->have) { s->have = 1; s->last = s->good = enc; return 0; }
  /* carry the last believable angle on at the last believable speed. A reading far from it for jump_n steps in a row is a slip, a single one is noise */
  const float room = (float)(s->n_jump + 1) * c->max_speed * c->dt + .02f; const int out = fabsf(wrap(enc - s->good)) > room;
  if (out) ++s->n_jump; else { const float step = wrap(enc - s->last), k = c->dt * TURN * 200.f; if (!s->n_jump) s->w += (k < 1 ? k : 1) * (step / c->dt - s->w); s->n_jump = 0; s->good = enc; }
  s->last = enc; s->n_emf = fabsf(gap) > dc_room(c, amps) ? s->n_emf + 1 : 0; s->n_sum = c->three && fabsf(sum) > c->sum_lim ? s->n_sum + 1 : 0;
  if (!s->fault) { const float share = fabsf(gap) / dc_room(c, amps); if (fabsf(gap) > s->top_emf) s->top_emf = fabsf(gap); if (share > s->top_share) s->top_share = share; if (fabsf(sum) > s->top_sum) s->top_sum = fabsf(sum); }
  if (!s->fault) s->fault = s->n_jump >= c->jump_n ? DC_JUMP : s->n_emf >= c->emf_n ? DC_EMF : s->n_sum >= c->sum_n ? DC_SUM : 0;
  return s->fault;
}
int dc_step(dc *s, float enc, float off, const float i[3], const float v[3]) {
  const dc_cfg *c = &s->c; float w[3]; for (int k = 0; k < 3; ++k) w[k] = v[k] - c->v_dead * (i[k] > 1 ? 1 : i[k] < -1 ? -1 : i[k]);
  /* two-axis form. With one dead sensor the three currents no longer add to zero */
  const float ia = (2 * i[0] - i[1] - i[2]) / 3, ib = (i[1] - i[2]) * .57735027f, va = (2 * w[0] - w[1] - w[2]) / 3, vb = (w[1] - w[2]) * .57735027f;
  const float th = (float)c->pp * enc + off, we = (float)c->pp * s->w, k = c->dt * TURN * 150.f;
  if (s->have) { /* the winding's own voltage, less what the encoder's speed says it should be; low-passed at 150 Hz in the encoder's frame */
    const float xa = va - c->r * ia - c->l * (ia - s->ia) / c->dt + we * c->flux * sinf(th), xb = vb - c->r * ib - c->l * (ib - s->ib) / c->dt - we * c->flux * cosf(th), cs = cosf(th), sn = sinf(th);
    s->ea += k * (xa * cs + xb * sn - s->ea); s->eb += k * (xb * cs - xa * sn - s->eb); }
  s->ia = ia; s->ib = ib; return dc_judge(s, enc, sqrtf(s->ea * s->ea + s->eb * s->eb) / c->flux, sqrtf(ia * ia + ib * ib), i[0] + i[1] + i[2]);
}
