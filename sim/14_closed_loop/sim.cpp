// The closed loop: the FPGA design itself (Verilog, turned into C++ by Verilator) runs against a model of the
// two-channel board and two motors. Three things are stepped together, once per FPGA clock (27.8 ns):
//
//   1. THE FPGA DESIGN  fpga/dual/rtl/dual_top.v and what it uses, unchanged, compiled by Verilator.
//   2. THE BOARD        built by build/board_gen.hpp, which netlist.py writes from board/dual/circuit.py.
//                       Resistors, capacitors, inductors, switches and diodes are solved as a circuit (below).
//                       The chips are behavioural models with their datasheet figures (netlist.py, PART).
//   3. THE MOTORS       each a winding resistance and inductance per phase IN the circuit, a back-EMF source per
//                       phase set from the rotor's angle and speed, and a rotor with inertia, friction and a load.
//
// The circuit solver. Every node's voltage is found each step from Kirchhoff's current law ("modified nodal
// analysis"), with the backward Euler rule for capacitors and inductors: a capacitor is a conductance C/h with a
// current source that remembers its last voltage, an inductor a conductance h/L with a source that remembers its
// current. A switch is a conductance that is large or tiny. A diode is a switch with a voltage step, and its state
// is found by solving, checking each diode against its own current or voltage, and solving again until none
// disagrees. The matrix depends only on which switches and diodes are on, so its factors are kept per pattern.
// run.py checks this solver against ngspice on the same circuit.
//
// What one clock of delay means here: a chip sees the pins as the FPGA left them at the last clock edge and the
// FPGA sees the chip's answer at the next. That is 27.8 ns for paths whose real delays are 5 to 16 ns.
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
#ifndef SOLVER_ONLY
#include "Vdual_top.h"
#include "Vdual_top___024root.h"
#include "verilated.h"
#endif
#include "board_gen.hpp"

static const double CLK = 36e6, H = 1.0 / CLK, PI = 3.14159265358979323846;

// ------------------------------------------------------------------------------------------------ the circuit
struct Solver {
    struct Res { int a, b; double g; };
    struct Cap { int a, b; double g, v; };
    struct Ind { int a, b; double g, i; };
    struct Src { int a, b; double v; };
    struct Sw  { int a, b; double g; bool on; };
    struct Dio { int a, k; double vf, g; bool on; };
    std::map<std::string, int> index;
    std::vector<std::string> names;
    std::vector<Res> res; std::vector<Cap> cap; std::vector<Ind> ind; std::vector<Src> src; std::vector<Sw> sw; std::vector<Dio> dio;
    int nn = 0, N = 0;
    std::vector<double> x, rhs;
    struct LU { std::vector<double> a; std::vector<int> p; };
    std::unordered_map<uint64_t, LU> cache;
    long factorings = 0, resolves = 0, stuck = 0;

    int node(const std::string& s) {
        if (s == "GND") return -1;
        auto it = index.find(s);
        if (it != index.end()) return it->second;
        index[s] = nn; names.push_back(s);
        return nn++;
    }
    double v(int i) const { return i < 0 ? 0.0 : x[i]; }
    void changed() { cache.clear(); }          // a resistor's value was changed mid-run (the rig's battery lead): the kept factors are stale
    void finish() { N = nn + (int)src.size(); x.assign(N, 0.0); rhs.assign(N, 0.0); if (sw.size() + dio.size() > 64) { fprintf(stderr, "more than 64 switches and diodes\n"); exit(2); } }
    uint64_t mask() const {
        uint64_t m = 0; int k = 0;
        for (auto& s : sw) m |= (uint64_t)s.on << k++;
        for (auto& d : dio) m |= (uint64_t)d.on << k++;
        return m;
    }
    const LU& factors(uint64_t m) {
        auto it = cache.find(m);
        if (it != cache.end()) return it->second;
        LU& f = cache[m];
        f.a.assign((size_t)N * N, 0.0); f.p.resize(N);
        auto G = [&](int a, int b, double g) {
            if (a >= 0) f.a[(size_t)a * N + a] += g;
            if (b >= 0) f.a[(size_t)b * N + b] += g;
            if (a >= 0 && b >= 0) { f.a[(size_t)a * N + b] -= g; f.a[(size_t)b * N + a] -= g; }
        };
        for (auto& r : res) G(r.a, r.b, r.g);
        for (auto& c : cap) G(c.a, c.b, c.g);
        for (auto& l : ind) G(l.a, l.b, l.g);
        for (auto& s : sw) G(s.a, s.b, s.on ? s.g : 1e-9);
        for (auto& d : dio) G(d.a, d.k, d.on ? d.g : 1e-9);
        for (int i = 0; i < nn; i++) f.a[(size_t)i * N + i] += 1e-12;         // nothing is left with no path at all
        for (size_t k = 0; k < src.size(); k++) {
            int r = nn + (int)k;
            if (src[k].a >= 0) { f.a[(size_t)r * N + src[k].a] = 1; f.a[(size_t)src[k].a * N + r] = 1; }
            if (src[k].b >= 0) { f.a[(size_t)r * N + src[k].b] = -1; f.a[(size_t)src[k].b * N + r] = -1; }
        }
        for (int c = 0; c < N; c++) {                                            // LU with row exchanges
            int best = c; double big = std::fabs(f.a[(size_t)c * N + c]);
            for (int r = c + 1; r < N; r++) if (std::fabs(f.a[(size_t)r * N + c]) > big) { big = std::fabs(f.a[(size_t)r * N + c]); best = r; }
            f.p[c] = best;
            if (best != c) for (int k = 0; k < N; k++) std::swap(f.a[(size_t)c * N + k], f.a[(size_t)best * N + k]);
            double d = f.a[(size_t)c * N + c];
            if (d == 0) { fprintf(stderr, "the circuit's matrix is singular\n"); exit(2); }
            for (int r = c + 1; r < N; r++) {
                double m2 = f.a[(size_t)r * N + c] / d;
                if (m2 == 0) continue;
                f.a[(size_t)r * N + c] = m2;
                double* rr = &f.a[(size_t)r * N]; const double* cc = &f.a[(size_t)c * N];
                for (int k = c + 1; k < N; k++) rr[k] -= m2 * cc[k];
            }
        }
        factorings++;
        return f;
    }
    void solve() {
        std::fill(rhs.begin(), rhs.end(), 0.0);
        for (auto& c : cap) { double i = c.g * c.v; if (c.a >= 0) rhs[c.a] += i; if (c.b >= 0) rhs[c.b] -= i; }
        for (auto& l : ind) { if (l.a >= 0) rhs[l.a] -= l.i; if (l.b >= 0) rhs[l.b] += l.i; }
        for (auto& d : dio) if (d.on) { double i = d.vf * d.g; if (d.a >= 0) rhs[d.a] += i; if (d.k >= 0) rhs[d.k] -= i; }
        for (size_t k = 0; k < src.size(); k++) rhs[nn + k] = src[k].v;
        const LU& f = factors(mask());
        x = rhs;
        for (int c = 0; c < N; c++) if (f.p[c] != c) std::swap(x[c], x[f.p[c]]);      // every row exchange first: whole rows were exchanged
        for (int c = 0; c < N; c++) {
            double xc = x[c];
            if (xc != 0) for (int r = c + 1; r < N; r++) x[r] -= f.a[(size_t)r * N + c] * xc;
        }
        for (int r = N - 1; r >= 0; r--) {
            const double* rr = &f.a[(size_t)r * N]; double s = x[r];
            for (int k = r + 1; k < N; k++) s -= rr[k] * x[k];
            x[r] = s / rr[r];
        }
    }
    void step() {
        for (int pass = 0; ; pass++) {
            solve();
            int wrong = 0;
            for (auto& d : dio) {
                double vak = v(d.a) - v(d.k);
                if (d.on && (vak - d.vf) * d.g < -1e-9) { d.on = false; wrong++; }
                else if (!d.on && vak > d.vf + 1e-9) { d.on = true; wrong++; }
            }
            if (!wrong) break;
            resolves++;
            if (pass == 40) { stuck++; break; }
        }
        for (auto& c : cap) c.v = v(c.a) - v(c.b);
        for (auto& l : ind) l.i += l.g * (v(l.a) - v(l.b));
    }
};

// ------------------------------------------------------------------------------------------------ the board
struct Sig { int kind, idx; };            // kind 0: always 0, 1: always 1, 2: a logic net, 3: an analog node

struct Board {
    Solver s;
    std::map<std::string, int> dindex; std::vector<char> d;      // the logic nets
    int dnet(const std::string& n) { auto it = dindex.find(n); if (it != dindex.end()) return it->second; dindex[n] = (int)d.size(); d.push_back(0); return (int)d.size() - 1; }
    Sig lo() { return {0, 0}; } Sig hi() { return {1, 0}; }
    Sig dig(const std::string& n) { return {2, dnet(n)}; }
    Sig ana(const std::string& n) { return {3, s.node(n)}; }
    bool read(Sig g) const { return g.kind == 0 ? false : g.kind == 1 ? true : g.kind == 2 ? d[g.idx] != 0 : s.v(g.idx) > RAIL / 2; }

    // ---- plain parts
    void R(const std::string&, const std::string& a, const std::string& b, double ohm) { s.res.push_back({s.node(a), s.node(b), 1 / ohm}); }
    void C(const std::string&, const std::string& a, const std::string& b, double f) { s.cap.push_back({s.node(a), s.node(b), f / H, 0}); }
    void Cesr(const std::string& n, const std::string& a, const std::string& b, double f, double esr) { R(n, a, n + "#", esr); C(n, n + "#", b, f); }
    int L(const std::string&, const std::string& a, const std::string& b, double h) { s.ind.push_back({s.node(a), s.node(b), H / h, 0}); return (int)s.ind.size() - 1; }
    int V(const std::string&, const std::string& a, const std::string& b, double volts) { s.src.push_back({s.node(a), s.node(b), volts}); return (int)s.src.size() - 1; }
    int SW(const std::string& a, const std::string& b, double ohm) { s.sw.push_back({s.node(a), s.node(b), 1 / ohm, false}); return (int)s.sw.size() - 1; }

    // ---- MOSFETs: a switch from drain to source, and the diode every MOSFET has from source to drain
    struct Fet { std::string ref, gate; int sw, drain, source; };
    std::vector<Fet> fets;
    std::map<std::string, char> gate;                             // gate net -> on or off, set by the gate driver
    void fet(const std::string& ref, const std::string& g, const std::string& dr, const std::string& so) {
        fets.push_back({ref, g, SW(dr, so, FET_RON), s.node(dr), s.node(so)});
        s.dio.push_back({s.node(so), s.node(dr), FET_DIODE_V, 1 / FET_DIODE_R, false});
        gate[g] = 0;
    }
    // ---- current amplifier (INA240): output = middle of its two reference pins + gain x (IN+ - IN-), one pole, slew limit, rails
    struct Amp { int out, inp, inn, r1, r2, vs; bool stuck; };   // stuck: a fault of lesson 21, the output sits at mid-supply (reads 0 A)
    std::vector<Amp> amps;
    void amp(const std::string& ref, const std::string& out, const std::string& inp, const std::string& inn, const std::string& r1, const std::string& r2, const std::string& vs) {
        amps.push_back({V(ref, out, "GND", RAIL / 2), s.node(inp), s.node(inn), s.node(r1), s.node(r2), s.node(vs), false});
    }
    // ---- analog switch (SN74LVC1G66)
    struct Sw66 { int sw, ctrl; };
    std::vector<Sw66> sw66s;
    void sw66(const std::string&, const std::string& a, const std::string& b, const std::string& ctrl) { sw66s.push_back({SW(a, b, SW_RON), s.node(ctrl)}); }
    // ---- comparator (LM339LV): its output pulls low while IN+ is below IN-, after its delay
    struct Cmp { int sw, inp, inn; std::deque<char> line; };
    std::vector<Cmp> cmps;
    void cmp(const std::string&, const std::string& out, const std::string& inp, const std::string& inn) {
        cmps.push_back({SW(out, "GND", CMP_RON), s.node(inp), s.node(inn), std::deque<char>((size_t)std::lround(CMP_DELAY / H), 0)});
    }
    // ---- logic
    struct Gate { int kind, out, out2; Sig a, b, c, e; bool last, q, schmitt; double t, tw; };   // 0 and, 1 inverter, 2 flip-flop, 3 one-shot
    std::vector<Gate> gates;
    void and2(const std::string&, const std::string& y, Sig a, Sig b) { gates.push_back({0, dnet(y), -1, a, b, {}, {}, false, false, false, 0, 0}); }
    void inv(const std::string&, const std::string& y, Sig a) { gates.push_back({1, dnet(y), -1, a, {}, {}, {}, false, false, true, 0, 0}); }
    // The flip-flop starts SET (tripped): its datasheet does not say how it wakes, and this is the case the FPGA must handle.
    void dff(const std::string&, Sig clk, Sig dd, Sig pre_n, Sig clr_n, const std::string& q, const std::string& qn) { gates.push_back({2, dnet(q), dnet(qn), clk, dd, pre_n, clr_n, false, true, false, 0, 0}); }
    void oneshot(const std::string&, Sig b, const std::string& q, double tw) { gates.push_back({3, dnet(q), -1, b, {}, {}, {}, false, false, false, 0, tw}); }
    void combinational() {
        for (int pass = 0; pass < 3; pass++)
            for (auto& g : gates) {
                if (g.kind == 0) d[g.out] = read(g.a) && read(g.b);
                else if (g.kind == 1) {
                    if (g.a.kind == 3) { double vin = s.v(g.a.idx); if (vin > SCHMITT_UP) g.schmitt = true; else if (vin < SCHMITT_DOWN) g.schmitt = false; d[g.out] = !g.schmitt; }
                    else d[g.out] = !read(g.a);
                } else if (g.kind == 2) { d[g.out] = g.q; d[g.out2] = !g.q; }
                else d[g.out] = g.t > 0;
            }
    }
    void logic() {
        combinational();
        for (auto& g : gates) {
            if (g.kind == 2) {
                bool clk = read(g.a);
                if (!read(g.c)) g.q = true; else if (!read(g.e)) g.q = false; else if (clk && !g.last) g.q = read(g.b);
                g.last = clk;
            } else if (g.kind == 3) {
                bool b = read(g.a);
                if (b && !g.last) g.t = g.tw; else if (g.t > 0) g.t -= H;
                g.last = b;
            }
        }
        combinational();
    }
    // ---- gate driver (DRV8353, six-command mode, its reset state). SLVSDY6A p30 table 1.
    struct Drv { Sig en; int nfault; std::array<Sig, 6> in; std::array<std::string, 6> g; double awake; std::deque<std::array<char, 6>> line; std::array<int, 6> off_for; double low_for; };
    std::vector<Drv> drvs;
    // HOW LONG AFTER ENABLE GOES LOW THE GATES GO OFF. The datasheet gives one figure: "turnoff time, ENABLE = 0 V to device
    // sleep mode", 1 ms AT MOST (SLVSDY6A p12, tSLEEP), and a low pulse of 5 to 40 us is a fault reset, not a stop (p12,
    // p54). Lessons 14 to 16 take it as at once (0, the default here). Lesson 21 also runs the full millisecond: the
    // rig's figure "drv_sleep". While it lasts the driver is taken to go on obeying its six commands (an ASSUMPTION:
    // the datasheet does not say what the gates do in that time).
    double drv_sleep = 0;
    void drv(const std::string&, Sig en, const std::string& nfault, std::array<Sig, 6> in, std::array<std::string, 6> g) {
        drvs.push_back({en, dnet(nfault), in, g, 0, std::deque<std::array<char, 6>>((size_t)std::lround(DRV_TPD / H), std::array<char, 6>{}), {}, 1.0});
        drvs.back().off_for.fill(1000);
    }
    void drivers() {
        int dead = (int)std::lround(DRV_DEAD / H);
        for (auto& v : drvs) {
            d[v.nfault] = 1;
            bool pin = read(v.en);
            v.low_for = pin ? 0 : v.low_for + H;
            bool en = pin || v.low_for <= drv_sleep;
            v.awake = en ? v.awake + H : 0;
            std::array<char, 6> want{};
            for (int p = 0; p < 3; p++) {
                bool h = read(v.in[2 * p]), l = read(v.in[2 * p + 1]);
                want[2 * p] = en && v.awake >= DRV_WAKE && h && !l;
                want[2 * p + 1] = en && v.awake >= DRV_WAKE && l && !h;
            }
            v.line.push_back(want);
            std::array<char, 6> now = v.line.front(); v.line.pop_front();
            for (int k = 0; k < 6; k++) {
                char& g = gate[v.g[k]];
                int other = k ^ 1;
                if (!en || !now[k]) g = 0;
                else if (!gate[v.g[other]] && v.off_for[other] >= dead) g = 1;
            }
            for (int k = 0; k < 6; k++) v.off_for[k] = gate[v.g[k]] ? 0 : v.off_for[k] + 1;
        }
        for (auto& f : fets) s.sw[f.sw].on = gate[f.gate];
    }
    // ---- converter (ADS7038). SBAS979C: frames p23 and p26, registers p30 to p37. What is modelled is what the
    // FPGA's link uses: register writes, on-the-fly input selection, sampling on the rising chip select, a 12-bit
    // result in the next frame, and inputs used as push-pull or open-drain outputs. No noise, no offset.
    struct Adc {
        std::string ref; Sig sclk, cs, sdi; int sdo, avdd; std::array<int, 8> ain; std::array<bool, 8> wired; std::array<int, 8> gsw, gsrc;
        uint8_t reg[256] = {0}; bool cs_was = true, sclk_was = false, bit = false; uint32_t in = 0; int nbits = 0, pos = 0, mux = 0, result = 0;
        long samples = 0, writes = 0, bad_outputs = 0;
    };
    std::vector<Adc> adcs;
    void adc(const std::string& ref, Sig sclk, Sig cs, Sig sdi, const std::string& sdo, const std::string& avdd, std::array<std::string, 8> ain) {
        Adc a; a.ref = ref; a.sclk = sclk; a.cs = cs; a.sdi = sdi; a.sdo = dnet(sdo); a.avdd = s.node(avdd);
        for (int i = 0; i < 8; i++) {
            a.wired[i] = !ain[i].empty(); a.ain[i] = a.wired[i] ? s.node(ain[i]) : -1; a.gsw[i] = a.gsrc[i] = -1;
            if (a.wired[i] && ain[i] != "GND" && (i == 5 || i == 6)) {       // the two pins the board uses as outputs
                std::string inner = ref + "#out" + std::to_string(i);
                a.gsrc[i] = V(inner, inner, "GND", 0); a.gsw[i] = SW(inner, ain[i], GPO_R);
            }
        }
        adcs.push_back(a);
    }
    void converters() {
        for (auto& a : adcs) {
            bool cs = read(a.cs), sclk = read(a.sclk), sdi = read(a.sdi);
            if (a.cs_was && !cs) { a.nbits = 0; a.in = 0; a.pos = 11; a.bit = (a.result >> 11) & 1; }
            if (!cs) {
                if (sclk && !a.sclk_was) { a.in = (a.in << 1) | (sdi ? 1u : 0u); a.nbits++; }
                if (!sclk && a.sclk_was) { a.pos--; a.bit = a.pos >= 0 ? (a.result >> a.pos) & 1 : 0; }
            }
            if (!a.cs_was && cs) {
                if (a.nbits == 24 && (a.in >> 16) == 0x08) { a.reg[(a.in >> 8) & 0xff] = a.in & 0xff; a.writes++; }
                else if ((a.reg[0x10] & 3) == 2 && a.nbits >= 5) { uint32_t first = a.in >> (a.nbits - 5); if (first & 0x10) a.mux = first & 7; }
                double full = s.v(a.avdd), vin = (a.reg[0x05] >> a.mux) & 1 ? 0.0 : s.v(a.ain[a.mux]);
                long code = full > 0 ? (long)std::floor(vin / full * 4096.0) : 0;
                a.result = (int)(code < 0 ? 0 : code > 4095 ? 4095 : code);
                a.samples++;
            }
            a.cs_was = cs; a.sclk_was = sclk;
            if (!cs) d[a.sdo] = a.bit;                                    // it lets go of the wire when not selected
            for (int i = 0; i < 8; i++) {
                bool out = ((a.reg[0x05] >> i) & 1) && ((a.reg[0x07] >> i) & 1), high = (a.reg[0x0B] >> i) & 1, push = (a.reg[0x09] >> i) & 1;
                if (a.gsw[i] >= 0) { s.src[a.gsrc[i]].v = high ? s.v(a.avdd) : 0.0; s.sw[a.gsw[i]].on = out && (push || !high); }
                else if (out && a.wired[i] && a.ain[i] == -1 && high && push) a.bad_outputs++;    // an output driven high into ground
            }
        }
    }
    void pullups(const std::vector<int>& nets) { for (int n : nets) d[n] = 1; }
    // ---- the analog chips, from the node voltages of the step before
    void analog_chips() {
        double tau = 1 / (2 * PI * AMP_BW), k = 1 - std::exp(-H / tau), slew = AMP_SLEW * H;
        for (auto& a : amps) {
            double vs = s.v(a.vs), want = (s.v(a.r1) + s.v(a.r2)) / 2 + AMP_GAIN * (s.v(a.inp) - s.v(a.inn));
            want = want > vs - AMP_TOP ? vs - AMP_TOP : want < 0.001 ? 0.001 : want;
            double& out = s.src[a.out].v;
            if (a.stuck) { out = vs / 2; continue; }
            double step = (want - out) * k;
            out += step > slew ? slew : step < -slew ? -slew : step;
        }
        for (auto& w : sw66s) { double c = s.v(w.ctrl); if (c > SW_ON * RAIL) s.sw[w.sw].on = true; else if (c < SW_OFF * RAIL) s.sw[w.sw].on = false; }
        for (auto& c : cmps) { c.line.push_back(s.v(c.inp) < s.v(c.inn)); s.sw[c.sw].on = c.line.front(); c.line.pop_front(); }
    }
    // ---- the motors (the rig)
    struct Motor {
        std::array<std::string, 3> wire; std::array<int, 3> coil, emf; int fault = -1, ground = -1;
        double flux = 0.031 / (1.5 * 7), pairs = 7, J = 1e-4, B = 1e-4, load = 0, theta = 0, omega = 0, torque = 0; bool locked = false;
        double R = MOTOR_R, L = MOTOR_L, sensor = 1, drag = 0;      // sensor -1: it counts the other way; drag: friction that does not grow with speed, N m
        double i[3] = {0, 0, 0};
    };
    std::array<Motor, 2> motor;
    void motor_wire(int ch, int ph, const std::string& n) { motor[ch].wire[ph] = n; }
    void add_motors() {
        for (int ch = 0; ch < 2; ch++) {
            Motor& m = motor[ch]; std::string p = "motor" + std::to_string(ch + 1);
            for (int k = 0; k < 3; k++) {
                std::string a = p + "#r" + std::to_string(k), b = p + "#l" + std::to_string(k);
                R(a, m.wire[k], a, m.R); m.coil[k] = L(b, a, b, m.L); m.emf[k] = V(b, b, p + "#star", 0);
            }
            // the fault: wires A and B joined through a length of cable (the rig, netlist.py)
            m.fault = SW(m.wire[0], p + "#short", SHORT_R); L(p + "#short", p + "#short", m.wire[1], SHORT_L);
            // a second fault: wire A to the battery's negative, through the same length of cable
            m.ground = SW(m.wire[0], p + "#gnd", SHORT_R); L(p + "#gnd", p + "#gnd", "GND", SHORT_L);
        }
    }
    void motors_before() {
        for (auto& m : motor) for (int k = 0; k < 3; k++)
            s.src[m.emf[k]].v = -m.omega * m.pairs * m.flux * std::sin(m.pairs * m.theta - k * 2 * PI / 3);
    }
    void motors_after() {
        for (auto& m : motor) {
            double t = 0;
            for (int k = 0; k < 3; k++) { m.i[k] = s.ind[m.coil[k]].i; t -= m.pairs * m.flux * m.i[k] * std::sin(m.pairs * m.theta - k * 2 * PI / 3); }
            m.torque = t;
            if (m.locked) { m.omega = 0; continue; }
            double push = t - m.B * m.omega - m.load;
            if (m.drag > 0) {                                  // dry friction: holds a still rotor against less than itself, else opposes the motion
                if (std::fabs(m.omega) < 1e-3 && std::fabs(push) <= m.drag) { m.omega = 0; continue; }
                push -= m.drag * (m.omega > 0 ? 1 : m.omega < 0 ? -1 : (push > 0 ? 1 : -1));
            }
            m.omega += H * push / m.J;
            m.theta += H * m.omega;
        }
    }
};

#ifndef SOLVER_ONLY
// ------------------------------------------------------------------------------------------------ the run
struct Frame { long start, ack; std::string bits; };
struct Event { long at; std::string key; double value; };
#define CORE(n, x) top->rootp->dual_top__DOT__ch__BRA__##n##__KET____DOT__core__DOT__##x
#define CH(n, x) top->rootp->dual_top__DOT__ch__BRA__##n##__KET____DOT__##x

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: sim SCENARIO OUT_PREFIX\n"); return 2; }
    Verilated::commandArgs(argc, argv);
    Board b;
    build_board(b);
    double tvs_v = TVS_V, tvs_r = TVS_R;
    {   // the motors and the battery of this run: lines "M <channel> <what> <value>" and "G <what> <value>", before anything is built
        std::ifstream in(argv[1]); std::string line;
        while (std::getline(in, line)) {
            std::istringstream ls(line); std::string kind, key; ls >> kind;
            if (kind == "M") {
                int ch; double v; ls >> ch >> key >> v; Board::Motor& m = b.motor[ch - 1];
                if (key == "R") m.R = v; else if (key == "L") m.L = v; else if (key == "flux") m.flux = v; else if (key == "pairs") m.pairs = v;
                else if (key == "J") m.J = v; else if (key == "B") m.B = v; else if (key == "theta") m.theta = v; else if (key == "sensor") m.sensor = v;
                else if (key == "drag") m.drag = v; else { fprintf(stderr, "unknown motor figure %s\n", key.c_str()); return 2; }
            } else if (kind == "G") {
                double v; ls >> key >> v; bool done = false;
                if (key == "battery") { for (auto& s : b.s.src) if (s.a == b.s.node("BATT")) { s.v = v; done = true; } }
                else if (key == "supply_r") { for (auto& r : b.s.res) if ((r.a == b.s.node("BATT") && r.b == b.s.node("LEAD")) || (r.b == b.s.node("BATT") && r.a == b.s.node("LEAD"))) { r.g = 1 / v; done = true; } }
                if (key == "drv_sleep") { b.drv_sleep = v; done = true; }
                if (key == "vbus_sense_c") {                 // the bus reading's filter capacitor (100 nF on the board): lesson 21 tries a smaller one
                    for (int c2 = 1; c2 <= 2; c2++) { int nd = b.s.node("M" + std::to_string(c2) + "_VBUS_SENSE"); for (auto& c : b.s.cap) if (c.a == nd || c.b == nd) { c.g = v / H; done = true; } }
                }
                if (key == "tvs_v") { tvs_v = v; done = true; }
                if (key == "tvs_r") { tvs_r = v; done = true; }
                if (!done) { fprintf(stderr, "unknown rig figure %s\n", key.c_str()); return 2; }
            }
        }
    }
    b.add_motors();
    // THE BUS SURGE DIODE (board/dual/circuit.py, block 4: Vishay SMBJ58A, VBUS to GND). The "supply" group it is drawn in
    // is one netlist.py leaves out whole, so it is put in here from the two figures netlist.py gives (RIG: tvs_v, tvs_r):
    // nothing below tvs_v, then a straight line. No run of lessons 14 to 16 brings the bus anywhere near it.
    int tvs = (int)b.s.dio.size();
    b.s.dio.push_back({b.s.node("VBUS"), -1, tvs_v, 1 / tvs_r, false});
    b.s.finish();
    int supply_r = -1;
    for (size_t k = 0; k < b.s.res.size(); k++) if ((b.s.res[k].a == b.s.node("BATT") && b.s.res[k].b == b.s.node("LEAD")) || (b.s.res[k].b == b.s.node("BATT") && b.s.res[k].a == b.s.node("LEAD"))) supply_r = (int)k;
    int lead = -1;
    for (size_t k = 0; k < b.s.ind.size(); k++) if (b.s.ind[k].a == b.s.node("LEAD") || b.s.ind[k].b == b.s.node("LEAD")) lead = (int)k;
    std::vector<Frame> frames; std::vector<Event> events; long total = 0; int every = 1800;
    {
        std::ifstream in(argv[1]); std::string line;
        while (std::getline(in, line)) {
            std::istringstream ls(line); std::string kind; ls >> kind;
            if (kind == "T") ls >> total;
            else if (kind == "LOG") ls >> every;
            else if (kind == "F") { Frame f; ls >> f.start >> f.ack >> f.bits; frames.push_back(f); }
            else if (kind == "P") { Event e; ls >> e.at >> e.key >> e.value; events.push_back(e); }
        }
    }
    Vdual_top* top = new Vdual_top;
    int run_net = b.dnet("RUN");
    b.d[run_net] = 1;
    const char* ph = "ABC";
    std::array<std::array<int, 6>, 2> in_net; std::array<int, 2> en_net, sclk, csadc, mosi, csdrv, treset, miso, miso2, trip, nfault, tripok, enable;
    for (int ch = 0; ch < 2; ch++) {
        std::string m = "M" + std::to_string(ch + 1) + "_";
        for (int p = 0; p < 3; p++) { in_net[ch][p] = b.dnet(m + "INH_" + ph[p]); in_net[ch][3 + p] = b.dnet(m + "INL_" + ph[p]); }
        en_net[ch] = b.dnet(m + "FPGA_EN"); sclk[ch] = b.dnet(m + "SCLK"); csadc[ch] = b.dnet(m + "CS_ADC"); mosi[ch] = b.dnet(m + "MOSI");
        csdrv[ch] = b.dnet(m + "CS_DRV"); treset[ch] = b.dnet(m + "TRIP_RESET"); miso[ch] = b.dnet(m + "MISO"); miso2[ch] = b.dnet(m + "MISO2");
        trip[ch] = b.dnet(m + "TRIP"); nfault[ch] = b.dnet(m + "nFAULT"); tripok[ch] = b.dnet(m + "TRIP_OK"); enable[ch] = b.dnet(m + "EN");
    }
    int kick = b.dnet("WDT_KICK"), wdt_ok = b.dnet("WDT_OK");
    int vbus = b.s.node("VBUS");
    FILE* log = fopen((std::string(argv[2]) + ".csv").c_str(), "w");
    FILE* ev = fopen((std::string(argv[2]) + ".events").c_str(), "w");
    fprintf(log, "t,vbus,ibatt");
    for (int ch = 1; ch <= 2; ch++) fprintf(log, ",ia%d,ib%d,ic%d,theta%d,omega%d,torque%d,id_true%d,iq_true%d,id_fpga%d,iq_fpga%d,iq_ref%d,state%d,en%d,trip%d,pos%d,speed%d,vbus_code%d,curr_a%d,status%d,vd%d,vq%d", ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch, ch);
    fprintf(log, ",wdt_ok,count1,count2,itvs\n");
    size_t fi = 0, ei = 0; long acks = 0, shoot = 0, frames_played = 0, kicks = 0;
    double peak[2] = {0, 0}, idsum[2] = {0, 0}, iqsum[2] = {0, 0}, ibsum = 0; bool can_tx_was = true, kick_was = false, frozen = false, armed = false; long since = 0;
    // lesson 21's faults: the watchdog's line stuck, a sensor's wires frozen or one stuck, counts the sensor never made,
    // a converter's data wire stuck (-1: not), and the figures kept since the last "mark"
    bool kick_stuck = false; std::array<bool, 2> enc_frozen{false, false}; std::array<int, 2> a_stuck{-1, -1}, miso_a_stuck{-1, -1}, miso_b_stuck{-1, -1};
    std::array<long, 2> slip{0, 0}, slip_want{0, 0}, slip_every{4, 4}; int ea_was = 0, eb_was = 0;
    double vmax = -1e9, vmin = 1e9, tvs_j = 0, tvs_peak = 0, tvs_j_all = 0;
    std::vector<char> watch_was(b.d.size(), 0);
    std::vector<std::pair<std::string, int>> watch;
    for (auto& kv : b.dindex) if (kv.first.find("TRIP") != std::string::npos || kv.first.find("_EN") != std::string::npos || kv.first == "WDT_OK" || kv.first == "SYS_OK" || kv.first.find("OC_N_CLEAN") != std::string::npos) watch.push_back({kv.first, kv.second});
    std::array<bool, 2> gates_on_was{true, true}, over_was{false, false}; std::array<long, 2> off_since{0, 0};     // gates_on_was: "off" has been logged
    for (long n = 0; n < total; n++) {
        double t = n * H;
        while (ei < events.size() && events[ei].at <= n) {
            const Event& e = events[ei++]; int ch = e.key.back() - '1'; std::string k = e.key.substr(0, e.key.size() - 1);
            if (e.key == "run") b.d[run_net] = e.value != 0;
            else if (e.key == "freeze") { frozen = e.value == 1; armed = e.value == 2; }   // 2: stop at the next clock on which channel 1's three high switches are not all alike                 // the FPGA's clock stops: its pins stay as they are
            else if (k == "load") b.motor[ch].load = e.value; else if (k == "short") b.s.sw[b.motor[ch].fault].on = e.value != 0;
            else if (k == "ground") b.s.sw[b.motor[ch].ground].on = e.value != 0;
            else if (k == "locked") b.motor[ch].locked = e.value != 0; else if (k == "J") b.motor[ch].J = e.value; else if (k == "B") b.motor[ch].B = e.value;
            // ---- lesson 21 (sim/21_faults)
            else if (e.key == "supply_r") { b.s.res[supply_r].g = 1 / e.value; b.s.changed(); }          // the battery's and its lead's resistance; 1e6 = the lead open
            else if (e.key == "battery") { for (auto& s : b.s.src) if (s.a == b.s.node("BATT")) s.v = e.value; }
            else if (e.key == "kick_stuck") kick_stuck = e.value != 0;                                  // the watchdog's line stays as it is; the FPGA carries on
            else if (e.key == "mark") {                                                                 // write out, and start again, the largest figures since the last mark
                fprintf(ev, "%.9f PEAK1 %.3f\n%.9f PEAK2 %.3f\n%.9f VBUS_MAX %.4f\n%.9f VBUS_MIN %.4f\n%.9f TVS_J %.6f\n%.9f TVS_PEAK %.4f\n", t, peak[0], t, peak[1], t, vmax, t, vmin, t, tvs_j, t, tvs_peak);
                peak[0] = peak[1] = 0; vmax = -1e9; vmin = 1e9; tvs_j = tvs_peak = 0;
            }
            else if (k == "trip") { for (auto& g : b.gates) if (g.kind == 2 && g.out == trip[ch]) g.q = true; }   // the board's trip latch set, as a comparator would set it
            else if (k == "enc_freeze") enc_frozen[ch] = e.value != 0;                                  // the sensor's cable out: A and B stay as they were
            else if (k == "enc_a_stuck") a_stuck[ch] = (int)e.value;                                    // wire A held at 0 or 1; -1: free again
            else if (k == "enc_slip") slip_want[ch] = (long)e.value;                                    // counts the rotor did not make, added one every 4 clocks (noise that looks like steps)
            else if (k == "enc_slip_every") slip_every[ch] = (long)e.value < 2 ? 2 : (long)e.value;     // ... or one every so many clocks
            else if (k == "miso_a") miso_a_stuck[ch] = (int)e.value;                                    // converter 1's data wire (phases A and C) held at 0 or 1; -1: free
            else if (k == "miso_b") miso_b_stuck[ch] = (int)e.value;                                    // converter 2's (phase B and the bus voltage)
            else if (k == "amp_stuck") { for (int p = 0; p < 3; p++) b.amps[3 * ch + p].stuck = (int)e.value == p + 1; }   // 1, 2, 3: that phase's amplifier output sits at mid-supply; 0: none
            else { fprintf(stderr, "unknown event %s\n", e.key.c_str()); return 2; }
            fprintf(ev, "%.9f %s %g\n", t, e.key.c_str(), e.value);
        }
        // 1. the FPGA's pins, as it left them at the last clock edge
        for (int ch = 0; ch < 2; ch++) {
            for (int p = 0; p < 3; p++) { b.d[in_net[ch][p]] = (top->inh >> (3 * ch + p)) & 1; b.d[in_net[ch][3 + p]] = (top->inl >> (3 * ch + p)) & 1; }
            b.d[en_net[ch]] = (top->fpga_en >> ch) & 1; b.d[sclk[ch]] = (top->adc_sclk >> ch) & 1; b.d[csadc[ch]] = (top->adc_cs_n >> ch) & 1;
            b.d[mosi[ch]] = (top->adc_mosi >> ch) & 1; b.d[csdrv[ch]] = (top->cs_drv_n >> ch) & 1; b.d[treset[ch]] = (top->trip_reset >> ch) & 1;
            b.d[miso[ch]] = 1; b.d[miso2[ch]] = 1;                       // pulled up unless a converter is driving
        }
        if (!kick_stuck) b.d[kick] = top->wdt_kick;
        if (top->wdt_kick && !kick_was) kicks++;
        kick_was = top->wdt_kick;
        // 2. the board
        b.logic();
        b.drivers();
        b.converters();
        b.analog_chips();
        b.motors_before();
        b.s.step();
        b.motors_after();
        for (size_t f = 0; f + 1 < b.fets.size(); f += 2) if (b.s.sw[b.fets[f].sw].on && b.s.sw[b.fets[f + 1].sw].on) shoot++;
        {
            double vb = b.s.v(vbus), it = b.s.dio[tvs].on ? (vb - tvs_v) / tvs_r : 0.0;
            if (vb > vmax) vmax = vb;
            if (vb < vmin && n > 36000) vmin = vb;                       // not the first millisecond, in which the bus charges from nothing
            if (it > tvs_peak) tvs_peak = it;
            tvs_j += vb * it * H; tvs_j_all += vb * it * H;
        }
        for (int ch = 0; ch < 2; ch++) {                                 // the current in each shunt (the amplifiers' own inputs): what the board can see
            bool over = false;
            for (int k = 0; k < 3; k++) {
                const Board::Amp& a = b.amps[3 * ch + k]; double i = std::fabs(b.s.v(a.inp) - b.s.v(a.inn)) / SHUNT;
                if (i > peak[ch]) peak[ch] = i;
                over |= i > 80.0;
            }
            if (over != over_was[ch]) { over_was[ch] = over; fprintf(ev, "%.9f M%d_OVER_80A %d\n", t, ch + 1, (int)over); }
        }
        for (auto& w : watch) if (b.d[w.second] != watch_was[w.second]) { watch_was[w.second] = b.d[w.second]; fprintf(ev, "%.9f %s %d\n", t, w.first.c_str(), (int)b.d[w.second]); }
        for (int ch = 0; ch < 2; ch++) {
            bool on = false;
            for (int f = 6 * ch; f < 6 * ch + 6; f++) on |= b.s.sw[b.fets[f].sw].on;
            // "gates off" is logged once every gate of the bridge has been off for 1 us (the dead time between two
            // switches is 0.42 us and is not that), and carries the time the last gate went off
            if (on) { if (gates_on_was[ch]) fprintf(ev, "%.9f M%d_GATES_OFF 0\n", t, ch + 1); gates_on_was[ch] = false; off_since[ch] = -1; }
            else {
                if (off_since[ch] < 0) off_since[ch] = n;
                if (!gates_on_was[ch] && n - off_since[ch] == 36) { gates_on_was[ch] = true; fprintf(ev, "%.9f M%d_GATES_OFF 1\n", off_since[ch] * H, ch + 1); }
            }
        }
        // 3. the FPGA's inputs, then one clock
        bool rx = true;
        while (fi < frames.size() && n >= frames[fi].start + (long)frames[fi].bits.size()) { fi++; frames_played++; }
        if (fi < frames.size() && n >= frames[fi].start) {
            long k = n - frames[fi].start;
            rx = frames[fi].bits[k] == '1';
            if (k == frames[fi].ack && !can_tx_was) acks++;
        }
        can_tx_was = top->can_tx;
        top->can_rx = rx && top->can_tx;                                 // the bus is low if either end pulls it low
        int ma = 0, mb = 0, tr = 0, nf = 0, ea = 0, eb = 0;
        for (int ch = 0; ch < 2; ch++) {
            ma |= b.d[miso[ch]] << ch; mb |= b.d[miso2[ch]] << ch; tr |= b.d[trip[ch]] << ch; nf |= b.d[nfault[ch]] << ch;
            if (n % slip_every[ch] == 0 && slip[ch] != slip_want[ch]) slip[ch] += slip[ch] < slip_want[ch] ? 1 : -1;
            long c = (long)std::floor(b.motor[ch].sensor * b.motor[ch].theta / (2 * PI) * 8192.0) + slip[ch]; int qd = (int)(((c % 4) + 4) % 4);
            int qa = (qd == 1 || qd == 2) ? 1 : 0, qb = (qd == 2 || qd == 3) ? 1 : 0;
            if (enc_frozen[ch]) { qa = (ea_was >> ch) & 1; qb = (eb_was >> ch) & 1; }
            if (a_stuck[ch] >= 0) qa = a_stuck[ch];
            ea |= qa << ch; eb |= qb << ch;
            if (miso_a_stuck[ch] >= 0) ma = (ma & ~(1 << ch)) | (miso_a_stuck[ch] << ch);
            if (miso_b_stuck[ch] >= 0) mb = (mb & ~(1 << ch)) | (miso_b_stuck[ch] << ch);
        }
        ea_was = ea; eb_was = eb;
        top->adc_miso_a = ma; top->adc_miso_b = mb; top->trip = tr; top->nfault = nf; top->enc_a = ea; top->enc_b = eb; top->enc_z = 0;
        if (armed) {
            bool a = b.s.sw[b.fets[0].sw].on, bb = b.s.sw[b.fets[2].sw].on, c = b.s.sw[b.fets[4].sw].on;
            bool whole = true;                                     // not in the pause between two switches: every half-bridge has one switch on
            for (int f = 0; f < 6; f += 2) whole &= b.s.sw[b.fets[f].sw].on != b.s.sw[b.fets[f + 1].sw].on;
            if (whole && (a != bb || bb != c)) { armed = false; frozen = true; fprintf(ev, "%.9f FROZEN 1\n", t); }
        }
        if (!frozen) { top->clk = 0; top->eval(); top->clk = 1; top->eval(); }
        since++; ibsum += b.s.ind[lead].i * (b.s.ind[lead].a == b.s.node("LEAD") ? 1 : -1);
        for (int ch = 0; ch < 2; ch++) {                                 // the true currents along and across the magnets, averaged over a PWM period
            const Board::Motor& m = b.motor[ch]; double te = m.pairs * m.theta, al = (2 * m.i[0] - m.i[1] - m.i[2]) / 3, be = (m.i[1] - m.i[2]) / std::sqrt(3.0);
            idsum[ch] += al * std::cos(te) + be * std::sin(te); iqsum[ch] += be * std::cos(te) - al * std::sin(te);
        }
        if (n % every == every / 2) {
            fprintf(log, "%.9f,%.4f,%.4f", t, b.s.v(vbus), ibsum / since); ibsum = 0;
            for (int ch = 0; ch < 2; ch++) {
                const Board::Motor& m = b.motor[ch];
                double idt = idsum[ch] / since, iqt = iqsum[ch] / since;
                idsum[ch] = iqsum[ch] = 0;
                int idf = ch ? (int16_t)CORE(1, id) : (int16_t)CORE(0, id), iqf = ch ? (int16_t)CORE(1, iq) : (int16_t)CORE(0, iq);
                int iqr = ch ? (int16_t)CORE(1, iq_ref) : (int16_t)CORE(0, iq_ref), st = ch ? CORE(1, state) : CORE(0, state);
                int pos = ch ? (int32_t)CORE(1, position) : (int32_t)CORE(0, position), sp = ch ? (int16_t)CORE(1, speed) : (int16_t)CORE(0, speed);
                int vb = ch ? CORE(1, vbus) : CORE(0, vbus);
                fprintf(log, ",%.4f,%.4f,%.4f,%.6f,%.4f,%.5f,%.4f,%.4f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.5f,%d,%d,%d", m.i[0], m.i[1], m.i[2], m.theta, m.omega, m.torque, idt, iqt, idf, iqf, iqr, st,
                        (int)b.d[enable[ch]], (int)b.d[trip[ch]], pos, sp, vb, b.s.v(b.s.node("M" + std::to_string(ch + 1) + "_CURR_A")), (int)(ch ? CORE(1, status) : CORE(0, status)), (int)(int16_t)(ch ? CORE(1, vd) : CORE(0, vd)), (int)(int16_t)(ch ? CORE(1, vq) : CORE(0, vq)));
            }
            fprintf(log, ",%d,%d,%d,%.4f\n", (int)b.d[wdt_ok], (int)CORE(0, count), (int)CORE(1, count), b.s.dio[tvs].on ? (b.s.v(vbus) - tvs_v) / tvs_r : 0.0);
            since = 0;
        }
    }
    FILE* sum = fopen((std::string(argv[2]) + ".summary").c_str(), "w");
    fprintf(sum, "clocks %ld\nunknowns %d\nswitches %zu\ndiodes %zu\npatterns %zu\nfactorings %ld\ndiode_resolves %ld\ndiode_stuck %ld\n", total, b.s.N, b.s.sw.size(), b.s.dio.size(), b.s.cache.size(), b.s.factorings, b.s.resolves, b.s.stuck);
    fprintf(sum, "frames %ld\nacks %ld\nshoot_through_clocks %ld\nkicks %ld\npeak1 %.3f\npeak2 %.3f\n", frames_played, acks, shoot, kicks, peak[0], peak[1]);
    fprintf(sum, "vbus_max %.4f\nvbus_min %.4f\ntvs_joules %.6f\ntvs_peak %.4f\ntvs_joules_all %.6f\n", vmax, vmin, tvs_j, tvs_peak, tvs_j_all);     // the first four: since the last "mark"
    for (auto& a : b.adcs) fprintf(sum, "adc %s samples %ld writes %ld pin_cfg %d gpio_cfg %d drive %d gpo %d seq %d bad_outputs %ld\n", a.ref.c_str(), a.samples, a.writes, a.reg[5], a.reg[7], a.reg[9], a.reg[0xB], a.reg[0x10], a.bad_outputs);
#define IDENT(n) fprintf(sum, "ident %d dv %d di %d tau %d moved %d dvq %d ds %d flags %d pairs %d offset %d dir %d kp %d ki %d kff %d vbus_code %d theta %.6f\n", n + 1, \
        (int)(int16_t)CH(n, ident_dv), (int)(int16_t)CH(n, ident_di), (int)CH(n, ident_tau), (int)(int32_t)CH(n, ident_moved), (int)(int16_t)CH(n, ident_dvq), (int)(int16_t)CH(n, ident_ds), \
        (int)CH(n, ident_flags), (int)CORE(n, pairs), (int)CORE(n, offset), (int)CORE(n, dir), (int)(int16_t)CORE(n, kp), (int)(int16_t)CORE(n, ki), (int)(int16_t)CORE(n, kff), (int)CORE(n, vbus), b.motor[n].theta)
    IDENT(0); IDENT(1);
    { int k = 0; for (auto& w : b.sw66s) fprintf(sum, "sw66_%d %d\n", k++, (int)b.s.sw[w.sw].on); }
    fclose(sum); fclose(log); fclose(ev);
    top->final(); delete top;
    return 0;
}
#endif
