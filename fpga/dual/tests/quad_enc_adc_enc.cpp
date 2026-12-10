// Main loop for quad_enc.v under Verilator. Used by test_quad_enc_adc.py; it holds no checks of its own.
//   argv: stimulus file, output file, seed
// The stimulus file has one byte per clock: bit 0 = a, bit 1 = b, bit 2 = z, bit 3 = rst, as the first flip-flop
// would sample them at that clock edge (the script has already decided what a badly timed edge is sampled as).
// The output file has two bytes per clock: count, after that clock edge.
// The flip-flops start with random contents (the module resets only "count"), different for each seed.
#include "Vquad_enc.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
int main(int argc, char **argv) {
    if (argc < 4) return 2;
    Verilated::randReset(2);
    Verilated::randSeed(atoi(argv[3]) + 1);
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    std::vector<unsigned char> in;
    int ch;
    while ((ch = fgetc(f)) != EOF) in.push_back((unsigned char)ch);
    fclose(f);
    std::vector<unsigned char> out(in.size() * 2);
    Vquad_enc t;
    for (size_t n = 0; n < in.size(); n++) {
        t.a = in[n] & 1; t.b = (in[n] >> 1) & 1; t.z = (in[n] >> 2) & 1; t.rst = (in[n] >> 3) & 1;
        t.clk = 0; t.eval(); t.clk = 1; t.eval();
        out[2 * n] = t.count & 255; out[2 * n + 1] = (t.count >> 8) & 255;
    }
    f = fopen(argv[2], "wb");
    fwrite(out.data(), 1, out.size(), f);
    fclose(f);
    return 0;
}
