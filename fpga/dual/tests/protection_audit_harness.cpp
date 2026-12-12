#include "driver_spi.hpp"
// The main loop for test_protection_audit.py: channel_core.v, whole, with stand-ins for the board around it.
//
//   THE CONVERTERS. Two ADS7038 as ads7038_link.v talks to them (a 12-clock frame selects an input and reads the
//   last one; a 24-clock frame is a register write and is only counted). Converter 1: input 0 = phase A, input 1 =
//   phase C. Converter 2: input 0 = phase B, input 1 = the bus voltage (code 2000).
//       amps 0   no motor: every phase reads zero current (code 2048), whatever the bridge does
//       amps 1   the currents follow the loop's own targets (id_ref, iq_ref) at the angle the FPGA uses, once
//                the zero measurement is done: a motor whose current loop is perfect
//   THE ENCODER. A and B a quarter step apart, from a position in counts that moves at "rate" counts per PWM period
//   (any real number, + or -). Z is high for "zw" counts each time the position passes a multiple of 8192 plus "zat",
//   or for one PWM period on the command "zpulse".
//   THE HEARTBEAT: one every "hb" PWM periods (0: none).
//
// Script commands, one a line:  reset | set NAME VALUE | per N | until NAME VALUE MAXPERIODS | pulse NAME | show TAG
//   "until" prints  U <periods waited> <1 if reached>.  "show" prints  S TAG name=value ...
// Built with -DHAS_ITEST when channel_core.v has the ident_i_test port, -DHAS_DIR when motion.v has a dir input.
#include "Vchannel_core.h"
#include "Vchannel_core___024root.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#define R(n) (t.rootp->channel_core__DOT__##n)
static inline int s16(unsigned v) { return (int)(short)(v & 0xffff); }

static Vchannel_core t;
static long long cyc = 0, periods = 0;
static const int PERIOD = 1800;

static int amps = 0, hb = 50, vb = 2000, zw = 4, zat = 1000, zhold = 0;
static double rate = 0, pos = 0;
static long long hbn = 0;

// ---- the converters
static int a_prev_cs = 1, a_prev_sclk = 0, a_bits = 0, a_sel = 0;
static unsigned a_in = 0, out_a = 0, out_b = 0, pend_a = 0, pend_b = 0;
static long long t_ab = -1, cdelay = -1;          // clocks from A and B's sample to C's: the link's frame
static int clampc(long v) { return v < 0 ? 0 : v > 4095 ? 4095 : (int)v; }
static void adc_sample() {
    double ia = 0, ib = 0, ic = 0;
    if (amps == 1 && R(run) && R(awake) && R(zeroed)) {     // no current while the legs are driven alike for the zero measurement
        double th = (t.angle & 0xffff) * 2.0 * M_PI / 65536.0;
        double Id = s16(R(id_ref)), Iq = s16(R(iq_ref));
        ia = Id * cos(th) - Iq * sin(th);
        ib = Id * cos(th - 2.0 * M_PI / 3.0) - Iq * sin(th - 2.0 * M_PI / 3.0);
        ic = -ia - ib;
    }
    if (a_sel == 0) { pend_a = clampc(2048 + lround(ia / 16.0)); pend_b = clampc(2048 + lround(ib / 16.0)); }
    else            { pend_a = clampc(2048 + lround(ic / 16.0)); pend_b = clampc(vb); }
}
static void adc_react() {
    int cs = t.adc_cs_n, sc = t.adc_sclk;
    if (a_prev_cs && !cs) { a_bits = 0; a_in = 0; out_a = pend_a; out_b = pend_b; }
    if (!cs && !a_prev_sclk && sc) { a_in = (a_in << 1) | t.adc_mosi; a_bits++; }
    if (!cs && a_prev_sclk && !sc) { out_a = (out_a << 1) & 0xfff; out_b = (out_b << 1) & 0xfff; }
    if (!a_prev_cs && cs) {
        if (a_bits == 12 && (a_in & 0x800)) a_sel = (a_in >> 7) & 15;
        if (a_sel == 0) t_ab = cyc; else if (t_ab >= 0) { cdelay = cyc - t_ab; t_ab = -1; }
        adc_sample();
    }
    static DriverSpi drv;
    t.adc_miso_a = drv.tick(t.fpga_en, t.cs_drv_n, t.adc_sclk, t.adc_mosi, t.adc_cs_n, (out_a >> 11) & 1); t.adc_miso_b = (out_b >> 11) & 1;
    a_prev_cs = cs; a_prev_sclk = sc;
}

static void clock1() {
    double was = pos;
    pos += rate / PERIOD;
    long long c = (long long)std::floor(pos);
    int ph = (int)(((c % 4) + 4) % 4);
    t.enc_a = (ph == 1 || ph == 2); t.enc_b = (ph >= 2);
    long long w0 = (long long)std::floor((was - zat) / 8192.0), w1 = (long long)std::floor((pos - zat) / 8192.0);
    if (w0 != w1) zhold = (int)(zw * PERIOD / (std::fabs(rate) + 1e-9)) + 1;
    t.enc_z = zhold > 0;
    if (zhold > 0) zhold--;
    t.heartbeat = 0;
    if (hb > 0 && ++hbn >= (long long)hb * PERIOD) { hbn = 0; t.heartbeat = 1; }
    t.clk = 0; t.eval();
    t.clk = 1; t.eval();
    adc_react();
    cyc++;
    if (R(adc_done)) periods++;
}

static void per(long n) {
    for (long i = 0; i < n; i++) { int g = 0; do { clock1(); } while (!R(adc_done) && ++g < 4 * PERIOD); }
}

static long long get(const std::string &n) {
    if (n == "state") return R(state);
    if (n == "run") return R(run);
    if (n == "fpga_en") return t.fpga_en;
    if (n == "awake") return R(awake);
    if (n == "status") return t.status;
    if (n == "id_ref") return s16(R(id_ref));
    if (n == "iq_ref") return s16(R(iq_ref));
    if (n == "id_fw") return s16(R(id_fw));
    if (n == "id_total") return s16(R(id_total));
    if (n == "iq_asked") return s16(R(iq_asked));
    if (n == "vd") return s16(R(vd));
    if (n == "vq") return s16(R(vq));
    if (n == "count") return R(count);
    if (n == "angle") return t.angle & 0xffff;
    if (n == "position") return (int)t.position;
    if (n == "speed") return s16(t.speed);
    if (n == "iq_want") return s16(R(iq_want));
    if (n == "turn") return s16(R(turn));
    if (n == "periods") return periods;
    if (n == "pos") return (long long)std::floor(pos);
    if (n == "gates") return (t.inh | t.inl) != 0;
    if (n == "cdelay") return cdelay;
    if (n == "id") return s16(t.id);
    if (n == "iq") return s16(t.iq);
    if (n == "ia") return s16(R(ia));
    if (n == "ib") return s16(R(ib));
    if (n == "ic") return s16(R(ic));
#ifdef HAS_ITEST
    if (n == "ident_i_test") return s16(t.ident_i_test);
#endif
    fprintf(stderr, "no signal %s\n", n.c_str()); exit(3);
}

static bool setv(const std::string &n, double v) {
    long iv = lround(v);
#define IN(x) if (n == #x) { t.x = iv; return true; }
    IN(run_req) IN(clear_fault) IN(iq_cmd) IN(id_cmd) IN(kp) IN(ki) IN(target) IN(g1) IN(g2) IN(batt_max) IN(regen_max) IN(i_max)
    IN(aux) IN(pairs) IN(offset) IN(dir) IN(kff) IN(nfault) IN(ident_active) IN(ident_open) IN(ident_force) IN(ident_angle)
    IN(ident_mul_ok) IN(ident_vd) IN(ident_id) IN(ident_iq) IN(trip)
#ifdef HAS_ITEST
    IN(i_test)
#endif
#undef IN
    if (n == "amps") { amps = iv; return true; }
    if (n == "hb") { hb = iv; return true; }
    if (n == "rate") { rate = v; return true; }
    if (n == "zw") { zw = iv; return true; }
    if (n == "zat") { zat = iv; return true; }
    if (n == "pos") { pos = v; return true; }
    return false;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: harness script\n"); return 3; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror(argv[1]); return 3; }
    t.stop_fault = 0; t.nfault = 1; t.ident_mul_ok = 1; t.rst = 1; t.pairs = 7; t.i_max = 13903; t.trip = 0;
    char line[512];
    while (fgets(line, sizeof line, f)) {
        char cmd[64] = "", a1[256] = "", a2[64] = "", a3[64] = "";
        int n = sscanf(line, "%63s %255s %63s %63s", cmd, a1, a2, a3);
        if (n < 1 || cmd[0] == '#') continue;
        std::string c = cmd;
        if (c == "reset") {
            t.rst = 1; for (int i = 0; i < 8; i++) clock1(); t.rst = 0;
        } else if (c == "set") {
            if (!setv(a1, atof(a2))) { fprintf(stderr, "set: no name %s\n", a1); return 3; }
        } else if (c == "per") {
            per(atol(a1));
        } else if (c == "until") {
            long want = atol(a2), most = atol(a3), k = 0; bool ok = false;
            for (; k < most; k++) { if (get(a1) == want) { ok = true; break; } per(1); }
            if (!ok) ok = get(a1) == want;
            printf("U %ld %d\n", k, ok ? 1 : 0);
        } else if (c == "pulse") {
            setv(a1, 1); clock1(); setv(a1, 0);
        } else if (c == "zpulse") {
            zhold = PERIOD;
        } else if (c == "show") {
            printf("S %s", a1);
            const char *names[] = {"state", "run", "fpga_en", "awake", "status", "id_ref", "iq_ref", "id_fw", "id_total", "iq_asked",
                                   "vd", "vq", "count", "angle", "position", "speed", "iq_want", "turn", "periods", "pos", "gates", "cdelay", "id", "iq", "ia", "ib", "ic"};
            for (auto nm : names) printf(" %s=%lld", nm, get(nm));
#ifdef HAS_ITEST
            printf(" ident_i_test=%lld", get("ident_i_test"));
#endif
            printf("\n");
        } else { fprintf(stderr, "no command %s\n", cmd); return 3; }
        fflush(stdout);
    }
    t.final();
    return 0;
}
