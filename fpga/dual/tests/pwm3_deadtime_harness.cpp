// The simulation side of test_pwm3_deadtime.py: one copy of pwm3.v (with its deadtime module), driven with random
// inputs, and every clock checked. Run as:  t HALF W DEAD seed random_clocks
//
// A clock is numbered n, from 0. in[n] are the inputs the rising edge n sees; out[n] are the outputs after it.
// From the RTL, read as text (these three lines are all the tests lean on, and the checks below would fail if they
// were wrong):   want[n] = run_in[n] and (counter[n-1] < compare[n-1])      one register
//                out[n]  = f(out[n-1], want[n-1], dead-time counter[n-1])   one more register
//                compare is taken from the inputs at the edge where the counter returns to 0 (valley[n] = 1).
//
// Printed:  F <property> ...      a failed check (the first 3 of each property, with the signals)
//           C <property> checks fails
//           M g leg c on_h on_l nh rh fh nl rl fl     one measurement of the steady sweep, for the hand sums in
//                                                    test_pwm3_deadtime.py (see "hold" below)
#include "Vpwm3.h"
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

enum { BOTH_ON, DEAD_MIN, DEAD_EXACT, MIN_OFF, RUN_OFF, RESET_OFF, SV_PERIOD, SV_PLACE, ONE_PULSE, GLITCH_CLK, MODEL, NPROP };
static const char *NAME[NPROP] = {"both_on", "dead_min", "dead_exact", "min_off", "run_off", "reset_off", "sv_period",
                                  "sv_place", "one_pulse", "glitch_clk", "model"};
static long checks[NPROP], fails[NPROP];

static int H, W, DEAD, SEED;
static long n = -1;                       // the last rising edge done
static Vpwm3 t;
static uint64_t rs;
static uint32_t rnd() { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (uint32_t)(rs >> 16); }

struct Out { int h[3], l[3], sample, valley; };
static Out cur, prev;
static int in_rst, in_run, in_c[3];       // in[n]
static int pin_rst = 1, pin_run = 0;      // in[n-1]
static std::vector<uint8_t> hist;         // out[n], bits 0-2 high side, 3-5 low side

static Out read() {
    Out o;
    for (int i = 0; i < 3; i++) { o.h[i] = (t.inh >> i) & 1; o.l[i] = (t.inl >> i) & 1; }
    o.sample = t.sample; o.valley = t.valley;
    return o;
}
static bool same(const Out &a, const Out &b) {
    for (int i = 0; i < 3; i++) if (a.h[i] != b.h[i] || a.l[i] != b.l[i]) return false;
    return a.sample == b.sample && a.valley == b.valley;
}
static void check(int p, bool ok, const char *fmt, ...) {
    checks[p]++;
    if (ok) return;
    if (fails[p]++ < 3) {
        printf("F %s seed=%d clock=%ld rst=%d run=%d cmp=%d,%d,%d inh=%d%d%d inl=%d%d%d sample=%d valley=%d : ", NAME[p], SEED,
               n, in_rst, in_run, in_c[0], in_c[1], in_c[2], cur.h[0], cur.h[1], cur.h[2], cur.l[0], cur.l[1], cur.l[2],
               cur.sample, cur.valley);
        va_list ap; va_start(ap, fmt); vprintf(fmt, ap); va_end(ap);
        printf("\n");
    }
}

// ---- what the checks remember -------------------------------------------------------------------------------
static const long NEVER = -1000000000L;
static long last_on[3][2] = {{NEVER, NEVER}, {NEVER, NEVER}, {NEVER, NEVER}};   // [leg][0 high, 1 low]: last clock it was on
static long last_dirty = 0;               // the last clock with run_in = 0 or rst_in = 1
static long lastV = 0, lastS = NEVER;     // the last valley (a reset counts as one) and sample
static long winS[2] = {NEVER, NEVER}, winV[2] = {NEVER, NEVER};   // starts of the present and the previous window
static int rises_h[3], rises_l[3];

// ---- a second description of the module, written from the comments' wording, not from the RTL's structure ----
// position p runs 0 .. 2*HALF-1; the counter is p going up and 2*HALF-p coming down
static int m_p = 0, m_cnt = 0, m_lat[3], m_wh[3], m_wl[3], m_h[3], m_l[3], m_s = 0, m_v = 0;
static long m_reload[3] = {NEVER, NEVER, NEVER};   // the clock at which a leg's dead time last began
static void model() {
    int cnt_prev = m_cnt, wh_prev[3], wl_prev[3], lat_prev[3];
    for (int i = 0; i < 3; i++) { wh_prev[i] = m_wh[i]; wl_prev[i] = m_wl[i]; lat_prev[i] = m_lat[i]; }
    for (int i = 0; i < 3; i++) {
        m_wh[i] = in_run && (cnt_prev < lat_prev[i]);
        m_wl[i] = in_run && !(cnt_prev < lat_prev[i]);
        if (in_rst) { m_h[i] = m_l[i] = 0; m_reload[i] = n; }
        else if (m_h[i] && !wh_prev[i]) { m_h[i] = 0; m_reload[i] = n; }
        else if (m_l[i] && !wl_prev[i]) { m_l[i] = 0; m_reload[i] = n; }
        else if (n - 1 - m_reload[i] < DEAD) { }
        else if (wh_prev[i] && !m_l[i]) m_h[i] = 1;
        else if (wl_prev[i] && !m_h[i]) m_l[i] = 1;
    }
    if (in_rst) { m_p = 0; m_s = m_v = 0; for (int i = 0; i < 3; i++) m_lat[i] = 0; }
    else {
        m_p = (m_p + 1) % (2 * H);
        m_s = (m_p == H); m_v = (m_p == 0);
        if (m_v) for (int i = 0; i < 3; i++) m_lat[i] = in_c[i];
    }
    m_cnt = (m_p <= H) ? m_p : 2 * H - m_p;
}

static void step(int rst, int run, const int c[3]) {
    // the falling half of the clock, then the inputs change: neither may move an output
    if (n >= 0) {
        t.clk = 0; t.eval();
        Out o = read();
        check(GLITCH_CLK, same(o, cur), "an output changed at the falling clock edge");
        t.rst = rst; t.run = run; t.cmp_a = c[0]; t.cmp_b = c[1]; t.cmp_c = c[2]; t.eval();
        o = read();
        check(GLITCH_CLK, same(o, cur), "an output followed an input without a clock");
    } else {
        t.clk = 0; t.rst = rst; t.run = run; t.cmp_a = c[0]; t.cmp_b = c[1]; t.cmp_c = c[2]; t.eval();
    }
    pin_rst = in_rst; pin_run = in_run;
    in_rst = rst; in_run = run; for (int i = 0; i < 3; i++) in_c[i] = c[i];
    t.clk = 1; t.eval(); n++;
    prev = cur; cur = read();
    uint8_t b = 0;
    for (int i = 0; i < 3; i++) b |= (cur.h[i] << i) | (cur.l[i] << (3 + i));
    hist.push_back(b);
    model();
    if (n == 0) { last_dirty = 0; lastV = 0; return; }      // the first clock is a reset; nothing to compare with yet

    // model: all eight outputs, every clock
    bool eq = cur.sample == m_s && cur.valley == m_v;
    for (int i = 0; i < 3; i++) eq = eq && cur.h[i] == m_h[i] && cur.l[i] == m_l[i];
    check(MODEL, eq, "second description says inh=%d%d%d inl=%d%d%d sample=%d valley=%d", m_h[0], m_h[1], m_h[2], m_l[0],
          m_l[1], m_l[2], m_s, m_v);

    if (in_rst || !in_run) last_dirty = n;
    bool any = false;
    for (int i = 0; i < 3; i++) any = any || cur.h[i] || cur.l[i];
    if (in_rst) check(RESET_OFF, !any && !cur.sample && !cur.valley, "an output is on in reset");
    if (!pin_run) check(RUN_OFF, !any, "run was 0 at the clock before, and a switch is still on");

    for (int i = 0; i < 3; i++) {
        check(BOTH_ON, !(cur.h[i] && cur.l[i]), "leg %d: high and low on together", i);
        for (int s = 0; s < 2; s++) {
            int now = s ? cur.l[i] : cur.h[i], was = s ? prev.l[i] : prev.h[i];
            if (now && !was) {
                long other = n - 1 - last_on[i][1 - s], self = n - 1 - last_on[i][s];
                check(DEAD_MIN, other >= DEAD, "leg %d %s on after only %ld clocks with both off, DEAD = %d", i,
                      s ? "low" : "high", other, DEAD);
                check(MIN_OFF, self >= DEAD + 1, "leg %d %s back on after %ld clocks off, less than DEAD + 1 = %d", i,
                      s ? "low" : "high", self, DEAD + 1);
                // run steady since before the other side went off: the gap is DEAD + 1 exactly
                if (last_on[i][1 - s] > last_on[i][s] && last_dirty + 2 < last_on[i][1 - s])
                    check(DEAD_EXACT, other == DEAD + 1, "leg %d %s on after %ld clocks with both off, not DEAD + 1 = %d", i,
                          s ? "low" : "high", other, DEAD + 1);
                if (s) rises_l[i]++; else rises_h[i]++;
            }
            if (now) last_on[i][s] = n;
        }
    }

    // sample and valley: a reset counts as a valley. sample exactly HALF after a valley, valley 2 x HALF after
    if (in_rst) { lastV = n; lastS = NEVER; }
    else {
        bool expS = (n - lastV == H), expV = (n - lastV == 2 * H);
        check(SV_PLACE, cur.sample == (int)expS, "sample %s, %ld clocks after the last valley (HALF = %d)",
              cur.sample ? "seen" : "missing", n - lastV, H);
        check(SV_PERIOD, cur.valley == (int)expV, "valley %s, %ld clocks after the last one (2 x HALF = %d)",
              cur.valley ? "seen" : "missing", n - lastV, 2 * H);
        if (cur.sample) lastS = n;
        if (cur.valley) lastV = n;
    }
    // at most one on-pulse a period: high side counted sample to sample, low side valley to valley,
    // when run was 1 and reset 0 for that window and the one before
    if (cur.sample) {
        for (int i = 0; i < 3; i++) {
            if (winS[1] != NEVER && last_dirty < winS[1])
                check(ONE_PULSE, rises_h[i] <= 1, "leg %d high switched on %d times between two samples", i, rises_h[i]);
            rises_h[i] = 0;
        }
        winS[1] = winS[0]; winS[0] = n;
    }
    if (cur.valley) {
        for (int i = 0; i < 3; i++) {
            if (winV[1] != NEVER && last_dirty < winV[1])
                check(ONE_PULSE, rises_l[i] <= 1, "leg %d low switched on %d times between two valleys", i, rises_l[i]);
            rises_l[i] = 0;
        }
        winV[1] = winV[0]; winV[0] = n;
    }
}

// a compare value, weighted to the awkward ones: 0, just above 0, around HALF, above HALF
static int pick() {
    int top = (1 << W) - 1;
    switch (rnd() % 8) {
        case 0: return 0;
        case 1: return rnd() % (DEAD + 6);
        case 2: return H - rnd() % (DEAD + 6);
        case 3: return H;
        case 4: return H + 1 + rnd() % (top - H);
        case 5: return top;
        default: return rnd() % (H + 1);
    }
}

// Hold the compare values x for four valleys, v1 to v4, with run = 1. v1 takes them in. If g, the inputs carry
// other values at EVERY clock except the one a valley takes them at, so only that clock's value can matter.
// Measured: on-clocks of high and low in [v2, v3); the high on-pulses in [v3 - HALF, v3 + HALF), how many (nh) and
// the first one's first on clock and first off clock counted from v3 (rh, fh); the low on-pulses in [v2, v3), how
// many (nl) and the first one's edges counted from the sample between, v2 + HALF (rl, fl).
static void hold(const int x[3], bool g) {
    long v[4], start = n;
    int k = 0;
    while (k < 4) {
        int c[3];
        for (int i = 0; i < 3; i++) c[i] = (!g || n + 1 == lastV + 2 * H) ? x[i] : pick();
        step(0, 1, c);
        if (cur.valley) v[k++] = n;
        if (n - start > 12L * H) { check(SV_PERIOD, false, "no four valleys in 12 x HALF clocks"); return; }
    }
    for (int i = 0; i < 3; i++) {
        long on[2] = {0, 0}, cnt[2] = {0, 0}, r[2] = {0, 0}, f[2] = {0, 0};
        for (int s = 0; s < 2; s++) {
            int bit = s ? 3 + i : i;
            for (long m = v[1]; m < v[2]; m++) on[s] += (hist[m] >> bit) & 1;
            long a = s ? v[1] : v[2] - H, b = s ? v[2] : v[2] + H, ref = s ? v[1] + H : v[2];
            bool in = false;
            for (long m = a; m <= b; m++) {
                int o = (m < b) ? (hist[m] >> bit) & 1 : 0;
                if (o && !in) { if (cnt[s]++ == 0) r[s] = m - ref; in = true; }
                if (!o && in) { if (cnt[s] == 1) f[s] = m - ref; in = false; }
            }
        }
        printf("M %d %d %d %ld %ld %ld %ld %ld %ld %ld %ld\n", g ? 1 : 0, i, x[i], on[0], on[1], cnt[0], r[0], f[0], cnt[1],
               r[1], f[1]);
    }
}

int main(int argc, char **argv) {
    if (argc < 6) return 2;
    H = atoi(argv[1]); W = atoi(argv[2]); DEAD = atoi(argv[3]); SEED = atoi(argv[4]);
    long nrandom = atol(argv[5]);
    rs = 0x9E3779B97F4A7C15ULL * (uint64_t)(SEED + 1);
    for (int i = 0; i < 8; i++) rnd();
    int top = (1 << W) - 1, z[3] = {0, 0, 0};
    for (int i = 0; i < 3; i++) step(1, 0, z);

    // 1. the steady sweep: every awkward value (every value at all, if there are few), on each leg, clean and
    //    with other values on the inputs between the clocks that count
    std::vector<int> list;
    if (top <= 300) for (int c = 0; c <= top; c++) list.push_back(c);
    else {
        for (int c = 0; c <= DEAD + 6; c++) list.push_back(c);
        for (int c = H - DEAD - 6; c <= H + 2; c++) list.push_back(c);
        list.push_back(H / 2); list.push_back(top);
        for (int k = 0; k < 20; k++) list.push_back(rnd() % (top + 1));
    }
    int L = list.size();
    for (int g = 0; g < 2; g++)
        for (int k = 0; k < L; k++) {
            int x[3] = {list[k], list[(k + L / 3) % L], list[(k + 2 * L / 3 + 1) % L]};
            hold(x, g);
        }

    // 2. random: compare values changing at any clock, run dropping for a clock, for a while, or chattering,
    //    and a reset now and then
    long end = n + nrandom;
    int c[3] = {pick(), pick(), pick()}, run_low = 0, chatter = 0, rst_left = 0;
    while (n < end) {
        long len = 1 + rnd() % (3 * H);
        int every = 0;
        switch (rnd() % 4) { case 0: every = 0; break; case 1: every = 1; break; case 2: every = 50; break; default: every = 2 * H; }
        for (long k = 0; k < len && n < end; k++) {
            if (every && rnd() % every == 0) { int i = rnd() % 4; if (i == 3) { c[0] = pick(); c[1] = pick(); c[2] = pick(); } else c[i] = pick(); }
            if (run_low == 0 && rnd() % (3 * H) == 0) {
                switch (rnd() % 5) { case 0: run_low = 1; break; case 1: run_low = 2; break; case 2: run_low = 3; break;
                                     case 3: run_low = 1 + rnd() % 40; break; default: run_low = 1 + rnd() % (3 * H); }
            }
            if (chatter == 0 && rnd() % (10 * H) == 0) chatter = 1 + rnd() % 60;
            if (rst_left == 0 && rnd() % (15 * H) == 0) rst_left = 1 + rnd() % 3;
            int run = 1;
            if (run_low) { run = 0; run_low--; }
            if (chatter) { run = rnd() & 1; chatter--; }
            int rst = 0;
            if (rst_left) { rst = 1; rst_left--; }
            step(rst, run, c);
        }
    }
    for (int p = 0; p < NPROP; p++) printf("C %s %ld %ld\n", NAME[p], checks[p], fails[p]);
    return 0;
}
