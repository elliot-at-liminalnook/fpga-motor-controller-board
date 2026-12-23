/* Tries EVERY order of inputs on the compiled decide functions of stopboard.c, for two joints on one branch. SPDX-License-Identifier: MIT
 * The waiting times are cut to 1 to 3 steps, their order kept, so that every state can be visited. prove.py covers the real times. Prints one line a property.
 *   ../search.py compiles and runs it: with -DTWO for two joints, where the waiting times are shorter still, and with -DSB_PLANT_x or -DSB_OLD_x for a planted mistake.
 * Each state holds both joints and the branch. From each state every combination of the listed facts is tried, so no order of events is left out for these facts. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define T_ASK 1u
#define T_MUTE 1u
#ifdef TWO                                   /* two joints: 1.8 million states */
#define T_HOLD 1u
#define T_TRUST 1u
#define T_READY 1u
#define T_ACK 2u
#define SB_TOP 3u                            /* counters above every limit are alike, so they stop here in the search */
#else
#define T_HOLD 2u
#define T_TRUST 2u
#define T_READY 2u
#define T_ACK 3u
#define SB_TOP 5u
#endif
#define T_OBEY 1u
#define T_SEE 1u
#define T_CUT 1u
#define T_MOVE 2u
#define T_PRESS 1u
#define T_LOOSE 1u
#define T_LATCH 1u
#define T_BACK 1u
#include "stopboard.c"
#define CAP SB_TOP
/* the world around the program: what the searches must keep themselves. `person`: a hand held the start button long enough since the last start. The hand is an input of its own, and the wires of the button may be broken in any step */
typedef struct { uint32_t a[2]; uint8_t c[2][6], ran[2], kind[2], cut[2]; uint32_t b; uint8_t press, ack_n, step, ack, keep, go, cutting, person, held; } node;
#define BITS 23
#ifdef TWO
enum { joints = 2 };
#else
enum { joints = 1 };
#endif
static uint64_t at_stage[7], at_branch[5]; static node *table, *queue; static uint8_t *used; static uint64_t count, tried, head;
static const char *NAME[] = {"a stop never becomes weaker without a new start", "no start without a hand that held the start button and let go since the last one", "a brake is ordered open only while the drive is being watched", "no brake opens unless the watcher is warm, sees the angle, and somebody asked", "a lost run latch closes both brakes in the same step",
  "missing pulses close the brake in the same step", "stops do not fight: supply is cut only after every joint has been told to brake", "stops do not fight: a planned stop keeps the drive holding until the brake had time to grip", "one joint's reset does not end another joint's hold, unless the supply is cut", "nothing leaves a drive awake for ever with nobody asking",
  "damaged limits close every brake in the same step", "a dead angle sensor closes the brake in the same step", "an open brake has its drive awake", "a drive that moves its joint against the closed brake is in reset in the same step",
  "no drive stays awake against its closed brake without an angle"};
enum { NP = sizeof NAME / sizeof *NAME }; static uint64_t broken[NP]; static char first[NP][256];
static int rank(uint32_t s) { return s == S_RUN ? 3 : s == S_OPENING ? 4 : s == S_READY ? 5 : s == S_BRAKED ? 2 : s == S_LIMP ? 1 : 0; }
static uint64_t mix(const void *p) { const uint8_t *b = p; uint64_t h = 1469598103934665603u; for (size_t i = 0; i < sizeof(node); ++i) h = (h ^ b[i]) * 1099511628211u; return h ^ h >> 29; }
static int add(const node *n) {
  uint64_t i = mix(n) & ((1u << BITS) - 1); while (used[i]) { if (!memcmp(&table[i], n, sizeof *n)) return 0; i = (i + 1) & ((1u << BITS) - 1); }
  if (count > (1u << BITS) * 3 / 4) { puts("TOO MANY STATES"); exit(3); } used[i] = 1; table[i] = *n; queue[count++] = *n; return 1; }
static void unfold(const node *n, sb_dj d[2], sb_db *g) {
  memset(d, 0, 2 * sizeof *d); memset(g, 0, sizeof *g);
  for (int i = 0; i < 2; ++i) { d[i].stage = n->a[i]; d[i].guard = ~n->a[i]; d[i].n_health = n->c[i][0]; d[i].n_silent = n->c[i][1]; d[i].n_closed = n->c[i][2]; d[i].n_reset = n->c[i][3]; d[i].n_good = n->c[i][4]; d[i].n_open = n->c[i][5]; d[i].ran = n->ran[i]; d[i].kind = n->kind[i]; d[i].cut = n->cut[i]; }
  g->stage = n->b; g->guard = ~n->b; g->n_press = n->press; g->n_ack = n->ack_n; g->n_step = n->step; g->ack = n->ack; g->keep = n->keep; g->go = n->go; g->cutting = n->cutting; }
static void fold(node *n, const sb_dj d[2], const sb_db *g) {
  for (int i = 0; i < 2; ++i) { n->a[i] = d[i].stage; n->c[i][0] = (uint8_t)d[i].n_health; n->c[i][1] = (uint8_t)d[i].n_silent; n->c[i][2] = (uint8_t)d[i].n_closed; n->c[i][3] = (uint8_t)d[i].n_reset; n->c[i][4] = (uint8_t)d[i].n_good; n->c[i][5] = (uint8_t)d[i].n_open; n->ran[i] = d[i].ran; n->kind[i] = d[i].kind; n->cut[i] = d[i].cut; }
  n->b = g->stage; n->press = (uint8_t)g->n_press; n->ack_n = (uint8_t)g->n_ack; n->step = (uint8_t)g->n_step; n->ack = g->ack; n->keep = g->keep; n->go = g->go; n->cutting = g->cutting; }
static void fail(int p, const node *n, const sb_dj d[2], uint32_t in) { if (!broken[p]++) snprintf(first[p], sizeof first[p], "joints %08x %08x branch %08x -> %08x %08x, facts %05x", n->a[0], n->a[1], n->b, d[0].stage, d[1].stage, in); }
/* one step, in the order of sb_step: joints, then branch */
static sb_dj last[2];
static void step(const node *n, uint32_t in) {
  sb_dj d[2]; sb_db g; unfold(n, d, &g); sb_bfact b; memset(&b, 0, sizeof b); sb_fact f[2]; memset(f, 0, sizeof f); node m = *n;
  b.run = in & 1; b.d1 = 1; b.loop = !(in >> 1 & 1); b.live = !(in >> 2 & 1); b.start_ask = in >> 3 & 1; b.stop_ask = in >> 4 & 1; b.sound = !(in >> 5 & 1); b.flow = b.live; b.full = n->step > 1; b.on = n->b == B_ON; const int hand = in >> 18 & 1, broken = in >> 19 & 1; b.no = hand && !broken; b.nc = !hand && !broken; b.go = n->go == GO_YES; b.cutting = n->cutting;
  for (int i = 0; i < 2; ++i) { const uint32_t v = in >> (6 + 6 * i);      /* joint 0 gets every fact, joint 1 the ones that matter to its neighbour: main() */
    f[i].pulses = !(v & 1); f[i].pulse_now = f[i].pulses; f[i].angle = !(v >> 1 & 1); f[i].says = v >> 2 & 1 ? SAYS_NOTHING : SAYS_RUNNING; f[i].pull = v >> 3 & 1; f[i].watch = f[i].pull ? K_NOW : K_NONE; f[i].why = f[i].pull ? W_CROSS : 0; f[i].open_ask = v >> 4 & 1; f[i].warm = !(v >> 5 & 1); f[i].drift = f[i].pull; f[i].turning = (v >> 5 & 1) || f[i].pull; }
  for (int i = 0; i < joints; ++i) { sb_joint(&d[i], &f[i], &b); d[i].why = 0; }
  memcpy(last, d, sizeof last); uint8_t idle = 1, cut = 0; for (int i = 0; i < 2; ++i) { idle &= d[i].stage == S_OFF || d[i].stage == S_LIMP || d[i].stage == S_RESET; cut |= d[i].cut; }
  sb_branch(&g, &b, idle, cut); ++tried;
  /* the person, kept apart from the program and from every wire */
  m.held = hand ? (uint8_t)(n->held < CAP ? n->held + 1u : CAP) : 0; if (hand && m.held > T_PRESS) m.person = 1;
  if (n->b != B_CHARGE && g.stage == B_CHARGE) { if (!m.person || hand || !b.loop) fail(1, n, d, in); m.person = 0; }
  for (int i = 0; i < 2; ++i) { const uint32_t was = n->a[i], now = d[i].stage; sb_out o; memset(&o, 0, sizeof o); sb_wires(&d[i], &o, 0, 0); const int open = o.brake_lo[0] || o.brake_hi[0], had = was == S_OPENING || was == S_RUN;
    if (now != was && !(was == S_READY && now == S_OPENING) && !(was == S_OPENING && now == S_RUN) && !(b.go && (was == S_OFF || was == S_LIMP || was == S_RESET) && now == S_READY) && rank(now) > rank(was)) fail(0, n, d, in);
    if (open && now != S_OPENING && now != S_RUN) fail(2, n, d, in);
    if (open && !had && !(f[i].warm && f[i].angle && f[i].open_ask)) fail(3, n, d, in);
    if (open && had && !b.run) fail(4, n, d, in);
    if (open && was == S_RUN && !f[i].pulses) fail(5, n, d, in);
    if (g.stage == B_CUT && n->b != B_CUT && open) fail(6, n, d, in);
    if (had && (now == S_LIMP || now == S_RESET) && f[i].pulses && !f[i].pull && b.on) fail(7, n, d, in);                          /* let go in the very step of the stop, although its drive is fine */
    if (was == S_BRAKED && (now == S_LIMP || now == S_RESET) && n->c[i][2] < T_HOLD && f[i].pulses && f[i].angle && !f[i].pull && n->c[i][0] == 0) fail(d[1 - i].stage == S_RESET ? 8 : 7, n, d, in);
    if (was == S_READY && now == S_READY && n->c[i][5] >= T_READY + 1) fail(9, n, d, in);
    if (open && had && !b.sound) fail(10, n, d, in);
    if (open && was == S_RUN && !f[i].angle) fail(11, n, d, in);
    if (open && (o.reset[0] || !o.permit[0] || !o.stop_ok[0])) fail(12, n, d, in);
    if (was == S_READY && f[i].pull && now != S_RESET) fail(13, n, d, in);
    if (was == S_READY && now != S_RESET && !f[i].angle && n->c[i][1] >= T_SEE) fail(14, n, d, in); }
  fold(&m, d, &g); add(&m); }
int main(void) {
  static const uint32_t ss[7] = {S_OFF, S_READY, S_OPENING, S_RUN, S_BRAKED, S_LIMP, S_RESET}, bs[5] = {B_OFF, B_CHARGE, B_ON, B_CUT, B_DROP};
  /* one joint: every fact. Two joints: the run latch, the stop loop, the start button, both orders; pulses, a wrong drive and the order to open for each joint */
  const uint32_t all = joints == 1 ? 0xc0fffu : 0x1bu | 1u << 18 | 1u << 6 | 1u << 9 | 1u << 10 | 1u << 12 | 1u << 15 | 1u << 16;
  table = malloc(sizeof(node) << BITS); queue = malloc(sizeof(node) << BITS); used = calloc(1u << BITS, 1); if (!table || !queue || !used) return 2;
  node n; memset(&n, 0, sizeof n); n.a[0] = n.a[1] = S_OFF; n.b = B_OFF; add(&n);
  for (; head < count; ++head) { n = queue[head];
#ifdef FIRST                                    /* for a planted mistake: the first broken rule is enough */
    int found = 0; for (int p = 0; p < NP; ++p) found |= broken[p] != 0; if (found) break;
#endif
    for (int k = 0; k < 7; ++k) at_stage[k] += n.a[0] == ss[k]; for (int k = 0; k < 5; ++k) at_branch[k] += n.b == bs[k];
    uint32_t skip = 0;                    /* facts that the functions do not look at in this state */
    for (int i = 0; i < 2; ++i) { const uint32_t a = n.a[i]; skip |= (a == S_OFF ? 63u : a == S_READY ? 5u : a == S_RESET ? (n.b == B_ON ? 20u : 63u) : 48u) << (6 + 6 * i); }
    /* The joints never see the stop loop, the button and the order to start. When the joints come out the same with the same facts for the branch, these four need not be tried again */
    static struct { sb_dj d[2]; uint32_t facts; } seen[4096]; uint32_t kinds = 0; const uint32_t late = all & (1u << 1 | 1u << 3 | 3u << 18), mask = all & ~skip & ~late; uint32_t in = 0;
    do { step(&n, in); uint32_t k = 0; const uint32_t facts = in & 0x35u; while (k < kinds && (seen[k].facts != facts || memcmp(seen[k].d, last, sizeof last))) ++k;
      if (k == kinds) { if (kinds == 4096) { puts("TOO MANY KINDS"); exit(3); } memcpy(seen[k].d, last, sizeof last); seen[kinds++].facts = facts; for (uint32_t x = (0u - late) & late; x; x = (x - late) & late) step(&n, in | x); }
      in = (in - mask) & mask; } while (in); }

  printf("{\"joints\": %d, \"states\": %llu, \"steps\": %llu, \"properties\": [", (int)joints, (unsigned long long)count, (unsigned long long)tried); int bad = 0;
  for (int p = 0; p < NP; ++p) { printf("%s\n {\"name\": \"%s\", \"broken\": %llu, \"first\": \"%s\"}", p ? "," : "", NAME[p], (unsigned long long)broken[p], first[p]); bad += broken[p] != 0; }
  printf("],\n \"states_by_stage\": ["); for (int k = 0; k < 7; ++k) printf("%s%llu", k ? ", " : "", (unsigned long long)at_stage[k]); printf("], \"states_by_branch\": ["); for (int k = 0; k < 5; ++k) printf("%s%llu", k ? ", " : "", (unsigned long long)at_branch[k]); puts("]}"); return bad != 0; }
