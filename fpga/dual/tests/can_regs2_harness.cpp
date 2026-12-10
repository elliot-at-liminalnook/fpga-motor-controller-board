// The C++ side of test_can_regs2.py. It knows nothing about what the registers should do: it plays a script
// (one command per line) into the test bench and writes down, with the clock number, everything that happens.
// test_can_regs2.py writes the script, and afterwards checks the record against its own model of the registers.
//
// The test bench (can_regs2_tb.v, written by test_can_regs2.py) is: two can_regs2, identifiers 0x100 and 0x110,
// and one more can_fd acting as the host, all on one wire, as on the board (dual_top.v ANDs the two can_tx).
// "inj" is one more open-drain input to the wire, for frames written out bit by bit by the Python reference
// encoder (../../can/canfd_ref.py), which shares no code with can_fd.v.
//
// Clock numbers. Clock edge number c is the c-th rising edge. An input set by the script is logged with the
// number of the first edge that sees it. An output is logged with the number of the edge that changed it.
//
// Script commands:
//   sec NAME                      a new section starts (only logged)
//   in CH NAME VALUE              set an input of channel CH (the names are can_regs2's ports, and "rst")
//   hrst V                        the host's reset
//   tick N                        N clocks
//   tx TAG ID DLC BRS HEX         the host sends a frame (HEX: the data bytes, or "-")
//   waitdone N                    clocks until the host's frame has gone out and been acknowledged (at most N)
//   quiet N MAX                   clocks until the wire has been idle for N clocks and neither channel is busy
//   at CH STEP K MAX              clocks until channel CH is about to act on step STEP of its state machine, then
//                                 K more: the commands that follow are seen by exactly that clock edge
//   inj TAG LEVELS                put LEVELS (a string of 0 and 1, one per clock) on the wire
//   buslog V                      log every change of the wire
// The record:
//   SEC c name | I c ch name v | S6 c ch (edge c is the one where the channel acts on a frame) |
//   O c ch name v | B c v | T c tag id dlc brs hex | HD c tag (host: sent and acknowledged) | HE c (host: error) |
//   NE c ch (a channel's controller: error) | HR c id dlc hex (host: frame received) | J c len tag |
//   HRST c v (the host's reset) | TIMEOUT c what | END c
#include "Vcan_regs2_tb.h"
#include "verilated.h"
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

static Vcan_regs2_tb *top;
static uint64_t cyc = 0;
static FILE *out;
#include "can_regs2_fields.inc"     // NIN, NOUT, in_name[], out_name[], set_in(), get_out(), get_step(), get_nerr()

static uint32_t prev_out[2][64];
static bool have_prev = false, buslog = false, done_flag = false;
static int prev_bus = -1, cur_tag = 0;
static uint64_t quiet_n = 0;
static std::string inj;
static size_t inj_pos = 0;
static bool rd_active = false;
static int rd_i = 0, rd_len = 0, rd_wait = 0, rd_id = 0, rd_dlc = 0;
static uint64_t rd_cyc = 0;
static uint8_t rd_buf[64];
static const int LEN[16] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64};

static void log_hr() {
    fprintf(out, "HR %lu %x %d ", (unsigned long)rd_cyc, rd_id, rd_dlc);
    if (rd_len == 0) fprintf(out, "-");
    for (int i = 0; i < rd_len; i++) fprintf(out, "%02x", rd_buf[i]);
    fprintf(out, "\n");
}

static void tick() {
    for (int ch = 0; ch < 2; ch++)
        if (get_step(ch) == 6) fprintf(out, "S6 %lu %d\n", (unsigned long)(cyc + 1), ch);
    top->inj = (inj_pos < inj.size()) ? (inj[inj_pos++] == '1') : 1;
    top->clk = 0; top->eval();
    top->clk = 1; top->eval();
    cyc++;
    for (int ch = 0; ch < 2; ch++)
        for (int f = 0; f < NOUT; f++) {
            uint32_t v = get_out(ch, f);
            if (!have_prev || v != prev_out[ch][f]) fprintf(out, "O %lu %d %s %u\n", (unsigned long)cyc, ch, out_name[f], v);
            prev_out[ch][f] = v;
        }
    have_prev = true;
    int bus = top->bus;
    if (buslog && bus != prev_bus) fprintf(out, "B %lu %d\n", (unsigned long)cyc, bus);
    prev_bus = bus;
    quiet_n = (bus && get_step(0) == 0 && get_step(1) == 0) ? quiet_n + 1 : 0;
    if (top->h_done) { fprintf(out, "HD %lu %d\n", (unsigned long)cyc, cur_tag); done_flag = true; }
    if (top->h_err) fprintf(out, "HE %lu\n", (unsigned long)cyc);
    for (int ch = 0; ch < 2; ch++) if (get_nerr(ch)) fprintf(out, "NE %lu %d\n", (unsigned long)cyc, ch);
    // the host reads a received frame out of its store: the store answers one clock after the address is given
    if (rd_active) {
        if (++rd_wait == 2) {
            rd_buf[rd_i++] = top->h_rdata; rd_wait = 0;
            if (rd_i == rd_len) { rd_active = false; log_hr(); } else top->h_raddr = rd_i;
        }
    }
    if (top->h_valid) {
        if (rd_active) fprintf(out, "TIMEOUT %lu host-readout-overrun\n", (unsigned long)cyc);
        rd_id = top->h_rid; rd_dlc = top->h_rdlc; rd_len = LEN[rd_dlc]; rd_cyc = cyc; rd_i = 0; rd_wait = 0;
        top->h_raddr = 0; rd_active = rd_len > 0;
        if (!rd_active) log_hr();
    }
}

int main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    if (argc < 3) { fprintf(stderr, "usage: harness script record [+verilator+seed+N +verilator+rand+reset+2]\n"); return 2; }
    std::ifstream script(argv[1]);
    out = fopen(argv[2], "w");
    if (!script || !out) { fprintf(stderr, "cannot open the script or the record\n"); return 2; }
    top = new Vcan_regs2_tb;
    top->clk = 0; top->inj = 1; top->h_rst = 1; top->h_req = 0; top->h_we = 0; top->h_raddr = 0;
    top->h_id = 0; top->h_dlc = 0; top->h_brs = 0; top->h_waddr = 0; top->h_wdata = 0;
    for (int ch = 0; ch < 2; ch++) for (int f = 0; f < NIN; f++) set_in(ch, f, 0);
    std::string line;
    while (std::getline(script, line)) {
        std::istringstream s(line);
        std::string cmd; s >> cmd;
        if (cmd == "sec") { std::string n; s >> n; fprintf(out, "SEC %lu %s\n", (unsigned long)(cyc + 1), n.c_str()); }
        else if (cmd == "in") {
            int ch; std::string n; unsigned long v; s >> ch >> n >> v;
            int f = -1;
            for (int i = 0; i < NIN; i++) if (n == in_name[i]) f = i;
            if (f < 0 || ch < 0 || ch > 1) { fprintf(stderr, "bad input: %s\n", line.c_str()); return 2; }
            set_in(ch, f, (uint32_t)v);
            fprintf(out, "I %lu %d %s %lu\n", (unsigned long)(cyc + 1), ch, n.c_str(), v);
        }
        else if (cmd == "hrst") { int v; s >> v; top->h_rst = v; fprintf(out, "HRST %lu %d\n", (unsigned long)(cyc + 1), v); }
        else if (cmd == "tick") { long n; s >> n; for (long i = 0; i < n; i++) tick(); }
        else if (cmd == "tx") {
            int tag, dlc, brs; unsigned id; std::string hex; s >> tag >> std::hex >> id >> std::dec >> dlc >> brs >> hex;
            int n = LEN[dlc];
            for (int i = 0; i < n; i++) {
                top->h_we = 1; top->h_waddr = i; top->h_wdata = (uint8_t)std::stoul(hex.substr(2 * i, 2), nullptr, 16);
                tick();
            }
            top->h_we = 0; top->h_req = 1; top->h_id = id; top->h_dlc = dlc; top->h_brs = brs;
            done_flag = false; cur_tag = tag;
            fprintf(out, "T %lu %d %x %d %d %s\n", (unsigned long)(cyc + 1), tag, id, dlc, brs, hex.c_str());
            tick();
            top->h_req = 0;
        }
        else if (cmd == "waitdone") {
            long n, i = 0; s >> n;
            while (!done_flag && i++ < n) tick();
            if (!done_flag) fprintf(out, "TIMEOUT %lu waitdone\n", (unsigned long)cyc);
        }
        else if (cmd == "quiet") {
            long n, mx, i = 0; s >> n >> mx;
            quiet_n = 0;
            while (quiet_n < (uint64_t)n && i++ < mx) tick();
            if (quiet_n < (uint64_t)n) fprintf(out, "TIMEOUT %lu quiet\n", (unsigned long)cyc);
        }
        else if (cmd == "at") {
            int ch, st; long k, mx, i = 0; s >> ch >> st >> k >> mx;
            while (get_step(ch) != st && i++ < mx) tick();
            if (get_step(ch) != st) fprintf(out, "TIMEOUT %lu at\n", (unsigned long)cyc);
            for (long j = 0; j < k; j++) tick();
        }
        else if (cmd == "inj") {
            int tag; std::string lv; s >> tag >> lv;
            fprintf(out, "J %lu %zu %d\n", (unsigned long)(cyc + 1), lv.size(), tag);
            inj = lv; inj_pos = 0;
            for (size_t i = 0; i < lv.size(); i++) tick();
        }
        else if (cmd == "buslog") { int v; s >> v; buslog = v; }
        else if (cmd.empty() || cmd[0] == '#') {}
        else { fprintf(stderr, "bad command: %s\n", line.c_str()); return 2; }
    }
    fprintf(out, "END %lu\n", (unsigned long)cyc);
    fclose(out);
    top->final();
    delete top;
    return 0;
}
