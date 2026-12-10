// A DRV8353RS as its serial port behaves, written from the datasheet (TI SLVSDY6A; pages in brackets), and the
// cases test_drv8353_cfg.py runs against ../rtl/drv8353_cfg.v. Nothing here is taken from the module under test.
//
// WHAT THE MODEL DOES
//   - the frame [p54, p55]: 16 bits, most significant first; bit 15 = 1 reads, 0 writes; 4 address bits; 11 data bits.
//     SDI is taken on the FALLING clock edge, SDO changes on the RISING one. The answer is 5 bits that mean nothing
//     (the model sends 0 1 0 1 0, so a master that used them would be caught), then the register's 11 bits; on a
//     write, what the register held BEFORE. A word with other than 16 clocks is ignored.
//   - every figure of the timing table [p18, 7.6] is CHECKED, and a word that breaks one is ignored as well as counted:
//       tREADY    1 ms after ENABLE rises before the port answers        tCLK      100 ns clock period
//       tCLKH     50 ns clock high                                       tCLKL     50 ns clock low
//       tSU_SDI   20 ns SDI steady before the falling edge               tH_SDI    30 ns SDI steady after it
//       tSU_nSCS  50 ns chip select low before the first rising edge     tH_nSCS   50 ns last falling edge to chip select high
//       tHI_nSCS  400 ns chip select high between words
//     and that the clock is low when chip select falls and when it rises [p54].
//   - SDO is open-drain [p54, p55]. Pulling low is good tD_SDO = 30 ns after the rising edge [p18]. Letting go is good
//     only when the board's pull-up has raised the wire: 0.93 x 4.7 kohm x C_BUS later (to 2.0 V of 3.3 V, the FPGA's
//     input-high level: Gowin DS1103 p68, LVCMOS33). C_BUS = 50 pF is an ALLOWANCE with no reference. Until a new
//     level is good the wire still reads as the old one.
//   - the registers [p56 to p63], with their reset values. ENABLE low puts them back to reset at once [p53, 8.4.1.1;
//     the part may take up to tSLEEP = 1 ms, p12: at once is the harder case for the master].
//     Register 3's LOCK field [p60]: writing 110b locks every register; 011b unlocks; while unlocked the field reads 011b.
//     Register 2's CLR_FLT bit clears itself [p59]. Registers 0 and 1 are read-only. A write to 7 or above is counted
//     as a fault of the master ("do not modify reserved registers", p56).
// NOT MODELLED: the gate drive itself, nFAULT, what a fault does, the analogue side of the pins, tDIS_nSCS, and what
// the part really does with a word that breaks a timing figure (here: ignores it, the worst for the master).
#include "Vdrv8353_cfg.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>

typedef long long ps;
static const ps TCK = 27778;                       // 36 MHz
static const ps NS = 1000;
static const ps T_READY = 1000000 * NS, T_CLK = 100 * NS, T_CLKH = 50 * NS, T_CLKL = 50 * NS, T_SU_SDI = 20 * NS,
                T_H_SDI = 30 * NS, T_D_SDO = 30 * NS, T_SU_NSCS = 50 * NS, T_H_NSCS = 50 * NS, T_HI_NSCS = 400 * NS;
static const double R_PULL = 4700.0, C_BUS = 50e-12;                       // board/dual/circuit.py; ALLOWANCE
static const ps T_RISE = (ps)(0.93 * R_PULL * C_BUS * 1e12);               // 219 ns

struct Frame { int rw, addr, data, clocks, taken; };

struct Drv8353 {
    int reg[8];
    bool locked = false, fault = false;
    bool en = false, cs = true, sclk = false, sdi = false;
    ps t_en = 0, t_cs_rise = -1000000 * NS, t_cs_fall = 0, t_rise = -1000000 * NS, t_fall = -1000000 * NS, t_sdi = -1000000 * NS;
    int nclk = 0, in = 0, out = 0;
    bool bad = false;                                  // this word broke a rule: it will be ignored
    bool line = true, line_was = true; ps line_good = 0;
    int corrupt_frame = -1, corrupt_bit = 0, frame_no = 0;
    std::map<std::string, int> broken;
    std::vector<Frame> frames;
    Drv8353() { defaults(); }
    void defaults() {
        reg[0] = 0; reg[1] = 0; reg[2] = 0x000;        // [p57, p58, p59]
        reg[3] = 0x3FF;                                // LOCK 011b, IDRIVEP 1111b, IDRIVEN 1111b [p60]
        reg[4] = 0x7FF;                                // CBC 1, TDRIVE 11b, 1111b, 1111b [p61]
        reg[5] = 0x169;                                // the TABLE's values [p62]; the figure on the same page says 0x15D
        reg[6] = 0x283;                                // VREF_DIV 1, CSA_GAIN 10b, SEN_LVL 11b [p63]
        reg[7] = 0; locked = false;
    }
    void broke(const char* what) { broken[what]++; bad = true; }
    void drive(bool level, ps t) {
        if (level == line) return;
        line_was = line; line = level; line_good = t + T_D_SDO + (level ? T_RISE : 0);
    }
    bool sdo(ps t) const { return t >= line_good ? line : line_was; }
    int status0() const { return fault ? 0x400 : 0; }
    // the pins as they are from time t on
    void step(ps t, bool en_now, bool cs_now, bool sclk_now, bool sdi_now) {
        if (en_now && !en) t_en = t;
        if (!en_now && en) { defaults(); nclk = 0; drive(true, t); }
        en = en_now;
        bool ready = en && t - t_en >= T_READY;
        if (sdi_now != sdi) {
            if (!cs && !cs_now && nclk > 0 && t - t_fall < T_H_SDI) broke("tH_SDI");
            t_sdi = t; sdi = sdi_now;
        }
        if (cs && !cs_now) {                           // chip select falls: a word begins
            bad = false; nclk = 0; in = 0; out = 0; t_cs_fall = t;
            if (!ready) broke("word before tREADY");
            if (sclk_now) broke("clock high when chip select falls");
            if (t - t_cs_rise < T_HI_NSCS) broke("tHI_nSCS");
        }
        if (!cs && !cs_now) {
            if (sclk_now && !sclk) {                   // rising edge: SDO changes
                if (nclk == 0 && t - t_cs_fall < T_SU_NSCS) broke("tSU_nSCS");
                if (nclk > 0 && t - t_fall < T_CLKL) broke("tCLKL");
                if (nclk > 0 && t - t_rise < T_CLK) broke("tCLK");
                t_rise = t; nclk++;
                if (ready) {
                    bool bit = nclk <= 5 ? (nclk % 2 == 0) : nclk <= 16 ? ((out >> (16 - nclk)) & 1) : true;
                    drive(bit, t);
                }
            }
            if (!sclk_now && sclk) {                   // falling edge: SDI is taken
                if (t - t_rise < T_CLKH) broke("tCLKH");
                if (t - t_sdi < T_SU_SDI) broke("tSU_SDI");
                t_fall = t;
                if (nclk <= 16) in = (in << 1) | (sdi_now ? 1 : 0);
                if (nclk == 5) {
                    int addr = in & 15;
                    out = addr == 0 ? status0() : addr < 8 ? reg[addr] : 0;
                    if (frame_no == corrupt_frame) out ^= 1 << corrupt_bit;
                }
            }
        }
        if (!cs && cs_now) {                           // chip select rises: the word ends
            if (sclk_now || sclk) broke("clock high when chip select rises");       // high now, or until this very moment
            if (nclk > 0 && t - t_fall < T_H_NSCS) broke("tH_nSCS");
            if (nclk != 16) broke("not 16 clocks");
            int rw = (in >> 15) & 1, addr = (in >> 11) & 15, data = in & 0x7FF;
            bool taken = ready && !bad;
            if (taken && !rw) {
                if (addr >= 7) { broke("write to a register that is not in the map"); }
                else if (addr >= 2) {
                    if (addr == 3) {
                        int lock = (data >> 8) & 7;
                        if (!locked && lock == 6) { locked = true; reg[3] = data; }
                        else if (locked && lock == 3) { locked = false; reg[3] = (reg[3] & 0xFF) | 0x300; }
                        else if (!locked) reg[3] = (data & 0xFF) | 0x300;
                    } else if (!locked) reg[addr] = data;
                    else if (addr == 2) reg[2] = (reg[2] & ~7) | (data & 7);
                    reg[2] &= ~1;                      // CLR_FLT clears itself
                }
            }
            frames.push_back({rw, addr, data, nclk, taken ? 1 : 0});
            frame_no++; t_cs_rise = t; drive(true, t);
        }
        cs = cs_now; sclk = sclk_now;
    }
};

struct Bench {
    Vdrv8353_cfg dut;
    Drv8353 drv;
    long n = 0;
    bool en = false, go = false;
    int stuck = -1;                                    // 0 or 1: the wire held there whatever the driver does
    bool ok_ever = false, fail_ever = false, ok_and_busy = false, ok_and_fail = false;
    long first_ok = -1, go_at = -1;
    std::vector<std::pair<int, int>> reads;
    Bench() { dut.clk = 0; dut.rst = 1; dut.go = 0; dut.miso = 1; for (int i = 0; i < 4; i++) clock(); dut.rst = 0; }
    void clock() {
        ps t = n * TCK;
        dut.go = go;
        dut.miso = stuck >= 0 ? stuck : (drv.sdo(t) ? 1 : 0);
        dut.clk = 0; dut.eval(); dut.clk = 1; dut.eval();
        drv.step(t, en, dut.cs_n, dut.sclk, dut.mosi);
        if (dut.ok) { ok_ever = true; if (first_ok < 0) first_ok = n; }
        if (dut.fail) fail_ever = true;
        if (dut.ok && dut.busy) ok_and_busy = true;
        if (dut.ok && dut.fail) ok_and_fail = true;
        if (dut.rd_valid) reads.push_back({(int)dut.rd_addr, (int)dut.rd_data});
        n++;
    }
    void run(long k) { for (long i = 0; i < k; i++) clock(); }
    void wait_end(long most) { for (long i = 0; i < most && dut.busy; i++) clock(); }
    void start() { go = true; go_at = n; }
    void report() {
        printf("ok=%d\nfail=%d\nbusy=%d\nok_ever=%d\nfail_ever=%d\nok_and_busy=%d\nok_and_fail=%d\n", (int)dut.ok, (int)dut.fail, (int)dut.busy,
               (int)ok_ever, (int)fail_ever, (int)ok_and_busy, (int)ok_and_fail);
        printf("cs_n=%d\nsclk=%d\n", (int)dut.cs_n, (int)dut.sclk);
        printf("regs=%03x %03x %03x %03x %03x\n", drv.reg[2], drv.reg[3], drv.reg[4], drv.reg[5], drv.reg[6]);
        printf("frames=");
        for (auto& f : drv.frames) printf("%c%d:%03x/%d%s ", f.rw ? 'R' : 'W', f.addr, f.data, f.clocks, f.taken ? "" : "!");
        printf("\nreads=");
        for (auto& r : reads) printf("%d:%03x ", r.first, r.second);
        printf("\nbroken=");
        for (auto& b : drv.broken) printf("[%s x%d] ", b.first.c_str(), b.second);
        printf("\nclocks_to_ok=%ld\n", first_ok < 0 ? -1 : first_ok - go_at);
    }
};

static const long WAKE = 43200;                        // clocks: 1.2 ms, as channel_core.v waits (WAKE = 24 periods of 50 us)
static const long MOST = 20000;                        // clocks: more than three times the sequence

int main(int argc, char** argv) {
    std::string what = argc > 1 ? argv[1] : "normal";
    Bench b;
    if (what == "normal" || what == "stuck0" || what == "stuck1" || what == "fault" || what == "corrupt") {
        if (what == "stuck0") b.stuck = 0;
        if (what == "stuck1") b.stuck = 1;
        if (what == "fault") b.drv.fault = true;
        if (what == "corrupt") { b.drv.corrupt_frame = atoi(argv[2]); b.drv.corrupt_bit = atoi(argv[3]); }
        b.en = true; b.run(WAKE); b.start(); b.run(1); b.wait_end(MOST);
        size_t words = b.drv.frames.size();
        b.run(MOST);                                   // afterwards the wires must stay quiet
        printf("words_after_end=%zu\n", b.drv.frames.size() - words);
    } else if (what == "early") {                      // go only 0.5 ms after ENABLE: the port does not answer yet
        b.en = true; b.run(18000); b.start(); b.run(1); b.wait_end(MOST); b.run(MOST);
    } else if (what == "drop") {                       // ENABLE (and go with it) falls in the middle of the sequence
        b.en = true; b.run(WAKE); b.start(); b.run(atol(argv[2]));
        printf("busy_at_drop=%d\n", (int)b.dut.busy);
        b.en = false; b.go = false; b.run(3600);       // 0.1 ms
        printf("after_drop_regs=%03x %03x %03x %03x %03x\nafter_drop_ok=%d\nafter_drop_busy=%d\nafter_drop_cs_n=%d\nok_before_second=%d\n",
               b.drv.reg[2], b.drv.reg[3], b.drv.reg[4], b.drv.reg[5], b.drv.reg[6], (int)b.dut.ok, (int)b.dut.busy, (int)b.dut.cs_n, (int)b.ok_ever);
        b.en = true; b.run(WAKE); b.start(); b.run(1); b.wait_end(MOST);
    } else if (what == "again") {                      // ENABLE falls AFTER a good configuration, then the same again
        b.en = true; b.run(WAKE); b.start(); b.run(1); b.wait_end(MOST);
        printf("first_ok=%d\nfirst_regs=%03x %03x %03x %03x %03x\n", (int)b.dut.ok, b.drv.reg[2], b.drv.reg[3], b.drv.reg[4], b.drv.reg[5], b.drv.reg[6]);
        b.en = false; b.go = false; b.run(2);
        printf("after_drop_ok=%d\n", (int)b.dut.ok);
        b.run(3600);
        printf("after_drop_regs=%03x %03x %03x %03x %03x\n", b.drv.reg[2], b.drv.reg[3], b.drv.reg[4], b.drv.reg[5], b.drv.reg[6]);
        b.first_ok = -1;
        b.en = true; b.run(WAKE); b.start(); b.run(1); b.wait_end(MOST);
    } else if (what == "blip") {                       // go low for a few clocks in mid-word, ENABLE staying high
        b.en = true; b.run(WAKE); b.start(); b.run(atol(argv[2]));
        b.go = false; b.run(atol(argv[3])); b.first_ok = -1; b.ok_ever = false; b.start(); b.run(1); b.wait_end(MOST);
    } else { fprintf(stderr, "unknown case %s\n", what.c_str()); return 2; }
    b.report();
    return 0;
}
