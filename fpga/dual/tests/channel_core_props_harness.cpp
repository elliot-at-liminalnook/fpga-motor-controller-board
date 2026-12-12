#include "driver_spi.hpp"
// The main loop for test_channel_core_props.py: channel_core.v, whole, with two things standing in for the board.
//
//   THE CONVERTERS. Two ADS7038 as ads7038_link.v talks to them: a frame is 12 clocks (a 24-clock frame is a
//   register write and is only counted); the first five bits of a frame are 1 and an input number; the input is
//   sampled when chip select rises, and its 12 bits come out in the next frame. Converter 1: input 0 = phase A,
//   input 1 = phase C. Converter 2: input 0 = phase B, input 1 = the bus voltage.
//   What they read is set by the script, not by a motor:
//       mode 0   three fixed codes (ca, cb, cc), each with up to +-noise added
//       mode 1   the three codes, plus phase currents made from two numbers along and across the rotor,
//                id = sid + trk x (the loop's own id target) / 256, iq likewise; so trk = 256 "answers" the loop.
//                Only while the loop is at work (running, awake, zero measured): before that the three legs are off
//                or driven alike, and no current flows.
//   THE ENCODER. Two square waves a quarter step apart, moved at "rate" (counts per PWM period, in 256ths) or by
//   "step n" (n counts, one every 8 clocks).
//
// It reads a script (argv[1]) and prints what happened, one record a line, the clock number second:
//   H  names of the P record's fields            P  one per PWM period, at the clock "adc_done" is high
//   L  the winding limit's inputs and answer     F  id_fw or the field-weakening amps changed
//   G  "any of the six commands high" changed    T  the trip input changed       R  trip_reset changed
//   K  clear_fault is high (with the state)      Z  reset went low               A  reset went high
//   S  the safety state changed                  E  awake or zeroed changed      U  the answer to "until"
//   M  a mark from the script
// "The clock number" c means: the values the flip-flops will use at rising edge number c (inputs set, clock low).
#include "Vchannel_core.h"
#include "Vchannel_core___024root.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>

#define R(n) (t.rootp->channel_core__DOT__##n)
static inline int s16(unsigned v) { return (int)(short)(v & 0xffff); }

static Vchannel_core t;
static long long cyc = 0;
static const int PERIOD = 1800;

// ---- the script's settings for the two stand-ins
static int rate = 0, rate_age = 0, mode = 0, ca = 2048, cb = 2048, cc = 2048, noise = 0, sid = 0, siq = 0, trk = 0, vb = 2000;
static int hb = 50, latch = 0, trip_cmd = 0;
static long long pos = 0, acc = 0, hbn = 0;
static int steps_left = 0, step_wait = 0;
static unsigned lcg = 1;
static unsigned rnd() { lcg = lcg * 1664525u + 1013904223u; return lcg >> 8; }

// ---- the converters
static int a_prev_cs = 1, a_prev_sclk = 0, a_bits = 0, a_sel = 0, writes = 0;
static unsigned a_in = 0, out_a = 0, out_b = 0, pend_a = 0, pend_b = 0;
static int clampc(long v) { return v < 0 ? 0 : v > 4095 ? 4095 : (int)v; }
static void adc_sample() {
    double ia = 0, ib = 0, ic = 0;
    if (mode == 1 && R(run) && R(awake) && R(zeroed)) {      // no current before the loop is at work
        long cnt = ((pos - (long)t.offset) % 8192 + 8192) % 8192;
        long e = (cnt * (long)t.pairs * 8) & 0xffff;
        if (t.dir) e = (-e) & 0xffff;
        double th = e * 2.0 * M_PI / 65536.0;
        double Id = sid + trk * s16(R(id_ref)) / 256.0, Iq = siq + trk * s16(R(iq_ref)) / 256.0;
        ia = Id * cos(th) - Iq * sin(th);
        ib = Id * cos(th - 2.0 * M_PI / 3.0) - Iq * sin(th - 2.0 * M_PI / 3.0);
        ic = -ia - ib;
    }
    int na = noise ? (int)(rnd() % (2 * noise + 1)) - noise : 0;
    int nb = noise ? (int)(rnd() % (2 * noise + 1)) - noise : 0;
    int nc = noise ? (int)(rnd() % (2 * noise + 1)) - noise : 0;
    if (a_sel == 0) { pend_a = clampc(ca + lround(ia / 16.0) + na); pend_b = clampc(cb + lround(ib / 16.0) + nb); }
    else            { pend_a = clampc(cc + lround(ic / 16.0) + nc); pend_b = clampc(vb); }
}
static void adc_react() {
    int cs = t.adc_cs_n, sc = t.adc_sclk;
    if (a_prev_cs && !cs) { a_bits = 0; a_in = 0; out_a = pend_a; out_b = pend_b; }
    if (!cs && !a_prev_sclk && sc) { a_in = (a_in << 1) | t.adc_mosi; a_bits++; }
    if (!cs && a_prev_sclk && !sc) { out_a = (out_a << 1) & 0xfff; out_b = (out_b << 1) & 0xfff; }
    if (!a_prev_cs && cs) {
        if (a_bits == 12 && (a_in & 0x800)) a_sel = (a_in >> 7) & 15;
        else if (a_bits == 24) writes++;
        adc_sample();
    }
    static DriverSpi drv;
    t.adc_miso_a = drv.tick(t.fpga_en, t.cs_drv_n, t.adc_sclk, t.adc_mosi, t.adc_cs_n, (out_a >> 11) & 1); t.adc_miso_b = (out_b >> 11) & 1;
    a_prev_cs = cs; a_prev_sclk = sc;
}

// ---- what is watched
static int p_first = 1;
static int l_prev[7], f_prev[3] = {99999, -1, -1}, g_prev = -1, tr_prev = -1, r_prev = -1, s_prev = -1, e_prev = -1, rst_prev = -1;
static int cutmin = 1 << 20, cutmax = -1, fwmin = 1 << 20, fwmax = -(1 << 20), runlow = 0, auxz = 0;
static int m2vd = 0, m2id = 0, m3vq = 0, m3iq = 0, m4want = 0, m4cut = 0, m4state = 0, m4turn = 0;
static bool quiet_l = false;

static void monitors() {
    int rst = t.rst;
    if (rst != rst_prev) { if (rst_prev != -1) printf("%c %lld\n", rst ? 'A' : 'Z', cyc); rst_prev = rst; }
    int state = R(state), cut = R(cut), idfw = s16(R(id_fw)), aux8 = R(fw_amps);
    if (cut < cutmin) cutmin = cut;
    if (cut > cutmax) cutmax = cut;
    if (idfw < fwmin) fwmin = idfw;
    if (idfw > fwmax) fwmax = idfw;
    if (!R(run)) runlow = 1;
    if (aux8 == 0) auxz = 1;
    int ms = R(mstep);
    if (ms == 2) { m2vd = s16(R(vd)); m2id = s16(t.id); }
    if (ms == 3) { m3vq = s16(R(vq)); m3iq = s16(t.iq); }
    if (ms == 4) { m4want = s16(R(iq_want_raw)); m4cut = cut; m4state = state; m4turn = s16(R(turn)); }
    int l[7] = {s16(R(id_total)), s16(t.i_max), s16(R(iq_cut16)), (int)t.ident_active, s16(t.ident_iq), s16(R(iq_asked)), s16(R(iq_safe))};
    if (!quiet_l && memcmp(l, l_prev, sizeof l)) {
        printf("L %lld %d %d %d %d %d %d %d\n", cyc, l[0], l[1], l[2], l[3], l[4], l[5], l[6]); memcpy(l_prev, l, sizeof l);
    }
    if (idfw != f_prev[0] || aux8 != f_prev[1] || t.i_max != f_prev[2]) { printf("F %lld %d %d %d\n", cyc, idfw, aux8, s16(t.i_max)); f_prev[2] = t.i_max; f_prev[0] = idfw; f_prev[1] = aux8; }
    int g = (t.inh | t.inl) != 0;
    if (g != g_prev) { printf("G %lld %d\n", cyc, g); g_prev = g; }
    if ((int)t.trip != tr_prev) { printf("T %lld %d\n", cyc, (int)t.trip); tr_prev = t.trip; }
    if ((int)t.trip_reset != r_prev) { printf("R %lld %d\n", cyc, (int)t.trip_reset); r_prev = t.trip_reset; }
    if (t.clear_fault) printf("K %lld %d\n", cyc, state);
    if (state != s_prev) { printf("S %lld %d\n", cyc, state); s_prev = state; }
    int e = (R(awake) << 1) | R(zeroed);
    if (e != e_prev) {
        printf("E %lld %d %d %d %d %d %d %d %d\n", cyc, (int)R(awake), (int)R(zeroed), (int)R(zero_a), (int)R(zero_b), (int)R(zero_c),
               (int)R(zn), (int)R(count), (int)R(zcount));
        e_prev = e;
    }
    if (R(adc_done)) {
        if (p_first) {
            printf("H cyc state run awake zeroed zn count zcount pos cut cutmin cutmax ibatt bmax rmax idfw fwmin fwmax aux vd vq id iq "
                   "turn want iqcut16 asked paced iqref idref idtot imax idcmd iqcmd dir pairs rate rateage m2vd m2id m3vq m3iq m4want "
                   "m4cut m4state m4turn runlow auxz d0 d1 d2 za zb zc cmpa cmpb cmpc fast tripped t2 open identvd status mok angle fw_amps\n");
            p_first = 0;
        }
        printf("P %lld %d %d %d %d %d %d %d %lld %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d "
               "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n",
               cyc, state, (int)R(run), (int)R(awake), (int)R(zeroed), (int)R(zn), (int)R(count), (int)R(zcount), pos, cut, cutmin,
               cutmax, s16(R(i_batt)), s16(t.batt_max), s16(t.regen_max), idfw, fwmin, fwmax, (int)t.aux, s16(R(vd)), s16(R(vq)),
               s16(t.id), s16(t.iq), s16(R(turn)), s16(R(iq_want_raw)), s16(R(iq_cut16)), s16(R(iq_asked)), s16(R(iq_paced)),
               s16(R(iq_ref)), s16(R(id_ref)), s16(R(id_total)), s16(t.i_max), s16(t.id_cmd), s16(t.iq_cmd), (int)t.dir, (int)t.pairs,
               rate, rate_age, m2vd, m2id, m3vq, m3iq, m4want, m4cut, m4state, m4turn, runlow, auxz, (int)R(d0), (int)R(d1), (int)R(d2),
               (int)R(zero_a), (int)R(zero_b), (int)R(zero_c), (int)R(cmp_a), (int)R(cmp_b), (int)R(cmp_c), (int)R(fast),
               (int)R(tripped), (int)R(t2), (int)t.ident_open, s16(t.ident_vd), (int)t.status, (int)R(mul_ok), (int)t.angle, aux8);
        cutmin = 1 << 20; cutmax = -1; fwmin = 1 << 20; fwmax = -(1 << 20); runlow = 0; auxz = 0;
        if (rate_age < 1000000) rate_age++;
    }
}

static void clock1() {
    // the encoder
    if (steps_left != 0) {
        if (step_wait == 0) { pos += steps_left > 0 ? 1 : -1; steps_left += steps_left > 0 ? -1 : 1; step_wait = 8; }
        else step_wait--;
    }
    acc += rate;
    while (acc >= 256LL * PERIOD) { acc -= 256LL * PERIOD; pos++; }
    while (acc <= -256LL * PERIOD) { acc += 256LL * PERIOD; pos--; }
    int ph = (int)(((pos % 4) + 4) % 4);
    t.enc_a = (ph == 1 || ph == 2); t.enc_b = (ph >= 2); t.enc_z = (pos & 8191) < 4;
    // the heartbeat, and the board's latch
    t.heartbeat = 0;
    if (hb > 0 && ++hbn >= (long long)hb * PERIOD) { hbn = 0; t.heartbeat = 1; }
    if (latch && t.trip_reset) trip_cmd = 0;
    t.trip = trip_cmd;
    t.clk = 0; t.eval();
    monitors();
    t.clk = 1; t.eval();
    adc_react();
    cyc++;
}

static long long sig(const std::string &n) {
    if (n == "state") return R(state);
    if (n == "awake") return R(awake);
    if (n == "zeroed") return R(zeroed);
    if (n == "zn") return R(zn);
    if (n == "fast") return R(fast);
    if (n == "ready") return R(adc_ready);
    if (n == "run") return R(run);
    if (n == "waking") return R(waking);
    if (n == "tripped") return R(tripped);
    if (n == "mok") return R(mul_ok);
    fprintf(stderr, "until: no signal %s\n", n.c_str()); exit(3);
}

static bool setv(const std::string &n, long v) {
#define IN(x) if (n == #x) { t.x = v; return true; }
    IN(run_req) IN(clear_fault) IN(iq_cmd) IN(id_cmd) IN(kp) IN(ki) IN(target) IN(g1) IN(g2) IN(batt_max) IN(regen_max) IN(i_max)
    IN(aux) IN(pairs) IN(offset) IN(dir) IN(kff) IN(nfault) IN(ident_active) IN(ident_open) IN(ident_force) IN(ident_angle)
    IN(ident_mul_ok) IN(ident_vd) IN(ident_id) IN(ident_iq)
#undef IN
#define ST(x) if (n == #x) { x = (int)v; return true; }
    ST(mode) ST(ca) ST(cb) ST(cc) ST(noise) ST(sid) ST(siq) ST(trk) ST(vb) ST(hb) ST(latch)
#undef ST
    if (n == "rate") { rate = (int)v; rate_age = 0; return true; }
    if (n == "trip") { trip_cmd = (int)v; return true; }
    if (n == "seed") { lcg = (unsigned)v; return true; }
#ifdef PLANTED
    if (n == "plant") { R(plant) = v; return true; }
    if (n == "fix") { R(fixon) = v; return true; }
#else
    if (n == "plant" || n == "fix") { return v == 0; }
#endif
    return false;
}

// a number for the winding limit's inputs: often an end or a small one, otherwise anything
static int pick() {
    static const int sp[] = {-32768, -32767, -1, 0, 1, 32767, 13903, -13903, 2, -2, 16384, -16384, 8, -8};
    unsigned r = rnd();
    if (r % 5 == 0) return sp[(r >> 4) % 14];
    if (r % 5 == 1) return (int)((r >> 4) % 4001) - 2000;
    return (int)((r >> 4) & 0xffff) - 32768;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: harness script\n"); return 3; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror(argv[1]); return 3; }
    static char buf[1 << 16];
    setvbuf(stdout, buf, _IOFBF, sizeof buf);
    t.stop_fault = 0; t.nfault = 1; t.ident_mul_ok = 1; t.rst = 1; t.pairs = 7; t.i_max = 13903;
    char line[512];
    while (fgets(line, sizeof line, f)) {
        char cmd[64] = "", a1[256] = "";
        long v1 = 0, v2 = 0;
        int n = sscanf(line, "%63s %255s %ld %ld", cmd, a1, &v1, &v2);
        if (n < 1 || cmd[0] == '#') continue;
        std::string c = cmd;
        if (c == "reset") {
            long k = n >= 2 ? atol(a1) : 4;
            t.rst = 1; pos = 0; acc = 0; steps_left = 0; hbn = 0;
            a_prev_cs = 1; a_prev_sclk = 0; a_bits = 0; a_sel = 0; out_a = out_b = pend_a = pend_b = 0;
            for (long i = 0; i < k; i++) clock1();
            t.rst = 0;
        } else if (c == "set") {
            if (!setv(a1, v1)) { fprintf(stderr, "set: no name %s\n", a1); return 3; }
        } else if (c == "run") {
            for (long i = atol(a1); i > 0; i--) clock1();
        } else if (c == "per") {
            for (long i = atol(a1); i > 0; i--) {
                int guard = 0;
                do { clock1(); } while (!R(adc_done) && ++guard < 4 * PERIOD);
            }
        } else if (c == "until") {
            long k = 0; bool ok = false;
            for (; k < v2; k++) { if (sig(a1) == v1) { ok = true; break; } clock1(); }
            printf("U %lld %s %ld %d\n", cyc, a1, v1, ok ? 1 : 0);
        } else if (c == "pulse") {
            long k = n >= 3 ? v1 : 1;
            setv(a1, 1); for (long i = 0; i < k; i++) clock1(); setv(a1, 0);
        } else if (c == "step") {
            steps_left = (int)atol(a1); step_wait = 0;
            while (steps_left != 0) clock1();
        } else if (c == "mark") {
            printf("M %lld %s\n", cyc, a1);
        } else if (c == "wl") {
            // the winding limit with the bridge off: a1 = periods, v1 = settings tried in each
            long periods = atol(a1);
            quiet_l = true;
            for (long p = 0; p < periods; p++) {
                t.iq_cmd = pick() & 0xffff;
                for (int k = 0; k < 2; k++) { int guard = 0; do { clock1(); } while (!R(adc_done) && ++guard < 4 * PERIOD); }
                for (int k = 0; k < 40; k++) clock1();              // the fifth product is kept 8 clocks after a reading
                for (long j = 0; j < v1; j++) {
                    t.id_cmd = pick() & 0xffff; t.i_max = pick() & 0xffff;
                    unsigned r = rnd();
                    t.ident_active = (r % 16 == 0); t.ident_iq = pick() & 0xffff;
                    t.clk = 0; t.eval();
                    printf("L %lld %d %d %d %d %d %d %d\n", cyc, s16(R(id_total)), s16(t.i_max), s16(R(iq_cut16)), (int)t.ident_active,
                           s16(t.ident_iq), s16(R(iq_asked)), s16(R(iq_safe)));
                }
                t.ident_active = 0;
            }
            quiet_l = false;
        } else { fprintf(stderr, "no command %s\n", cmd); return 3; }
    }
    printf("END %lld %d\n", cyc, writes);
    t.final();
    return 0;
}
