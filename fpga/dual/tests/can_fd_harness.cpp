// The simulation side of test_can_fd.py: two copies of can_fd.v (node 0 and node 1) on one bus with a "tester",
// all on one clock. test_can_fd.py sends one command per line on standard input and reads the answer.
//
// The bus is dominant (0) if either node or the tester sends dominant. Each node can also be shown a level that is
// not the bus's ("override"), which is how a disturbance that only one node sees is made.
// A clock is called a "cycle" and they are numbered from 0. What the tester sends and what is overridden are kept
// as one byte per cycle, set ahead of time by the commands p and o.
//
// Commands (numbers in decimal, bytes in hex):
//   s i v                 node i's reset input = v
//   w i addr hh hh ...    write bytes into node i's store of bytes to send, one per cycle
//   q i id dlc brs        ask node i to send (tx_req for one cycle, the next one)
//   p t0 lvl n lvl n ...  the tester sends these levels from cycle t0 (lvl 0 = dominant), n cycles each
//   o mask t0 n lvl       for n cycles from t0 the nodes in mask (1 = node 0, 2 = node 1) see lvl whatever the bus is
//   r n stop              run up to n cycles; stop early on: 1 = node 0 starts driving dominant, 2 = a tx_done,
//                         4 = an rx_valid, 8 = an error, 16 = node 1 starts driving dominant, 32 = a busoff change
//   d i n                 read n received bytes from node i (one cycle each)
// Every command answers with lines and then a line holding only ".". r answers with everything that happened since
// the last r:  T i cycle level   node i's can_tx has this level from this cycle on
//              D i cycle         tx_done          V i cycle id dlc   rx_valid          E i cycle   error
//              C i cycle tec rec passive busoff   one of these four changed
//              R cycle reason    where the run stopped and why (0 = it ran out)
#include "Vcan_fd.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sstream>
#include <string>
#include <vector>

static Vcan_fd *d[2];
static std::vector<uint8_t> tl;   // per cycle: bit 0 tester dominant; bits 1,2 node 0 override on, level; bits 3,4 node 1
static uint64_t cyc = 0;
static int prev_tx[2] = {1, 1}, prev_cnt[2] = {0, 0};
static std::string ev;
static int hit = 0;

static void need(uint64_t n) { if (tl.size() < n) tl.resize(n + 4096, 0); }

static void step() {
    uint8_t f = cyc < tl.size() ? tl[cyc] : 0;
    int bus = d[0]->can_tx & d[1]->can_tx & !(f & 1);
    for (int i = 0; i < 2; i++) {
        int on = (f >> (1 + 2 * i)) & 1, lvl = (f >> (2 + 2 * i)) & 1;
        d[i]->can_rx = on ? lvl : bus;
    }
    for (int i = 0; i < 2; i++) { d[i]->clk = 0; d[i]->eval(); }
    for (int i = 0; i < 2; i++) { d[i]->clk = 1; d[i]->eval(); }
    for (int i = 0; i < 2; i++) { d[i]->tx_req = 0; d[i]->tx_we = 0; }
    cyc++;
    char s[96];
    for (int i = 0; i < 2; i++) {
        if (d[i]->can_tx != prev_tx[i]) {
            prev_tx[i] = d[i]->can_tx;
            snprintf(s, sizeof s, "T %d %llu %d\n", i, (unsigned long long)cyc, prev_tx[i]); ev += s;
            if (!prev_tx[i]) hit |= (i == 0) ? 1 : 16;
        }
        if (d[i]->tx_done) { snprintf(s, sizeof s, "D %d %llu\n", i, (unsigned long long)cyc); ev += s; hit |= 2; }
        if (d[i]->rx_valid) {
            snprintf(s, sizeof s, "V %d %llu %d %d\n", i, (unsigned long long)cyc, (int)d[i]->rx_id, (int)d[i]->rx_dlc);
            ev += s; hit |= 4;
        }
        if (d[i]->error) { snprintf(s, sizeof s, "E %d %llu\n", i, (unsigned long long)cyc); ev += s; hit |= 8; }
        int c = d[i]->tec | (d[i]->rec << 9) | (d[i]->passive << 17) | (d[i]->busoff << 18);
        if (c != prev_cnt[i]) {
            if ((c ^ prev_cnt[i]) >> 18) hit |= 32;
            prev_cnt[i] = c;
            snprintf(s, sizeof s, "C %d %llu %d %d %d %d\n", i, (unsigned long long)cyc, (int)d[i]->tec, (int)d[i]->rec,
                     (int)d[i]->passive, (int)d[i]->busoff);
            ev += s;
        }
    }
}

int main() {
    for (int i = 0; i < 2; i++) {
        d[i] = new Vcan_fd;
        d[i]->rst = 1; d[i]->can_rx = 1; d[i]->tx_req = 0; d[i]->tx_we = 0; d[i]->rx_raddr = 0; d[i]->clk = 0; d[i]->eval();
    }
    for (int k = 0; k < 4; k++) step();
    ev.clear();
    std::string line;
    char buf[1 << 16];
    while (fgets(buf, sizeof buf, stdin)) {
        std::istringstream in(buf);
        std::string c;
        in >> c;
        if (c == "s") { int i, v; in >> i >> v; d[i]->rst = v; }
        else if (c == "w") {
            int i, a; std::string h; in >> i >> a;
            while (in >> h) { d[i]->tx_we = 1; d[i]->tx_waddr = a++; d[i]->tx_wdata = strtol(h.c_str(), 0, 16); step(); }
        }
        else if (c == "q") { int i, id, dlc, brs; in >> i >> id >> dlc >> brs; d[i]->tx_req = 1; d[i]->tx_id = id; d[i]->tx_dlc = dlc; d[i]->tx_brs = brs; }
        else if (c == "p") {
            uint64_t t; int lvl; uint64_t n; in >> t;
            while (in >> lvl >> n) { need(t + n); for (uint64_t k = 0; k < n; k++) { if (lvl) tl[t + k] &= ~1; else tl[t + k] |= 1; } t += n; }
        }
        else if (c == "o") {
            int mask, lvl; uint64_t t, n; in >> mask >> t >> n >> lvl; need(t + n);
            for (int i = 0; i < 2; i++) if (mask & (1 << i))
                for (uint64_t k = 0; k < n; k++) { tl[t + k] &= ~(3 << (1 + 2 * i)); tl[t + k] |= (1 | (lvl << 1)) << (1 + 2 * i); }
        }
        else if (c == "r") {
            uint64_t n; int stop; in >> n >> stop; hit = 0;
            uint64_t k = 0;
            for (; k < n; k++) { step(); if (hit & stop) break; }
            fputs(ev.c_str(), stdout); ev.clear();
            printf("R %llu %d\n", (unsigned long long)cyc, hit & stop);
        }
        else if (c == "d") {
            int i, n; in >> i >> n; printf("B");
            for (int k = 0; k < n; k++) { d[i]->rx_raddr = k; step(); printf(" %02x", (int)d[i]->rx_rdata); }
            printf("\n");
        }
        printf(".\n"); fflush(stdout);
    }
    return 0;
}
