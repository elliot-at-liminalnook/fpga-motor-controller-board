// identify.v alone, with a small stand-in for the motor and the current loop, for test_identify_audit.py.
// Each run is one scenario (first argument); it prints key=value lines, and the Python script judges them.
//
// THE STAND-IN (no reference; a design decision, kept as plain as will exercise the sequencer):
//   - one "tick" (PWM period) every CPT clocks. CPT = 64, not the board's 1800, so runs are quick; the dividers
//     (48 clocks) and the multiplier's GAIN steps still finish between two ticks.
//   - current along d. Plain voltage (open = 1): it heads for (|vd_set| - 300) x 2, with the sign of vd_set (300
//     units are lost in the bridge's pauses), with a time constant of 20 ticks. Under the loop (open = 0): it heads
//     for id_ref, with the same time constant. No noise unless a scenario adds some.
//   - the rotor has 7 pole pairs and no inertia: while identify steers the angle, the rotor follows it exactly.
//     When identify hands over (steer = 0), the rotor speeds up by 0.005 counts per tick per tick while iq_ref > 0.
//     vq = 1300 + 300 x speed (counts per tick). The sensor has 8192 counts and starts at count 1000.
// So a clean run must end done, with 7 pole pairs, and every number of ticks below is of this stand-in, not a motor.
#include "Videntify.h"
#include "Videntify___024root.h"
#include "verilated.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

static const int CPT = 64;
static const int RAMP2 = 2, SET2 = 3, STEP = 4, ROT1 = 11;

struct Bench {
    Videntify *top;
    double i = 0, cum_e = 0, spin = 0, vel = 0;
    uint16_t last_angle = 0;
    long t = 0;                        // ticks since reset
    bool phase_open = false;           // the bridge's voltage reaches no winding
    bool wobble = false;               // the current swings +-40 counts, 64 ticks each way
    bool flicker = false;              // the sensor reads one count more every other 32 ticks
    bool creep = false;                // the rotor creeps one count every 32 ticks
    double i_peak = 0;                 // the largest current, from start
    int ref_peak = -100000;            // the largest id_ref or iq_ref, from start
    int vd_max = -100000, vd_min = 100000;
    Bench() {
        top = new Videntify;
        top->clk = 0; top->rst = 1; top->tick = 0; top->start = 0; top->enabled = 1; top->i_test = 2000;
#ifdef HAS_IMAX
        top->i_max = 13902;
#endif
        top->id = 0; top->vq = 0; top->position = 1000; top->count = 1000; top->speed = 0;
        for (int k = 0; k < 8; k++) clock(false);
        top->rst = 0;
    }
    int st() { return top->rootp->identify__DOT__st; }
    int waiting() { return top->rootp->identify__DOT__waiting; }
    int vb() { return (int16_t)top->rootp->identify__DOT__vb; }
    void clock(bool tick) {
        top->tick = tick; top->clk = 1; top->eval(); top->clk = 0; top->eval(); top->tick = 0;
    }
    void set_imax(int v) {
#ifdef HAS_IMAX
        top->i_max = v;
#else
        (void)v;
#endif
    }
    void start() { top->start = 1; clock(false); top->start = 0; clock(false); }
    // one PWM period: the stand-in reacts to identify's outputs, then identify sees one tick
    void period() {
        int vd = (int16_t)top->vd_set;
        double target;
        if (top->open) target = vd > 300 ? (vd - 300) * 2.0 : vd < -300 ? (vd + 300) * 2.0 : 0;
        else target = (int16_t)top->id_ref;
        if (phase_open) { target = 0; i = 0; }
        i += (target - i) / 20.0;
        double meas = i + (wobble ? (((t / 64) & 1) ? 40 : -40) : 0);
        if (meas > 32767) meas = 32767;
        if (meas < -32768) meas = -32768;
        if (top->active) {
            if (i > i_peak) i_peak = i;
            int r = std::max((int)(int16_t)top->id_ref, (int)(int16_t)top->iq_ref);
            if (r > ref_peak) ref_peak = r;
        }
        if (top->steer) { cum_e += (int16_t)(uint16_t)(top->angle_f - last_angle); last_angle = top->angle_f; }
        else { if ((int16_t)top->iq_ref > 0) vel += 0.005; else vel *= 0.995; spin += vel; }
        long pos = 1000 + (long)std::floor(cum_e * 8192.0 / 65536.0 / 7.0) + (long)std::floor(spin)
                 + (flicker ? ((t / 32) & 1) : 0) + (creep ? t / 32 : 0);
        double vq = 1300 + 300 * vel;
        top->id = (int16_t)std::lround(meas);
        top->vq = (int16_t)(vq > 32767 ? 32767 : vq);
        top->position = (uint32_t)pos; top->count = (uint32_t)pos & 8191;
        clock(true);
        for (int k = 1; k < CPT; k++) clock(false);
        vd = (int16_t)top->vd_set;
        if (top->active) { if (vd > vd_max) vd_max = vd; if (vd < vd_min) vd_min = vd; }
        t++;
    }
    // run until identify is idle again, or for at most n ticks; returns ticks run
    long until_idle(long n) { long k = 0; while (k < n) { period(); k++; if (!top->active) break; } return k; }
    long until_state(int s, long n) { long k = 0; while (k < n && st() != s) { period(); k++; } return k; }
};

static void out(const char *k, long v) { printf("%s=%ld\n", k, v); }
static void results(Bench &b, const char *p) {
    std::string s(p);
    out((s + "flags").c_str(), b.top->flags); out((s + "active").c_str(), b.top->active); out((s + "st").c_str(), b.st());
    out((s + "r_dv").c_str(), (int16_t)b.top->r_dv); out((s + "r_di").c_str(), (int16_t)b.top->r_di); out((s + "r_tau").c_str(), b.top->r_tau);
    out((s + "r_moved").c_str(), (int32_t)b.top->r_moved); out((s + "r_dvq").c_str(), (int16_t)b.top->r_dvq); out((s + "r_ds").c_str(), (int16_t)b.top->r_ds);
    out((s + "pairs").c_str(), b.top->pairs);
    out((s + "vd_set").c_str(), (int16_t)b.top->vd_set); out((s + "id_ref").c_str(), (int16_t)b.top->id_ref); out((s + "iq_ref").c_str(), (int16_t)b.top->iq_ref);
}

int main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    std::string sc = argc > 1 ? argv[1] : "clean";
    Bench b;
    for (int k = 0; k < 50; k++) b.period();
    if (sc == "clean") {                             // a whole run, then a start while the bridge is not running
        b.start();
        long n = 0, ramp2 = 0;
        while (n < 200000) { b.period(); n++; if (b.st() == RAMP2) ramp2++; if (!b.top->active) break; }
        out("ticks", n); out("ramp2_ticks", ramp2); results(b, "");
        for (int k = 0; k < 50; k++) b.period();
        b.top->enabled = 0; b.start();
        for (int k = 0; k < 50; k++) b.period();
        results(b, "ref_");
    } else if (sc == "open_ramp2") {                 // a phase comes loose once the run is in RAMP2
        b.start();
        b.until_state(RAMP2, 100000);
        out("vb_ramp1", b.vb());
        b.phase_open = true;
        out("ticks", b.until_idle(40000));
        out("vd_max", b.vd_max); out("vd_min", b.vd_min); results(b, "");
    } else if (sc.rfind("wobble", 0) == 0) {          // wobble:<state>:<rep>:<waiting> (-1 = any): the current stops settling from there on
        int s = -1, rep = -1, w = -1;
        sscanf(sc.c_str(), "wobble:%d:%d:%d", &s, &rep, &w);
        b.start();
        long n = 0;
        while (n < 200000 && b.top->active) {
            if (b.st() == s && (rep < 0 || b.top->rootp->identify__DOT__rep == rep) && (w < 0 || b.waiting() == w)) break;
            b.period(); n++;
        }
        out("reached", b.st() == s); out("rep", b.top->rootp->identify__DOT__rep);
        b.wobble = true;
        out("ticks", b.until_idle(40000)); results(b, "");
    } else if (sc == "flicker" || sc == "creep") {    // the sensor flickers by one count, or the rotor creeps, all run long
        (sc == "flicker" ? b.flicker : b.creep) = true;
        b.start();
        out("ticks", b.until_idle(200000)); results(b, "");
    } else if (sc == "abandon") {                    // abandoned while STEP waits, then started again
        b.start();
        long n = 0;
        while (n < 200000 && !(b.st() == STEP && b.waiting() && b.top->rootp->identify__DOT__rep == 2)) { b.period(); n++; }
        out("waiting_before", b.waiting());
        b.top->enabled = 0; b.period(); b.period();
        out("abandoned_active", b.top->active); out("abandoned_flags", b.top->flags); out("waiting_after", b.waiting());
        b.top->enabled = 1;
        for (int k = 0; k < 400; k++) b.period();
        b.start();
        b.until_state(RAMP2, 100000);
        out("waiting_at_ramp2", b.waiting());
        long ramp2 = 0;
        while (ramp2 < 100000 && b.st() == RAMP2) { b.period(); ramp2++; }
        out("ramp2_ticks", ramp2);
        out("ticks", b.until_idle(200000)); results(b, "");
    } else if (sc.rfind("limit", 0) == 0) {           // limit:<i_test>:<i_max>: a whole run with the test current above i_max
        int it = atoi(sc.c_str() + 6), im = atoi(strchr(sc.c_str() + 6, ':') + 1);
        b.top->i_test = it; b.set_imax(im);
        b.start();
        out("ticks", b.until_idle(200000)); results(b, "");
        out("i_peak", (long)std::lround(b.i_peak)); out("ref_peak", b.ref_peak);
    } else if (sc.rfind("refuse", 0) == 0) {          // refuse:<i_test>:<i_max>: a start that should be refused
        int it = atoi(sc.c_str() + 7), im = atoi(strchr(sc.c_str() + 7, ':') + 1);
        b.top->i_test = it; b.set_imax(im);
        b.start();
        long n = 0; bool ever = false;
        while (n < 30000) { b.period(); n++; ever |= b.top->active; }
        out("ever_active", ever); results(b, "");
    } else { fprintf(stderr, "unknown scenario %s\n", sc.c_str()); return 2; }
    delete b.top;
    return 0;
}
