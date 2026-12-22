/* COPY of studies/watcher/watcher.c, sha256 7317366a, 2026-12-22. One change: with bit 1 of always_cut set, two angle sensors that disagree close the brakes first and
 * reset the drive only when they grip. Before, the drive was reset at once and a loaded knee fell free for 20 ms.
 * See watcher.h. SPDX-License-Identifier: MIT
 * The rules follow studies/faults/sup.c and studies/capstone/arm.cpp. New here: runs at real bus rates, throws out single bad sensor readings,
 * compares motor and joint angle at the moment the drive was asked, and removes torque only as fast as the evidence supports. */
#include "watcher.h"
#define TURN 6.2831853f
static float mag(float x) { return x < 0 ? -x : x; }
static float wrap(float x) { while (x > .5f * TURN) x -= TURN; while (x < -.5f * TURN) x += TURN; return x; }
static float up(float a, float b) { return a > b ? a : b; }
void wt_init(wt *w, const wt_cfg *c) {
  unsigned char *p = (unsigned char *)w; for (unsigned i = 0; i < sizeof *w; ++i) p[i] = 0;
  w->c = *c; w->joint = -1;
}
/* HOLD: the joint is off its command, but both sensors agree and the drive answers. Close the brakes and leave the drive holding.
 * GRIP: the drive is silent, stopped itself, or our sensor died. Close the brakes, reset the drive once they grip, unless it answers again by then.
 * NOW:  the joint is moving wrongly. Close the brakes and reset at once. A stop only ever becomes stronger. */
static void stop(wt *w, int kind, int why, int joint) {
  const int who = joint < 0 ? (1 << w->c.joints) - 1 : 1 << joint;
  if (kind < w->kind) return;
  if (w->kind == WT_HOLD && why == WT_FAST && kind > WT_HOLD && (float)(w->tick - w->t_stop) * w->c.tick_s < w->c.calm_s) return;
  if (w->kind && kind > w->kind) w->later = why;
  if (!w->kind) { w->why = why; w->joint = joint; w->t_stop = w->tick; }
  w->mask = kind > w->kind ? who : w->mask | who; w->kind = kind; w->o.brake = 1;
}
static int past(int *n, int bad, int need) { *n = bad ? *n + 1 : 0; return *n >= need; }
void wt_step(wt *w, const wt_in *in, wt_out *out) {
  const wt_cfg *c = &w->c; const float dt = c->tick_s; int done = 0;
  const uint32_t t = ++w->tick; float since = w->kind ? (float)(t - w->t_stop) * dt : 0; int moving = 0;
  w->poll_age = in->poll ? 0 : w->poll_age + dt;
  for (int i = 0; i < c->joints; ++i, ++done) {
    const wt_joint_in *x = &in->j[i]; const wt_lim *l = &c->j[i]; wt_joint *s = &w->j[i];
    /* own sensor: a step no real joint could make is a bad reading. Carry on at the last speed until sensor_n in a row */
    float step = s->have ? wrap(x->enc - s->ang) : 0; if (!s->have && x->enc_ok) { s->ang = wrap(x->enc); for (int k = 0; k < WT_RING; ++k) s->ring[k] = s->ang; }
    /* two readings in a row that agree with each other win over our estimate: one bad reading must not start a chain of rejections */
    const int bad = !x->enc_ok || (s->have && mag(step - s->vel * dt) > 3.f * l->over * dt && mag(wrap(x->enc - s->raw)) > 1.5f * l->over * dt); s->have |= x->enc_ok; if (x->enc_ok) s->raw = x->enc;
    s->bad = bad ? s->bad + 1 : 0; s->ang += bad ? s->vel * dt : step;
    for (int k = WT_RING - 1; k; --k) s->ring[k] = s->ring[k - 1];
    s->ring[0] = s->ang; if (!bad) s->vel = (s->ring[0] - s->ring[5]) / (5 * dt);
    /* overheard command; when it goes stale the drive holds, so the reference stops too */
    if (x->cmd_new) { s->ref = x->cmd_pos; s->ref_v = x->cmd_vel; s->ref_age = 0; s->ref_ok = 1; } else s->ref_age += dt;
    const int fresh = s->ref_ok && s->ref_age < c->coast_s; const float err = wrap(s->ang - s->ref - s->ref_v * (fresh ? s->ref_age : c->coast_s)), off = mag(err);
    /* speed beyond the command, counted only while it carries the joint further away: springing back after a push is not a runaway */
    const float dv = s->vel - (s->ref_age < 5 * c->coast_s ? s->ref_v : 0), fast = err * dv > 0 ? mag(dv) : 0;
    /* overheard reply. Angles are compared within one turn: where the supervisor and the drive began counting turns may differ */
    s->miss += in->poll; float cross = 0;
    if (x->rep_new && x->count != s->count) {
      s->count = x->count; s->miss = 0; s->tau = x->rep_tau; const float a = x->rep_age_s / dt; int k = (int)a; if (k > WT_RING - 2) k = WT_RING - 2;
      const float f = a - (float)k, own = s->ring[k] + (f > 1 ? 1 : f) * (s->ring[k + 1] - s->ring[k]); cross = mag(wrap(x->rep_pos - own)); past(&s->n_cross, cross > l->cross, c->cross_n);
      if (w->armed && x->fault) stop(w, WT_GRIP, WT_DRIVE, i);
    }
    if (!w->armed) { s->miss = 0; continue; }
    const int quiet = s->miss - (w->poll_age < 1.5f * dt);                       /* the newest question has 2 ms to be answered before it counts */
    if (!w->kind) { if (fresh) s->seen[0] = up(s->seen[0], off); s->seen[1] = up(s->seen[1], fast); s->seen[2] = up(s->seen[2], mag(s->vel)); s->seen[3] = up(s->seen[3], cross); s->seen[4] = up(s->seen[4], (float)s->bad); if (quiet > w->top_miss) w->top_miss = quiet; }
    if (s->n_cross >= c->cross_n) stop(w, c->always_cut & 2 ? WT_GRIP : WT_NOW, WT_CROSS, i);
    if (past(&s->n_over, mag(s->vel) > l->over, c->over_n)) stop(w, WT_NOW, WT_OVER, i);
    /* a push from outside: the drive answers and says it is resisting. Keep it holding while the brakes close. Otherwise assume the drive is the
     * cause. If the host has gone quiet nobody asked the drive, so its silence proves nothing: hold, and look again when the brakes have closed */
    if (s->ref_ok && past(&s->n_fast, !s->bad && fast > l->fast, c->fast_n)) stop(w, (s->tau * dv < 0 && s->miss < 2) || w->poll_age > .5f * c->coast_s ? WT_HOLD : WT_NOW, WT_FAST, i);
    if (past(&s->n_track, fresh && off > l->track, c->track_n)) stop(w, WT_HOLD, WT_TRACK, i);
    if (past(&s->n_lim, s->ang < l->lo || s->ang > l->hi, c->track_n)) stop(w, WT_HOLD, WT_LIMIT, i);
    if (quiet >= c->silent_n) stop(w, WT_GRIP, WT_SILENT, i);
    if (s->bad >= c->sensor_n) stop(w, WT_GRIP, WT_SENSOR, i);
    /* after the brakes should grip, nothing may move */
    const float settle = c->settle_s > 0 ? c->settle_s : 2 * c->grip_s; if (w->kind && since > settle) { if (since < settle + 1.5f * dt) s->after = s->ang; else if (mag(s->ang - s->after) > .5f * l->track) moving |= 1 << i; }
  }
  if (w->armed) {
    if (!w->kind) { w->top_volts = up(w->top_volts, in->volts); w->top_amps = up(w->top_amps, in->amps); }
    if (past(&w->n_volts, in->volts > c->volts, c->volts_n)) stop(w, WT_GRIP, WT_VOLTS, -1);
    if (past(&w->n_amps, in->amps > c->amps, c->amps_n)) stop(w, WT_NOW, WT_AMPS, -1);
  }
  if (w->poll_age > c->host_s && w->armed) stop(w, WT_HOLD, WT_HOST, -1);
  since = w->kind ? (float)(t - w->t_stop) * dt : 0;         /* again: the stop may have begun in this very tick */
  if (w->kind == WT_GRIP && w->why == WT_SILENT && since >= c->grip_s && !w->t_reset) {           /* the bus came back: keep holding */
    int still = 0; for (int i = 0; i < c->joints; ++i) still |= (w->mask >> i & 1 && w->j[i].miss >= 2) << i;
    if (!still) w->kind = WT_HOLD; else w->mask = still;
  }
  if (w->kind == WT_NOW || (w->kind == WT_GRIP && since >= c->grip_s)) {
    if (!w->t_reset) w->t_reset = t;
    for (int i = 0; i < c->joints; ++i) if (w->mask >> i & 1) w->o.reset[i] = 1;
  }
  const float gone = w->t_reset ? (float)(t - w->t_reset) * dt : 0;
  if (moving && w->t_reset && gone > c->cut_s) w->o.cut = 1;                    /* reset or brake did not work */
  if (moving && !w->t_reset) { w->kind = WT_NOW; w->mask = moving; w->later = -1; }
  if (w->t_reset && gone >= c->cut_s && (c->always_cut & 1 || in->amps > .25f * c->amps)) w->o.cut = 1;       /* current still flowing: a failed transistor */
  if (!w->armed && (float)t * dt > .15f) w->armed = 1;
  if (done == c->joints) w->o.kick ^= 1;                                            /* only a tick that checked every joint feeds the timer */
  *out = w->o;
}
