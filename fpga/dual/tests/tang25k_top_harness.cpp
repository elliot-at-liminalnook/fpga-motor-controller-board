#include "driver_spi.hpp"
#include "diagnostic_spi.hpp"
// The main loop of test_tang25k_top.py: tang25k_top.v with the REAL dual_top.v under it, a stand-in PLL whose two
// outputs this file writes (tang25k_top_plla.v), and stand-ins for what the board answers with:
//   the converters   every reading is code 0x800, "zero current" (the first bit of each 12-bit frame is 1, the rest 0)
//   the CAN bus      frames made by fpga/can/canfd_ref.py are played into can_rx, one level per clk36 clock, and the
//                    design's own can_tx is wired back (low wins), so it acknowledges them
//   NFAULT high (no fault), TRIP low, the encoder still.
// Time is counted in femtoseconds (1e-15 s) in whole numbers, so two clocks that are not multiples of one another
// (50 MHz and 36 MHz) can both be exact enough: clk50 changes every 10 ns, clk36 every 13.888889 ns when it is right.
// After EVERY change of clk50, clk36, LOCK or an input the design is worked out again and the checks below look at
// the pins. What each check is, and where its expected numbers come from, is in test_tang25k_top.py.
//
// use: harness <seed> <frames file>      prints lines for test_tang25k_top.py to read; always exits 0 unless it broke
#include "Vtang25k_top_tb.h"
#include "Vtang25k_top_tb___024root.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <cstdarg>
#include <deque>
#include <fstream>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <vector>

typedef long long i64;
static const i64 NS = 1000000, US = 1000 * NS, MS = 1000 * US, NEVER = (i64)1 << 62;
static const i64 H50 = 10 * NS;              // half a period of 50 MHz
static const i64 H36 = 13888889;             // half a period of 36 MHz, to the femtosecond
static const i64 NEED = 524287 * 2 * H50;    // 2^19 rising edges of clk50 span at least 524,287 periods: 10,485,740 ns
static const i64 PERIOD = 50 * US;           // one PWM period: 1,800 clocks of 36 MHz

#define TOPSIG(x) top->rootp->tang25k_top_tb__DOT__top__DOT__##x
#define CHSIG(n, x) ((n) ? TOPSIG(dual__DOT__ch__BRA__1__KET____DOT__##x) : TOPSIG(dual__DOT__ch__BRA__0__KET____DOT__##x))

static Vtang25k_top_tb *top;
static std::mt19937_64 rng;
static i64 uni(i64 lo, i64 hi) { return lo + (i64)(rng() % (unsigned long long)(hi - lo + 1)); }
static i64 logu(i64 lo, i64 hi) {            // spread evenly over the SIZES 1 fs, 10 fs, ... not over the range
    double a = std::log((double)lo), b = std::log((double)hi);
    double x = a + (b - a) * (double)(rng() >> 11) / 9007199254740992.0;
    i64 v = (i64)std::exp(x);
    return v < lo ? lo : v > hi ? hi : v;
}

// ---------------------------------------------------------------- the checks' book-keeping
enum { P0, P1, P2, P3, P4, RIG, NPROP };
static const char *PNAME[NPROP] = {"P0", "P1", "P2", "P3", "P4", "RIG"};
static long fails[NPROP];
static std::string first[NPROP];
static long seed;
static i64 t = 0, cyc = 0;                   // now; rising edges of clk36 so far
static const char *phase = "start";
static std::string pins();
static void fail(int p, const char *fmt, ...) {
    char buf[600];
    va_list ap; va_start(ap, fmt); vsnprintf(buf, sizeof buf, fmt, ap); va_end(ap);
    if (!fails[p]++) {
        char where[400];
        snprintf(where, sizeof where, "seed %ld, %.6f ms, clk36 edge %lld, phase \"%s\": ", seed, t / (double)MS, cyc, phase);
        first[p] = std::string(where) + buf + " [" + pins() + "]";
    }
}
static std::map<std::string, double> stat;

// ---------------------------------------------------------------- the stand-in PLL and the event loop
enum { STOPPED, NOMINAL, FIXED, WILD };
static int  mode = STOPPED;
static i64  m_lo = H36, m_hi = H36;          // FIXED: m_lo; WILD: each half period anywhere from m_lo to m_hi
static i64  next50, next36 = NEVER, next_noise = NEVER;
static bool lock = false, noise = false;
static i64  t_rise = 0, t_fall = 0;          // when LOCK last rose, and last fell
struct Act { int kind; int v; i64 a, b; };   // kind 0: LOCK = v; 1: clock mode v (a, b); 2: input noise on/off
static std::multimap<i64, Act> sched;
static void at(i64 when, int kind, int v, i64 a = 0, i64 b = 0) { sched.insert({when, Act{kind, v, a, b}}); }
static i64 half36() { return mode == NOMINAL ? H36 : mode == FIXED ? m_lo : uni(m_lo, m_hi); }

enum { E_LOCK_FALL, E_LOCK_RISE, E_MODE, E_NOISE, E_POS36, E_NEG36, E_50 };

// the pins, packed: 21 lines that must be low until "go", then the five that must be undriven
static unsigned lows() {
    return top->inh | top->inl << 6 | top->fpga_en << 12 | top->trip_reset << 14 | top->wdt_kick << 16 | top->adc_sclk << 17 | top->adc_mosi << 19;
}
static unsigned drv() { return top->cs_drv_n_driven | top->adc_cs_n_driven << 2 | top->can_tx_driven << 4; }
static unsigned tri() { return top->cs_drv_n | top->adc_cs_n << 2 | top->can_tx << 4; }
static std::string pins() {
    char b[300];
    snprintf(b, sizeof b, "LOCK %d go %d ok %d rst %d | inh %02x inl %02x fpga_en %x trip_reset %x wdt_kick %d adc_sclk %x adc_mosi %x | driven: cs_drv_n %x adc_cs_n %x can_tx %d | state %d %d run_req %d %d",
             (int)lock, (int)TOPSIG(go), (int)TOPSIG(ok), (int)TOPSIG(dual__DOT__rst), top->inh, top->inl, top->fpga_en, top->trip_reset, top->wdt_kick, top->adc_sclk, top->adc_mosi,
             top->cs_drv_n_driven, top->adc_cs_n_driven, top->can_tx_driven,
             (int)CHSIG(0, core__DOT__safe__DOT__state), (int)CHSIG(1, core__DOT__safe__DOT__state), (int)CHSIG(0, regs__DOT__run_req), (int)CHSIG(1, regs__DOT__run_req));
    return b;
}

// ---------------------------------------------------------------- the board's stand-ins
static void converters() {
    if (noise) return;
    static DriverSpi drv[2];
    static DiagnosticSpi adc[2];
    top->adc_miso_a=0; top->adc_miso_b=0; top->trip=0;
    for (int n=0;n<2;n++) {
        int k=1<<n;
        bool cs=!(top->cs_drv_n_driven & k) || (top->cs_drv_n & k);
        bool sel=!(top->adc_cs_n_driven & k) || (top->adc_cs_n & k);
        adc[n].tick(sel,top->adc_sclk & k,top->adc_mosi & k,top->trip_reset & k);
        top->adc_miso_a|=drv[n].tick(top->fpga_en & k,cs,top->adc_sclk & k,
                                     top->adc_mosi & k,sel,adc[n].a)<<n;
        top->adc_miso_b|=adc[n].b<<n;
        top->trip|=adc[n].trip<<n;
    }
}
struct Frame { int ch, addr, value; std::string bits; };
static std::vector<Frame> setup_f, hb_f, run_f, clear_f;
static std::deque<const std::string *> queue;
static const std::string *playing = nullptr;
static size_t play_at = 0;
static long gap = 0, since_hb = 0, frames_played = 0;
static bool hb_auto = false;
static void tester() {                        // at each falling edge of clk36: the level the bus has for the next rising edge
    bool level = true;
    if (playing) { level = (*playing)[play_at++] == '1'; if (play_at == playing->size()) { playing = nullptr; gap = 500; frames_played++; } }
    else if (gap > 0) gap--;
    else if (!queue.empty()) { playing = queue.front(); queue.pop_front(); play_at = 0; }
    since_hb++;
    if (hb_auto && queue.empty() && since_hb >= 20000) { queue.push_back(&hb_f[0].bits); queue.push_back(&hb_f[1].bits); since_hb = 0; }
    bool tx = !top->can_tx_driven || top->can_tx;                                       // undriven reads as high (the isolator)
    top->can_rx = level && tx;
}
static void bus_quiet() { queue.clear(); playing = nullptr; gap = 500; hb_auto = false; }
static void benign() { top->sys_ok = 1; top->nfault = 3; top->trip = 0; top->enc_a = 0; top->enc_b = 0; top->enc_z = 0; top->can_rx = 1; }
static void random_inputs() {
    unsigned long long r = rng();
    top->nfault = r & 3; top->trip = (r >> 2) & 3; top->enc_a = (r >> 4) & 3; top->enc_b = (r >> 6) & 3; top->enc_z = (r >> 8) & 3;
    top->can_rx = (r >> 10) & 1; top->adc_miso_a = (r >> 11) & 3; top->adc_miso_b = (r >> 13) & 3;
}

// ---------------------------------------------------------------- the monitor: runs after every change
static unsigned lows_was = 0, drv_was = 0, tri_was = 0;
static bool go_was = false, kick_watch = false, expect_reset_quiet = false, expect_off = false;
static i64  kick_fall_t = 0, go_rise_t = -1, last_kick_t = -1, max_kick_gap = 0;
static long looks_low = 0, looks = 0, off_edge_changes_ok = 0, kick_changes = 0, gate_rises = 0, go_rises = 0, trst_rises[2] = {0, 0};
static long cov_gate = 0, cov_en = 0, cov_trst = 0, cov_kick = 0, cov_run = 0, cov_cs = 0, falls = 0, narrow_falls = 0;
static bool kick_alive_watch = false, config_seen = false;
static i64 max_config_gap = 0;
static void monitor(int kind) {
    bool go = TOPSIG(go);
    unsigned lo = lows(), dr = drv(), tr = tri();
    looks++;
    // P0: "go" against LOCK's own history
    if (go && !lock) fail(P0, "go is high while LOCK is low");
    else if (go && t - t_rise < NEED) fail(P0, "go is high after only %.6f ms of unbroken LOCK (2^19 clocks of 50 MHz need 10.485740 ms)", (t - t_rise) / (double)MS);
    if (go && !go_was) { go_rises++; go_rise_t = t; if (kind != E_POS36) fail(P2, "go rose at a moment that is not a rising edge of clk36"); }
    // P1: nothing high, nothing driven, while "go" is low
    if (!go) {
        looks_low++;
        if (lo & 0x1FFFF) fail(P1, "a gate command, enable, trip reset or watchdog kick is high while go is low");
        else if (lo) fail(P1, "adc_sclk or adc_mosi is high while go is low");
        if (dr) fail(P1, "a pin that must be undriven until go is driven while go is low");
    } else if (dr != 31) fail(P1, "after go, one of cs_drv_n, adc_cs_n, can_tx is not driven");
    // P2: a pin may change only at a rising edge of clk36; the one exception is everything going low and undriven as LOCK falls
    if ((lo != lows_was || dr != drv_was || tr != tri_was) && kind != E_POS36) {
        if (kind == E_LOCK_FALL && lo == 0 && dr == 0) off_edge_changes_ok++;
        else fail(P2, "a pin changed at a moment that is not a rising edge of clk36 (%s): the 21 lines %06x -> %06x, driven %02x -> %02x, levels %02x -> %02x",
                  kind == E_LOCK_FALL ? "LOCK fell" : kind == E_LOCK_RISE ? "LOCK rose" : kind == E_50 ? "an edge of clk50" : kind == E_NEG36 ? "the falling edge of clk36" : "an input changed",
                  lows_was, lo, drv_was, dr, tri_was, tr);
    }
    if (kick_alive_watch && go && ((~tr & dr) & 3)) config_seen = true;
    // P4: the watchdog kick after LOCK has fallen
    if (((lo ^ lows_was) >> 16) & 1) {
        kick_changes++;
        if (kick_watch && t > kick_fall_t + PERIOD) fail(P4, "wdt_kick changed %.3f us after LOCK fell (one PWM period is 50 us)", (t - kick_fall_t) / (double)US);
        if (kick_alive_watch && last_kick_t >= 0) {
            i64& longest = config_seen ? max_config_gap : max_kick_gap;
            if (t - last_kick_t > longest) longest = t - last_kick_t;
        }
        config_seen = false;
        last_kick_t = t;
    }
    if (go && lock && t - t_rise >= NEED) kick_watch = false;
    // P3: what the scenario says must hold now
    if (expect_reset_quiet && lo) fail(P3, "an output is high during the 256 clocks of reset after go");
    if (expect_off && (lo & 0x3FFF)) fail(P3, "a gate command or enable is high though no run command has been sent since the restart");
    if ((lo & ~lows_was) & 0xFFF) gate_rises++;
    for (int n = 0; n < 2; n++) if (((lo & ~lows_was) >> (14 + n)) & 1) trst_rises[n]++;
    lows_was = lo; drv_was = dr; tri_was = tr; go_was = go;
}

static int step() {
    i64 ts = sched.empty() ? NEVER : sched.begin()->first, tn = noise ? next_noise : NEVER;
    int kind;
    if (ts <= next36 && ts <= next50 && ts <= tn) {
        Act a = sched.begin()->second; sched.erase(sched.begin()); t = ts;
        if (a.kind == 0) {
            if (a.v == (int)lock) return -1;
            kind = a.v ? E_LOCK_RISE : E_LOCK_FALL;
            if (!a.v) {                                   // what was on the pins at the moment LOCK fell: is the test looking at anything?
                falls++; t_fall = t;
                if (lows_was & 0xFFF) cov_gate++;
                if (lows_was & 0x3000) cov_en++;
                if (lows_was & 0xC000) cov_trst++;
                if (lows_was & 0x10000) cov_kick++;
                if ((tri_was & 0xC) != 0xC && drv_was) cov_cs++;
                if (go_was && (CHSIG(0, core__DOT__safe__DOT__state) == 1 || CHSIG(1, core__DOT__safe__DOT__state) == 1)) cov_run++;
                if (!kick_watch && go_was) { kick_watch = true; kick_fall_t = t; }
            } else t_rise = t;
            lock = a.v; TOPSIG(pll__DOT__lock_r) = lock;
        } else if (a.kind == 1) {
            kind = E_MODE; mode = a.v; m_lo = a.a; m_hi = a.b;
            next36 = mode == STOPPED ? NEVER : t + half36();
        } else {
            kind = E_NOISE; noise = a.v;
            if (noise) { next_noise = t + logu(NS, 10 * US); random_inputs(); } else { next_noise = NEVER; benign(); }
        }
    } else if (tn <= next36 && tn <= next50) {
        t = tn; kind = E_NOISE; random_inputs(); next_noise = t + logu(NS, 10 * US);
    } else if (next36 <= next50) {
        t = next36; next36 = t + half36();
        bool level = !TOPSIG(pll__DOT__clk_r);
        kind = level ? E_POS36 : E_NEG36;
        if (level) cyc++; else if (!noise) tester();
        TOPSIG(pll__DOT__clk_r) = level;
    } else {
        t = next50; next50 = t + H50; kind = E_50; top->clk50 = !top->clk50;
    }
    top->eval();
    monitor(kind);
    converters();
    return kind;
}

// ---------------------------------------------------------------- the scenario
static bool aborted = false;
template <class F> static bool until(F done, i64 limit, const char *what) {
    i64 end = t + limit;
    while (!done()) { if (t > end) { fail(RIG, "gave up waiting for: %s", what); aborted = true; return false; } step(); }
    return true;
}
static void clocks(long n) { long seen = 0; while (seen < n) if (step() == E_POS36) seen++; }

// LOCK comes and goes a few times, then comes for good at the time returned. w_max: the longest false "locked".
static i64 flicker(i64 from, int most) {
    i64 at_t = from;
    int n = (int)uni(0, most);
    for (int i = 0; i < n; i++) {
        i64 high = (rng() % 10 < 7) ? logu(1, 100 * US) : uni(100 * US, 10400 * US);      // never as long as 2^19 clocks
        at(at_t, 0, 1); at_t += high; at(at_t, 0, 0); at_t += logu(1, 200 * US);
    }
    at(at_t, 0, 1);
    return at_t;
}
static void wrong_clock(i64 when) {           // the clock before lock: stopped, steady at a wrong frequency, or every half period different
    int k = (int)uni(0, 3);
    if (k == 0) at(when, 1, STOPPED);
    else if (k == 1) at(when, 1, FIXED, uni(8928571, 100 * NS));                          // 56 MHz (1400 / 25, tang25k_top.v section 5) down to 5 MHz
    else if (k == 2) at(when, 1, FIXED, uni(2 * NS, 8928571));                            // faster still: 56 to 250 MHz
    else at(when, 1, WILD, 2 * NS, uni(20 * NS, 200 * NS));
    stat["clock_kind_" + std::to_string(k)] += 1;
}

static int REG_RESET(int addr) { return addr == 18 ? 7 : addr == 32 ? 11916 : 0; }      // can_regs2.v, the "if (rst)" line
static int reg_now(int n, int addr) {
    switch (addr) {
        case 0: return CHSIG(n, regs__DOT__run_req);
        case 1: return (unsigned short)CHSIG(n, regs__DOT__iq_cmd);  case 2: return (unsigned short)CHSIG(n, regs__DOT__id_cmd);
        case 3: return (unsigned short)CHSIG(n, regs__DOT__kp);      case 4: return (unsigned short)CHSIG(n, regs__DOT__ki);
        case 6: return (unsigned short)CHSIG(n, regs__DOT__aux);     case 7: return (unsigned short)CHSIG(n, regs__DOT__target);
        case 12: return (unsigned short)CHSIG(n, regs__DOT__g1);     case 13: return (unsigned short)CHSIG(n, regs__DOT__g2);
        case 17: return (unsigned short)CHSIG(n, regs__DOT__i_test); case 18: return CHSIG(n, regs__DOT__pairs);
        case 19: return CHSIG(n, regs__DOT__offset);                 case 20: return CHSIG(n, regs__DOT__dir);
        case 29: return (unsigned short)CHSIG(n, regs__DOT__kff);    case 30: return (unsigned short)CHSIG(n, regs__DOT__batt_max);
        case 38: return (unsigned short)CHSIG(n, regs__DOT__speed_max);
        case 31: return (unsigned short)CHSIG(n, regs__DOT__regen_max); default: return (unsigned short)CHSIG(n, regs__DOT__i_max);
    }
}
static const int ADDRS[] = {0, 1, 2, 3, 4, 6, 7, 12, 13, 17, 18, 19, 20, 29, 30, 31, 32, 38};
static void registers_are_reset(const char *when, bool heartbeats_sent = false) {
    for (int n = 0; n < 2; n++) {
        for (int a : ADDRS) if (reg_now(n, a) != REG_RESET(a))
            fail(P3, "%s: channel %d register %d is %d, its reset value is %d", when, n + 1, a, reg_now(n, a), REG_RESET(a));
        if (CHSIG(n, core__DOT__safe__DOT__state) != 0) fail(P3, "%s: channel %d is not OFF (state %d)", when, n + 1, (int)CHSIG(n, core__DOT__safe__DOT__state));
        if (!heartbeats_sent && CHSIG(n, core__DOT__safe__DOT__seen)) fail(P3, "%s: channel %d still counts a heartbeat from before", when, n + 1);
        if (CHSIG(n, core__DOT__tripped)) fail(P3, "%s: channel %d still holds a trip from before", when, n + 1);
    }
}

// Called at the look where "go" has just risen. Returns false if LOCK was taken away in the middle (on purpose).
static long fresh_checks = 0;
static void fresh(bool pulse_too) {
    fresh_checks++;
    for (int n = 0; n < 2; n++) trst_rises[n] = 0;
    expect_off = true;
    if (!TOPSIG(dual__DOT__rst) || TOPSIG(dual__DOT__por) != 0)
        fail(P3, "at go, dual_top.v is not at the start of its reset (rst %d, its counter %d)", (int)TOPSIG(dual__DOT__rst), (int)TOPSIG(dual__DOT__por));
    expect_reset_quiet = true;
    long n = 0;
    while (TOPSIG(dual__DOT__rst) && n < 1000) { if (step() == E_POS36) n++; }
    expect_reset_quiet = false;
    if (n != 256) fail(P3, "the reset after go lasted %ld clocks of clk36; by hand 256", n);
    stat["reset_clocks"] = n;
    registers_are_reset("as the reset after go ends");
    if (!pulse_too) return;
    // No unconditional clearing on reset. The first pulse follows a
    // stationary interval and the second follows an observed test trip.
    long high[2]={0,0};
    for (int c=0;c<540*1800;c++) {
        while (step()!=E_POS36) {}
        for(int k=0;k<2;k++) {
            high[k]+=(top->trip_reset>>k)&1;
            if(c<60*1800 && (top->trip_reset & (1<<k)))
                fail(P3,"premature latch clear on channel %d",k+1);
        }
        if(((CHSIG(0,regs__DOT__proof_word)>>9)&7)==5 && ((CHSIG(1,regs__DOT__proof_word)>>9)&7)==5)break;
    }
    for(int k=0;k<2;k++) if(high[k]!=16 || trst_rises[k]!=2 || ((CHSIG(k,regs__DOT__proof_word)>>9)&7)!=5)
        fail(P3,"channel %d startup used %ld clocks in %ld pulses, result 0x%x",k+1,high[k],trst_rises[k],CHSIG(k,regs__DOT__proof_word));
    stat["trip_reset_clocks"]=high[0];
}
static void quiet_window(long periods, bool heartbeats) {       // no run command: nothing may start (expect_off does the looking)
    hb_auto = heartbeats; since_hb = 20000;
    clocks(periods * 1800);
    registers_are_reset(heartbeats ? "after heartbeats only" : "after a wait with nothing sent", heartbeats);
    if (heartbeats) for (int n = 0; n < 2; n++) if (!CHSIG(n, core__DOT__safe__DOT__seen)) fail(RIG, "channel %d did not take the heartbeats sent after the restart", n + 1);
    for (int k = 0; k < 2; k++) if (trst_rises[k] != 2) fail(P3, "channel %d's trip_reset pulsed %ld times since go with no clear-faults command; expected two startup pulses", k + 1, trst_rises[k]);
}

// Write every register, start the channels in "which" (bit 0 = motor 1), and wait until they are in RUN.
static bool start_running(int which) {
    top->sys_ok = 1; clocks(2100); top->sys_ok = 0; clocks(2100); top->sys_ok = 1; clocks(2100);
    phase = "writing the registers"; hb_auto = false;
    for (auto &f : setup_f) queue.push_back(&f.bits);
    if (!until([] { return queue.empty() && !playing && gap == 0; }, 20 * MS, "the register writes to go out")) return false;
    for (auto &f : setup_f) if (reg_now(f.ch, f.addr) != f.value)
        fail(RIG, "channel %d register %d reads %d after %d was written over CAN", f.ch + 1, f.addr, reg_now(f.ch, f.addr), f.value);
    for (auto &f : clear_f) queue.push_back(&f.bits);
    queue.push_back(&hb_f[0].bits); queue.push_back(&hb_f[1].bits); since_hb = 0; hb_auto = true;
    expect_off = false;
    for (int n = 0; n < 2; n++) if ((which >> n) & 1) queue.push_back(&run_f[n].bits);
    phase = "waiting for RUN";
    static int w; w = which;
    if (!until([] { for (int n = 0; n < 2; n++) if (((w >> n) & 1) && CHSIG(n, core__DOT__safe__DOT__state) != 1) return false; return true; }, 10 * MS, "RUN")) return false;
    for (int n = 0; n < 2; n++) if (!((which >> n) & 1) && CHSIG(n, core__DOT__safe__DOT__state) != 0) fail(RIG, "channel %d runs though only the other was asked to", n + 1);
    stat["reached_run"] += 1;
    return true;
}

// LOCK is lost at "when" and comes back. kind 0: the clock carries on; 1: it goes wrong; 2: it stops.
static void lose_and_relock(i64 when, int kind) {
    i64 low = (rng() % 4 == 0) ? logu(1, H50) : logu(1, MS);                              // one time in four shorter than half a clock of 50 MHz
    if (low < 2 * H50) narrow_falls++;
    at(when, 0, 0);
    at(when, 2, 1);
    i64 wrong_at = when + uni(0, low < US ? low : US);                                     // never after LOCK is back: the clock is right by then
    if (kind == 1) wrong_clock(wrong_at); else if (kind == 2) at(when, 1, STOPPED);
    i64 back = flicker(when + low, 2);
    i64 right_at = back - uni(0, 50 * US);
    if (kind != 0) at(right_at > wrong_at ? right_at : back, 1, NOMINAL);
    at(back, 2, 0);
    stat["loss_kind_" + std::to_string(kind)] += 1;
    phase = kind == 0 ? "LOCK lost, clk36 carries on" : kind == 1 ? "LOCK lost, clk36 goes wrong" : "LOCK lost, clk36 stops";
    until([when] { return t >= when; }, when - t + MS, "the moment LOCK is taken away");
    bus_quiet();
    static i64 b; b = back;
    until([] { return t >= b && sched.empty(); }, back - t + MS, "LOCK to come back");
    // by hand: go rises 2^19 clocks of clk50 and then two rising edges of clk36 after LOCK came back for good
    phase = "waiting for go after LOCK came back";
    if (!until([] { return (bool)TOPSIG(go); }, 12 * MS, "go after LOCK came back")) return;
    double took = (t - back) / (double)NS;
    if (took < 10485767.7 || took > 10485815.7) fail(P0, "go rose %.1f ns after LOCK came back for good; by hand 10,485,767.8 to 10,485,815.6 ns", took);
    if (stat.find("lock_to_go_min") == stat.end() || took < stat["lock_to_go_min"]) stat["lock_to_go_min"] = took;
    if (took > stat["lock_to_go_max"]) stat["lock_to_go_max"] = took;
}

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    seed = atol(argv[1]);
    rng.seed(seed * 7919 + 17);
    std::ifstream in(argv[2]);
    for (std::string line; std::getline(in, line);) {
        std::istringstream ls(line); std::string k; Frame f; ls >> k >> f.ch >> f.addr >> f.value >> f.bits;
        (k == "S" ? setup_f : k == "H" ? hb_f : k == "C" ? clear_f : run_f).push_back(f);
    }
    Verilated::commandArgs(argc, argv);
    top = new Vtang25k_top_tb;
    top->clk50 = 0; benign(); top->adc_miso_a = 0; top->adc_miso_b = 0;
    top->eval();
    lows_was = lows(); drv_was = drv(); tri_was = tri();
    next50 = uni(1, 2 * H50);

    // 1. POWER-UP: the clock wrong, the inputs anything, LOCK flickering, then LOCK for good.
    phase = "power-up, before lock";
    at(1, 2, 1);
    i64 wrong_at = uni(1, US);
    wrong_clock(wrong_at);
    i64 up = flicker(uni(US, 300 * US), 3);
    i64 right_at = up - uni(0, 50 * US);
    at(right_at > wrong_at ? right_at : up, 1, NOMINAL);                                  // the clock is right by the time LOCK stays
    at(up, 2, 0);
    static i64 b0; b0 = up;
    until([] { return t >= b0 && sched.empty(); }, up + MS, "LOCK at power-up");
    phase = "waiting for go at power-up";
    if (until([] { return (bool)TOPSIG(go); }, 12 * MS, "go at power-up")) {
        double took = (t - up) / (double)NS;
        if (took < 10485767.7 || took > 10485815.7) fail(P0, "go rose %.1f ns after LOCK came for good; by hand 10,485,767.8 to 10,485,815.6 ns", took);
        stat["lock_to_go_min"] = took; stat["lock_to_go_max"] = took;
        phase = "the reset after power-up";
        bool on_the_pulse = (seed % 3 == 0);
        fresh(!on_the_pulse);
        if (on_the_pulse) {
            // 2. LOCK LOST WHILE trip_reset IS HIGH (its first startup pulse), at any moment inside the pulse
            until([] { return top->trip_reset != 0; }, 8 * MS, "the trip_reset pulse");
            lose_and_relock(t + uni(1, 7 * 2 * H36), (int)uni(0, 2));
            if (!aborted) { phase = "the reset after the first loss"; fresh(true); }
        }
        if (!aborted) { phase = "nothing sent after the reset"; quiet_window(4, false); }
        // 3. RUN, THEN LOSE LOCK at any moment of any PWM period, three times, each a different way
        int kinds[3] = {(int)(seed % 3), (int)((seed + 1) % 3), (int)((seed + 2) % 3)};
        for (int round = 0; round < 3 && !aborted; round++) {
            int which = (int)uni(1, 3);
            if (!start_running(which)) break;
            phase = "running";
            long more = uni(0, 70) * 1800 + uni(0, 1799);                                 // 24 periods to wake, 40 to find zero: before, during or after
            long gates_before = gate_rises, kicks_before = kick_changes;
            kick_alive_watch = true; config_seen = false; last_kick_t = -1;
            clocks(more);
            kick_alive_watch = false;
            if (more > 30 * 1800 && gate_rises == gates_before) fail(RIG, "no gate command rose in %ld clocks of RUN", more);
            if (more > 4 * 1800 && kick_changes == kicks_before) fail(RIG, "the watchdog kick did not move in %ld clocks of RUN", more);
            if ((top->fpga_en & which) != (unsigned)which) fail(RIG, "fpga_en is %x with channels %x in RUN", top->fpga_en, which);
            lose_and_relock(t + uni(1, 2 * H36 * 3), kinds[round]);
            if (aborted) break;
            phase = "the reset after a loss in RUN";
            fresh(true);
            phase = "heartbeats only after the restart";
            quiet_window(round == 0 ? 60 : 30, true);                                     // 24 periods would wake the gate driver, were a run request left
        }
    }
    for (int p = 0; p < NPROP; p++) printf("PROP %s %ld %s\n", PNAME[p], fails[p], first[p].c_str());
    stat["looks"] = looks; stat["looks_go_low"] = looks_low; stat["falls"] = falls; stat["narrow_falls"] = narrow_falls;
    stat["cov_gate"] = cov_gate; stat["cov_en"] = cov_en; stat["cov_trip_reset"] = cov_trst; stat["cov_kick"] = cov_kick; stat["cov_run"] = cov_run; stat["cov_cs_low"] = cov_cs;
    stat["safe_at_fall"] = off_edge_changes_ok; stat["go_rises"] = go_rises; stat["fresh_checks"] = fresh_checks; stat["frames"] = frames_played;
    stat["config_gap_us"] = max_config_gap / (double)US;
    stat["kick_changes"] = kick_changes; stat["gate_rises"] = gate_rises; stat["max_kick_gap_us"] = max_kick_gap / (double)US;
    stat["sim_ms"] = t / (double)MS; stat["clk36_edges"] = cyc; stat["finished"] = aborted ? 0 : 1;
    for (auto &s : stat) printf("STAT %s %.3f\n", s.first.c_str(), s.second);
    top->final();
    return 0;
}
