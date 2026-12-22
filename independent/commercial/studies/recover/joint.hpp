// SPDX-License-Identifier: MIT
// Level 2, "joint": a short model of a moteus drive, its motor and its gear, for many joints at once. OUR SIMULATION.
// Reimplementation of the maker's control law (Apache-2.0 source read, not copied; vendor/moteus at dfd74db6, fw/):
//   position law and limits  bldc_servo_control.h:1262-1500, :941-1230    speed filter  motor_position.h:832, :1297-1340, :936
//   time-out                 bldc_servo_control.h:1595-1625, :1803-1808   after a fault bldc_servo_control.h:1564-1580
// Winding: average voltage per control step, no switching. Gear: same friction law as bench/plant.hpp (FricP is included, not copied),
// so gear agreement between levels 1 and 2 checks step size and coupling, never the friction law itself.
#pragma once
#include <deque>
#include "../../bench/json.hpp"
#include "../../bench/plant.hpp"
// COPY of openstack/twin/joint.hpp, sha256 28d3038e, 2026-12-22. Additions, all off by default, marked RECOVER:
//   jlim    the drive subtracts a step of its angle sensor that no motor could make
//   keepff  after lost commands the drive keeps the last extra torque (the maker passes 0.0f, bldc_servo_control.h:1600-1602)
//   slip    a sensor slip may take time (rate, rad/s at the rotor) instead of being instant
//   oa, ob  hidden zero error of the current sensors, A, in the two standing directions
namespace tw {
using bm::FricP; using bm::TAU;
constexpr double NaN = std::numeric_limits<double>::quiet_NaN();
struct Cmd { double t = 0; int mode = 0; double pos = NaN, vel = 0, ff = 0, kps = 1, kds = 1, tmax = 1e9, timeout = .1; };
enum { STOPPED = 0, FAULT = 1, ENABLING = 2, POSITION = 10, TIMEOUT = 11 };

struct Short {
  // --- set once
  int pp = 7; double R25 = .05, Rfet = .005, Ld = 3e-5, Lq = 3e-5, lam0 = .003, ihalf = 0, tc_r = .00393, tc_m = 0, mount = 0, cpr = 16384, elec_err = 0, the0 = 0;
  double Jm = 5e-5, N = 9, K = 1614, D = 0, lash = 0, f0 = 0, f1 = 0; FricP fm; std::vector<double> ck, ca, cp;
  double Vs = 24, Rs = .05, Cb = 470e-6;
  double T = 50e-6, kp = 0, kd = 0, wdq = 0, Rm = 0, Lm = 0, ktm = 0, imax = 100, rate = 1e4, pk = 0, pi = 0, vmaxr = 0, fpe = NaN, fve = NaN, tmo_nm = 5, vmax = 56, accel = 50 * TAU, pwm = 2e4, Plo = 1e9, Phi = 1e9, Vlo = 0, Vhi = 1; int tmode = 12;
  double delay = 25e-6, vdt = 0, i0 = 1, en_s = .0, diode = 0, node = 0, hotT = 75, hotM = 25, derA = -20, share = 0, told_c = 25;                       // the numbers found by fit.py
  double amb = 25, Cw = 30, Rwc = .5, Cc = 100, Rca = 2, Cf = .05, Rfh = 2, Ch = 50, Rha = 5;
  // --- state
  double t = 0, tc = 0, th = 0, w = 0, am = 0, id = 0, iq = 0, vb = 24, Tw = 25, Tc = 25, Tf = 25, Tl[3] = {25, 25, 25}, Th = 25, heat = 0, heatl[3] = {0, 0, 0}, theat = 0, R = .05, lam = .003;
  double filt = 0, vint = 0, xfilt = 0; bool seen = false, frozen = false, hung = false, off = false, cut = false; double jump = 0, word = 0, wrap0 = 0;
  int mode = STOPPED, fault = 0, cool = 0; double t_en = 0, left = NaN, cpos = NaN, cvel = 0, Id = 0, Iq = 0, dd = NaN, dq = NaN, fb = 24, fb1 = 24, pd_old = 0, pq_old = 0, vmaxw = 0, vbasew = 0, tq_ask = 0, mid = 0, miq = 0; Cmd c; std::deque<Cmd> in;
  struct Volt { double t, d, q, ang; int kind; }; Volt now{0, 0, 0, 0, 0}, next[3]; int nn = 0;    // kind 0 all off, 1 driving, 2 windings shorted. ang: electrical angle the drive used
  double sg = 0, sT = 0, si = 0, sb = 0, gear = 0; long seen_[5] = {0, 0, 0, 0, 0};
  // seen_: control steps on, at the torque or current ceiling, out of voltage, cutting current for heat; winding steps with back-EMF above the supply and gates off

  void load(const J &j) {
    { const J &m = j.at("motor"); pp = (int)m.num("pole_pairs", 7); R25 = m.num("r_ohm", .05); const double l = m.num("l_h", 3e-5); Ld = m.num("ld_h", l); Lq = m.num("lq_h", l); lam0 = m.num("kt_nm_a", .03) / (1.5 * pp); ihalf = m.num("flux_half_a", 0); the0 = m.num("theta_e0_rad", 0); tc_r = m.num("tc_r", tc_r); tc_m = m.num("tc_flux", 0); Jm = m.num("rotor_j", 5e-5); fm.b = m.num("viscous", 0); fm.fc = fm.fs = m.num("coulomb_nm", 0);
      for (auto &e : m.arr("cogging")) { ck.push_back(e.a[0].n); ca.push_back(e.a[1].n); cp.push_back(e.a[2].n); } }
    { const J &g = j.at("gear"); N = g.num("ratio", 1); K = g.num("k_nm_rad", 1e4); D = g.num("d_nm_s_rad", 0); lash = g.num("backlash_rad", 0); f0 = g.num("fric_fixed_nm", 0); f1 = g.num("fric_load", 0); }
    { const J &b = j.at("bus_supply"); Vs = b.num("v", 24); Rs = b.num("r_ohm", .05); Cb = b.num("c_f", 470e-6); }
    { const J &e = j.at("encoder"); cpr = e.num("cpr", 16384); mount = e.num("mount_rad", 0); }
    { const J &h = j.at("thermal"); amb = h.num("ambient_c", 25); Cw = h.num("c_wind", Cw); Rwc = h.num("r_wc", Rwc); Cc = h.num("c_case", Cc); Rca = h.num("r_ca", Rca); Tw = h.num("winding0_c", amb); Tc = h.num("case0_c", amb); }
    { const J &f = j.at("fit"); delay = f.num("delay_s", 25e-6); vdt = f.num("dead_v", 0); i0 = f.num("dead_i_a", 1); en_s = f.num("enable_s", .02); }
    { const J &b = j.at("drive"); pwm = b.num("pwm_hz", 2e4); T = b.num("period_s", 1 / pwm); const double mn = b.num("blank_s", 1.5e-6) * 2 * pwm; vmaxr = (1 - 2 * mn) / std::sqrt(3.); Plo = b.num("p_low_v_w", 1e9); Phi = b.num("p_high_v_w", 1e9); Vlo = b.num("p_low_v", 0); Vhi = b.num("p_high_v", 1);
      Rfet = b.num("rds_ohm", .005); diode = b.num("diode_w_a", 0); node = b.num("node_w", 0); elec_err = b.num("elec_err_rad", 0); Rm = b.num("r_set_ohm", R25 + Rfet); Lm = b.num("l_set_h", Lq); ktm = b.num("kt_set_nm_a", 1.5 * pp * lam0); }
    { const J &s = j.at("conf"); auto z = [&](const char *k, double d) { return s.num(k, d); }; kp = z("servo.pid_position.kp", 4) / TAU; kd = z("servo.pid_position.kd", .05) / TAU; wdq = TAU * z("servo.pid_dq_hz", 100); imax = z("servo.max_current_A", 100); rate = z("servo.max_current_desired_rate", 1e4); tmode = (int)z("servo.timeout_mode", 12); tmo_nm = z("servo.timeout_max_torque_Nm", 5); vmax = z("servo.max_voltage", 56);
      fpe = z("servo.fault_position_error", 0) * TAU; fve = z("servo.fault_velocity_error", 0) * TAU; accel = z("servo.default_accel_limit", 50) * TAU; hotT = z("servo.fault_temperature", 75); hotM = z("servo.temperature_margin", 25); derA = z("servo.derate_current_A", -20); const double wn = TAU * z("motor_position.sources.0.pll_filter_hz", 400) / 2.48; pk = 2 * wn; pi = wn * wn; Plo = std::min(Plo, z("servo.max_power_W", 1e9)); Phi = std::min(Phi, z("servo.max_power_W", 1e9)); }
    vb = fb = fb1 = Vs; Tf = Tl[0] = Tl[1] = Tl[2] = Th = told_c = amb; R = Rm; warm(); vbasew = vmaxw = 0; }           // the maker's speed ceiling climbs from zero at power-up through two filters: bldc_servo_control.h:665, :716, :1897-1898
  double vlimit() const { return vmaxr * std::sqrt(3.) * .5 * fb / (ktm / 1.5) ; }                                     // fastest speed the drive will ask for: bldc_servo_control.h:441-446, :706
  void warm() { R = R25 * (1 + tc_r * (Tw - 25)) + Rfet * (1 + .004 * (Tf - 25)); lam = lam0 * (1 + tc_m * (Tc - 25)); }
  double pos() const { return filt - wrap0; }

  void set_out(const Volt &v) { while (nn && next[nn - 1].t >= v.t) --nn; if (nn == 3) { now = next[0]; next[0] = next[1]; next[1] = next[2]; nn = 2; } next[nn++] = v; }
  void trip(int code) { if (mode == FAULT) return; mode = FAULT; fault = code; }
  // vote: the turning motor's own voltage shows where its magnets are. When it disagrees with the angle sensor by more than vote (rad, electrical) for 1 ms, the drive shifts the angle by the difference.
  // Once a slip has been seen it is believed three times sooner, so that a slip still going on is followed. Trusted only above vmin + 0.4 R i volts, and above the whole dead-time loss when little current flows. The dead-time loss (1.27 x fit.dead_v, along the current) is taken off, as the maker's drives can.
  // rerr, verr: hidden errors of this drive: resistance (ratio) and volts of dead-time loss. The voltage is that of the step before last, as sent
  double vote = 0, vote2 = 0, hold = 1e-3, vmin = .25, rerr = 1, verr = 0, Ed = 0, Eq = 0, vd1 = 0, vq1 = 0; int nvote = 0; long nfix = 0; double xtop = 0, xsum = 0; long xn = 0;          // xtop: largest disagreement in a trusted moment, for the false-alarm margin. xsum / xn: its mean over a move, for the check between moves
  // vote2: the lower limit once a slip has been seen (0: a third of vote). hold: s the disagreement must last
  double oa = 0, ob = 0, quiet = 0; bool still = false;                   // still: the reading has not changed although the rotor should have passed three marks. A freeze the drive can see for itself. The first version read the simulation's own fault flag here, which no drive can
  void ballot() { const double we = pp * vint, ia = std::hypot(mid, miq), loss = 1.27 * vdt * vb / Vs + verr, k = loss / std::max(ia, 1.), ed = vd1 - (Rm * rerr + k) * mid + we * Lm * miq, eq = vq1 - (Rm * rerr + k) * miq - we * Lm * mid, f = T / 1e-3; Ed += f * (ed - Ed); Eq += f * (eq - Eq);
    const double s = we < 0 ? -1 : 1, x = std::atan2(Ed * s, Eq * s); const bool on = mode == POSITION && !off && !hung && !still && std::hypot(Ed, Eq) > vmin + .4 * Rm * ia + (ia < 3 ? std::fabs(loss) : 0) && std::fabs(we) > 60; if (on) { xtop = std::max(xtop, std::fabs(x)); xsum += x; ++xn; } nvote = on && std::fabs(x) > (slipped ? (vote2 > 0 ? vote2 : vote / 3) : vote) ? nvote + 1 : 0;
    if (nvote * T >= hold) { fix -= x / pp; filt -= x / pp; const double c_ = std::cos(x), s_ = std::sin(x), a = Ed, b = Id, g = pd_old; Ed = c_ * Ed - s_ * Eq; Eq = s_ * a + c_ * Eq; Id = c_ * Id - s_ * Iq; Iq = s_ * b + c_ * Iq; pd_old = c_ * pd_old - s_ * pq_old; pq_old = s_ * g + c_ * pq_old; slipped = true; ++nfix; nvote = 0; } }
  double jlim = 0, raw = 0, fix = 0, slip_left = 0, slip_rate = 0; bool raw_ok = false, slipped = false, keepff = false;       // RECOVER
  void sense() { if (slip_left != 0) { const double d = slip_rate > 0 ? std::clamp(slip_left, -slip_rate * T, slip_rate * T) : slip_left; jump += d; slip_left -= d; }
    double u = std::floor((th + mount + jump) / TAU * cpr) / cpr * TAU; if (frozen) u = raw_ok ? raw : u; if (raw_ok && u == raw) quiet += std::fabs(vint) * T; else { quiet = 0; still = false; } if (quiet > 3 * TAU / cpr) still = true;
    if (jlim > 0 && raw_ok) { const double d = u - raw - vint * T; if (std::fabs(d) > jlim) { fix -= d; slipped = true; } } raw = u; raw_ok = true; u += fix; word = u; if (!seen) { seen = true; filt = word; wrap0 = TAU * std::floor(word / TAU + .5); } const double e = word - filt; vint += T * pi * e; filt += T * (vint + pk * e); }
  void current(double want_d, double want_q) {
    double a = std::cos(eps), b = std::sin(eps), md = a * id + b * iq, mq = -b * id + a * iq; if (oa != 0 || ob != 0) zero_error(md, mq); mid = md; miq = mq;                // what the drive's angle makes of the true current
    const double top = share > 0 ? std::clamp(imax + share * (derA - imax), 0., imax) : imax; ++seen_[0]; if (std::fabs(want_q) > top || capped) ++seen_[1]; if (share > 0) ++seen_[3]; capped = false; want_q = std::clamp(want_q, -top, top); want_d = std::clamp(want_d, -top, top);
    const double pw = 1.5 * std::fabs(pd_old * want_d + pq_old * want_q), cap = std::clamp(Plo + (Phi - Plo) * (fb - Vlo) / (Vhi - Vlo), std::min(Phi, Plo), std::max(Phi, Plo)) * pwm / 3e4; if (pw > cap) { want_d *= cap / pw; want_q *= cap / pw; }
    const double s = rate > 0 ? rate * T : 1e9; dd = std::isnan(dd) ? want_d : dd + std::clamp(want_d - dd, -s, s); dq = std::isnan(dq) ? want_q : dq + std::clamp(want_q - dq, -s, s);
    const double we = pp * cvel, ed = md - dd, eq = mq - dq, P = wdq * Lm, I = wdq * Rm * T; Id += I * ed; Iq += I * eq;
    const double fd = want_d * Rm - we * Lm * want_q, fq = want_q * Rm + we * Lm * want_d, M = vmaxr * fb; double vd = -(P * ed + Id) + fd, vq = -(P * eq + Iq) + fq;
    if (vd * vd + vq * vq >= M * M) { ++seen_[2]; const double d = std::clamp(vd, -M, M), z = std::sqrt(std::max(0., M * M - d * d)), q = std::clamp(vq, -z, z); if (d != vd) Id = -(d - fd) - P * ed; if (q != vq) Iq = -(q - fq) - P * eq; vd = d; vq = q; }
    Id = std::clamp(Id, -M, M); Iq = std::clamp(Iq, -M, M); vd1 = pd_old; vq1 = pq_old; pd_old = vd; pq_old = vq; set_out({tc + delay, vd / fb, vq / fb, pp * filt_used, 1}); }
  double eps = 0, filt_used = 0;
  void zero_error(double &d, double &q) const { const double a = pp * filt_used, c_ = std::cos(a), s_ = std::sin(a); d += c_ * oa + s_ * ob; q += c_ * ob - s_ * oa; }
  void regulate(double kps, double kds, double ff, double lim, bool hold) {
    cvel = std::clamp(cvel, -vmaxw, vmaxw); cpos += cvel * T; const double e = hold ? pos_used - cpos : 0, r = vint - cvel;
    if (fpe > 0 && std::fabs(pos_used - cpos) > fpe) return trip(49); if (fve > 0 && std::fabs(r) > fve) return trip(50);
    tq_ask = -(kp * kps * e + kd * kds * r) + ff; capped = std::fabs(tq_ask) > lim; tq_ask = std::clamp(tq_ask, -lim, lim); const double over = fb1 - (vmax - 3); current(over > 0 ? -over / .025 : 0, tq_ask / ktm); }
  double pos_used = 0; bool capped = false;
  void start() { Id = Iq = 0; dd = dq = NaN; Iq = -vint * ktm / 1.5; cpos = NaN; cvel = 0; }                             // integrator starts at the back-EMF: bldc_servo_control.h:830-850
  void control() {
    while (!in.empty() && in.front().t <= tc + 1e-12) { const bool keep = std::isnan(in.front().pos); c = in.front(); in.pop_front(); left = c.timeout; fresh = !keep; if (c.mode == STOPPED && mode != FAULT) mode = STOPPED; else if (c.mode == STOPPED) { mode = STOPPED; fault = 0; } else if (mode == STOPPED) { mode = ENABLING; t_en = tc + en_s; } }
    if (vb < 5 && t > 0) dead = true; if (dead) { nn = 0; now.kind = 0; } if (hung || dead) return; sense(); filt_used = filt - mount; pos_used = pos(); eps = pp * (filt_used - th) + elec_err; { double d = std::cos(eps), s = std::sin(eps); mid = d * id + s * iq; miq = -s * id + d * iq; if (oa != 0 || ob != 0) zero_error(mid, miq); } if (vote > 0) ballot();
    fb += 2 * T * (vb - fb); fb1 += std::min(1., 1000 * T) * (vb - fb1); vbasew += 5 * T * (vlimit() - vbasew); vmaxw += 10 * T * (vbasew - vmaxw); if (left > 0) left = std::max(0., left - T);
    if (mode == ENABLING && tc >= t_en - 1e-9) { mode = POSITION; start(); }
    if (mode == POSITION || mode == TIMEOUT) { if (vb > vmax) trip(34); else if (vb < 4) trip(40); else if (share > 1) trip(38); }
    if (mode == POSITION && left <= 0) mode = TIMEOUT;
    if (mode == POSITION) { cool = 256; if (fresh) { cpos = c.pos; fresh = false; } else if (std::isnan(cpos)) cpos = pos_used; cvel = c.vel; regulate(c.kps, c.kds, c.ff, c.tmax, true); }
    else if (mode == TIMEOUT) { if (tmode == 12) { cool = 256; cvel = 0; regulate(0, c.kds, 0, tmo_nm, false); }
      else if (tmode == 10) { cool = 256; cvel -= std::clamp(cvel, -accel * T, accel * T); if (std::isnan(cpos)) cpos = pos_used; regulate(1, 1, keepff ? c.ff : 0, 1e9, true); }
      else if (tmode == 15) set_out({tc + delay, 0, 0, 0, 2}); else rest(); }
    if (mode == FAULT || mode == STOPPED) rest(); else if (mode == ENABLING) set_out({tc, 0, 0, 0, 0}); }
  bool fresh = false, dead = false;                          // dead: below 5 V the processor is taken as off, as studies/capstone/joint.hpp does
  // In a fault the maker clears its integrators every cycle: ISR_ClearPid, bldc_servo_control.h:742-775.
  void rest() { if (cool > 64) { --cool; cvel = 0; Id = Iq = 0; dd = dq = NaN; current(0, 0); } else { if (cool) --cool; pd_old = pq_old = 0; set_out({tc, 0, 0, 0, 0}); } }

  void winding(double h) {
    const double a0 = pp * (th + .5 * h * w), we = pp * w; int kind = now.kind; double vd = 0, vq = 0, t0 = t; const double t1 = t + h;
    for (int k = 0; k <= nn; ++k) { const double te = k < nn ? std::clamp(next[k].t, t0, t1) : t1, f = (te - t0) / h; const Volt &v = k ? next[k - 1] : now; if (f > 0) { kind = v.kind; if (v.kind == 1) { const double x = v.ang + elec_err - a0, cx = std::cos(x), sx = std::sin(x); vd += f * (v.d * cx - v.q * sx); vq += f * (v.d * sx + v.q * cx); } } t0 = te; }
    while (nn && next[0].t <= t1 + 1e-13) { now = next[0]; for (int k = 1; k < nn; ++k) next[k - 1] = next[k]; --nn; }
    if (kind == 0 || off) { id = iq = 0; if (std::sqrt(3.) * lam * std::fabs(we) > vb) ++seen_[4]; const double k = cut ? 0 : 1; vb += k * (Vs - vb) * (1 - decay(h)); miq_step = 0; Tstep = 0; return; }
    vd *= vb; vq *= vb; const double g = ihalf > 0 ? 1 / (1 + iq * iq / (ihalf * ihalf)) : 1, dv = kind == 1 ? vdt * vb / Vs : 0, vda = vd, vqa = vq;
    { const double a = a0 + the0, ca_ = std::cos(a), sa = std::sin(a); double ed = 0, eq = 0; for (int x = 0; x < 3; ++x) { const double u = ca_ * bm::PC[x] + sa * bm::PS[x], v = sa * bm::PC[x] - ca_ * bm::PS[x], i = u * id - v * iq; heatl[x] += (Rfet * i * i + diode * std::fabs(i) + node) * h; if (dv <= 0) continue; const double r = std::fabs(i) / i0, z = std::copysign(r < 1 ? .5 * r : 1 - .5 / r, i) * dv; ed += u * z; eq -= v * z; } vd -= 2. / 3 * ed; vq -= 2. / 3 * eq; }
    const double A = Ld / h + .5 * R, B = -.5 * we * Lq, C = .5 * we * Ld, E = Lq / h + .5 * R, x = vd + (Ld / h - .5 * R) * id + .5 * we * Lq * iq, y = vq + (Lq / h - .5 * R) * iq - .5 * we * Ld * id - we * lam * g, dt = A * E - B * C, nd = (x * E - B * y) / dt, nq = (A * y - C * x) / dt, md = .5 * (id + nd), mq = .5 * (iq + nq);
    id = nd; iq = nq; miq_step = mq; const double gm = ihalf > 0 ? 1 / (1 + mq * mq / (ihalf * ihalf)) : 1; Tstep = 1.5 * pp * (lam * gm + (Ld - Lq) * md) * mq; const double i2 = md * md + mq * mq; heat += 1.5 * (R - Rfet) * i2 * h;
    const double ib = 1.5 * (vda * md + vqa * mq) / vb; sb += ib * h; if (cut) vb = std::max(.5, vb - ib * h / Cb); else { const double z = Vs - Rs * ib; vb = z + (vb - z) * decay(h); } }
  // Dead time: current i needs i0 = C V / dead time to swing a node fully. Lost share of (dead time x rate x V): i / 2 i0 below that, 1 - i0 / 2 i above.
  double miq_step = 0, Tstep = 0, eh = -1, ev = 0; double decay(double h) { if (h != eh) { eh = h; ev = std::exp(-h / (Rs * Cb)); } return ev; }
  void mech(double h, double q, double qd) {                               // q: link angle at the middle of the step
    const double wm = w + .5 * h * am, a = th + .5 * h * w, tw = a / N - q; double z = tw > .5 * lash ? tw - .5 * lash : tw < -.5 * lash ? tw + .5 * lash : 0, g = 0; if (z != 0) { g = K * z + D * (wm / N - qd); if (g * z < 0) g = 0; }
    double k = 0; for (size_t i = 0; i < ck.size(); ++i) k += ca[i] * std::sin(ck[i] * a + cp[i]); const double f = fm.step(wm, h, (f0 + f1 * std::fabs(g)) / N, Jm);
    am = (Tstep + k - f - g / N) / Jm; const double w1 = w + h * am; th += .5 * h * (w + w1); w = w1; gear = g; sg += g * h; sT += Tstep * h; si += miq_step * h; }
  void cool_down(double h) { const double qw = (Tw - Tc) / Rwc * h, qc = (Tc - amb) / Rca * h, n = 0; double f = 0; Tw += (heat - qw) / Cw; Tc += (qw - qc) / Cc; Tf = 0; for (int x = 0; x < 3; ++x) { const double o = (Tl[x] - Th) / Rfh * h; Tl[x] += (heatl[x] - o) / Cf; f += o; heatl[x] = 0; Tf = std::max(Tf, Tl[x]); } Th += (f - (Th - amb) / Rha * h) / Ch; heat = n; told_c += std::min(1., h * 2) * (Tf - told_c); share = std::max(0., (told_c - hotT + hotM) / hotM); warm(); }

  double advance(double te, double q, double qd) { const double t0 = t; sg = sT = si = sb = 0;
    while (t < te - 1e-12) { if (tc <= t + 1e-12) { control(); tc += T; } const double h = std::min(te, tc) - t; winding(h); mech(h, q + qd * (t - t0 + .5 * h), qd); t = std::min(te, tc); }
    if (t - theat > 1e-3) { cool_down(t - theat); theat = t; } if (!(std::fabs(w) < 1e6)) throw std::runtime_error("joint diverged"); const double h = te - t0; sg /= h; sT /= h; si /= h; sb /= h; return sg; }
};
} // namespace tw
