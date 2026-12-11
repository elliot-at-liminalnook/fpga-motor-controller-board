// Main loop for ads7038_link.v under Verilator, for test_ads7038_filter_change.py only: the link runs for a number of
// PWM periods, the filter setting (filt) is changed at chosen periods, and everything the link does is written down.
// The script judges it.
//   argv: number of PWM periods, then the periods at which filt changes, as period:value pairs (e.g. 12:1 20:3)
//
// THE CONVERTER MODEL (TI ADS7038, SBAS979C; pages in brackets), the two converters together, as simple as will do:
//   * A frame is the time chip select is low. Data-in is taken on each rising clock edge [p22, table 7-7].
//   * If the first bit of a frame is 1, bits 2 to 5 select the input, at the fifth clock ("on-the-fly" mode, p26,
//     figure 7-15). A frame whose first bit is 0 leaves the selected input alone (ASSUMED: ads7038_link.v's own
//     header marks this NOT VERIFIED).
//   * 24 clocks starting 0000 1000 is a register write, decoded when chip select rises [p23].
//   * When chip select rises the selected input is sampled [p25, table 7-9]. Its result comes out in the NEXT frame,
//     12 bits, most significant first, the first bit there when chip select falls, the next after each falling clock
//     edge [p18-19, figure 7-4].
//   * THE RESULT IS A LABEL, not a voltage: bit 11 set (so it is never 0, the reset value), bits 10..4 the number of
//     the sample (which chip-select rise took it, modulo 128), bit 1 which converter (0 = converter 1, 1 = 2), bit 0
//     which input was selected. So the script can tell, from any word the link outputs, which input it came from and
//     how old it is.
// No timing is modelled (Verilator has no delays): this is about which frame's data goes where, not about nanoseconds.
// The log, n = the clock count:
//   S n                     "sample" given (one per PWM period)
//   F n nclk sdi ch label   chip select rose after nclk clocks carrying sdi (hex); input ch sampled; label number
//   W n addr data           a register write decoded
//   D n da db dc vbus       "period" high (the four words as they are at that clock)
//   R n                     "ready" rose
//   X n da db dc vbus       one of the four output words changed
#include "Vads7038_link.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <map>
int main(int argc, char **argv) {
    if (argc < 2) return 2;
    const long periods = atol(argv[1]);
    std::map<long, int> change;                       // period -> new filt
    for (int i = 2; i < argc; i++) { long p; int v; if (sscanf(argv[i], "%ld:%d", &p, &v) == 2) change[p] = v; }
    const long PERIOD = 1800;                         // clocks: 50 us at 36 MHz, as pwm3.v's HALF = 900
    Vads7038_link t;
    t.clk = 0; t.rst = 1; t.sample = 0; t.filt = 0; t.miso_a = 0; t.miso_b = 0;
    int mux = 0, nclk = 0, label = 0;
    unsigned sdi = 0, res_a = 0, res_b = 0, sh_a = 0, sh_b = 0;
    int last_cs = 1, last_sclk = 0, last_ready = 0;
    long period = -1, first_sample = -1;
    unsigned was[4] = {0, 0, 0, 0};
    const long END = 2000 + (periods + 2) * PERIOD;
    for (long n = 0; n < END; n++) {
        // inputs for this rising edge
        t.rst = n < 10;
        if (t.ready && first_sample < 0) first_sample = n + 100;
        t.sample = 0;
        if (first_sample >= 0 && n >= first_sample && (n - first_sample) % PERIOD == 0) {
            period++;
            if (period >= periods) break;
            auto c = change.find(period);
            if (c != change.end()) t.filt = c->second;
            t.sample = 1;
            printf("S %ld %ld %d\n", n, period, (int)t.filt);
        }
        t.clk = 1; t.eval();
        t.clk = 0; t.eval();
        // the converters see the pins as they are after this edge
        int cs = t.cs_n, sclk = t.sclk, mosi = t.mosi;
        if (last_cs && !cs) {                         // a frame starts: the last result goes out, first bit now
            nclk = 0; sdi = 0; sh_a = res_a; sh_b = res_b;
        } else if (!cs && sclk && !last_sclk) {       // rising clock edge: take a data-in bit
            sdi = (sdi << 1) | (unsigned)mosi; nclk++;
            if (nclk == 5 && (sdi >> 4) & 1) mux = sdi & 15;
        } else if (!cs && !sclk && last_sclk) {       // falling clock edge: next data-out bit
            sh_a = (sh_a << 1) & 0xFFF; sh_b = (sh_b << 1) & 0xFFF;
        } else if (!last_cs && cs) {                  // chip select rises: decode, sample
            if (nclk == 24 && (sdi >> 16) == 0x08) printf("W %ld %02x %02x\n", n, (sdi >> 8) & 255, sdi & 255);
            res_a = 0x800 | ((label & 127) << 4) | (0 << 1) | (mux & 1);
            res_b = 0x800 | ((label & 127) << 4) | (1 << 1) | (mux & 1);
            printf("F %ld %d %x %d %d\n", n, nclk, sdi, mux, label);
            label++;
        }
        t.miso_a = (sh_a >> 11) & 1; t.miso_b = (sh_b >> 11) & 1;
        last_cs = cs; last_sclk = sclk;
        if (t.ready && !last_ready) printf("R %ld\n", n);
        last_ready = t.ready;
        if (t.period) printf("D %ld %x %x %x %x\n", n, t.da, t.db, t.dc, t.vbus);
        unsigned now[4] = {t.da, t.db, t.dc, t.vbus};
        bool moved = false;
        for (int i = 0; i < 4; i++) { moved |= now[i] != was[i]; was[i] = now[i]; }
        if (moved) printf("X %ld %x %x %x %x\n", n, now[0], now[1], now[2], now[3]);
    }
    t.final();
    return 0;
}
