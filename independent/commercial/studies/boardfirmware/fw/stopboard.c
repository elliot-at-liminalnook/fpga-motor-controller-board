/* See stopboard.h. SPDX-License-Identifier: MIT
 * The motion rules follow studies/watcher/watcher.c, the wire rules studies/stopspec/walk.py rules() and joint/outside/boards.py. */
#include "stopboard.h"
#include "decide.h"
#define TAU_F 6.2831853f
#ifdef SB_OLD_GO
#define GONE(x) ((x) != 0u)
#else
#define GONE(x) ((x) == GO_YES)
#endif
#define BIG 1.0e5f                            /* rad or V or N.m: anything larger is not believed */
#define EACH(i) for (uint32_t i = 0; i < SB_JOINTS; ++i)

const sb_cfg sb_default = {
  .track = .10f, .fast = 1.5f, .over = 10.f, .cross = .065f, .volts = 45.8f, .amps = 85.f, .ratio = {15.f, 15.f, 15.f, 15.f}, .r_ohm = {.0271f, .0271f, .0271f, .0271f},      /* joint/outside/boards.py LIMITS, data.py RATIO and R_SET */
  .clamp_on_v = 40.8f, .clamp_extra_a = 20.f, .ratio_low = .83f, .ratio_high = .955f, .hot_a = 1.45f, .short_a = 5.f,      /* studies/stopspec/limits.json */
  .lapse_us = 230, .bus_us = 300, .joints = 1, .own_id = 0x60, .drive_id = {1, 2, 3, 4}, .charge = 220, .settle = 1200, .full = 280 };

static float mag(float x) { return x < 0 ? -x : x; }
static int fine(float x) { return x > -BIG && x < BIG; }                                       /* false for NaN and infinity too */
/* A sum of its own, so that the compiler makes no VMLA instruction: the maker's processor model skips that one without a word. build.py refuses a program that has it */
__attribute__((noinline)) static float plus(float a, float b) { return a + b; }
static int32_t nearest(float x) { return (int32_t)(x + (x < 0 ? -.5f : .5f)); }                 /* only called after fine() */
static float wrap(float x) { return fine(x) ? x - TAU_F * (float)nearest(x / TAU_F) : 0; }       /* watcher.c takes turns off one by one: a damaged number would keep it busy for ever */
static void inc(uint16_t *n) { if (*n < 0xffffu) { ++*n; } }
static int past(uint8_t *n, int bad, int need) { *n = (uint8_t)(bad ? (*n < 255 ? *n + 1 : 255) : 0); return *n >= need; }
static uint32_t word(const uint8_t *p) { return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24; }
static float unpack(const uint8_t *p) { union { uint32_t u; float f; } x; x.u = word(p); return x.f; }

uint32_t sb_crc(uint32_t c, const uint8_t *p, uint32_t n) {                                     /* CRC-32, polynomial 0xedb88320, bit by bit */
  for (uint32_t i = 0; i < n; ++i) { c ^= p[i]; for (uint32_t k = 0; k < 8; ++k) { c = (c >> 1) ^ (0xedb88320u & (0u - (c & 1u))); } }
  return c;
}

void sb_init(sb *s, const sb_cfg *c) {
  uint8_t *p = (uint8_t *)s; for (uint32_t i = 0; i < sizeof *s; ++i) { p[i] = 0; }
  s->c = c; s->crc = sb_crc(~0u, (const uint8_t *)c, sizeof *c); s->crc_run = ~0u; s->sound = 1;
  EACH(i) { s->d[i].stage = S_OFF; s->d[i].guard = ~S_OFF; }
  s->g.stage = B_OFF; s->g.guard = ~B_OFF; EACH(i) { s->old_edge[i] = 1; }
}

/* ---- bus ---- */
/* One moteus frame, vendor/moteus/docs/protocol/can.md. Fills v[] for registers 0x00 to 0x2f that came as float or, for mode and fault, as int8. Returns a mask, or 0 for anything it cannot read to the end */
typedef struct { float v[48]; uint32_t low, high, steps; int counted; } sb_regs;
static int number(const sb_frame *f, uint32_t *at, uint32_t *x) {
  uint32_t k = 0; *x = 0;
  while (k < 5 && *at < f->len) { const uint8_t b = f->d[(*at)++]; *x |= (uint32_t)(b & 0x7f) << (7 * k++); if (!(b & 0x80)) { return 1; } }
  return 0;
}
static int regs(const sb_frame *f, uint8_t base, sb_regs *r) {
  static const uint8_t width[4] = {1, 2, 4, 4}; uint32_t at = 0; r->low = r->high = r->steps = 0; r->counted = 0; for (uint32_t i = 0; i < 48; ++i) { r->v[i] = 0; }
  if (f->len > 64) { return 0; }
  for (uint32_t turn = 0; turn < 64 && at < f->len; ++turn) {
    const uint8_t k = f->d[at++]; uint32_t n = k & 3, start; if (k == 0x50) { continue; }
    if ((k & 0xf0) != base && (k & 0xf0) != 0x10) { return 0; }
    if (!n && !number(f, &at, &n)) { return 0; }
    if (!number(f, &at, &start) || n > 64 || start > 0xffffu) { return 0; }
    if ((k & 0xf0) == 0x10) { continue; }                                                    /* a question */
    const uint32_t type = k >> 2 & 3, w = width[type]; if (at + n * w > f->len) { return 0; }
    for (uint32_t i = 0; i < n; ++i, at += w) {
      const uint32_t reg = start + i; if (reg == 0x1e0u && type == 2) { r->steps = word(f->d + at); r->counted = 1; }      /* control steps since power-up: our register, joint/image/combined/joint.patch */
      if (reg >= 48 || (type != 3 && type != 0)) { continue; }
      const float x = type == 3 ? unpack(f->d + at) : (float)(int8_t)f->d[at]; r->v[reg] = x;
      if (reg < 32) { r->low |= 1u << reg; } else { r->high |= 1u << (reg - 32); }
    }
  }
  return at >= f->len;
}
static void hear(sb *s, const sb_frame *f) {
  const uint32_t to = f->id & 0x7f, from = f->id >> 8 & 0x7f; const sb_cfg *c = s->c; sb_regs r;
  if (to == c->own_id) {                                                                     /* for the board itself */
    if (f->len != 8) { inc(&s->bad_frames); return; }
    const uint32_t a = word(f->d); if ((a ^ word(f->d + 4)) != 0xffffffffu) { inc(&s->bad_frames); return; }
    if (a == SB_START) { s->start_ask = 1; } else if (a == SB_STOP) { s->stop_ask = 1; }
    else if ((a & ~15u) == SB_OPEN) { EACH(i) { if (a >> i & 1) { s->open_ask[i] = 1; } } }
    else if ((a & 0xff000000u) == SB_ASK) { s->nonce = a; } else { inc(&s->bad_frames); }
    return;
  }
  EACH(i) {
    if (i >= c->joints) { break; }
    sb_watch *w = &s->w[i];
    if (to == c->drive_id[i]) {                                                              /* an order */
      s->poll = 1; if (w->ask_age == 0) { w->ask_age = 1; }
      if (!regs(f, 0x00, &r)) { inc(&s->bad_frames); return; }
      if ((r.low & 1) && r.v[0] == 10.f && (r.high & 3) == 3 && fine(r.v[32]) && fine(r.v[33])) { w->cmd_pos = r.v[32] * TAU_F; w->cmd_vel = r.v[33] * TAU_F; w->cmd_new = 1; }
      return;
    }
    if (from == c->drive_id[i]) {                                                            /* an answer */
      const uint32_t need = 1u | 2u | 4u | 8u | 1u << 15; if (!regs(f, 0x20, &r) || (r.low & need) != need || !fine(r.v[1]) || !fine(r.v[2]) || !fine(r.v[3]) || !fine(r.v[4])) { inc(&s->bad_frames); return; }      /* an answer that makes no sense counts as silence */
      if (r.counted) { if (w->counted && r.steps == w->steps) { return; } w->steps = r.steps; w->counted = 1; }      /* the same answer again: its control loop has not run since, so it said nothing */
      w->rep_pos = r.v[1] * TAU_F; w->tau = r.v[3] * c->ratio[i]; w->power = plus(r.v[3] * r.v[2] * TAU_F, 1.5f * c->r_ohm[i] * r.v[4] * r.v[4]); w->rep_us = f->us - c->bus_us; w->rep_mode = (uint8_t)(r.v[0] >= 0 && r.v[0] < 64.f ? r.v[0] : 63.f); w->rep_fault = r.v[15] != 0;
      w->rep_new = 1; w->rep_age = 1; w->ask_age = 0; return;
    }
  }
  if (from && to == 0 && regs(f, 0x20, &r) && (r.low >> 7 & 1) && fine(r.v[7])) { s->other_a = s->volts > 5 ? r.v[7] / s->volts : 0; s->other_age = 1; }      /* another drive on this branch and the power it reports: register 0x007 */
}

/* ---- the motion watcher, once a millisecond ---- */
static void stop(sb_watch *w, int kind, int why) {
  if (kind <= w->kind && w->kind) { return; }
  if (w->kind == K_HOLD && why == W_FAST && w->stop_age < 45) { return; }                      /* calm_s: a pause has begun, the plan stops quicker than the joint can follow */
  if (!w->kind) { w->why = (uint8_t)why; w->stop_age = 0; }
  w->kind = (uint8_t)kind;
}
static void watch(sb *s, sb_watch *w, const sb_cfg *c, float ratio, uint32_t now, int enc_ok, float enc) {
  const float dt = 1e-3f; const int poll = s->poll; inc(&w->warm); if (w->kind) { inc(&w->stop_age); } if (w->reset_age) { inc(&w->reset_age); }
  if (poll) { w->poll_age = 0; } else { inc(&w->poll_age); }
  const float step = w->have ? wrap(enc - w->ang) : 0; if (!w->have && enc_ok) { w->ang = wrap(enc); for (int k = 0; k < SB_RING; ++k) { w->ring[k] = w->ang; } }
  const int bad = !enc_ok || (w->have && mag(step - w->vel * dt) > 3.f * c->over * dt && mag(wrap(enc - w->raw)) > 1.5f * c->over * dt); if (enc_ok) { w->have = 1; w->raw = enc; }
  w->bad = (uint8_t)(bad ? (w->bad < 255 ? w->bad + 1 : 255) : 0); w->ang += bad ? w->vel * dt : step;
  if (w->ang > 64.f * TAU_F || w->ang < -64.f * TAU_F) { const float k = TAU_F * (float)nearest(w->ang / TAU_F); w->ang -= k; for (int q = 0; q < SB_RING; ++q) { w->ring[q] -= k; } }      /* a joint that turns for ever must not lose its last digits */
  for (int k = SB_RING - 1; k; --k) { w->ring[k] = w->ring[k - 1]; }
  w->ring[0] = w->ang; if (!bad) { w->vel = (w->ring[0] - w->ring[5]) / (5 * dt); }
  if (w->cmd_new && w->zero_ok) { w->ref = (w->cmd_pos - TAU_F * (float)w->turns) / ratio; w->ref_v = w->cmd_vel / ratio; w->ref_age = 0; w->ref_ok = 1; } else { inc(&w->ref_age); }
  w->cmd_new = 0;
  const int fresh = w->ref_ok && w->ref_age < 20; const float err = wrap(w->ang - w->ref - w->ref_v * (fresh ? (float)w->ref_age * dt : .02f)), off = mag(err), dv = w->vel - (w->ref_age < 100 ? w->ref_v : 0), fast = err * dv > 0 ? mag(dv) : 0;
  if (poll && w->miss < 255) { ++w->miss; }
  if (w->rep_new && w->zero_ok) {
    w->rep_new = 0; w->miss = 0; const uint32_t late = now - w->rep_us; const float a = late < 20000u ? (float)late * 1e-3f : 20.f; int k = (int)a; if (k > SB_RING - 2) { k = SB_RING - 2; }
    const float f = a - (float)k, own = w->ring[k] + (f > 1 ? 1 : f) * (w->ring[k + 1] - w->ring[k]); past(&w->n_cross, mag(wrap((w->rep_pos - TAU_F * (float)w->turns) / ratio - own)) > c->cross, 2);
    if (w->armed && w->rep_fault) { stop(w, K_GRIP, W_DRIVE); }
  }
  if (!w->armed) { w->miss = 0; w->armed = w->warm > 150; return; }
  const int quiet = w->miss - (w->poll_age < 2);
  if (w->n_cross >= 2) { stop(w, K_NOW, W_CROSS); }
  if (past(&w->n_over, mag(w->vel) > c->over, 2)) { stop(w, K_NOW, W_OVER); }
  if (past(&w->n_fast, w->ref_ok && !w->bad && fast > c->fast, 2)) { stop(w, (w->tau * dv < 0 && w->miss < 2) || w->poll_age > 10 ? K_HOLD : K_NOW, W_FAST); }
  if (past(&w->n_track, fresh && off > c->track, 2)) { stop(w, K_HOLD, W_TRACK); }
  if (quiet >= 4) { stop(w, K_GRIP, W_SILENT); }
  if (w->bad >= 5) { stop(w, K_GRIP, W_SENSOR); }
  if (past(&w->n_volts, s->volts > c->volts, 2)) { stop(w, K_GRIP, W_VOLTS); }
  if (past(&w->n_amps, mag(s->amps) > c->amps, 3)) { stop(w, K_NOW, W_AMPS); }
  if (w->poll_age > 100) { stop(w, K_HOLD, W_HOST); }
  if (w->kind == K_GRIP && w->why == W_SILENT && w->stop_age >= 32 && !w->pulled && w->miss < 2) { w->kind = K_HOLD; }      /* the bus came back: keep holding */
  if (w->kind == K_NOW || (w->kind == K_GRIP && w->stop_age >= 32)) { w->pulled = 1; }
}

/* ---- one step ---- */
static float volts_of(uint16_t code, float full) { return (float)(code & SB_ADC) * (full / 4095.f); }
void sb_wires(const sb_dj *d, sb_out *o, uint32_t i, uint16_t full) {                       /* the two brake switches are worked out from two separate copies of the stage */
  const uint32_t a = d->stage, b = ~d->guard; const int awake = a == S_READY || a == S_OPENING || a == S_RUN || a == S_BRAKED;
  o->brake_lo[i] = a == S_OPENING || a == S_RUN; o->brake_hi[i] = b == S_OPENING || b == S_RUN ? (d->n_open < full ? 2 : 1) : 0;
#ifdef SB_PLANT_ONEWORD
  o->brake_hi[i] = o->brake_lo[i];
#endif
  o->stop_ok[i] = (uint8_t)awake; o->permit[i] = awake || a == S_LIMP; o->reset[i] = !(b == S_READY || b == S_OPENING || b == S_RUN || b == S_BRAKED || b == S_LIMP);
}

void sb_step(sb *s, const sb_raw *in, sb_out *out) {
  const sb_cfg *c = s->c; sb_bfact b; sb_fact f; uint8_t *z = (uint8_t *)out; uint32_t done = 0, joints = c->joints < SB_JOINTS ? c->joints : SB_JOINTS; for (uint32_t i = 0; i < sizeof *out; ++i) { z[i] = 0; }
  s->half ^= 1; s->start_ask = s->stop_ask = 0; s->nonce = 0; EACH(i) { s->open_ask[i] = 0; }
  s->volts = volts_of(in->branch, 66.f); s->amps = volts_of(in->amps, 330.f) - 165.f; const float amps = s->amps;      /* dividers and shunt gain: OUR CHOICE, see README */
  EACH(i) { sb_watch *w = &s->w[i]; if (w->rep_age) { inc(&w->rep_age); } if (w->ask_age) { inc(&w->ask_age); } inc(&w->ang_age); }
  if (s->other_age) { inc(&s->other_age); }
  for (uint32_t k = 0; k < SB_FRAMES && k < in->n; ++k) { hear(s, &in->f[k]); }
  /* the limits, four bytes a step, against the checksum made at power-up */
  { const uint32_t n = sizeof *c, left = n - s->crc_at, m = left < 4 ? left : 4; s->crc_run = sb_crc(s->crc_run, (const uint8_t *)c + s->crc_at, m); s->crc_at = (uint16_t)(s->crc_at + m);
    if (s->crc_at >= n) { if (s->crc_run != s->crc) { s->sound = 0; } s->crc_last = s->crc_run; s->crc_at = 0; s->crc_run = ~0u; } }
  /* the board as a whole */
  float extra = amps - (s->other_age && s->other_age < 20 ? s->other_a : 0); EACH(i) { const sb_watch *w = &s->w[i]; if (i < joints && w->rep_age && w->rep_age < 20 && s->volts > 5) { extra -= w->power / s->volts; } }
  if (s->volts <= 5) { extra = 0; }
  s->n_extra = extra > c->clamp_extra_a ? (uint16_t)(s->n_extra < 0xffff ? s->n_extra + 1 : 0xffff) : 0;
  b.run = in->pins & PIN_RUN; b.d1 = (in->pins & PIN_D1) != 0; b.loop = (in->pins & PIN_LOOP) != 0; b.live = s->volts >= 20; b.flow = amps > .5f; const int whole = (s->g.stage ^ s->g.guard) == ~0u; b.on = s->g.stage == B_ON && whole; b.go = GONE(s->g.go); b.cutting = s->g.cutting || !whole;
  b.clamp = s->n_extra > 40 || ((in->pins & PIN_CLAMP) && s->volts < c->clamp_on_v - 1.5f); b.rail = volts_of(in->v24, 40.f) > 28 || volts_of(in->v12, 20.f) > 14; b.start_ask = s->start_ask; b.stop_ask = s->stop_ask; b.sound = s->sound; b.no = (in->pins & PIN_NO) != 0; b.nc = (in->pins & PIN_NC) != 0; b.full = s->g.n_step > c->charge;
  uint8_t idle = 1, cut = 0;
  EACH(i) {
#ifdef SB_OLD_COUNT
    if (i >= joints) { ++done; continue; }
#else
    const uint32_t a = s->d[i].stage; const int off = a == S_OFF || a == S_RESET || (a ^ s->d[i].guard) != 0xffffffffu;      /* sb_wires: brake closed, drive in reset */
    if (i >= joints && off) { ++done; continue; }                                            /* no such joint */
    if (i >= joints) { s->sound = b.sound = 0; }                                             /* found in review: one wrong bit in the number of joints left running drives awake with no rule looking at them */
#endif
    const sb_raw_joint *x = &in->j[i]; sb_watch *w = &s->w[i]; sb_dj *d = &s->d[i];
    /* health wire. A 32 bit microsecond counter: the age is right across its wrap, and `old` remembers an edge that is so old that the counter has gone round */
    uint32_t age = in->now_us - x->edge_us; if (age > 0xfffffc00u) { age = 0; }                /* an edge just after the clock was read */
#ifdef SB_PLANT_EDGE
    s->old_edge[i] = 0;
#else
    if (x->edge_new) { s->old_edge[i] = 0; } else if (age > 60000u) { s->old_edge[i] = 1; }
#endif
    f.pulses = !s->old_edge[i] && age <= c->lapse_us; f.pulse_now = !s->old_edge[i] && age < 500u;
    /* angle chip: one pulse a millisecond, 12 start and 4 good counts, 4095 of angle, 8 low, 4119 in all (MA600 Rev 1.0 table 25) */
    int fresh_angle = 0; float angle = w->raw;
    if (x->ang_new && x->ang_period >= 40000u && x->ang_period <= 45000u && x->ang_high < x->ang_period) {      /* 42.5 MHz counts: 0.94 to 1.06 ms */
      const uint32_t code = ((uint32_t)x->ang_high * 4119u + x->ang_period / 2u) / x->ang_period; if (code >= 15u && code <= 4112u) { angle = (float)(int32_t)(code - 16u) * (TAU_F / 4096.f); fresh_angle = 1; w->ang_age = 0; }
    }
#ifdef SB_OLD_PHASE
    const int alive = w->have ? w->ang_age < 5 : fresh_angle;
#else
    const int alive = fresh_angle || (w->n_ang && w->ang_age < 5);                           /* the watcher looks every other step. A chip whose pulses always came in the steps between was never seen at all */
#endif
    if (fresh_angle) {                                                                       /* speed over the last six samples, only to see whether a stopped joint still turns */
      const float was = w->n_ang ? w->a_vel[0] : angle; for (int k = 5; k; --k) { w->a_vel[k] = w->a_vel[k - 1]; w->t_vel[k] = w->t_vel[k - 1]; } w->a_vel[0] = was + wrap(angle - was); w->t_vel[0] = in->now_us; if (w->n_ang < 6) { ++w->n_ang; }
      if (mag(w->a_vel[0]) > 1000.f) { w->n_ang = 1; w->a_vel[0] = angle; w->rested = 0; }
      if (w->rep_new && !w->zero_ok) { w->turns = nearest((w->rep_pos - c->ratio[i] * angle) / TAU_F); w->zero_ok = 1; }      /* which turn the drive began in, as the robot computer finds it */
    }
    const uint32_t span = w->n_ang > 4 ? w->t_vel[0] - w->t_vel[w->n_ang - 1] : 0; const float v = span > 1000u && span < 100000u ? (w->a_vel[0] - w->a_vel[w->n_ang - 1]) / ((float)span * 1e-6f) : 0;
    const uint32_t was = d->stage;
    if (s->half) { watch(s, w, c, c->ratio[i], in->now_us, alive, w->n_ang ? w->a_vel[0] : angle); }
    /* what the last answer says. After the pulses end only an answer given since then counts */
    f.says = SAYS_NOTHING;
    if (w->rep_age && (d->n_health ? w->rep_age < d->n_health : w->ask_age < 8)) { f.says = d->stage == S_LIMP && w->rep_mode != 10 ? SAYS_STOPPED : w->rep_fault ? SAYS_FAULT : w->rep_mode == 10 ? SAYS_RUNNING : SAYS_STOPPED; }
    f.angle = (uint8_t)alive; f.turning = mag(v) > .15f;
    { const float lead = volts_of(x->reset, 6.6f), v3 = volts_of(x->logic, 6.6f); f.reset_high = lead > .99f; f.reset_odd = lead < c->ratio_low * 3.3f || lead > c->ratio_high * 3.3f; f.logic_odd = v3 < 2.9f || v3 > 3.6f; }
    { const float a = volts_of(x->brake, 6.6f); f.coil = d->n_open < c->settle || d->stage != S_RUN ? COIL_OK : a > c->short_a ? COIL_SHORT : a > c->hot_a ? COIL_HOT : a < .4f ? COIL_NONE : COIL_OK; }
    f.watch = w->kind; f.why = w->why; f.pull = w->pulled; f.open_ask = s->open_ask[i]; f.warm = w->armed && w->warm > 150;
    /* after a stop: how far does it get? A loaded arm rings on its gear for a while, so not how fast. 60 ms after a pause, 45 ms after a reset. A drive let go against its closed brake is looked at from its first angle on */
    const uint32_t calm = d->stage == S_RESET ? T_HOLD : 120u; const int rest = d->n_closed > calm || d->stage == S_READY; f.drift = 0; if (rest && alive && w->n_ang) { if (!w->rested) { w->rest = w->a_vel[0]; w->rested = 1; } f.drift = mag(w->a_vel[0] - w->rest) > .5f * c->track; } else if (!rest) { w->rested = 0; }
    sb_joint(d, &f, &b);
    if (d->stage == S_READY && was != S_READY) { z = (uint8_t *)w; for (uint32_t k = 0; k < sizeof *w; ++k) { z[k] = 0; } }      /* a new start: the watcher must warm up again before any brake opens */
    idle &= d->stage == S_OFF || d->stage == S_LIMP || d->stage == S_RESET; cut |= d->cut; ++done;
  }
  if (s->half) { s->poll = 0; }
  sb_branch(&s->g, &b, idle, cut);
  EACH(i) { sb_wires(&s->d[i], out, i, c->full); if (i >= joints) { out->brake_hi[i] = out->brake_lo[i] = 0; } }
  const uint32_t g = s->g.stage; out->branch = g == B_ON || (g == B_CHARGE && s->g.keep); out->precharge = g == B_CHARGE || g == B_ON; out->drop = g == B_DROP && ~s->g.guard == B_DROP; out->start = g == B_CHARGE && s->g.n_step < 4;
  if (s->nonce) { out->answer = 1; out->say[0] = ((s->nonce & 0xffffffu) * 0x9e3779b1u) ^ s->crc_last; out->say[1] = 0; EACH(i) { out->say[1] |= (uint32_t)(s->d[i].stage >> 28) << (4 * i); } out->say[1] |= g >> 28 << 16 | (uint32_t)s->sound << 20; }
  if (done == SB_JOINTS) { s->alive ^= 1; }                                                   /* only a step that looked at every joint feeds the alive timer */
  out->alive = s->alive;
}
