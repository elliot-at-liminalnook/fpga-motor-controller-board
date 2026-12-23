// SPDX-License-Identifier: MIT
// Revision E's fault monitor beside the simulated joint. Goes into the middle of studies/capstone/joint.hpp's Joint (native.py does it in a copy).
//
// EXECUTED UNCHANGED, commit 00001f2e: reve/controller/sender.h (what the drive reports 60,000 times a second) and inspect.h (their rules, the software twin of their FPGA logic).
// OURS, from the numbers of their reve/lab/sidecar.py `alternative` and second_angle.py `sense`: the second current sensors and the optical shaft track. Same copy as studies/weakout/monitor.hpp.
// OURS TOO: what happens after an alarm. No committed file acts on it, and their circuit that would is not built.
//   mon_cut = 1: the alarm opens the gates past the program at once. mon_cut = 0: the alarm only stops the health wire.
// The monitor sees codes, words and the drive's own numbers. It never sees the true current, the true angle or a planted fault.
struct EPair_ { double x = 0, y = 0; };
struct Second { double gain[2], bias[2], mount, amp, off, start, width[4], delay; Rng r; } two;
bool mon = false, mon_was = false, mon_cut = true, mon_quiet = false; ESTable crc_a{}; EIProfile crc_b{}; ESBuffer sb{}; EIHistory eh{}; unsigned mon_why = 0, mon_mask = 0xfff; double mon_t = -1, turn2 = 0; bool mon_log = false; std::vector<uint8_t> mon_book; uint16_t win[3][25] = {}; double sum2[2] = {}; long mon_n = 0; int mon_gap = 0;
void (*peek)(double *) = nullptr; void (*plant)(double) = nullptr; void (*lease)(int) = nullptr; void (*limit)(double) = nullptr; const char *law_why = ""; int law_fault = 0; bool deaf = false; double permit_s = .02, wide = 1, max_perr = 1e9, max_verr = 1e9;
void reve_load(const J &c, uint64_t seed, void *h) {
  peek = (void (*)(double *))dlsym(h, "weak_peek"); plant = (void (*)(double))dlsym(h, "weak_plant"); lease = (void (*)(int))dlsym(h, "joint_lease"); limit = (void (*)(double))dlsym(h, "joint_limit"); if (!peek || !plant || !lease || !limit) throw std::runtime_error("not the Revision E library of studies/reveinjoint");
  permit_s = c.num("permit_s", .02); max_perr = c.num("fault_position_rev", 1e9) * TAU; max_verr = c.num("fault_velocity_rev_s", 1e9) * TAU; mon = c.num("monitor", 0) != 0; mon_cut = c.num("monitor_cut", 1) != 0; mon_mask = (unsigned)c.num("monitor_mask", 0xfff); mon_log = c.num("monitor_log", 0) != 0;
  if (!mon) return;
  for (unsigned i = 0; i < 256; ++i) { unsigned v = i; for (int k = 0; k < 8; ++k) v = v & 128 ? (v << 1 ^ 7) & 255 : v << 1; crc_a.c[i] = crc_b.rem[i] = (uint8_t)v; }
  auto &z = two; z.r.seed(seed, 21); auto a = [&](double x, double y) { return x + (y - x) * z.r.u(); }; const double M = TAU / 21600, span = apc * full / 2;
  for (int i = 0; i < 2; ++i) { z.gain[i] = a(-.006, .006); z.bias[i] = a(-.0015, .0015) * .6 * span; }
  z.mount = a(-6, 6) * M; z.amp = a(4, 40) * M; z.off = a(0, TAU); z.start = a(0, TAU); for (double &w : z.width) w = a(-.16, .16); z.delay = a(.4e-6, 2e-6); }
void mon_take(int sk_) {                                                                 // one converter reading of all three leads has just been made
  const int s = (sk_ + 19) % 25; for (int l = 0; l < 3; ++l) { for (int k = 0; k < 24; ++k) win[l][k] = win[l][k + 1]; win[l][24] = (uint16_t)sbuf[3 * sk_ + l]; }
  if (s >= 7 && s <= 18) for (int l = 0; l < 2; ++l) sum2[l] += std::clamp(std::floor((P.ys[l] * (1 + two.gain[l]) + two.bias[l]) / apc + .68 * two.r.g() + .5), -2048., 2047.);
  if (s == 13) { auto &z = two; const double p = P.th - z.delay * P.w, line = (p - z.start + z.mount + z.amp * std::sin(p + z.off)) * 2000 / TAU, up = std::floor(line + .5); const double e = up - (line - up < z.width[((long)up % 4 + 4) % 4] ? 1 : 0); turn2 = P.m.pp * (z.start + (e + .5) * TAU / 2000) + P.the0 + TAU / 4; } }
void mon_alarm(unsigned why, double when) { if (mon_t >= 0) return; mon_why = why; mon_t = when; mon_quiet = true; if (mon_cut) stop_gates(when); }
// It drove, and now a whole period has passed without a record: "a missing decision has its own failure indication" (their MONITOR.md). When the drive switched itself off in that period there is nothing left to cut, and nothing is noted.
void mon_missing() { sum2[0] = sum2[1] = 0; if (mon_was && ++mon_gap >= 2 && powered()) mon_alarm(2048, t); }
void mon_step() {                                                                        // after each control step of the drive: its record, their rules
  double z[4]; peek(z); const bool ok = z[2] > 0 && !law_fault;
  if (gate_stop || mon_t >= 0) return;
  if (!ok) { mon_missing(); return; }
  mon_gap = 0;
  if (!mon_was) { sb = ESBuffer{}; eh = EIHistory{}; mon_was = true; mon_n = 0; mon_book.clear(); }
  ESSource x{}; memcpy(x.raw, win, sizeof win); x.tag = sb.next; x.center = (float)std::remainder(z[0], TAU); x.displacement = (float)z[1]; x.packet[0] = obs.enc; ESTransfer out{}; const unsigned slot = sb.next;
  x.prefix = 1; es_send(&crc_a, &x, &sb, &out); x.prefix = 0; es_send(&crc_a, &x, &sb, &out);
  EIPair p{}; memcpy(p.a, out.b, 12); auto put = [&](int at, int v) { p.b[at] = (uint8_t)(v >> 8); p.b[at + 1] = (uint8_t)v; }; const long ang2 = std::lround(turn2 / TAU * 65536);
  put(0, (int)slot); put(2, (int)(ang2 & 65535)); for (int l = 0; l < 2; ++l) put(4 + 2 * l, (int)sum2[l] & 65535); put(8, 3103); p.b[10] = 80; unsigned r = 165; for (int i = 0; i < 11; ++i) r = crc_b.rem[r ^ p.b[i]]; p.b[11] = (uint8_t)r; ++mon_n;
  sum2[0] = sum2[1] = 0; unsigned why = ei_watch(&crc_b, &p, &eh) & mon_mask; if (mon_n == 1) why &= ~256u;   // no earlier reading to compare the first one with
  if (mon_log) mon_book.insert(mon_book.end(), (uint8_t *)&p, (uint8_t *)&p + 24);      // for the test that reads the packets again
  if (why) mon_alarm(why, t); }
// ---- the joint law in front of their current loop. OURS: Revision E has no general position law. Same stiffness, damping and torque ceiling as the bought drive's settings, and the bought drive's own two limits on following errors.
void reve_law() {
  if (seen) ang += std::remainder((double)obs.enc - (double)last, (double)enc.cpr) * TAU / enc.cpr; else ang = obs.enc * TAU / enc.cpr; last = obs.enc; seen = true; const double T_ = CH * half; tr.put(ang, T_, fv);
  bm_cmd c{}; const bool go = have && cur.mode != BM_STOP && !law_fault; const double tau = want(t, ang, tr.v);
  if (go) { const double age = t - cur_t, e = cur.pos_rad + cur.vel_rad_s * std::min(age, timeout) - ang, ev = (age < timeout ? cur.vel_rad_s : 0) - tr.v; if (std::fabs(e) > max_perr) law_fault = 49; else if (std::fabs(ev) > max_verr) law_fault = 50; }
  c.mode = go && !law_fault ? BM_CURRENT : BM_STOP; c.iq_a = std::clamp(tau / g.kt_nm_a, -.999 * wide * g.i_max_a, .999 * wide * g.i_max_a); lease(have && t - cur_t <= permit_s);
  if (api->command(&c) != 0) ++rejected; if (ext) ext->samples((const int32_t(*)[3])sbuf.data(), ext->n_samples); }
bool reve_lives() { double z[4]; peek(z); return z[2] > 0 && !law_fault && !hang && !dead_mcu && !gate_stop; }
