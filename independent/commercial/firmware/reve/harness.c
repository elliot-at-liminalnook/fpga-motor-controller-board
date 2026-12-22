/* SPDX-License-Identifier: MIT
 * Revision E's own controller C, unchanged from its pinned commits, in a closed loop with
 * a small motor model, as a bare metal Cortex-M4F program or as a host program.
 * Only the calls between two reads of the cycle counter are Revision E's code.
 *
 *   PATH_FIRST       b4a9646  e_measure x75, e_track, e_average, e_control
 *   PATH_REGULATE    e77d0b5  e_measure x75, e_regulate (every option on)
 *   LEAN             the same functions with their optional parts configured off
 *   PICKED           the profile Revision E selected, from its pinned evidence (profile.h)
 *   LATE             new widths take effect a whole step after the last reading
 *
 * Three ways to add up the readings are ours, not Revision E's. All start from three buffers
 * of 16 bit readings, such as DMA leaves, and every step checks that they agree with e_measure:
 *   packed()    a plain loop, one multiply for each reading
 *   fast()      a running total of the running total, which needs no multiply
 *   checked()   fast() that also looks for readings at either end of the converter's range
 *
 * Schedule, from regulate.h's own checks: 60 kHz carrier, 20 kHz control, 75 readings
 * that end after the second of three carriers, new widths latched one carrier later. */
#include <stdint.h>
#ifdef PATH_REGULATE
#include "regulate.h"
#else
#include "current.h"
#include "track.h"
#endif
#ifdef PICKED
#include "commutation.h"
#include "profile.h"
#endif

enum { N = 75, HALF = 1400, GUARD = 112, STEPS = 400, PRIME = 25 };
#define T 5e-5f
#define TAU 6.28318530718f

/* First in memory: what the emulator prints. */
struct {
  uint32_t steps, fault, valid;
  uint32_t accumulate_max, accumulate_sum, control_max, control_sum;
  uint32_t track_max, average_max, law_max, overhead;
  uint32_t packed_max, packed_wrong;
  uint32_t fast_max, fast_wrong, checked_max, checked_wrong, rail_wrong, edge_max;
  float current_q, current_u, request, error_peak, turn;
  uint16_t width[STEPS][3];
} R __attribute__((section(".results")));

#ifdef __arm__
#define CYCLES() (*(volatile uint32_t *)0xE0001004)
#else
#define CYCLES() 0u
#endif
/* Compiled on its own. With noinline alone the compiler still specialised these functions for
 * this file, and unrelated code added here moved the first version's cost by 6 %. */
#ifdef __arm__
#define KEEP __attribute__((noipa))
#else
#define KEEP __attribute__((noinline))
#endif

static ECalibration cal;
static ETracker trk;
static EIntegral sum;
static int code[N][3];

static int16_t buffer[3][N + 1] __attribute__((aligned(4))), weight[N + 1] __attribute__((aligned(4)));
static EIntegral sum2;
KEEP static void packed(void) {
  e_begin(&sum2);
  for (int k = 0; k < 3; ++k) {
    int total = 0, moment = 0, top = -40000, bottom = 40000;
    for (const int16_t *x = buffer[k], *w = weight, *end = x + N; x != end; ++x, ++w) {
      total += *x;
      moment += *x * *w;
      if (*x > top) top = *x;
      if (*x < bottom) bottom = *x;
    }
    if (bottom <= -cal.rail || top >= cal.rail - 1) sum2.clip |= 1u << k;
    sum2.sum[k] = total;
    sum2.moment[k] = moment;
  }
  sum2.taken = N;
}

/* Readings as the converter gives them: 0 to 4095. With A the sum of the running totals of
 * N readings and S their sum, the moment sum((2j + 1 - N) x_j) is (N + 1) S - 2 A. The weights
 * add to zero, so the mid scale of 2048 drops out of the moment. */
static uint16_t raw[3][N + 1] __attribute__((aligned(4)));
static EIntegral sum3;
#ifdef __arm__
#define ADD2(r) "uxtah %[t], %[t], " r "\n add %[m], %[m], %[t]\n" \
                "add %[t], %[t], " r ", lsr #16\n add %[m], %[m], %[t]\n"
/* Bit 12 of either half appears if a reading is 4095 (add 1) or 0 (subtract 1). */
#define RAIL(r) "add %[x], " r ", #0x00010001\n orr %[c], %[c], %[x]\n" \
                "sub %[x], " r ", #0x00010001\n orr %[c], %[c], %[x]\n"
#define SUMS(CHECK) \
  __asm volatile("1: ldmia %[p]!, {r4,r5,r6,r8}\n" \
                 ADD2("r4") ADD2("r5") ADD2("r6") ADD2("r8") CHECK \
                 "cmp %[p], %[e]\n blo 1b\n" \
                 : [p] "+r"(p), [t] "+r"(total), [m] "+r"(area), [c] "+r"(seen), [x] "=&r"(x) \
                 : [e] "r"(end) : "r4", "r5", "r6", "r8", "cc", "memory")
#else
#define SUMS(CHECK) (void)end, (void)x
#endif
static inline __attribute__((always_inline)) void running(int check) {
  e_begin(&sum3);
  for (int k = 0; k < 3; ++k) {
    uint32_t total = 0, area = 0, seen = 0, x;
    const uint32_t *p = (const uint32_t *)(const void *)raw[k];
    const uint32_t *end = p + N / 8 * 4; /* four words, eight readings, at a time */
    if (check) SUMS(RAIL("r4") RAIL("r5") RAIL("r6") RAIL("r8"));
    else SUMS("");
    for (const uint16_t *y = (const uint16_t *)(const void *)p; y != raw[k] + N; ++y) {
      total += *y;
      area += total;
      if (check) seen |= (*y + 1u) | (*y - 1u);
    }
    if (check && (seen & 0x10001000u)) sum3.clip |= 1u << k;
    sum3.sum[k] = (int)total - N * 2048;
    sum3.moment[k] = (int)((N + 1) * total - 2 * area);
  }
  sum3.taken = N;
}
KEEP static void fast(void) { running(0); }
KEEP static void checked(void) { running(1); }

KEEP static void accumulate(void) {
  e_begin(&sum);
  for (int j = 0; j < N; ++j) e_measure(&sum, &cal, code[j]);
}

#ifdef PATH_REGULATE
static ECycle cyc;
static ECycleState cs;
static ECycleOutput out;
static EMotion motion;
static EForecastState fs;
static EForecast taps;
static EMotionEvent event;
static EAlignment boot;
static EHeading heading;
static ERegulator reg;
KEEP static unsigned control(const ECycleInput *in) {
  return e_regulate(&cyc, &cs, in, &out, &motion, &fs, &taps, &event, &boot, &heading, &reg);
}
#ifdef PICKED
/* The switch edge correction, called as studies/faceoff/reve_new.c does. */
static ETiming timing;
static ETransition gap;
static EError err[3];
static unsigned sent[3][3];
KEEP static unsigned edges(void) {
  unsigned bad = 0;
  for (unsigned j = 0; !bad && j < 3; ++j) {
    int extra[3] = {0, 0, 0};
    bad = e_anticipate(&gap, &timing, &motion, &cyc.tracker, &out.frame, out.action.width[j], j, extra);
    for (int h = 0; !bad && h < 3; ++h) {
      unsigned clip = 0;
      EError s = err[h];
      s.loss = extra[h];
      bad = e_adjust(&timing, &s, out.action.width[j][h], 0, &sent[j][h], &clip);
      err[h].carry = s.carry;
    }
  }
  return bad;
}
#endif
#else
static EDrive drv;
static ETrackState ts;
static EHistory hist;
static EFrame frame;
static EAction action;
static EEstimate est;
KEEP static unsigned track(const EAngleArrival *a, unsigned now) {
  return e_track(&trk, &ts, a, now, .5f, &est);
}
KEEP static int average(EPair *qu) { return e_average(&cal, &sum, est.axis, est.turn, 1, qu); }
KEEP static unsigned law(void) { return e_control(&drv, &frame, &hist, &action); }
#endif

static void maximum(uint32_t *into, uint32_t value) {
  if (value > *into) *into = value;
}

int main(void) {
  /* The vendor emulator's motor (fw/test/spmsm_motor_simulator.h), 24 V. */
  const float r = .047f, l = 28.6e-6f, flux = 8.3f / 304.f / 10.5f, bus = 24.f;
  const int pairs = 7;
  const float shaft_step = 40.f * TAU * T, turn = shaft_step * pairs;
  const float amps = 5.f / 4096.f / (.0005f * 50.f), bw = TAU * 1000.f;
  for (uint32_t *p = (uint32_t *)&R; p < (uint32_t *)(&R + 1); ++p) *p = 0;
  cal.count = N;
  cal.rail = 2048;
  for (int k = 0; k < 3; ++k) cal.amperes[k] = amps;
  trk = (ETracker){.kind = EA_AS5047, .pairs = pairs, .transport_us = 1, .algorithm = ET_QUADRATIC,
                   .encoder_sign = 1, .phase_sign = 1, .phi = TAU / 4, .delay = 0, .rate = .125f, .max_step = .2f};
  EDrive d = {.mode = 15, .carriers = 3, .half = HALF, .guard = GUARD, .kp = bw * l, .ki = bw * T * r,
              .back = flux / T, .inductive = l / T, .ceiling = 40.f, .span = 90.f, .bus_min = 10.f, .bus_max = 60.f};
  for (int j = 0; j < N; ++j) weight[j] = (int16_t)(2 * j + 1 - N);
#if defined LEAN && defined PATH_FIRST
  d.mode = E_SPIN + E_CARRY + E_DECOUPLE; /* one voltage for all three carriers */
#endif
#ifdef PATH_REGULATE
  cyc.drive = d;
  cyc.cal = cal;
  cyc.tracker = trk;
  cyc.back = .5f;
  cyc.age = 5.f / 6.f;
  cyc.field.ohms = r;
  cyc.field.mode = 7;
  for (int k = 0; k < 4; ++k) cyc.field.c[k] = e_xy(.01f, .005f);
  motion = (EMotion){.q = l / T, .u = l / T, .update = .1f, .trend = .01f, .ahead = 1.f, .weight = .5f, .blend = .9f,
                     .change = .05f, .history = .2f, .options = 3, .quiet = .05f};
  taps.count = E_LOOK;
  for (int k = 0; k < E_LOOK; ++k) taps.tap[k] = 1.f / E_LOOK;
  heading = (EHeading){.05f, 1.f, .01f};
  reg = (ERegulator){d.kp, d.kp, 50.f, 2};
#ifdef PICKED
  const float speed_scale = 1.f / (float)PROFILE_LIMIT;
  cyc.field.mode = 0;
  for (int k = 0; k < E_LOOK; ++k) taps.tap[k] = TAPS[k];
  motion = (EMotion){l / T, l / T, M_UPDATE, M_TREND, M_AHEAD, M_WEIGHT, M_BLEND, M_CHANGE, M_HISTORY, M_OPTIONS, M_QUIET};
  heading.gain = H_GAIN; /* one by one: the emulator has no LDMDB, which copying a constant used */
  heading.regularizer = H_VOLT;
  heading.slope = H_SLOPE;
  cyc.drive.kp = d.kp * (PROFILE_HZ / 1000.f);
  cyc.drive.ki = d.ki * (PROFILE_HZ / 1000.f);
  reg = (ERegulator){cyc.drive.kp, cyc.drive.kp, speed_scale, 1};
  const float bin = 1.f / (168e6f * 8.f); /* the dead time and charge of its planned power stage */
  timing = (ETiming){EC_PREDICT, 0, (int)((float)STAGE_GAP / bin + .5f), 1024, 256};
  gap = (ETransition){(float)STAGE_COSS / bin, STAGE_SLEW, STAGE_DROP, 0.f, 1};
#endif
#ifdef LATE
  cyc.age = 1.5f;
#endif
#ifdef LEAN
  cyc.field.mode = 0;
  heading.gain = 0;
  taps.count = 1;
  taps.tap[0] = 1.f;
#endif
#else
  drv = d;
#endif
  uint16_t width[2][3][3]; /* previous and present group of three carriers */
  for (int g = 0; g < 2; ++g) for (int c = 0; c < 3; ++c) for (int k = 0; k < 3; ++k) width[g][c][k] = HALF / 2;
  EPair i = e_xy(0, 0);
  float shaft = .3f; /* at the start of a group */
  unsigned seq = 0;
  uint32_t a = CYCLES(), b = CYCLES();
  R.overhead = b - a;
  for (int n = 0; n < STEPS; ++n) {
    /* Carrier 2 of the previous group, then 0 and 1 of this one, 25 readings each. */
    const float request = n < 150 ? 2.f : (n < 280 ? 20.f : -15.f);
    for (int j = 0; j < N; ++j) {
      const int c = j / 25;
      const uint16_t *w = c ? width[1][c - 1] : width[0][2];
      const float at = shaft + shaft_step * ((j + .5f) / N - 1.f / 3.f);
      EPair v = e_scale(e_clarke(w[0], w[1], w[2]), bus / HALF);
      const float el = e_wrap(at - TAU * (int)(at / TAU)) ;
      EPair q = e_unit(el * pairs + TAU / 4);
      EPair di = e_sub(e_sub(v, e_scale(i, r)), e_scale(q, d.back * turn));
      i = e_add(i, e_scale(di, T / N / l));
      float x[3];
      e_phases(i, x);
      for (int k = 0; k < 3; ++k) code[j][k] = (int)(x[k] / amps + 2048.5f) - 2048;
    }
    const float close = shaft + shaft_step * (2.f / 3.f - .02f);
    unsigned word = (unsigned)(close * (16384.f / TAU)) & 0x3fffu;
    word |= e_odd16(word) << 15;
    const unsigned now = 50u * n + 1000u;
    EAngleArrival arrival = {.kind = EA_AS5047, .serial = n + 1, .capture = now - 1, .received = now, .length = 2,
                             .data = {(uint8_t)(word >> 8), (uint8_t)word}};
    a = CYCLES();
    accumulate();
    uint32_t used = CYCLES() - a - R.overhead;
    maximum(&R.accumulate_max, used);
    R.accumulate_sum += used;
    for (int j = 0; j < N; ++j) for (int k = 0; k < 3; ++k) {
      buffer[k][j] = (int16_t)code[j][k];
      raw[k][j] = (uint16_t)(code[j][k] + 2048);
    }
    a = CYCLES();
    packed();
    maximum(&R.packed_max, CYCLES() - a - R.overhead);
    for (int k = 0; k < 3; ++k)
      R.packed_wrong += sum.sum[k] != sum2.sum[k] || sum.moment[k] != sum2.moment[k] || sum.clip != sum2.clip;
    a = CYCLES();
    fast();
    maximum(&R.fast_max, CYCLES() - a - R.overhead);
    for (int k = 0; k < 3; ++k) R.fast_wrong += sum.sum[k] != sum3.sum[k] || sum.moment[k] != sum3.moment[k];
    a = CYCLES();
    checked();
    maximum(&R.checked_max, CYCLES() - a - R.overhead);
    for (int k = 0; k < 3; ++k)
      R.checked_wrong += sum.sum[k] != sum3.sum[k] || sum.moment[k] != sum3.moment[k] || sum.clip != sum3.clip;
    uint16_t next[3][3];
    unsigned issue;
    EPair qu;
#ifdef PATH_REGULATE
    if (n < PRIME) {
      e_track(&trk, &cs.shaft, &arrival, now, .5f, &out.estimate);
      issue = 1;
    } else {
      ECycleInput in = {now, ++seq, 1, request, bus, &sum, &arrival};
      a = CYCLES();
      issue = control(&in);
      used = CYCLES() - a - R.overhead;
      maximum(&R.control_max, used);
      R.control_sum += used;
#ifdef PICKED
      a = CYCLES();
      if (!issue) issue = edges();
      maximum(&R.edge_max, CYCLES() - a - R.overhead);
#endif
    }
    qu = out.frame.current;
    const EAction *act = &out.action;
    const float speed = out.estimate.turn;
#else
    a = CYCLES();
    issue = track(&arrival, now);
    uint32_t t1 = CYCLES() - a - R.overhead;
    if (n >= PRIME) {
      a = CYCLES();
      const int ok = average(&qu);
      uint32_t t2 = CYCLES() - a - R.overhead;
      frame = (EFrame){++seq, 1, (unsigned)ok, bus, request, qu, est.axis, est.turn, 5.f / 6.f};
      a = CYCLES();
      issue |= law();
      uint32_t t3 = CYCLES() - a - R.overhead;
      maximum(&R.track_max, t1);
      maximum(&R.average_max, t2);
      maximum(&R.law_max, t3);
      maximum(&R.control_max, t1 + t2 + t3);
      R.control_sum += t1 + t2 + t3;
    } else {
      issue = 1;
    }
    const EAction *act = &action;
    const float speed = est.turn;
#endif
    for (int c = 0; c < 3; ++c) for (int k = 0; k < 3; ++k)
      next[c][k] = !issue && act->valid == 3 ? act->width[c][k] : HALF / 2;
    /* Bridge open while priming: hold the current at zero. */
    if (n < PRIME) i = e_xy(0, 0);
    if (n >= PRIME) {
      if (issue && !R.fault) R.fault = issue;
      R.valid += !issue;
      R.steps++;
      if ((n > 100 && n < 150) || (n > 230 && n < 280) || n > 360) {
        float e = qu.x - request;
        e = e < 0 ? -e : e;
        if (e > R.error_peak) R.error_peak = e;
      }
      R.current_q = qu.x;
      R.current_u = qu.y;
      R.request = request;
      R.turn = speed;
    }
    for (int k = 0; k < 3; ++k) R.width[n][k] = next[0][k];
    for (int c = 0; c < 3; ++c) for (int k = 0; k < 3; ++k) {
      width[0][c][k] = width[1][c][k];
      width[1][c][k] = next[c][k];
    }
    shaft += shaft_step;
    if (shaft > 2 * TAU) shaft -= TAU;
  }
  /* Plant one reading at each end of the range, and one next to it, in every place. */
  for (int k = 0; k < 3; ++k) for (int j = 0; j < N; ++j) {
    static const uint16_t plant[4] = {0, 4095, 1, 4094};
    const uint16_t keep = raw[k][j];
    for (int c = 0; c < 4; ++c) {
      raw[k][j] = plant[c];
      checked();
      R.rail_wrong += sum3.clip != (c < 2 ? 1u << k : 0u);
    }
    raw[k][j] = keep;
  }
  return 0;
}

#ifdef __arm__
__attribute__((naked, section(".start"), used)) void start(void) {
  __asm volatile(
      "ldr r0, =0x20010000\n mov sp, r0\n"
      "ldr r0, =0xE000ED88\n ldr r1, [r0]\n orr r1, #0xF00000\n str r1, [r0]\n dsb\n isb\n"
      "ldr r0, =0xE000EDFC\n ldr r1, [r0]\n orr r1, #0x1000000\n str r1, [r0]\n"
      "ldr r0, =0xE0001000\n ldr r1, [r0]\n orr r1, #1\n str r1, [r0]\n"
      "ldr r0, =0x20000000\n ldr r1, =bss_end\n movs r2, #0\n"
      "2: str r2, [r0], #4\n cmp r0, r1\n blo 2b\n"
      "bl main\n"
      "1: b 1b\n");
}
void *memset(void *p, int c, __SIZE_TYPE__ n) {
  for (char *q = p; n--;) { *q++ = (char)c; __asm volatile(""); }
  return p;
}
void *memcpy(void *p, const void *s, __SIZE_TYPE__ n) {
  const char *f = s;
  for (char *q = p; n--;) { *q++ = *f++; __asm volatile(""); }
  return p;
}
#else
#include <stdio.h>
int print(void) {
  const uint32_t *w = (const uint32_t *)&R;
  for (unsigned k = 0; k < sizeof R / 4; ++k) printf("%u\n", w[k]);
  return 0;
}
__attribute__((destructor)) static void done(void) { print(); }
#endif
