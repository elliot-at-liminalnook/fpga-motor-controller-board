// Small PMSM + three-phase inverter + current-loop model.  REIMPLEMENTATION written for
// this replication; no vendor code is included.  Control laws transcribed by reading:
//   moteus fw/simple_pi.h (Apply), fw/bldc_servo_control.h:868 (balanced PWM), :1165-1185 (law),
//          fw/bldc_servo.cc:1097 (integer offset), :1287 (compare = truncate(pwm*counts))
//   bldc   motor/mcpwm_foc.c:4592-4615 (law), motor/foc_math.c:255 (space vector), offset mean of 1000.
// Reads key=value arguments, prints one JSON line.
#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <random>
#include <string>
#include <vector>
using cd = std::complex<double>;
static std::map<std::string, double> P;
static double g(const char* k, double d) { auto i = P.find(k); return i == P.end() ? d : i->second; }

int main(int c, char** v) {
  for (int i = 1; i < c; i++) { std::string s = v[i]; auto e = s.find('='); P[s.substr(0, e)] = atof(s.c_str() + e + 1); }
  const double R = g("R", .047), L = g("L", 22e-6), V = g("V", 24), T = g("T", 1. / 30000);
  const double D = g("D", 1);                 // 0.5: new compare starts at the valley; 1: at next peak
  const int ARR = (int)g("arr", 2833);
  const double kp = g("kp", 0), ki = g("ki", 0), Rff = g("Rff", 0);
  const bool sw = g("switched", 1), quant = g("quant", 1), vesc = g("vesc", 0), adc = g("adc", 1);
  const double lsb = g("lsb", .0806), sig = g("sigma", 0), td = g("td", 0), C = std::max(1e-12, g("C", 1e-9)), hs = g("substep", 10e-9);
  const double iqc = g("iq", 0), th0 = g("theta", 0), we = 2 * M_PI * g("fe", 0), lam = g("lambda", 0);
  const double tend = g("tend", .2), tskip = g("tskip", .05), win = g("win", .01);
  const double fi = g("finj", 0), Ac = g("Acmd", 0), Av = g("Avolt", 0);
  const bool zerooff = g("perfect_offset", 0);
  std::mt19937_64 rng((unsigned)g("seed", 1)); std::normal_distribution<double> N(0, 1); std::uniform_real_distribution<double> U(0, 1);

  double off[3], ofs[3];
  auto conv = [&](double i, int x) { return adc ? std::floor(i / lsb + off[x] + sig * N(rng) + .5) : i / lsb + off[x]; };
  for (int x = 0; x < 3; x++) {
    off[x] = 2048 + (zerooff ? 0 : U(rng));
    const int n = vesc ? 1000 : 256; double s = 0; for (int k = 0; k < n; k++) s += conv(0, x);
    ofs[x] = zerooff ? off[x] : (vesc ? s / n : std::floor(s / n));     // moteus stores uint16: truncated
  }
  double i[3] = {0, 0, 0}, integ_d = 0, integ_q = 0, t = 0;
  double d0[3] = {.5, .5, .5}, d1[3] = {.5, .5, .5};      // compare fractions: previous, new
  const long n = (long)(tend / T), ns = (long)(tskip / T), nw = std::max(1L, (long)(win / T));
  double sq = 0, sq2 = 0, w = 0, wm = 0; long cnt = 0, wc = 0; std::vector<double> wt, wmeas; double me = 0;
  double av = 0, t63 = -1;
  cd acc_i = 0, acc_b = 0, acc_a = 0, acc_r = 0;
  auto fwd = [](const double* x, double th, double& d, double& q) {
    double a = (2 * x[0] - x[1] - x[2]) / 3, b = (x[1] - x[2]) / std::sqrt(3.);
    d = std::cos(th) * a + std::sin(th) * b; q = std::cos(th) * b - std::sin(th) * a; };
  for (long k = 0; k < n; k++, t += T) {
    const double th = th0 + we * t, ph = 2 * M_PI * fi * t;
    double m[3]; for (int x = 0; x < 3; x++) m[x] = (conv(i[x], x) - ofs[x]) * lsb;
    double md, mq, tru_d, tq_; fwd(m, th, md, mq); fwd(i, th, tru_d, tq_);
    const double ref = iqc + Ac * std::sin(ph);
    // integrator is updated BEFORE it is used, in both vendors
    integ_d += (0 - md) * ki * T; integ_q += (ref - mq) * ki * T;
    double vd = integ_d + kp * (0 - md), vq = integ_q + kp * (ref - mq) + Rff * ref;
    const double before = vq; vq += Av * std::sin(ph);
    const double va = std::cos(th) * vd - std::sin(th) * vq, vb = std::cos(th) * vq + std::sin(th) * vd;
    double p[3] = {va / V, (-va + std::sqrt(3.) * vb) / 2 / V, (-va - std::sqrt(3.) * vb) / 2 / V};
    const double mid = .5 * (std::min({p[0], p[1], p[2]}) + std::max({p[0], p[1], p[2]}));
    for (int x = 0; x < 3; x++) {
      d0[x] = d1[x]; double y = std::clamp(p[x] - mid + .5, .0, 1.);
      d1[x] = quant ? std::floor(y * ARR) / ARR : y;       // integer compare register
    }
    // d0/d1 are swapped in below: "first" = first half period after the sample
    double f[3], s2[3]; for (int x = 0; x < 3; x++) { f[x] = d0[x]; s2[x] = D < .75 ? d1[x] : d0[x]; }
    double iq_int = 0, tt = 0; double node[3];
    bool flt[3] = {false, false, false};
    auto piece = [&](double dt) {                      // node voltages constant: exact R-L solution
      const double thm = th0 + we * (t + tt + dt / 2), vn = (node[0] + node[1] + node[2]) / 3;
      const double a = std::exp(-R * dt / L); double i0[3] = {i[0], i[1], i[2]}, avg[3];
      for (int x = 0; x < 3; x++) { const double e = -we * lam * std::sin(thm - x * 2 * M_PI / 3), inf = (node[x] - vn - e) / R;
        i[x] = inf + (i0[x] - inf) * a; avg[x] = inf + (i0[x] - inf) * (1 - a) * L / (R * dt); }
      double dd, qq; fwd(avg, thm, dd, qq); iq_int += qq * dt; tt += dt; };
    auto adv = [&](double dt) {
      if (dt <= 0) return;
      if (!(flt[0] || flt[1] || flt[2])) return piece(dt);
      const int m = std::max(1, (int)std::ceil(dt / hs)); const double h = dt / m;
      for (int s = 0; s < m; s++) {                    // dead time: phase current charges the node, diodes clamp it to the rails
        for (int x = 0; x < 3; x++) if (flt[x]) node[x] = std::clamp(node[x] - i[x] * h / C, 0., V);
        piece(h); } };
    if (!sw) { for (int x = 0; x < 3; x++) node[x] = f[x] * V; adv(T / 2); for (int x = 0; x < 3; x++) node[x] = s2[x] * V; adv(T / 2); }
    else {
      struct E { double t; int x; int kind; };               // kind 0 rise cmd,1 fall cmd,2 rise real,3 fall real
      std::vector<E> q; for (int x = 0; x < 3; x++) { node[x] = 0; q.push_back({T / 2 * (1 - f[x]), x, 0}); q.push_back({T / 2 * (1 + s2[x]), x, 1}); }
      while (!q.empty()) {
        auto it = std::min_element(q.begin(), q.end(), [](const E& a, const E& b) { return a.t < b.t; }); E e = *it; q.erase(it);
        if (e.t > T) e.t = T;
        adv(e.t - tt);
        if (e.kind < 2) {   // gate turns off now, the other gate turns on after the dead time
          if (td > 0) { flt[e.x] = true; q.push_back({e.t + td, e.x, e.kind + 2}); } else node[e.x] = e.kind == 0 ? V : 0;
        } else { flt[e.x] = false; node[e.x] = e.kind == 2 ? V : 0; }
      }
      adv(T - tt);
    }
    { av += (iq_int / T - av) * T / 1e-3; if (t63 < 0 && iqc != 0 && av / iqc >= .632) t63 = t; }   // 1 ms smoothed rise time
    if (k >= ns) {
      const double q = iq_int / T; sq += q - iqc; sq2 += (q - iqc) * (q - iqc); me += mq - iqc; cnt++; w += q; wm += mq;
      if (++wc == nw) { wt.push_back(w / nw); wmeas.push_back(wm / nw); w = wm = 0; wc = 0; }
      const cd r = std::exp(cd(0, -ph)); acc_i += tq_ * r; acc_b += before * r; acc_a += vq * r; acc_r += ref * r;
    }
  }
  auto sdv = [](const std::vector<double>& x) { double m = 0, s = 0; for (double y : x) m += y; m /= std::max<size_t>(1, x.size()); for (double y : x) s += (y - m) * (y - m); return x.size() > 1 ? std::sqrt(s / (x.size() - 1)) : 0.; };
  const double mean = sq / cnt; const cd H = std::abs(acc_r) > 0 ? acc_i / acc_r : 0, Lp = std::abs(acc_a) > 0 ? -acc_b / acc_a : 0;
  printf("{\"mean_err\":%.9g,\"rms\":%.9g,\"meas_mean_err\":%.9g,\"win_sd\":%.9g,\"win_sd_meas\":%.9g,\"Hmag\":%.9g,\"Harg\":%.9g,\"Lmag\":%.9g,\"Larg\":%.9g,\"t63\":%.9g}\n",
         mean, std::sqrt(std::max(0., sq2 / cnt - mean * mean)), me / cnt, sdv(wt), sdv(wmeas), std::abs(H), std::arg(H) * 180 / M_PI, std::abs(Lp), std::arg(Lp) * 180 / M_PI, t63);
}
