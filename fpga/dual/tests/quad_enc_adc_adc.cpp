// Main loop for ads7038_link.v under Verilator, with a model of the two ADS7038 converters it talks to.
// Used by test_quad_enc_adc.py. The model answers the link and writes down what happened; the script judges it.
//   argv: stimulus file, log file, seed, extra delay on the data-out wires in picoseconds
// The stimulus file has one byte per clock: bit 0 = sample, bits 1-2 = filt, bit 3 = rst.
//
// The model, from TI's data sheet SBAS979C (pages in brackets). Both converters see the same clock, chip select
// and data-in, so they hold the same registers and the same selected input; each has its own results.
//   * A frame is the time chip select is low. Data-in is taken on each rising clock edge, data-out moves on each
//     falling one: "SPI-00", the protocol after power-up [p22, table 7-7].
//   * When chip select rises the frame is decoded: 24 clocks starting 0000 1000 is a register write [p23]. The
//     same rising edge samples the selected input and starts a conversion [p25, table 7-9], which takes up to
//     tCONV = 600 ns [p7]. Each converter's reading is a fresh random number, written to the log.
//   * In on-the-fly mode (SEQUENCE_CFG bits 1:0 = 10b [p38]) the first five data-in bits of a frame, if the first
//     is 1, select the input at the fifth clock, without waiting for chip select to rise [p26, figure 7-15].
//   * In the next frame the reading comes out, 12 bits, most significant first [p18-19, figure 7-4]. If chip
//     select fell before tCONV had passed, the model sends the reading with every bit turned over.
//   * Data-out: nothing is driven until tDEN_CSDO = 15 ns after chip select falls; after a falling clock edge the
//     old bit stays for tHT_CKDO = 4.3 ns and the new bit is there by tD_CKDO = 16 ns [p7]. Whenever the wire is
//     not driven, or is between bits, the model gives a random level. The extra delay moves all three later.
// ASSUMED, not in the data sheet: a frame whose first bit is 0 leaves the selected input alone; a register write
// frame still samples and converts when chip select rises; the wire floats to a random level.
// The log (n = the clock edge after which it was seen; edge n is at n / 36 MHz):
//   E n cs sclk mosi        a pin changed
//   F n nclk sdi ch a b     chip select rose at n after nclk clocks carrying sdi (hex); input ch was sampled and
//                           the two converters' readings are a and b
//   W n addr data           register write decoded
//   M n ch                  on-the-fly: input ch selected at the fifth clock
//   V n text                something the model does not allow
//   D n da db dc vbus       "done" is high
//   R n v                   "ready" changed
//   X n da db dc vbus       an output word changed
#include "Vads7038_link.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
static uint64_t rs;
static uint32_t rnd() { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (uint32_t)(rs >> 16); }
static const double T = 1e6 / 36.0;                       // one clock, ps
static const double T_DEN = 15000, T_HOLD = 4300, T_DCK = 16000, T_CONV = 600000;
int main(int argc, char **argv) {
    if (argc < 5) return 2;
    rs = 0x9E3779B97F4A7C15ull ^ ((uint64_t)atoi(argv[3]) * 0x100000001B3ull + 12345);
    for (int i = 0; i < 8; i++) rnd();
    const double delay = atof(argv[4]);
    Verilated::randReset(2);
    Verilated::randSeed(atoi(argv[3]) + 1);
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    std::vector<unsigned char> in;
    int ch;
    while ((ch = fgetc(f)) != EOF) in.push_back((unsigned char)ch);
    fclose(f);
    FILE *log = fopen(argv[2], "w");
    Vads7038_link t;
    // the converters
    unsigned reg[256] = {0};
    int mux = 0, nclk = 0;
    uint32_t sdi = 0;
    unsigned reading[2] = {0, 0}, shift[2] = {0, 0};
    int cur[2] = {0, 0}, prev[2] = {0, 0};
    bool prev_driven = false;
    double t_fall = -1e18, t_hold_end = -1e18, t_valid = -1e18, t_conv_done = -1e18;
    int cs = 1, sclk = 0, mosi = 0, ready = 0;
    unsigned words[4] = {0, 0, 0, 0};
    bool first = true;
    for (size_t n = 0; n < in.size(); n++) {
        const double now = n * T;
        int miso[2];
        for (int i = 0; i < 2; i++) {
            if (cs || now < t_fall + T_DEN + delay) miso[i] = rnd() & 1;            // not driven
            else if (now < t_hold_end) miso[i] = prev_driven ? prev[i] : (int)(rnd() & 1);
            else if (now < t_valid) miso[i] = rnd() & 1;                             // between bits
            else miso[i] = cur[i];
        }
        t.sample = in[n] & 1; t.filt = (in[n] >> 1) & 3; t.rst = (in[n] >> 3) & 1;
        t.miso_a = miso[0]; t.miso_b = miso[1];
        t.clk = 0; t.eval(); t.clk = 1; t.eval();
        const int ncs = t.cs_n, nsclk = t.sclk, nmosi = t.mosi;
        if (first || ncs != cs || nsclk != sclk || nmosi != mosi) fprintf(log, "E %zu %d %d %d\n", n, ncs, nsclk, nmosi);
        if (!first && cs && !ncs) {                                                  // chip select falls
            t_fall = now; nclk = 0; sdi = 0;
            if (nsclk) fprintf(log, "V %zu clock high when chip select fell\n", n);
            const bool ok = now >= t_conv_done;
            if (!ok) fprintf(log, "V %zu chip select fell %.1f ns after it rose, before tCONV\n", n, (now - (t_conv_done - T_CONV)) / 1000);
            for (int i = 0; i < 2; i++) {
                shift[i] = (ok ? reading[i] : (~reading[i] & 0xFFF)) << 20;
                cur[i] = (shift[i] >> 31) & 1; shift[i] <<= 1;
            }
            prev_driven = false; t_hold_end = now; t_valid = now + T_DEN + delay;
        }
        if (!first && !cs && nsclk != sclk) {
            if (nsclk) {                                                             // rising: data-in is taken
                sdi = (sdi << 1) | (nmosi & 1); nclk++;
                if (nclk == 5 && (reg[0x10] & 3) == 2 && (sdi & 0x10)) { mux = sdi & 15; fprintf(log, "M %zu %d\n", n, mux); }
            } else {                                                                 // falling: data-out moves
                for (int i = 0; i < 2; i++) { prev[i] = cur[i]; cur[i] = (shift[i] >> 31) & 1; shift[i] <<= 1; }
                prev_driven = true; t_hold_end = now + T_HOLD + delay; t_valid = now + T_DCK + delay;
            }
        }
        if (!first && cs && nsclk != sclk) fprintf(log, "V %zu clock moved while chip select was high\n", n);
        if (!first && !cs && ncs) {                                                  // chip select rises
            if (nclk == 24 && (sdi >> 16) == 0x08) { reg[(sdi >> 8) & 255] = sdi & 255; fprintf(log, "W %zu %u %u\n", n, (sdi >> 8) & 255, sdi & 255); }
            else if (nclk != 12) fprintf(log, "V %zu frame of %d clocks\n", n, nclk);
            const int chan = ((reg[0x10] & 3) == 2) ? mux : (int)(reg[0x11] & 15);
            for (int i = 0; i < 2; i++) {
                const uint32_t r = rnd();
                reading[i] = ((r & 15) == 0) ? ((r & 16) ? 0xFFF : 0x000) : ((r >> 8) & 0xFFF);
            }
            t_conv_done = now + T_CONV;
            fprintf(log, "F %zu %d %x %d %u %u\n", n, nclk, sdi, chan, reading[0], reading[1]);
        }
        cs = ncs; sclk = nsclk; mosi = nmosi;
        if (t.done) fprintf(log, "D %zu %u %u %u %u\n", n, t.da, t.db, t.dc, t.vbus);
        if (first || t.ready != ready) fprintf(log, "R %zu %d\n", n, t.ready);
        ready = t.ready;
        const unsigned w[4] = {t.da, t.db, t.dc, t.vbus};
        if (first || w[0] != words[0] || w[1] != words[1] || w[2] != words[2] || w[3] != words[3]) fprintf(log, "X %zu %u %u %u %u\n", n, w[0], w[1], w[2], w[3]);
        for (int i = 0; i < 4; i++) words[i] = w[i];
        first = false;
    }
    fclose(log);
    return 0;
}
