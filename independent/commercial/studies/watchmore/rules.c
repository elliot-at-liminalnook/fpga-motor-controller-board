/* Extra rules for the watching board. One copy a joint, one call a millisecond. SPDX-License-Identifier: MIT
 * The same code runs on the board inside the joint (board.py), over recorded readings (offline.py) and in the small model (quick.c).
 * Everything it uses is a reading, an order or an answer the board already gets, except order_n, which needs a counter in the order. Without it both order rules stay off.
 * A rule is off when its limit is 0. */
#include <math.h>
#include <stdint.h>
#include "rules.h"

static double clip(double x, double a) { return x > a ? a : x < -a ? -a : x; }
static int held(int *n, int bad, double need) { *n = bad ? *n + 1 : 0; return *n >= (int)need; }

void wm_init(wm *s, const double *cfg) {
  unsigned char *p = (unsigned char *)s; for (unsigned i = 0; i < sizeof *s; ++i) p[i] = 0;
  const double *c = cfg; double *d = (double *)&s->c; for (unsigned i = 0; i < sizeof s->c / sizeof(double); ++i) d[i] = c[i];
}

/* returns a bit for every rule that fires now, and keeps the nearest approach of each (1 = at the limit) in s->near */
int wm_step(wm *s, const wm_in *x) {
  const wm_cfg *c = &s->c; int out = 0; const double dt = 1e-3;
  for (int k = WM_RING - 1; k; --k) { s->volt[k] = s->volt[k - 1]; }
  s->volt[0] = x->volts; if (s->ticks < WM_RING) ++s->ticks;
  const int ready = s->ticks >= WM_RING;
  /* ---- the order against the order before it. Its time is its NUMBER x the period, because number and angle are made together. The time it arrives is no clock: one late message would look like a jump */
  if (x->order_new) {
    const int counted = x->order_n == x->order_n, old = counted && s->have_order && x->order_n <= s->on;
    if (c->same > 0 && counted) { if (held(&s->n_same, old, c->same)) out |= 1 << WM_SAME; s->near[WM_SAME] = fmax(s->near[WM_SAME], s->n_same / c->same); }
    if (!old) {                                                                      /* an old order that turns up late is not compared with anything */
      if (s->have_order) {
        const double gap = counted ? (x->order_n - s->on) * c->period : x->order_t - s->ot;
        if (c->jump > 0 && counted) {                                                /* a number that leaps 0.1 s ahead counts as a jump: orders really lost for so long have stopped the joint already */
          const double e = gap < .1 ? fabs(x->order_q - s->oq - .5 * (x->order_v + s->ov) * gap) / c->jump : 99.; s->near[WM_JUMP] = fmax(s->near[WM_JUMP], e); if (e > 1) out |= 1 << WM_JUMP;
        }
        if (gap > 0 && gap < .1) s->acc += (clip((x->order_v - s->ov) / gap, 300.) - s->acc) * .5;                       /* planned acceleration, from two orders */
      }
      s->have_order = 1; s->ot = x->order_t; s->oq = x->order_q; s->ov = x->order_v; s->off = x->order_ff; s->on = x->order_n;
    }
  }
  const double J = c->rotor * s->acc, plan = c->ratio * s->off;                       /* torque that speeds up the rotor; what the order says the joint needs, rotor included */
  /* ---- answers of the drive */
  if (x->reply_new) {
    s->tau = c->ratio * x->tau; s->have_reply = x->mode == 10; s->age = 0;
    if (s->have_reply && s->have_order && c->torque > 0) { const double e = fabs(s->tau - plan); s->near[WM_TORQUE] = fmax(s->near[WM_TORQUE], e / c->torque); if (held(&s->n_torque, e > c->torque, c->torque_n)) out |= 1 << WM_TORQUE; }
    if (c->volts > 0 && ready) {                                                     /* the answer is a little old: compare with every board reading of the last ms */
      double e = 1e9; for (int k = 0; k < WM_RING; ++k) e = fmin(e, fabs(x->drive_v - s->volt[k]));
      s->near[WM_VOLTS] = fmax(s->near[WM_VOLTS], e / c->volts); if (held(&s->n_volts, e > c->volts, c->volts_n)) out |= 1 << WM_VOLTS;
    }
    if (c->power > 0) {                                                              /* current from the branch that the answers do not explain */
      const double e = x->volts * (x->amps - x->neighbour_a) - x->tau * x->speed - 1.5 * c->ohm * x->iq * x->iq; s->pow += (e - s->pow) * .1; s->near[WM_POWER] = fmax(s->near[WM_POWER], fabs(s->pow) / c->power);
      if (held(&s->n_power, fabs(s->pow) > c->power, 10)) out |= 1 << WM_POWER;
    }
  } else s->age += dt;
  /* ---- the force sensor */
  const int force = x->force_age < 4e-3;                                              /* false for NaN as well: a dead sensor switches both rules off */
  if (force && s->have_reply && s->have_order && s->age < .02 && ready) {
    if (c->force > 0) { const double e = fabs(x->force - plan + J); s->near[WM_FORCE] = fmax(s->near[WM_FORCE], e / c->force); if (held(&s->n_force, e > c->force, c->force_n)) out |= 1 << WM_FORCE; }
    s->fsum += x->force; ++s->fn;
    if (c->gap > 0 && x->reply_new) {
      /* Momentum over the last WM_SPAN answers: mean motor torque - mean force - rotor inertia x change of speed / time = what friction took.
       * Friction only takes: a gear that lifts passes on LESS than the motor gives, one that lowers passes on MORE. Standing still it may be either */
      for (int k = WM_SPAN; k; --k) { s->mt[k] = s->mt[k - 1]; s->mv[k] = s->mv[k - 1]; s->mm[k] = s->mm[k - 1]; s->mf[k] = s->mf[k - 1]; }
      s->mt[0] = x->t; s->mv[0] = x->speed / c->ratio; s->mm[0] = s->tau; s->mf[0] = s->fsum / s->fn; s->fsum = 0; s->fn = 0; if (s->span <= WM_SPAN) ++s->span;
      if (s->span > WM_SPAN && s->mt[0] - s->mt[WM_SPAN] < .03) {
        double T = 0, F = 0; for (int k = 0; k < WM_SPAN; ++k) { T += s->mm[k] / WM_SPAN; F += s->mf[k] / WM_SPAN; }
        const double a = (s->mv[0] - s->mv[WM_SPAN]) / (s->mt[0] - s->mt[WM_SPAN]), w = .5 * (s->mv[0] + s->mv[WM_SPAN]), lost = T - F - c->rotor * a;
        const double room = c->gap + c->gap_share * fabs(F) + c->gap_acc * fabs(a), wrong = c->wrong_way * room; s->lost = lost;
        const double e = lost > 0 ? lost - (w < -c->still ? wrong : room) : -lost - (w > c->still ? wrong : room);
        s->gap = fmin(fmax(0, s->gap + e * (s->mt[0] - s->mt[1])), 2 * c->gap_sum); s->near[WM_GAP] = fmax(s->near[WM_GAP], s->gap / c->gap_sum); if (s->gap > c->gap_sum) out |= 1 << WM_GAP;      /* a large difference counts fast, a small one slowly */
      }
    }
  } else { s->n_force = 0; s->span = 0; s->fsum = 0; s->fn = 0; }
  return out;
}

/* a whole recording. first[k]: tick at which rule k fired for the first time, -1 never. */
void wm_run(const double *cfg, const wm_in *x, int n, int *first, double *near) {
  wm s; wm_init(&s, cfg); for (int k = 0; k < WM_RULES; ++k) first[k] = -1;
  for (int i = 0; i < n; ++i) {
    const int a = wm_step(&s, x + i);
    if (!x[i].armed) { for (int k = 0; k < WM_RULES; ++k) s.near[k] = 0; s.gap = 0; continue; }      /* before the board trusts the joint it listens, but nothing counts */
    for (int k = 0; k < WM_RULES; ++k) if (a >> k & 1 && first[k] < 0) first[k] = i;
  }
  for (int k = 0; k < WM_RULES; ++k) near[k] = s.near[k];
}
int wm_size(void) { return sizeof(wm); }
