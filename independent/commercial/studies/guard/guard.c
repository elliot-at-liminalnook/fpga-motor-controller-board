/* See guard.h. SPDX-License-Identifier: MIT. The sensor filter follows studies/watcher/watcher.c (snapshot in snap/). */
#include "guard.h"
#define TURN 6.2831853f
static float mag(float x) { return x < 0 ? -x : x; }
static float wrap(float x) { while (x > .5f * TURN) x -= TURN; while (x < -.5f * TURN) x += TURN; return x; }
static float up(float a, float b) { return a > b ? a : b; }
static float lim(float x, float m) { return x > m ? m : x < -m ? -m : x; }
static int past(int *n, int bad, int need) { *n = bad ? *n + 1 : 0; return *n >= need; }
void gd_init(gd *w, const gd_cfg *c) { unsigned char *p = (unsigned char *)w; for (unsigned i = 0; i < sizeof *w; ++i) p[i] = 0; w->c = *c; w->joint = -1; }
float gd_law(const gd_lim *l, float ref, float ref_v, float ff, float age, float coast, float pos, float vel) {
  const int live = age < coast; return lim(l->kp * (ref + ref_v * (live ? age : coast) - pos) + l->kd * ((live ? ref_v : 0) - vel) + ff, l->tmax);
}
/* proof: this drive is not doing what it was told. doubt: it cannot be asked. Neither: something else moved the joint, so its drive is the best holder we have. */
static void stop(gd *w, int why, int joint, int proof, int doubt) {
  if (!(w->c.rules & GD_BIT(why))) return;
  if (w->state == GD_RUN) { w->state = GD_PAUSE; w->why = why; w->joint = joint; w->t_stop = w->tick; w->o.brake = 1; for (int i = 0; i < w->c.joints; ++i) w->j[i].v_stop = mag(w->j[i].vel); }
  if (joint >= 0) { if (proof) w->proof |= 1 << joint; if (doubt) w->doubt |= 1 << joint; }
}
void gd_step(gd *w, const gd_in *in, gd_out *out) {
  const gd_cfg *c = &w->c; const float dt = c->tick_s; const uint32_t t = ++w->tick; int done = 0;
  w->poll_age = in->poll ? 0 : w->poll_age + dt;
  for (int i = 0; i < c->joints; ++i, ++done) {
    const gd_joint_in *x = &in->j[i]; const gd_lim *l = &c->j[i]; gd_joint *s = &w->j[i];
    float step = s->have ? wrap(x->enc - s->ang) : 0; if (!s->have && x->enc_ok) { s->ang = wrap(x->enc); for (int k = 0; k < GD_RING; ++k) s->ring[k] = s->ang; }
    const int bad = !x->enc_ok || (s->have && mag(step - s->vel * dt) > 3.f * l->over * dt && mag(wrap(x->enc - s->raw)) > 1.5f * l->over * dt);
    s->have |= x->enc_ok; if (x->enc_ok) s->raw = x->enc;
    s->bad = bad ? s->bad + 1 : 0; s->ang += bad ? s->vel * dt : step;
    for (int k = GD_RING - 1; k; --k) s->ring[k] = s->ring[k - 1];
    s->ring[0] = s->ang; if (!bad) s->vel = (s->ring[0] - s->ring[5]) / (5 * dt);
    s->ref_age += dt; s->p_age += dt;
    if (x->cmd_new) { s->p_ref = s->ref; s->p_v = s->ref_v; s->p_ff = s->ff; s->p_age = s->ref_age; s->ref = x->cmd_pos; s->ref_v = x->cmd_vel; s->ff = x->cmd_ff; s->ref_age = x->cmd_age_s; s->ref_ok += s->ref_ok < 2; }
    const int fresh = s->ref_ok && s->ref_age < c->coast_s; const float err = wrap(s->ang - s->ref - s->ref_v * (fresh ? s->ref_age : c->coast_s)), off = mag(err), dv = s->vel - (s->ref_ok && s->ref_age < 5 * c->coast_s ? s->ref_v : 0), fast = err * dv > 0 ? mag(dv) : 0;
    s->miss += in->poll; float cross = 0, law = 0;
    if (x->rep_new && x->count != s->count) {
      s->count = x->count; s->miss = 0; s->tau = x->rep_tau; const float a = x->rep_age_s / dt; int k = (int)a; if (k > GD_RING - 2) k = GD_RING - 2;
      const float f = a - (float)k, own = s->ring[k] + (f > 1 ? 1 : f) * (s->ring[k + 1] - s->ring[k]);
      cross = mag(wrap(x->rep_pos - own - lim(x->rep_tau, l->tmax) * l->twist)); past(&s->n_cross, cross > l->cross, c->proof_n);
      if (s->ref_ok > 1) {        /* the reply may have been made just before or just after the newest command took effect: judge it by the kinder one */
        const float age = s->ref_age - x->rep_age_s, pa = s->p_age - x->rep_age_s, r0 = mag(x->rep_tau - gd_law(l, s->ref, s->ref_v, s->ff, up(age, 0), c->coast_s, x->rep_pos, x->rep_vel)), r1 = mag(x->rep_tau - gd_law(l, s->p_ref, s->p_v, s->p_ff, up(pa, 0), c->coast_s, x->rep_pos, x->rep_vel));
        law = r0 < r1 ? r0 : r1; past(&s->n_law, law > l->law, c->proof_n);
      }
      s->n_fine = x->wire && !x->fault ? s->n_fine + 1 : 0; s->said = x->fault; if (w->armed && x->fault) stop(w, GD_DRIVE, i, 0, 1);      /* it has already stopped, or is braking with its own windings. A reset may wait for the brake */
    }
    if (!w->armed) { s->miss = 0; continue; }
    const int quiet = s->miss - (w->poll_age < 1.5f * dt);
    if (w->state == GD_RUN) { if (fresh) s->seen[0] = up(s->seen[0], off); s->seen[1] = up(s->seen[1], fast); s->seen[2] = up(s->seen[2], mag(s->vel)); s->seen[3] = up(s->seen[3], cross); s->seen[4] = up(s->seen[4], law); s->seen[5] = up(s->seen[5], (float)quiet); }
    if (!x->wire || quiet > 1) s->n_fine = 0;
    const int broken = s->n_fine >= 2;      /* the wire says "fault", but the drive has since answered twice, with a control count that moved, that it is fine: it is the wire that is broken */
    if (past(&s->n_wire, x->wire, c->wire_n)) stop(w, GD_WIRE, i, 0, !broken);      /* the wire closes the brakes. Torque goes only if the drive then stays silent or says it stopped */
    const int owns_up = s->said || (x->wire && !broken && c->rules & GD_BIT(GD_WIRE));      /* the drive itself says it has a fault: leave it to its own safe state until the brake grips */
    if (s->n_cross >= c->proof_n && !owns_up) stop(w, GD_CROSS, i, !c->vote || (w->state && (float)(t - w->t_stop) * dt >= 3 * c->grip_s && mag(s->vel) > .3f * l->fast), 0);      /* three brake times: a joint that is merely slowing down has stopped by then */
    if (s->n_law >= c->proof_n && !owns_up) stop(w, GD_LAW, i, 1, 0);
    if (past(&s->n_over, mag(s->vel) > l->over, c->over_n)) stop(w, GD_OVER, i, 0, 0);
    if (past(&s->n_fast, !s->bad && s->ref_ok && fast > l->fast, c->fast_n)) stop(w, GD_FAST, i, 0, 0);
    if (past(&s->n_track, fresh && off > l->track, c->track_n)) stop(w, GD_TRACK, i, 0, 0);
    if (past(&s->n_lim, s->ang < l->lo || s->ang > l->hi, c->track_n)) stop(w, GD_LIMIT, i, 0, 0);
    if (quiet >= c->silent_n) stop(w, GD_SILENT, i, 0, 1);
    if (s->bad >= c->sensor_n) stop(w, GD_SENSOR, i, 0, 0);
    if (w->state && s->miss == 0 && !owns_up) w->doubt &= ~(1 << i);                       /* it answers again, with a control count that moved */
  }
  if (w->armed && w->poll_age > c->host_s) stop(w, GD_HOST, -1, 0, 0);
  if (w->state) {
    const float since = (float)(t - w->t_stop) * dt; const int gripped = since >= c->grip_s;
    for (int i = 0; i < c->joints; ++i) { gd_joint *s = &w->j[i]; const int who = 1 << i, proof = w->proof & who, doubt = w->doubt & who, runs = mag(s->vel) > s->v_stop + .5f * c->j[i].fast;      /* runs: faster than when the brakes were ordered. A joint that is being stopped slows down */
      if ((proof && (!c->graded || runs || gripped)) || (doubt && gripped)) { if (!w->o.reset[i]) { w->o.reset[i] = 1; if (!w->t_reset) w->t_reset = t; w->state = GD_OFF; } }
      else if (doubt && w->state == GD_PAUSE) w->state = GD_DOUBT;
      if (since > 5 * c->grip_s) { if (since < 5 * c->grip_s + 1.5f * dt) s->after = s->ang; else if (!w->o.reset[i] && mag(s->ang - s->after) > .02f) w->o.alarm = 1; } }
  }
  if (!w->armed && (float)t * dt > .15f) w->armed = 1;
  if (done == c->joints) w->o.kick ^= 1;
  *out = w->o;
}
