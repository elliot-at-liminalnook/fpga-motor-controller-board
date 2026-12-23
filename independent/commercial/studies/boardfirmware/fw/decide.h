/* The two decide functions of stopboard.c, alone in a file so that prove.py can read them as they are. SPDX-License-Identifier: MIT
 * Only whole numbers, if, else and assignment. SB_PLANT_n plants a mistake, SB_OLD_n puts back a rule that failed: the searches must find each of them. */
#ifndef SB_TOP
#define SB_TOP 0xffffu                       /* counters stop here and never go round */
#endif
#define COUNT(n, now) do { if (now) { if ((n) < SB_TOP) { (n) = (n) + 1u; } } else { (n) = 0u; } } while (0)
#ifdef SB_PLANT_WRAP
#undef COUNT
#define COUNT(n, now) do { if (now) { (n) = (n) + 1u; } else { (n) = 0u; } } while (0)
#endif
#ifndef T_ASK                                /* steps of 0.5 ms. Sources: studies/stopspec/limits.json */
#define T_ASK 6u                             /* 3 ms: ask_drive_ms */
#define T_MUTE 16u                           /* 8 ms: bus_quiet_ms */
#define T_HOLD 90u                           /* 45 ms: brake_to_reset_ms, the brake has gripped by then */
#define T_OBEY 2u                            /* 1 ms */
#define T_CUT 8u                             /* 4 ms: reset_to_cut_ms */
#define T_MOVE 18u                           /* 9 ms */
#define T_TRUST 40u                          /* 20 ms of good pulses */
#define T_SEE 40u                            /* 20 ms: OUR CHOICE. That long an awake drive may be without an angle while its brake is closed: 20 angle pulses */
#define T_READY 20000u                       /* 10 s: OUR CHOICE. A drive with nobody asking it to move does not stay awake against a closed brake */
#define T_PRESS 200u                         /* 100 ms: the start button held on purpose. OUR CHOICE */
#define T_LOOSE 40u                          /* 20 ms released */
#define T_ACK 20000u                         /* 10 s: a press is forgotten. OUR CHOICE */
#define T_LATCH 6u                           /* 3 ms for the run latch to answer the start pulse. OUR CHOICE */
#define T_BACK 2u                            /* 1 ms: cut to looking whether it worked */
#endif
/* The two notes that can wake a stopped joint are words, not flags: found by flips.py, one wrong bit in `go` or in `ack` undid a stop without a person. These differ from 0 and from each other in 4 bits or more */
#ifdef SB_OLD_GO
#define GO_YES 1u
#define ACK_YES 1u
#else
#define GO_YES 0x5au
#define ACK_YES 0xa6u
#endif
#define SAY(x) do { if (d->why == 0u) { d->why = (x); } } while (0)

void sb_joint(sb_dj *d, const sb_fact *f, const sb_bfact *b) {
  uint32_t s = d->stage; uint32_t next; uint8_t close = 0u; uint8_t reset = 0u; uint8_t limp = 0u; uint8_t closed; uint8_t ours;
#ifndef SB_PLANT_GUARD
  if ((s ^ d->guard) != 0xffffffffu) { s = S_RESET; SAY(W_MEMORY); }
#endif
  if (s != S_OFF && s != S_READY && s != S_OPENING && s != S_RUN && s != S_BRAKED && s != S_LIMP && s != S_RESET) { s = S_RESET; SAY(W_MEMORY); }
  next = s;
  if ((s == S_OFF || s == S_LIMP || s == S_RESET) && b->go) {
    next = S_READY; d->n_health = 0u; d->n_silent = 0u; d->n_closed = 0u; d->n_reset = 0u; d->n_good = 0u; d->n_open = 0u; d->ran = 0u; d->kind = 0u; d->why = 0u; d->cut = 0u;
  } else if (s == S_READY) {
    COUNT(d->n_open, 1u);
    COUNT(d->n_silent, !f->angle);
    if (!b->run || !b->on || b->stop_ask || b->cutting || b->clamp || !b->sound) { next = S_RESET; SAY(W_LATCH); }
#ifndef SB_OLD_READY
    else if (d->n_open > T_READY) { next = S_RESET; SAY(W_TIME); }
#endif
#ifndef SB_OLD_PUSH
    else if (f->drift || f->watch == K_NOW) { next = S_RESET; SAY(f->drift ? W_DRIFT : f->why); }      /* the drive is awake and the joint moves although its brake is closed. The first version did not look */
#endif
#ifndef SB_OLD_BLIND
    else if (d->n_silent > T_SEE) { next = S_RESET; SAY(W_ANGLE); }       /* found in review: without an angle nobody sees that movement. The drive stayed awake for 10 s */
    else if (f->watch == K_GRIP) { next = S_RESET; SAY(f->why); }         /* angle nonsense, drive silent or faulty. K_HOLD asks for a closed brake, and it is closed */
#endif
#ifdef SB_OLD_WARM
    else if (f->open_ask) { next = S_OPENING; d->n_open = 0u; }
#else
    else if (f->open_ask && f->warm && f->angle) { next = S_OPENING; d->n_open = 0u; }
#endif
  } else if (s == S_OPENING || s == S_RUN || s == S_BRAKED || s == S_LIMP) {
    closed = (s == S_BRAKED || s == S_LIMP) ? 1u : 0u;
    /* pulses */
    if (!f->pulses) { close = 1u; }
    if (!closed) { COUNT(d->n_open, 1u); }
    COUNT(d->n_health, !f->pulses);
    if (d->n_health > T_ASK && f->says != SAYS_RUNNING && !(f->says == SAYS_STOPPED && s == S_LIMP)) { reset = 1u; SAY(W_GONE); }
    if (s == S_OPENING) {
      if (f->pulses && b->run) { d->ran = 1u; }
      if (d->ran && !f->pulses) { SAY(W_HEALTH); }
      if (!d->ran && d->n_open <= T_TRUST) { close = 0u; reset = 0u; d->n_health = 0u; }      /* the drive has just been let go: give it time for its first pulse. The health timer keeps the coil off until then */
      if (!d->ran && d->n_open > T_TRUST) { close = 1u; SAY(W_NEVER); }
      COUNT(d->n_good, f->pulses && b->run);
    }
    if (close) { SAY(W_HEALTH); }
    /* readings */
    if (!f->angle) { close = 1u; SAY(W_ANGLE); }
    if (b->live && b->d1 && f->reset_odd) { close = 1u; SAY(W_LEAD); }
    if (b->live && f->logic_odd) { close = 1u; SAY(W_LOGIC); }
    if (!closed && b->run) {
      if (f->coil == COIL_SHORT) { close = 1u; d->cut = 1u; SAY(W_SHORT); }
      if (f->coil == COIL_HOT) { close = 1u; SAY(W_HOT); }
      if (f->coil == COIL_NONE) { close = 1u; SAY(W_NOCOIL); }
    }
    if (b->rail) { close = 1u; SAY(W_RAIL); }
    if (b->on && !b->live) { close = 1u; SAY(W_LOST); }
    COUNT(d->n_silent, f->says == SAYS_NOTHING && f->pulses);
    if (d->n_silent > T_MUTE) { close = 1u; SAY(W_MUTE); }
    /* the motion watcher. What we caused ourselves is no news */
    ours = ((closed && d->kind == 0u && (f->why == W_TRACK || f->why == W_FAST)) || (s == S_LIMP && (f->why == W_SILENT || f->why == W_DRIVE))) ? 1u : 0u;
    if (f->watch != K_NONE && !ours) { close = 1u; SAY(f->why); d->kind = f->watch; if (f->pull) { reset = 1u; } }
    if (closed && f->drift) { reset = 1u; SAY(W_DRIFT); }
    /* orders and the board as a whole */
    if (b->stop_ask) { close = 1u; SAY(W_ASKED); }
    if (!b->run) { close = 1u; SAY(W_LATCH); }
    if (b->cutting) { close = 1u; SAY(W_CUT); }
#ifndef SB_OLD_ON
    if (!b->on) { close = 1u; SAY(W_CUT); }                               /* found by prove.py: a joint could run on with its branch switched off by damaged memory */
#endif
    if (!b->sound) { close = 1u; SAY(W_MEMORY); }
    if (b->clamp) { close = 1u; reset = 1u; d->cut = 1u; SAY(W_CLAMP); }
    /* a pause: brake first, then the stop wire. Pulses that go on after that mean the drive does not obey */
    COUNT(d->n_closed, closed || close);
    if (d->n_closed > T_HOLD) { limp = 1u; }
    if (d->n_closed > T_HOLD + T_OBEY && f->pulse_now && s == S_LIMP) { reset = 1u; SAY(W_IGNORES); }
    if (d->n_closed > T_HOLD && !f->angle) { reset = 1u; SAY(W_BLIND); }
#ifndef SB_OLD_COUNT
    if (d->n_closed > T_HOLD && !b->sound) { reset = 1u; SAY(W_MEMORY); } /* with damaged limits nobody can judge a drive that is only told to let go */
#endif
#ifdef SB_PLANT_REOPEN
    if (s == S_BRAKED && f->pulses && f->says == SAYS_RUNNING && b->run && !close && d->n_closed > T_ASK) { next = S_RUN; d->n_closed = 0u; } else
#endif
    if (reset) { next = S_RESET; }
    else if (limp) { next = S_LIMP; }
    else if (close && !closed) { next = S_BRAKED; }
    else if (s == S_OPENING && d->n_good > T_TRUST) { next = S_RUN; }
  } else if (s == S_RESET) {
    /* did the reset work? A joint that still turns 9 ms later may be pushed by its drive or may only be falling: the board cannot tell, and cuts the supply of the whole branch. Its neighbours are braked one step earlier, but they lose their hold with the supply */
    COUNT(d->n_reset, 1u); COUNT(d->n_closed, 1u);
    if (!b->on) { d->cut = 0u; }                                          /* it is cut, and the branch remembers that by itself */
    if (d->n_reset > T_CUT && b->on) {
      if (f->reset_high || f->pulse_now) { d->cut = 1u; }
      if (!f->angle && d->n_closed > T_HOLD) { d->cut = 1u; }
#ifdef SB_LATE_CUT                                                       /* tried, not used: neighbours moved up to 3.7 mm farther, the supply peak was 0.8 V lower */
      if (f->drift) { d->cut = 1u; }
#else
      if (f->turning && d->n_reset > T_MOVE) { d->cut = 1u; }             /* as in the modelled board and studies/stopspec */
#endif
    }
  }
  d->stage = next; d->guard = ~next;
}

void sb_branch(sb_db *d, const sb_bfact *b, uint8_t idle, uint8_t cut) {
  uint32_t s = d->stage; uint32_t next; uint8_t asked;
#ifndef SB_OLD_LOOP
  uint8_t pressed;
#endif
  if ((s ^ d->guard) != 0xffffffffu) { s = B_CUT; }
  if (s != B_OFF && s != B_CHARGE && s != B_ON && s != B_CUT && s != B_DROP) { s = B_CUT; }
  next = s; d->go = 0u;
#ifdef SB_OLD_LOOP                                                       /* found in review: the stop loop open for 100 ms and closed again was taken for a person. One loose contact in that wire does the same */
  COUNT(d->n_press, !b->loop);
  if (!b->loop) { d->n_ack = 0u; if (d->n_press > T_PRESS) { d->ack = ACK_YES; } }
  else { if (d->ack != ACK_YES) { d->ack = 0u; } COUNT(d->n_ack, d->ack == ACK_YES); if (d->n_ack > T_ACK) { d->ack = 0u; } }
  asked = (b->start_ask && d->ack == ACK_YES && b->loop && d->n_ack > T_LOOSE && idle && b->sound) ? 1u : 0u;
#else
  /* a person: the START button held for a while and let go, while the stop loop is closed. It is a changeover contact on two pins, and only "one high, the other low" counts. A single wire, broken, shorted or loose, changes one of the two only.
   * Used once, forgotten after a while, wiped by an open stop loop */
  pressed = (b->loop && b->no && !b->nc) ? 1u : 0u;
  COUNT(d->n_press, pressed);
  if (d->n_press > T_PRESS) { d->ack = ACK_YES; }
  if (!b->loop || d->ack != ACK_YES) { d->ack = 0u; }
  COUNT(d->n_ack, d->ack == ACK_YES && !pressed);
  if (d->n_ack > T_ACK) { d->ack = 0u; }
  asked = (b->start_ask && d->ack == ACK_YES && b->loop && !b->no && b->nc && d->n_ack > T_LOOSE && idle && b->sound) ? 1u : 0u;
#endif
#ifdef SB_PLANT_NOPERSON
  asked = (b->start_ask && b->loop && idle && b->sound) ? 1u : 0u;
#endif
  if (cut && (s == B_ON || s == B_CHARGE)) {                              /* first tell every joint to brake, one step later cut */
#ifdef SB_PLANT_CUTFIRST
    next = B_CUT; d->n_step = 0u; d->cutting = 1u;
#else
    if (d->cutting == 1u) { next = B_CUT; d->n_step = 0u; } else { d->cutting = 1u; }
#endif
  } else if (asked && (s == B_OFF || s == B_ON || s == B_CUT)) {
    next = B_CHARGE; d->n_step = 0u; d->ack = 0u; d->keep = (s == B_ON) ? 1u : 0u; d->cutting = 0u;
  } else if (s == B_CHARGE) {
    COUNT(d->n_step, 1u);
    if (!b->loop || !b->sound || (d->n_step > T_LATCH && !b->run)) { next = B_OFF; }
    else if (d->n_step > T_LATCH && b->full) { if (b->live) { next = B_ON; d->go = GO_YES; } else { next = B_OFF; } }
  } else if (s == B_CUT) {
    COUNT(d->n_step, 1u);
    if (d->n_step > T_BACK && b->flow) { next = B_DROP; }
  }
  d->stage = next; d->guard = ~next;
}
