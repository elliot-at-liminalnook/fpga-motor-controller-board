// The circuit solver against ngspice, on the board's own circuit. Run by run.py.
//
// The same generated description (build/board_gen.hpp) is built twice: once into this folder's solver, and once
// into a netlist for ngspice. Both then get the same fixed pattern on channel 1's six gates (no FPGA, no chips:
// the chips' models are this folder's own, so ngspice cannot referee them), from everything at 0 V, for 1 ms.
// That covers the battery lead charging the bus capacitors, the switches, the dead-time diodes, the shunts and the
// motor's windings. Printed: phase currents and the bus voltage at the end of each PWM period, from both.
//
// usage: spice_check <netlist to write> <file ngspice will write its results to>
#define SOLVER_ONLY
#include "sim.cpp"
#include <cctype>

static const long PERIOD = 1800, DEAD = 15, PERIODS = 20;
static const double DUTY[3] = {0.52, 0.47, 0.47};           // high switch on for this part of each period, from its start
static bool gate(int f, long n) {                            // f: 0..5 = A high, A low, B high, B low, C high, C low
    long k = n % PERIOD, on = std::lround(DUTY[f / 2] * PERIOD);
    return f % 2 == 0 ? (k >= DEAD && k < on) : (k >= on + DEAD);
}

struct Spice : Board {                                       // the same calls, written out as a netlist instead
    FILE* f; int count = 0;
    static std::string nd(const std::string& n) {
        if (n == "GND") return "0";
        std::string o = "n_"; for (char c : n) o += std::isalnum((unsigned char)c) ? c : '_'; return o;
    }
    void R(const std::string&, const std::string& a, const std::string& b, double ohm) { fprintf(f, "R%d %s %s %.9g\n", count++, nd(a).c_str(), nd(b).c_str(), ohm); }
    void C(const std::string&, const std::string& a, const std::string& b, double fd) { fprintf(f, "C%d %s %s %.9g ic=0\n", count++, nd(a).c_str(), nd(b).c_str(), fd); }
    void Cesr(const std::string& n, const std::string& a, const std::string& b, double fd, double esr) { R(n, a, n + "#", esr); C(n, n + "#", b, fd); }
    int L(const std::string& n, const std::string& a, const std::string& b, double h) { fprintf(f, "L%s %s %s %.9g ic=0\n", nd(n).c_str(), nd(a).c_str(), nd(b).c_str(), h); return 0; }
    int V(const std::string&, const std::string& a, const std::string& b, double volts) { fprintf(f, "V%d %s %s %.9g\n", count++, nd(a).c_str(), nd(b).c_str(), volts); return 0; }
    int nfet = 0;
    void fet(const std::string&, const std::string&, const std::string& dr, const std::string& so) {
        int k = nfet++;
        fprintf(f, "S%d %s %s g%d 0 fet\n", k, nd(dr).c_str(), nd(so).c_str(), k);
        // the diode: this folder's solver has a sharp knee at 0.70 V; ngspice needs a curve, so 0.68 V and a diode that adds about 0.02 V
        fprintf(f, "Vd%d %s dm%d %.9g\nD%d dm%d %s body\n", k, nd(so).c_str(), k, FET_DIODE_V - 0.02, k, k, nd(dr).c_str());
        if (k < 6) {                                         // channel 1: the pattern. One clock is 27.78 ns; edges take 1 ns
            long on = std::lround(DUTY[k / 2] * PERIOD);
            double t0 = (k % 2 == 0 ? DEAD : on + DEAD) * H, width = (k % 2 == 0 ? on - DEAD : PERIOD - on - DEAD) * H;
            fprintf(f, "Vg%d g%d 0 PULSE(0 1 %.12g 1n 1n %.12g %.12g)\n", k, k, t0, width - 1e-9, PERIOD * H);
        } else fprintf(f, "Vg%d g%d 0 0\n", k, k);
    }
    void motors() {
        for (int ch = 0; ch < 2; ch++) for (int k = 0; k < 3; k++) {
            std::string p = "motor" + std::to_string(ch + 1), a = p + "#r" + std::to_string(k);
            R(a, motor[ch].wire[k], a, MOTOR_R); L(p + "#l" + std::to_string(k), a, p + "#star", MOTOR_L);
        }
    }
};

int main(int argc, char** argv) {
    if (argc < 3) return 2;
    Spice sp; sp.f = fopen(argv[1], "w");
    fprintf(sp.f, "the two-channel board's circuit, from board/dual/circuit.py through netlist.py\n");
    fprintf(sp.f, ".model fet sw(vt=0.5 vh=0 ron=%.9g roff=1e7)\n.model body d(is=1e-6 n=0.05 rs=%.9g)\n", FET_RON, FET_DIODE_R);
    build_board(sp); sp.motors();
    fprintf(sp.f, ".options method=gear reltol=1e-4 abstol=1e-8 vntol=1e-5 gmin=1e-9\n.control\ntran 10n %.12g 0 10n uic\n", PERIODS * PERIOD * H);
    for (long p = 1; p <= PERIODS; p++) {
        double at = (p * PERIOD - 2) * H;                    // two clocks before the period ends: clear of the next edge
        for (int k = 0; k < 3; k++) fprintf(sp.f, "meas tran i%d_%ld find i(Ln_motor1_l%d) at=%.12g\n", k, p, k, at);
        fprintf(sp.f, "meas tran vb_%ld find v(n_VBUS) at=%.12g\nmeas tran vs_%ld find v(n_M1_VBUS_SENSE) at=%.12g\n", p, at, p, at);
    }
    fprintf(sp.f, "quit\n.endc\n.end\n");
    fclose(sp.f);

    Board b; build_board(b); b.add_motors(); b.s.finish();
    for (long n = 0; n < PERIODS * PERIOD; n++) {
        for (int k = 0; k < 6; k++) b.s.sw[b.fets[k].sw].on = gate(k, n);
        b.s.step();
        if ((n + 1) % PERIOD == PERIOD - 2) {
            long p = (n + 1) / PERIOD + 1;
            printf("%ld %.6f %.6f %.6f %.6f %.6f\n", p, b.s.ind[b.motor[0].coil[0]].i, b.s.ind[b.motor[0].coil[1]].i, b.s.ind[b.motor[0].coil[2]].i, b.s.v(b.s.node("VBUS")), b.s.v(b.s.node("M1_VBUS_SENSE")));
        }
    }
    return 0;
}
