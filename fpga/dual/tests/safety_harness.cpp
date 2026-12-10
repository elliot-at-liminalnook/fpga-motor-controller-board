// Main loop for test_safety.py: plays a file of inputs into safety.v, one record per clock, and writes what the
// block's outputs were BEFORE each clock edge (so record n of the output goes with record n of the input), plus one
// last record after the final edge.
//   input record, 12 bytes:  flags, 0, ia, ib, ic, id_cmd, iq_cmd (five little-endian 16-bit numbers)
//     flags: 1 rst, 2 tick, 4 heartbeat, 8 logic_present, 16 run_req, 32 clear_fault, 64 fast, 128 sense_bad
//   output record, 6 bytes:  id_ref, iq_ref (16-bit), state, flags (1 fault_over, 2 fault_link, 4 fault_sense, 8 run)
#include "Vsafety.h"
#include <cstdint>
#include <cstdio>
#include <vector>

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s inputs outputs\n", argv[0]); return 2; }
    FILE *fi = fopen(argv[1], "rb"), *fo = fopen(argv[2], "wb");
    if (!fi || !fo) { fprintf(stderr, "cannot open the files\n"); return 2; }
    Vsafety t;
    std::vector<uint8_t> in(12 << 16), out;
    auto put = [&]() {
        uint16_t a = (uint16_t)t.id_ref, b = (uint16_t)t.iq_ref;
        out.push_back(a & 255); out.push_back(a >> 8); out.push_back(b & 255); out.push_back(b >> 8);
        out.push_back(t.state);
        out.push_back(t.fault_over | (t.fault_link << 1) | (t.fault_sense << 2) | (t.run << 3));
    };
    auto s16 = [](const uint8_t *p) { return (int16_t)(p[0] | (p[1] << 8)); };
    size_t got;
    while ((got = fread(in.data(), 12, 1 << 16, fi)) > 0) {
        out.clear();
        for (size_t i = 0; i < got; i++) {
            const uint8_t *r = &in[12 * i];
            t.rst = r[0] & 1; t.tick = (r[0] >> 1) & 1; t.heartbeat = (r[0] >> 2) & 1; t.logic_present = (r[0] >> 3) & 1;
            t.run_req = (r[0] >> 4) & 1; t.clear_fault = (r[0] >> 5) & 1; t.fast = (r[0] >> 6) & 1; t.sense_bad = (r[0] >> 7) & 1;
            t.ia = s16(r + 2); t.ib = s16(r + 4); t.ic = s16(r + 6); t.id_cmd = s16(r + 8); t.iq_cmd = s16(r + 10);
            t.clk = 0; t.eval();
            put();
            t.clk = 1; t.eval();
        }
        fwrite(out.data(), 1, out.size(), fo);
    }
    out.clear(); t.clk = 0; t.eval(); put();
    fwrite(out.data(), 1, out.size(), fo);
    fclose(fo); fclose(fi);
    return 0;
}
