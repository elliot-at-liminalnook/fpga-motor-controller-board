/* One landing leg: body, leg, sprung foot plate, motor behind an elastic gear with play. OUR SIMULATION. SPDX-License-Identifier: MIT
 *
 * Heights are positive DOWN. s = body - leg is how far the leg has folded, x_r is the same distance seen at the motor's side of the gear.
 * Everything is in metres and newtons at the foot: a motor torque T is a force T * N / r.
 * Dry friction is applied as an impulse that can stop a motion but not reverse it, so a brake really holds (no creep).
 * Energy is booked for every element; the caller checks that the sum closes. */
#include <math.h>
#include <string.h>
#define G 9.80665
enum { /* parameters, same order as model.P */
  MASS, FOOT, PLATE, MROT, V0, GAP, KGND, CGND, KPL, CPL, KGEAR, CGEAR, PLAY, FFIX, FLOAD, DRAG,      /* mechanics */
  TRAVEL, KSTOP, CSTOP,                                                                               /* the end stop of the leg */
  WN, ZETA, SREF, FMAX, LAG, MNOM,                                                                    /* the healthy drive's landing law */
  TFAULT, KIND, TDET,                                                                                 /* when, what, how long until noticed. KIND 0 none, 1 torque gone, 2 torque stuck, 3 full torque the wrong way, 4 gear broken */
  B_T0, B_T1, B_F,                                                                                    /* brake on the motor shaft: first grip, full grip after the notice; force */
  W_T, W_R, W_VD, PSI, LQ, NR, PP,                                                                    /* shorted windings: delay, ohm per phase in all, diode volts, flux linkage, henry, rotor rad per metre, pole pairs */
  S_K, S_S0, S_FF,                                                                                          /* spring beside the drive, always there: N/m, fold at which it starts to push */
  D_C, D_CX,                                                                                          /* damper beside the drive, always there: N s/m folding, unfolding */
  U_F,                                                                                                /* one-way friction beside the drive: N, resists folding only */
  A_S, A_F, A_K, A_ETA, A_C2,                                                                                /* absorber over the last part of the fold: start, flat force, its rise N/m (elastic), share of that not given back, N s2/m2 (oil through a hole) */
  I_T, I_K, I_C,                                                                                      /* Revision E's ideal spring and damper, from this delay on, spring starts unloaded */
  M2_F,                                                                                               /* second drive on the joint: share it can still give, N */
  P_MAX, P_STOP,                                                                                      /* the sprung foot plate's own end: stroke either way, stiffness there (0 = none) */
  F_WRONG,                                                                                            /* force of a motor that pushes the wrong way, 0 = FMAX */
  A_X1, A_F1, A_X2, A_F2, A_X3, A_F3, A_X4, A_F4,                                                     /* absorber's force curve by points (instead of A_K); after the last point the last slope goes on */
  TEND, H, NP };
enum { /* results */
  O_STOP, O_VSTOP, O_SMAX, O_SEND, O_VEND, O_GPEAK, O_GPRE, O_JPEAK, O_BWORK, O_BSPEED, O_IPEAK, O_WHEAT, O_ERR, O_SF, O_VF, O_ESTOP, O_AWORK, O_GEARPK, O_UWORK, O_DWORK, O_SMAXF, O_HOP, O_WANDER, O_DRIFT, O_PLATE, NO };
static double pos(double a) { return a > 0 ? a : 0; }
static double clampd(double a, double lo, double hi) { return a < lo ? lo : a > hi ? hi : a; }
/* absorber force at the squeeze x while it is squeezed; *e gets the energy under the curve */
static double curve(const double *p, double x, double *e) {
  if (x <= 0) { if (e) *e = 0; return 0; }
  if (p[A_X1] <= 0) { if (e) *e = .5 * p[A_K] * x * x; return p[A_K] * x; }
  double xa = 0, fa = 0, sum = 0;
  for (int i = 0; ; i++) { const double xb = p[A_X1 + 2 * i], fb = p[A_F1 + 2 * i], g = (fb - fa) / (xb - xa); if (x <= xb || i == 3) { const double f = fa + g * (x - xa); if (e) *e = sum + .5 * (fa + f) * (x - xa); return f; } sum += .5 * (fa + fb) * (xb - xa); xa = xb; fa = fb; }
}
/* one run; trace: rows of 8 every `every` steps, may be null */
int run(const double *p, double *o, double *trace, int rows, int every) {
  const double h = p[H], M = p[MASS], mf = p[FOOT], mp = p[PLATE], mr = p[MROT];
  double yb = -p[GAP], yf = -p[GAP], yp = -p[GAP], s_r = 0, vb = p[V0], vf = p[V0], vp = p[V0], vr = 0;
  double fm = 0, id = 0, iq = 0, crush = p[A_S], anchor = 0, work = 0, lost = 0, winding = 0; double lo = 1, hi = -1, m1 = 0, m2 = 0; int n1 = 0, n2 = 0, landed = 0; int shorted = 0, ideal = 0, broken = 0, n = 0;
  memset(o, 0, NO * sizeof(double)); o[O_STOP] = -1;
  const double kf = 1.5 * p[PP] * p[PSI] * p[NR];                       /* N per ampere (peak) at the foot */
  const double e0 = .5 * (M + mf + mp) * p[V0] * p[V0] + (M + mf + mp) * G * p[GAP] + .5 * p[S_K] * pow(pos(-p[S_S0]), 2);
  const int N = (int)(p[TEND] / h + .5);
  for (int k = 0; k < N; k++) {
    const double t = k * h, tn = t - p[TFAULT] - p[TDET]; const int hit = p[KIND] > 0 && t >= p[TFAULT], known = p[KIND] > 0 && tn >= 0;
    double s = yb - yf, v = vb - vf;
    if (hit && !o[O_SF]) { o[O_SF] = s; o[O_VF] = v; }
    if (p[KIND] == 4 && hit && !broken) { broken = 1; double d = s - s_r, half = .5 * p[PLAY], x = d > half ? d - half : d < -half ? d + half : 0; lost += .5 * p[KGEAR] * x * x; }
    /* healthy law: support the known weight, spring to the wanted fold, damp. It sees the motor side only. */
    double want = clampd(p[MNOM] * (G + p[WN] * p[WN] * (s_r - p[SREF]) + 2 * p[ZETA] * p[WN] * vr) - p[S_K] * pos(s_r - p[S_S0]) - p[S_FF], 0, p[FMAX]);   /* it knows the spring and the friction that sit beside it */
    if (yp <= 0 && s_r <= 1e-4 && vr <= 0) want = 0;                   /* in the air the leg waits, stretched */
    if (known) want = p[M2_F] > 0 ? clampd(want, 0, p[M2_F]) : 0;
    else if (hit && p[KIND] == 2) want = fm;
    else if (hit && p[KIND] == 1) want = p[M2_F] > 0 ? clampd(want, 0, p[M2_F]) : 0;
    else if (hit && p[KIND] == 3) want = p[M2_F] > 0 ? 0 : -(p[F_WRONG] > 0 ? p[F_WRONG] : p[FMAX]);    /* a second drive of the same size cancels it */
    if (hit && (p[KIND] == 1 || known) && p[M2_F] <= 0) fm = 0; else if (hit && p[KIND] == 3) fm = want; else fm += h / p[LAG] * (want - fm);
    double fw = 0;
    if (known && p[W_R] > 0 && tn >= p[W_T]) {                          /* windings tied together: two currents in the rotor's frame, solved implicitly */
      shorted = 1; double w = p[PP] * p[NR] * vr, a = hypot(id, iq), r = p[W_R] + (p[W_VD] > 0 ? p[W_VD] / (a > .5 ? a : .5) : 0), A = p[LQ] / h + r, B = w * p[LQ], x = p[LQ] / h * id, y = p[LQ] / h * iq - w * p[PSI];
      if (p[W_VD] > 0 && a < .5 && fabs(w) * p[PSI] < p[W_VD]) { id = iq = 0; } else { double d = A * A + B * B; id = (A * x + B * y) / d; iq = (A * y - B * x) / d; }
      fw = -kf * iq; a = hypot(id, iq); winding += h * 1.5 * r * a * a; if (a > o[O_IPEAK]) o[O_IPEAK] = a;
    }
    /* gear */
    double d = s - s_r, half = .5 * p[PLAY], over = d > half ? d - half : d < -half ? d + half : 0, fg = 0, fgk = 0;
    if (!broken && over != 0) { fgk = p[KGEAR] * over; fg = fgk + p[CGEAR] * (v - vr); if (fg * over < 0) fg = 0; }
    if (broken) fg = 0;
    /* elements beside the drive, from body to leg */
    double fs = p[S_K] * pos(s - p[S_S0]), fd = (v > 0 ? p[D_C] : p[D_CX]) * v, fa = 0, fi = 0, fstop = 0, fel = 0;
    if (s > p[A_S] && p[A_F] + p[A_K] + p[A_C2] + p[A_X1] > 0) {
      fel = curve(p, s - p[A_S], 0); fa += fel * (v > 0 ? 1 : 1 - p[A_ETA]); if (v > 0) fa += p[A_C2] * v * v;
    }
    const double block = p[A_F] > 0 && s >= crush - 1e-7 ? p[A_F] : 0;         /* crushes only where it is not crushed yet, never pushes back; booked with the dry friction below */
    if (s > crush) crush = s;
    if (p[I_K] > 0 && known && tn >= p[I_T]) { if (!ideal) { ideal = 1; anchor = pos(s); } fi = p[I_K] * pos(s - anchor) + p[I_C] * v; }
    double ov = s - p[TRAVEL]; if (ov > 0) { fstop = pos(p[KSTOP] * ov + p[CSTOP] * v); if (o[O_STOP] < 0) { o[O_STOP] = t; o[O_VSTOP] = v; } }
    if (s < 0) fstop += p[KSTOP] * s + (v < 0 ? p[CSTOP] * v : 0);      /* the leg cannot stretch beyond straight */
    const double fp = fs + fd + fa + fi + fstop, all = fg + fp;
    const double dp = yf - yp, pe = p[P_STOP] <= 0 ? 0 : dp > p[P_MAX] ? dp - p[P_MAX] : dp < -p[P_MAX] ? dp + p[P_MAX] : 0;      /* how far the plate is past its own stroke */
    double fpl = p[KPL] * dp + p[P_STOP] * pe + p[CPL] * (vf - vp), fgr = yp > 0 ? pos(p[KGND] * yp + p[CGND] * pos(vp)) : 0;
    /* step the speeds, then the dry friction as impulses */
    double b0 = vb, f0 = vf, p0 = vp, r0 = vr;
    vb += h * (G - all / M); vf += h * (G + (all - fpl) / mf); vp += h * (G + (fpl - fgr) / mp); vr += h * (fg - fm - fw - p[DRAG] * vr) / mr;
    double cap_g = p[FFIX] + p[FLOAD] * fabs(fg), cap_b = 0;
    if (known && p[B_F] > 0) cap_b = p[B_F] * clampd((tn - p[B_T0]) / (p[B_T1] - p[B_T0]), 0, 1);
    double J = h * (cap_g + cap_b), before = vr; if (fabs(vr) * mr <= J) vr = 0; else vr -= copysign(J / mr, vr);
    double jm = mr * (before - vr), share = cap_b / (cap_b + cap_g + 1e-30), wf = jm * .5 * (r0 + vr); lost += wf; o[O_BWORK] += share * wf;
    if (cap_b > 0 && o[O_BSPEED] == 0) o[O_BSPEED] = fabs(before);
    if (p[U_F] > 0 && vb - vf > 0) { double mu = M * mf / (M + mf), u = vb - vf, q = h * p[U_F] < mu * u ? h * p[U_F] : mu * u; vb -= q / M; vf += q / mf; double w = q * .5 * (vb - vf + b0 - f0); lost += w; o[O_UWORK] += w; }
    double jb = 0; if (block > 0 && vb - vf > 0) { double mu = M * mf / (M + mf), u = vb - vf; jb = h * block < mu * u ? h * block : mu * u; vb -= jb / M; vf += jb / mf; double w = jb * .5 * (vb - vf + b0 - f0); lost += w; o[O_AWORK] += w; }
    yb += h * vb; yf += h * vf; yp += h * vp; s_r += h * vr;
    double mv = .5 * (vb + b0) - .5 * (vf + f0), mrv = .5 * (vr + r0);
    /* energy: what left the motion for good, by element */
    work += h * (fm + fw) * mrv; lost += h * (p[DRAG] * vr * mrv + (fg - fgk) * (mv - mrv) + (fd + fi - p[I_K] * (ideal ? pos(s - anchor) : 0)) * mv + (fa - fel) * mv + (fstop - p[KSTOP] * (ov > 0 ? ov : s < 0 ? s : 0)) * mv + p[CPL] * (vf - vp) * (.5 * (vf + f0) - .5 * (vp + p0)) + (fgr - p[KGND] * pos(yp - h * vp)) * .5 * (vp + p0));
    o[O_AWORK] += h * fa * mv; o[O_DWORK] += h * fd * mv; if (fstop > 0 && ov > 0) o[O_ESTOP] += h * fstop * mv;
    s = yb - yf; v = vb - vf;
    if (s > o[O_SMAX]) o[O_SMAX] = s;
    if (hit) { if (fgr > o[O_GPEAK]) o[O_GPEAK] = fgr; if (fabs(fg) > o[O_GEARPK]) o[O_GEARPK] = fabs(fg); if (fabs(all + jb / h) > o[O_JPEAK]) o[O_JPEAK] = fabs(all + jb / h); if (s > o[O_SMAXF]) o[O_SMAXF] = s; if (landed && -yp > o[O_HOP]) o[O_HOP] = -yp; }
    else if (fgr > o[O_GPRE]) o[O_GPRE] = fgr;
    if (fabs(yf - yp) > o[O_PLATE]) o[O_PLATE] = fabs(yf - yp);
    if (t > p[TEND] - .04 && fabs(vb) > o[O_VEND]) o[O_VEND] = fabs(vb);
    if (t > p[TEND] - .1) { if (s < lo) lo = s; if (s > hi) hi = s; if (t > p[TEND] - .05) { m2 += s; n2++; } else { m1 += s; n1++; } }
    if (yp > 0) landed = 1;
    if (trace && k % every == 0 && n < rows) { double *r = trace + 8 * n++; r[0] = t; r[1] = s; r[2] = v; r[3] = fgr; r[4] = fg; r[5] = fp; r[6] = fm + fw; r[7] = yb; }
  }
  double s = yb - yf, d = s - s_r, half = .5 * p[PLAY], over = d > half ? d - half : d < -half ? d + half : 0, ov = s - p[TRAVEL], ea, dp = fabs(yf - yp), pe = p[P_STOP] > 0 ? pos(dp - p[P_MAX]) : 0; curve(p, s - p[A_S], &ea);
  double e1 = .5 * (M * vb * vb + mf * vf * vf + mp * vp * vp + mr * vr * vr) - G * (M * yb + mf * yf + mp * yp)
    + .5 * (broken ? 0 : p[KGEAR] * over * over) + .5 * p[S_K] * pow(pos(s - p[S_S0]), 2) + ea + .5 * p[P_STOP] * pe * pe + (ideal ? .5 * p[I_K] * pow(pos(s - anchor), 2) : 0)
    + .5 * p[KSTOP] * (ov > 0 ? ov * ov : s < 0 ? s * s : 0) + .5 * p[KPL] * (yf - yp) * (yf - yp) + .5 * p[KGND] * pow(pos(yp), 2);
  o[O_SEND] = s; o[O_WANDER] = hi - lo; o[O_DRIFT] = m2 / n2 - m1 / n1; o[O_WHEAT] = winding; o[O_ERR] = fabs(e0 - e1 - work - lost); (void)shorted;
  return n;
}
int many(const double *p, double *o, int lanes) { for (int i = 0; i < lanes; i++) run(p + i * NP, o + i * NO, 0, 0, 1); return NP * 1000 + NO; }
