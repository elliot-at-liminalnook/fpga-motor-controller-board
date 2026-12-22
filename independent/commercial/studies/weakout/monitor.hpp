// SPDX-License-Identifier: MIT
// Revision E's monitor beside a simulated joint, and one outside watcher. Included in the middle of ../watcher/joint.hpp's Joint by joint.py.
//
// EXECUTED UNCHANGED at the pin of build.py: reve/controller/sender.h (es_send: what the drive reports each 16.7 us) and inspect.h (ei_watch: the ten rules).
// OURS, from the numbers of their reve/lab/sidecar.py `alternative` and second_angle.py `sense`: the second current sensors, the second angle sensor.
// The monitor sees codes, words and the drive's own numbers. It never sees the planted voltage, the true current or the true angle.
struct Second { double gain[2], bias[2], mount, amp, off, start, width[4], delay; Rng r; } two;
bool mon = false, mon_was = false; double mon_from = 0; ESTable crc_a{}; EIProfile crc_b{}; ESBuffer sb{}; EIHistory eh{}; unsigned mon_why = 0, mon_mask = 0xfff; double mon_t = -1, mon_lag = 0, turn2 = 0, peek_v[4] = {}; uint16_t win[3][25] = {}; double sum2[2] = {}; long mon_n = 0;
void (*peek)(double *) = nullptr; EPair_ uv0{}, uv1{}, res{}; std::deque<std::pair<long, std::array<double, 4>>> said; double top[4] = {}; bool belief = false; void (*plant)(double) = nullptr;
void mon_load(const J &c, uint64_t seed, void *h) {
  belief = c.num("belief", 0) != 0; plant = (void (*)(double))dlsym(h, "weak_plant"); mon = c.num("monitor", 0) != 0; mon_mask = (unsigned)c.num("monitor_mask", 0xfff); mon_lag = c.num("monitor_lag_s", 0); mon_from = c.num("monitor_from_s", 0); if (!mon) return;
  peek = (void (*)(double *))dlsym(h, "weak_peek"); if (!peek) throw std::runtime_error("no weak_peek");
  for (unsigned i = 0; i < 256; ++i) { unsigned v = i; for (int k = 0; k < 8; ++k) v = v & 128 ? (v << 1 ^ 7) & 255 : v << 1; crc_a.c[i] = crc_b.rem[i] = (uint8_t)v; }
  auto &z = two; z.r.seed(seed, 21); auto a = [&](double x, double y) { return x + (y - x) * z.r.u(); }; const double M = TAU / 21600, span = apc * full / 2;
  for (int i = 0; i < 2; ++i) { z.gain[i] = a(-.006, .006); z.bias[i] = a(-.0015, .0015) * .6 * span; }          // their bias is a share of the 60 A rating of a 100 A range
  z.mount = a(-6, 6) * M; z.amp = a(4, 40) * M; z.off = a(0, TAU); z.start = a(0, TAU); for (double &w : z.width) w = a(-.16, .16); z.delay = a(.4e-6, 2e-6); }
void mon_sample(int s) {                                                      // s: place of this reading in its carrier, 0 to 24
  if (s >= 7 && s <= 18) for (int l = 0; l < 2; ++l) sum2[l] += std::clamp(std::floor((P.ys[l] * (1 + two.gain[l]) + two.bias[l]) / apc + .68 * two.r.g() + .5), -2048., 2047.);
  if (s == 13) { auto &z = two; const double p = P.th - z.delay * P.w, line = (p - z.start + z.mount + z.amp * std::sin(p + z.off)) * 2000 / TAU, up = std::floor(line + .5); const double e = up - (line - up < z.width[((long)up % 4 + 4) % 4] ? 1 : 0); turn2 = P.m.pp * (z.start + (e + .5) * TAU / 2000) + P.the0 + TAU / 4; } }
void mon_said(long at, const bm_out &x) { said.push_back({at, {x.duty[0], x.duty[1], x.duty[2], (double)x.enable}}); while (said.size() > 1 && said[1].first <= at - 24) said.pop_front(); }
std::array<double, 4> mon_told(long half_) const { std::array<double, 4> r{}; for (auto &s : said) if (s.first <= half_) r = s.second; return r; }
// Early loop only. How the shaft must be moving, from the voltage the loop believes it put out: the arithmetic of ep_prepare and ep_issue (prepared.h), with the early loop's angle.
double mon_raw(double angle, double turn, long carrier) {
  double i[3]; for (int l = 0; l < 3; ++l) { double z = 0; for (int k = 13; k < 25; ++k) z += win[l][k]; i[l] = (z / 12 - g.adc_offset_code[l]) * apc; }
  auto clarke = [](double a, double b_, double c) { return EPair_{(2 * a - b_ - c) / 3, (b_ - c) / std::sqrt(3.)}; }; const double tick = 1. / 60000, sa = std::sin(angle - .5 * turn / 3), ca = std::cos(angle - .5 * turn / 3);
  auto d = mon_told(2 * carrier); const double bus = obs.adc_vbus * b.adc_vref / full * b.vbus_scale; const EPair_ s = clarke(i[0], i[1], i[2]); uv1 = uv0; uv0 = clarke(d[0] * bus, d[1] * bus, d[2] * bus);
  const EPair_ f{s.x * g.l_h / tick, s.y * g.l_h / tick}, r{.5 * g.r_ohm * s.x, .5 * g.r_ohm * s.y}, v{.5 * (uv0.x + uv1.x) + res.x - f.x - r.x, .5 * (uv0.y + uv1.y) + res.y - f.y - r.y}; res = {f.x - r.x, f.y - r.y};
  return (v.x * ca + v.y * sa) / (g.flux_wb / 5e-5); }
void mon_step(double center, double raw, bool ok) {
  if (!ok || gate_stop || mon_t >= 0 || t < mon_from) { mon_was = false; sum2[0] = sum2[1] = 0; return; }
  if (!mon_was) { sb = ESBuffer{}; eh = EIHistory{}; mon_was = true; mon_n = 0; }
  ESSource x{}; memcpy(x.raw, win, sizeof win); x.tag = sb.next; x.center = (float)std::remainder(center, TAU); x.displacement = (float)raw; x.packet[0] = obs.enc; ESTransfer out{}; const unsigned slot = sb.next;
  x.prefix = 1; es_send(&crc_a, &x, &sb, &out); x.prefix = 0; es_send(&crc_a, &x, &sb, &out);
  EIPair p{}; memcpy(p.a, out.b, 12); auto put = [&](int at, int v) { p.b[at] = (uint8_t)(v >> 8); p.b[at + 1] = (uint8_t)v; }; const long ang2 = std::lround(turn2 / TAU * 65536);
  put(0, (int)slot); put(2, (int)(ang2 & 65535)); for (int l = 0; l < 2; ++l) put(4 + 2 * l, (int)sum2[l] & 65535); put(8, 3103); p.b[10] = 80; unsigned r = 165; for (int i = 0; i < 11; ++i) r = crc_b.rem[r ^ p.b[i]]; p.b[11] = (uint8_t)r; ++mon_n;
  if (getenv("MON")) fprintf(stderr, "%.6f %d %d | %d %d %d | %d %d\n", t, ei_read(p.a + 2), ei_read(p.b + 2), ei_signed(p.a + 4), ei_signed(p.a + 6), ei_signed(p.a + 8), ei_signed(p.b + 4), ei_signed(p.b + 6));
  sum2[0] = sum2[1] = 0; unsigned why = ei_watch(&crc_b, &p, &eh) & mon_mask; if (mon_n == 1) why &= ~256u;   // no earlier reading to compare the first one with
  if (why) { mon_why = why; mon_t = t; stop_gates(t + mon_lag); if (told_t < 0) told_t = t; } }
// ---- an outside watcher with its own current sensors and its own sensor on the motor shaft, 4 kHz. It hears the same commands and works out the current itself.
double out_a = 0, out_due = 0, out_base = 0, out_gain = 0, out_top = 0, out_t = -1; int out_n = 0, out_hits = 0; bool out_set = false; Track otr; Rng orr;
void out_load(const J &c, uint64_t seed) { out_a = c.num("outside_a", 0); out_n = (int)c.num("outside_n", 4); orr.seed(seed, 22); out_gain = .02 * orr.g(); }
void outside() { if (out_a <= 0 || t < out_due) return; out_due = t + 250e-6; if (!out_set && t > .09) { double p, v, a; int f; tell(p, v, a, f); out_base = p - P.th; out_set = true; }
  const double word = std::floor((P.th + .0015 * std::sin(P.th)) / TAU * 16384 + .5) * TAU / 16384; otr.put(word, 250e-6, 200); if (!out_set || t < .12 || gate_stop) { out_hits = 0; return; }
  const double save = asked, w = want(t, word + out_base, otr.v) / g.kt_nm_a; asked = save; double y[2]; const double an = P.elec(P.th), i0 = P.iph(0), i1 = P.iph(1), i2 = P.iph(2); y[0] = (2 * i0 - i1 - i2) / 3; y[1] = (i1 - i2) / std::sqrt(3.); const double iq = (-y[0] * std::sin(an) + y[1] * std::cos(an)) * (1 + out_gain) + .5 * orr.g();
  const double e = std::fabs(iq - w); out_hits = e > out_a ? out_hits + 1 : 0; if (told_t < 0) out_top = std::max(out_top, e); if (out_hits >= out_n) { if (out_t < 0) out_t = t; stop_gates(t + 5e-6); if (told_t < 0) told_t = t; } }
