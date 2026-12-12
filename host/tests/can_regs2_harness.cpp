// The simulation side of verilog_bus.py: ONE can_regs2.v (with the can_fd.v inside it) and a "tester" on one bus,
// on one clock. verilog_bus.py sends one command per line on standard input and reads the answer.
//
// The bus is dominant (0) if the module or the tester sends dominant; the module's can_rx is the bus.
// Commands (numbers in decimal):
//   s v n          rst = v, then n clocks
//   i name value   set one of the module's inputs (status, id, iq, angle, speed, position, vbus, ident_*)
//   l name         hold ident_load, ident_load_m or ident_load_f high for one clock
//   p 0110...      the tester sends these levels, one per clock (0 = dominant). Answer: "T " and the module's can_tx
//                  level at each of those clocks
//   o              Answer: "O " and name=value for every output register, then how many clocks clear_fault,
//                  heartbeat and ident_start have been high since the last o
// Every answer ends with a line holding only ".".
#include "Vcan_regs2.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sstream>
#include <string>

static Vcan_regs2 *d;
static int tester = 1, n_clear = 0, n_beat = 0, n_ident = 0;

static int step() {
    d->can_rx = tester & d->can_tx;
    d->clk = 0; d->eval();
    d->clk = 1; d->eval();
    n_clear += d->clear_fault; n_beat += d->heartbeat; n_ident += d->ident_start;
    return d->can_tx;
}

static bool set(const std::string &n, long v) {
#define IN(x) if (n == #x) { d->x = v; return true; }
    IN(status) IN(id) IN(iq) IN(angle) IN(speed) IN(position) IN(vbus) IN(proof_word) IN(temp_board) IN(temp_motor) IN(speed_guard_word) IN(pack_word) IN(draw_limit) IN(measured_bus) IN(return_limit) IN(budget) IN(effective_limit)
    IN(ident_kff) IN(ident_pairs) IN(ident_offset) IN(ident_dir) IN(ident_kp) IN(ident_ki) IN(ident_dv) IN(ident_di)
    IN(ident_dvq) IN(ident_ds) IN(ident_tau) IN(ident_moved) IN(ident_flags)
    IN(ident_load) IN(ident_load_m) IN(ident_load_f)
#undef IN
    return false;
}

int main() {
    d = new Vcan_regs2;
    d->rst = 1; d->can_rx = 1; d->clk = 0;
    d->ident_load = 0; d->ident_load_m = 0; d->ident_load_f = 0;
    d->eval();
    static char buf[1 << 20];
    while (fgets(buf, sizeof buf, stdin)) {
        std::istringstream in(buf);
        std::string c;
        in >> c;
        if (c == "s") { int v, n; in >> v >> n; d->rst = v; tester = 1; for (int k = 0; k < n; k++) step(); }
        else if (c == "i") { std::string n; long v; in >> n >> v; if (!set(n, v)) printf("E no input %s\n", n.c_str()); }
        else if (c == "l") { std::string n; in >> n; if (!set(n, 1)) printf("E no input %s\n", n.c_str()); tester = 1; step(); set(n, 0); }
        else if (c == "p") {
            std::string lv; in >> lv;
            std::string out; out.reserve(lv.size());
            for (char ch : lv) { tester = (ch != '0'); out.push_back(step() ? '1' : '0'); }
            tester = 1;
            printf("T %s\n", out.c_str());
        }
        else if (c == "o") {
#define OUT(x) printf(" " #x "=%d", (int)d->x);
            printf("O");
            OUT(run_req) OUT(iq_cmd) OUT(id_cmd) OUT(kp) OUT(ki) OUT(target) OUT(g1) OUT(g2) OUT(aux) OUT(pairs) OUT(offset)
            OUT(dir) OUT(i_test) OUT(kff) OUT(batt_max) OUT(regen_max) OUT(i_max) OUT(speed_max)
#undef OUT
            printf(" clear_fault=%d heartbeat=%d ident_start=%d\n", n_clear, n_beat, n_ident);
            n_clear = n_beat = n_ident = 0;
        }
        else printf("E unknown command\n");
        printf(".\n"); fflush(stdout);
    }
    return 0;
}
