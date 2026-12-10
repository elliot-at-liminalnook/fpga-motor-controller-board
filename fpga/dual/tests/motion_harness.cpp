// The main loop for fpga/dual/tests/test_motion.py: plays a file of inputs into motion.v, one record a clock, and
// writes what the module shows after each clock. All the judging is done in the Python script.
//   motion_harness <inputs> <outputs>
// Input record, 11 bytes, little-endian: flags (bit 0 tick, bit 1 hold, bit 2 rst, bits 4:3 mode, bit 5 dir), count (u16),
// target, limit, g1, g2 (i16 each). Output record, 12 bytes: iq_out (i16), speed (i16), position (i32), and the
// integrator "integ" (i32), which is inside the module and read through Verilator's --public-flat-rw.
#include "Vmotion.h"
#include "Vmotion___024root.h"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "use: motion_harness <inputs> <outputs>\n"); return 2; }
    FILE *fi = fopen(argv[1], "rb"), *fo = fopen(argv[2], "wb");
    if (!fi || !fo) { fprintf(stderr, "cannot open the files\n"); return 2; }
    Vmotion t;
    std::vector<unsigned char> in(11 * 65536), out(12 * 65536);
    size_t got;
    while ((got = fread(in.data(), 11, 65536, fi)) > 0) {
        for (size_t i = 0; i < got; i++) {
            const unsigned char *r = &in[11 * i];
            uint16_t count; int16_t target, limit, g1, g2;
            memcpy(&count, r + 1, 2); memcpy(&target, r + 3, 2); memcpy(&limit, r + 5, 2);
            memcpy(&g1, r + 7, 2); memcpy(&g2, r + 9, 2);
            t.tick = r[0] & 1; t.hold = (r[0] >> 1) & 1; t.rst = (r[0] >> 2) & 1; t.mode = (r[0] >> 3) & 3; t.dir = (r[0] >> 5) & 1;
            t.count = count & 0x1fff; t.target = (uint16_t)target; t.limit = (uint16_t)limit;
            t.g1 = (uint16_t)g1; t.g2 = (uint16_t)g2;
            t.clk = 0; t.eval(); t.clk = 1; t.eval();
            int16_t iq = (int16_t)t.iq_out, speed = (int16_t)t.speed;
            int32_t pos = (int32_t)t.position, integ = (int32_t)t.rootp->motion__DOT__integ;
            unsigned char *w = &out[12 * i];
            memcpy(w, &iq, 2); memcpy(w + 2, &speed, 2); memcpy(w + 4, &pos, 4); memcpy(w + 8, &integ, 4);
        }
        fwrite(out.data(), 12, got, fo);
    }
    fclose(fi); fclose(fo);
    return 0;
}
