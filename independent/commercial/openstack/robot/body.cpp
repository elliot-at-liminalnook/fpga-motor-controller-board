// SPDX-License-Identifier: MIT
// A tree of rigid links on a fixed or free base, with sphere contact. No dependencies. OUR SIMULATION.
//
// Method: Featherstone's articulated-body algorithm. One pass out for speeds, one pass in for effective inertias,
// one pass out for accelerations, so cost grows in line with the number of joints.
// Every 6-vector is (angular, linear) in WORLD axes, taken at that link's own origin. Moving a quantity from a link to
// its parent is then only a shift by r = child origin - parent origin; nothing is rotated.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <vector>
namespace {
constexpr double G = 9.81;
struct V { double x = 0, y = 0, z = 0; };
V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
V operator*(double s, V a) { return {s * a.x, s * a.y, s * a.z}; }
double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
double norm(V a) { return std::sqrt(dot(a, a)); }
struct M { double a[3][3] = {}; };
M operator*(const M &p, const M &q) { M r; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) for (int k = 0; k < 3; ++k) r.a[i][j] += p.a[i][k] * q.a[k][j]; return r; }
M operator+(M p, const M &q) { for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) p.a[i][j] += q.a[i][j]; return p; }
M operator-(M p, const M &q) { for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) p.a[i][j] -= q.a[i][j]; return p; }
V operator*(const M &p, V v) { return {p.a[0][0] * v.x + p.a[0][1] * v.y + p.a[0][2] * v.z, p.a[1][0] * v.x + p.a[1][1] * v.y + p.a[1][2] * v.z, p.a[2][0] * v.x + p.a[2][1] * v.y + p.a[2][2] * v.z}; }
M tr(const M &p) { M r; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) r.a[i][j] = p.a[j][i]; return r; }
M skew(V v) { M r; r.a[0][1] = -v.z; r.a[0][2] = v.y; r.a[1][0] = v.z; r.a[1][2] = -v.x; r.a[2][0] = -v.y; r.a[2][1] = v.x; return r; }
M outer(V a, V b, double s) { double p[3] = {a.x, a.y, a.z}, q[3] = {b.x, b.y, b.z}; M r; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) r.a[i][j] = s * p[i] * q[j]; return r; }
M turn(V axis, double th) {                                                  // rotation by th about a unit axis
  double c = std::cos(th), s = std::sin(th); M r = outer(axis, axis, 1 - c), k = skew(axis);
  for (int i = 0; i < 3; ++i) { r.a[i][i] += c; for (int j = 0; j < 3; ++j) r.a[i][j] += s * k.a[i][j]; } return r; }
struct S6 { V w, v; };                                                       // motion: angular, linear.  force: moment, force
S6 operator+(S6 a, S6 b) { return {a.w + b.w, a.v + b.v}; }
S6 operator*(double s, S6 a) { return {s * a.w, s * a.v}; }
double dot(S6 a, S6 b) { return dot(a.w, b.w) + dot(a.v, b.v); }
struct I6 { M A, B, C; };                                                    // [A B; B' C]
S6 operator*(const I6 &I, S6 m) { return {I.A * m.w + I.B * m.v, tr(I.B) * m.w + I.C * m.v}; }
S6 out(S6 m, V r) { return {m.w, m.v + cross(m.w, r)}; }                     // motion, parent to child
S6 in(S6 f, V r) { return {f.w + cross(r, f.v), f.v}; }                      // force, child to parent
I6 in(const I6 &I, V r) { M k = skew(r), B = I.B + k * I.C; return {I.A + k * tr(I.B) - B * k, B, I.C}; }

struct Link {
  int up, slide, iq; M Rt; V pt, axis; double m; V c; M Ic;                  // parent (-1 for the base), slider?, index in q; fixed offset; mass, centre, inertia about it
  double lo, hi, damp, dry;                                                  // end stops, bearing drag, bearing dry friction
  M R; V o, a, r; S6 vel, bias, ext, pa, acc, U; I6 I, Ia; double D, u, x, z;   // x: joint torque made here (bearing and stops), z: how fast it falls with acceleration
};
struct Ball { int link; V c; double r; };
struct Box { V c, h; };
struct Touch { V s; bool on = false; };                                      // tangential stretch of the friction spring
struct Hit { int link; V p, f; };
struct Law { double k = 2e4, b = 1.5, mu = .8, kt = 1e4, ct = 30, stop_k = 2000, stop_c = 20; };
struct Push { int link; V f, p; };

struct Robot {
  std::vector<Link> L; std::vector<Ball> balls; std::vector<Box> boxes; std::vector<Touch> touch; std::vector<Hit> hits; std::vector<Push> pushes;
  std::vector<double> q, qd, qdd; bool freebase = false, floor = false; Law law; double dry_v = .01;
  double quat[4] = {0, 0, 0, 1}; V o, w, v; double work[4] = {};             // work done on the robot: joint torque, pushes, contact, bearings and stops

  void frames() {                                                           // where every link is and how it moves
    double x = quat[0], y = quat[1], z = quat[2], s = quat[3]; M R; double T[3][3] = {{1 - 2 * (y * y + z * z), 2 * (x * y - z * s), 2 * (x * z + y * s)}, {2 * (x * y + z * s), 1 - 2 * (x * x + z * z), 2 * (y * z - x * s)}, {2 * (x * z - y * s), 2 * (y * z + x * s), 1 - 2 * (x * x + y * y)}}; std::memcpy(R.a, T, sizeof T);
    for (auto &l : L) {
      if (l.up < 0) { l.R = R; l.o = o; l.vel = {w, v}; }
      else { const Link &p = L[l.up]; const double qi = q[l.iq], vi = qd[l.iq]; M J = p.R * l.Rt; l.a = J * l.axis; l.r = p.R * l.pt; if (l.slide) l.r = l.r + qi * l.a; l.o = p.o + l.r; l.R = l.slide ? J : turn(l.a, qi) * J;
        S6 S = l.slide ? S6{{}, vi * l.a} : S6{vi * l.a, {}}; l.vel = out(p.vel, l.r) + S; l.bias = {cross(l.vel.w, S.w), cross(l.vel.v, S.w) + cross(l.vel.w, S.v)}; }
      M Iw = l.R * l.Ic * tr(l.R), k = skew(l.R * (l.m * l.c)); V c = l.R * l.c; M C; for (int i = 0; i < 3; ++i) C.a[i][i] = l.m;
      l.I = {Iw - skew(c) * k, k, C}; } }
  // Sphere against floor and boxes. Normal: k d (1 + b * closing speed), never pulling. Tangent: a spring that sticks until mu * normal, then drags.
  void collide(double ds, double commit) {
    hits.clear(); const size_t W = boxes.size() + 1; touch.resize(balls.size() * W);
    for (size_t i = 0; i < balls.size(); ++i) { const Link &l = L[balls[i].link]; const V c = l.o + l.R * balls[i].c; const double rad = balls[i].r;
      for (size_t j = 0; j < W; ++j) { V n; double d; Touch &t = touch[i * W + j];
        if (j == 0) { n = {0, 0, 1}; d = floor ? rad - c.z : -1; }
        else { const Box &b = boxes[j - 1]; V e = c - b.c; double p[3] = {e.x, e.y, e.z}, h[3] = {b.h.x, b.h.y, b.h.z}, g[3], best = -1e300; int f = 0;
          for (int a = 0; a < 3; ++a) { g[a] = p[a] - std::clamp(p[a], -h[a], h[a]); if (std::fabs(p[a]) - h[a] > best) best = std::fabs(p[a]) - h[a], f = a; }
          V gap{g[0], g[1], g[2]}; double z = norm(gap); if (z > 0) { n = (1 / z) * gap; d = rad - z; } else { double u[3] = {}; u[f] = p[f] < 0 ? -1 : 1; n = {u[0], u[1], u[2]}; d = rad - best; } }
        if (d <= 0) { if (commit > 0) t = Touch{}; continue; }
        const V at = c - (rad - .5 * d) * n, u = l.vel.v + cross(l.vel.w, at - l.o); const double un = dot(u, n), fn = law.k * d * std::max(0., 1 - law.b * un); const V ut = u - un * n;
        V s = t.s - dot(t.s, n) * n, s1 = s + ds * ut, ft = -law.kt * s1 - law.ct * ut; const double z = norm(ft), lim = law.mu * fn; bool slip = z > lim; if (slip) ft = (z > 0 ? lim / z : 0) * ft;
        if (commit > 0) { t.on = true; t.s = slip ? (-1 / law.kt) * (ft + law.ct * ut) : s + commit * ut; if (slip) { double m = norm(t.s), top = lim / law.kt; if (m > top) t.s = (top / m) * t.s; } }
        hits.push_back({balls[i].link, at, fn * n + ft}); } } }
  void forces() { for (auto &l : L) l.ext = {}; auto add = [&](int i, V p, V f) { L[i].ext = L[i].ext + S6{cross(p - L[i].o, f), f}; }; for (auto &h : hits) add(h.link, h.p, h.f); for (auto &p : pushes) add(p.link, L[p.link].o + L[p.link].R * p.p, p.f); }
  // Accelerations. hh > 0 treats bearing drag and end stops as if at the end of hh, so they cannot blow up; q0, v0 are the angles and speeds hh starts from.
  void solve(const double *tau, double hh, const double *q0, const double *v0, S6 &base) {
    for (auto &l : L) { l.Ia = l.I; S6 h = l.I * l.vel; l.pa = S6{cross(l.vel.w, h.w) + cross(l.vel.v, h.v), cross(l.vel.w, h.v)} + -1 * l.ext; }
    for (size_t k = L.size(); k-- > 1;) { Link &l = L[k]; const S6 S = l.slide ? S6{{}, l.a} : S6{l.a, {}}; l.U = l.Ia * S; const double qi = q0[l.iq], vi = v0[l.iq]; double soft = l.damp + (l.dry > 0 ? l.dry / std::max(std::fabs(vi), dry_v) : 0), x = -soft * vi, z = hh * soft;
      const double pen = qi > l.hi ? qi - l.hi : qi < l.lo ? qi - l.lo : 0; if (pen != 0) { double t = -law.stop_k * (pen + hh * vi) - law.stop_c * vi; if (t * pen < 0) { x += t; z += hh * law.stop_c + hh * hh * law.stop_k; } }
      l.D = dot(S, l.U) + z; l.x = x; l.u = tau[l.iq] + x - dot(S, l.pa); Link &p = L[l.up]; const double e = 1 / l.D; I6 I = l.Ia; I.A = I.A - outer(l.U.w, l.U.w, e); I.B = I.B - outer(l.U.w, l.U.v, e); I.C = I.C - outer(l.U.v, l.U.v, e);
      S6 f = l.pa + I * l.bias + (l.u * e) * l.U; p.pa = p.pa + in(f, l.r); I6 J = in(I, l.r); p.Ia = {p.Ia.A + J.A, p.Ia.B + J.B, p.Ia.C + J.C}; l.z = z; }
    const S6 up{{}, {0, 0, G}}; Link &b = L[0]; b.acc = up; if (freebase) b.acc = solve6(b.Ia, -1 * b.pa);
    for (size_t k = 1; k < L.size(); ++k) { Link &l = L[k]; S6 a = out(L[l.up].acc, l.r) + l.bias; const double y = (l.u - dot(l.U, a)) / l.D; qdd[l.iq] = y; l.acc = a + (l.slide ? S6{{}, y * l.a} : S6{y * l.a, {}}); l.x -= l.z * y; }
    base = {b.acc.w, b.acc.v - up.v + cross(b.vel.w, b.vel.v)}; }             // back to the ordinary acceleration of the base origin
  static S6 solve6(const I6 &I, S6 f) { double A[6][6], b[6] = {f.w.x, f.w.y, f.w.z, f.v.x, f.v.y, f.v.z}; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) { A[i][j] = I.A.a[i][j]; A[i][j + 3] = I.B.a[i][j]; A[i + 3][j] = I.B.a[j][i]; A[i + 3][j + 3] = I.C.a[i][j]; }
    for (int j = 0; j < 6; ++j) { for (int k = 0; k < j; ++k) A[j][j] -= A[j][k] * A[j][k]; A[j][j] = std::sqrt(A[j][j]); for (int i = j + 1; i < 6; ++i) { for (int k = 0; k < j; ++k) A[i][j] -= A[i][k] * A[j][k]; A[i][j] /= A[j][j]; } }
    for (int i = 0; i < 6; ++i) { for (int k = 0; k < i; ++k) b[i] -= A[i][k] * b[k]; b[i] /= A[i][i]; } for (int i = 5; i >= 0; --i) { for (int k = i + 1; k < 6; ++k) b[i] -= A[k][i] * b[k]; b[i] /= A[i][i]; } return {{b[0], b[1], b[2]}, {b[3], b[4], b[5]}}; }
  void move(double h, V wm, V vm) { o = o + h * vm; const double th = h * norm(wm); if (th == 0) return; const V a = (std::sin(th / 2) / th * h) * wm; const double s = std::cos(th / 2), *p = quat; const V b{p[0], p[1], p[2]}, e = s * b + p[3] * a + cross(a, b); double r[4] = {e.x, e.y, e.z, s * p[3] - dot(a, b)}, z = 0; for (double t : r) z += t * t; z = 1 / std::sqrt(z); for (int i = 0; i < 4; ++i) quat[i] = z * r[i]; }
  // order 1: speed first, then angle with the new speed. order 2: the same forces taken at mid-step, angle with the mean speed.
  int step(double h, const double *tau, int order) {
    const size_t n = q.size(); std::vector<double> &q0 = tq, &v0 = tv; q0 = q; v0 = qd; const V w0 = w, vv0 = v, o0 = o; double quat0[4]; std::memcpy(quat0, quat, sizeof quat); tl.resize(L.size()); for (size_t i = 0; i < L.size(); ++i) tl[i] = L[i].vel; S6 b;
    if (order == 2) { collide(0, 0); forces(); solve(tau, h / 2, q0.data(), v0.data(), b); for (size_t i = 0; i < n; ++i) { q[i] += h / 2 * qd[i]; qd[i] += h / 2 * qdd[i]; } if (freebase) { move(h / 2, w0, vv0); w = w0 + h / 2 * b.w; v = vv0 + h / 2 * b.v; } frames(); }
    if (order == 2) collide(h / 2, h); else collide(h, h);
    forces(); solve(tau, order == 2 ? h / 2 : h, q0.data(), v0.data(), b); tx.clear(); for (auto &p : pushes) tx.push_back(L[p.link].o + L[p.link].R * p.p);
    for (size_t i = 0; i < n; ++i) { qd[i] = v0[i] + h * qdd[i]; const double dq = h * (order == 2 ? .5 * (v0[i] + qd[i]) : qd[i]); q[i] = q0[i] + dq; work[0] += tau[i] * dq; }
    for (auto &l : L) if (l.up >= 0) work[3] += l.x * h * (order == 2 ? .5 * (v0[l.iq] + qd[l.iq]) : qd[l.iq]);
    if (freebase) { w = w0 + h * b.w; v = vv0 + h * b.v; o = o0; std::memcpy(quat, quat0, sizeof quat); if (order == 2) move(h, .5 * (w0 + w), .5 * (vv0 + v)); else move(h, w, v); }
    // work of outside forces: each force times the move of the point it acts on
    tr_.clear(); for (auto &x : hits) tr_.push_back(x.p - L[x.link].o); std::vector<V> &r = tr_; const size_t np = pushes.size(); for (size_t i = 0; i < np; ++i) tx[i] = tx[i] - L[pushes[i].link].o; frames();
    auto dx = [&](int i, V p) { S6 a = order == 2 ? .5 * (tl[i] + L[i].vel) : L[i].vel; return h * (a.v + cross(a.w, p)); };
    for (size_t i = 0; i < hits.size(); ++i) work[2] += dot(hits[i].f, dx(hits[i].link, r[i])); for (size_t i = 0; i < np; ++i) work[1] += dot(pushes[i].f, dx(pushes[i].link, tx[i]));
    for (double x : qd) if (!(std::fabs(x) < 1e5)) return 1; return std::fabs(o.z) < 1e5 && norm(v) < 1e5 && norm(w) < 1e5 ? 0 : 1; }
  // Torque for a wanted motion, by adding up each link's force. base: wanted acceleration of the base; wrench: what the world must supply there.
  void inverse(const double *a, S6 base, bool contact, double *tau, double *wrench) {
    if (contact) { collide(0, 0); forces(); } else for (auto &l : L) l.ext = {};
    for (auto &l : L) { if (l.up < 0) l.acc = {base.w, base.v + V{0, 0, G} - cross(l.vel.w, l.vel.v)}; else { double y = a[l.iq]; l.acc = out(L[l.up].acc, l.r) + l.bias + (l.slide ? S6{{}, y * l.a} : S6{y * l.a, {}}); }
      S6 h = l.I * l.vel; l.pa = l.I * l.acc + S6{cross(l.vel.w, h.w) + cross(l.vel.v, h.v), cross(l.vel.w, h.v)} + -1 * l.ext; }
    for (size_t k = L.size(); k-- > 1;) { Link &l = L[k]; const double vi = qd[l.iq]; tau[l.iq] = dot(l.a, l.slide ? l.pa.v : l.pa.w) + l.damp * vi + (l.dry > 0 ? l.dry * vi / std::max(std::fabs(vi), dry_v) : 0); L[l.up].pa = L[l.up].pa + in(l.pa, l.r); }
    S6 f = L[0].pa; double t[6] = {f.w.x, f.w.y, f.w.z, f.v.x, f.v.y, f.v.z}; std::memcpy(wrench, t, sizeof t); }
  std::vector<double> tq, tv; std::vector<S6> tl; std::vector<V> tx, tr_;
};
V vec(const double *p) { return {p[0], p[1], p[2]}; }
}  // namespace

extern "C" {
void *rb_new(int freebase) { auto *r = new Robot; r->freebase = freebase; return r; }
void rb_free(void *p) { delete (Robot *)p; }
// d: Rt 9, pt 3, axis 3, mass, com 3, inertia about com 9, lo, hi, drag, dry
void rb_link(void *p, int up, int slide, int iq, const double *d) { auto &R = *(Robot *)p; Link l{}; l.up = up; l.slide = slide; l.iq = iq; std::memcpy(l.Rt.a, d, 72); l.pt = vec(d + 9); l.axis = vec(d + 12); l.m = d[15]; l.c = vec(d + 16); std::memcpy(l.Ic.a, d + 19, 72); l.lo = d[28]; l.hi = d[29]; l.damp = d[30]; l.dry = d[31]; R.L.push_back(l); if (up >= 0) { R.q.push_back(0); R.qd.push_back(0); R.qdd.push_back(0); } }
void rb_ball(void *p, int link, const double *c, double r) { ((Robot *)p)->balls.push_back({link, vec(c), r}); }
void rb_box(void *p, const double *c, const double *half) { ((Robot *)p)->boxes.push_back({vec(c), vec(half)}); }
void rb_law(void *p, int floor, const double *k) { auto &R = *(Robot *)p; R.floor = floor; R.law = {k[0], k[1], k[2], k[3], k[4], k[5], k[6]}; }
double *rb_q(void *p) { return ((Robot *)p)->q.data(); }
double *rb_qd(void *p) { return ((Robot *)p)->qd.data(); }
double *rb_work(void *p) { return ((Robot *)p)->work; }
void rb_set(void *p, const double *q, const double *qd, const double *b) { auto &R = *(Robot *)p; std::copy(q, q + R.q.size(), R.q.begin()); std::copy(qd, qd + R.q.size(), R.qd.begin()); R.o = vec(b); std::memcpy(R.quat, b + 3, 32); R.w = vec(b + 10); R.v = vec(b + 7); R.frames(); }
void rb_clear(void *p) { auto &R = *(Robot *)p; R.touch.clear(); R.hits.clear(); R.pushes.clear(); std::fill(R.work, R.work + 4, 0.); }
void rb_get(void *p, double *b) { auto &R = *(Robot *)p; double t[13] = {R.o.x, R.o.y, R.o.z, R.quat[0], R.quat[1], R.quat[2], R.quat[3], R.v.x, R.v.y, R.v.z, R.w.x, R.w.y, R.w.z}; std::memcpy(b, t, sizeof t); }
int rb_step(void *p, double h, const double *tau, int order) { return ((Robot *)p)->step(h, tau, order); }
void rb_push(void *p, int link, const double *f, const double *at) { auto &P = ((Robot *)p)->pushes; for (auto &x : P) if (x.link == link) { x.f = vec(f); x.p = vec(at); return; } P.push_back({link, vec(f), vec(at)}); }
void rb_accel(void *p, const double *tau, double *qdd, double *base) { auto &R = *(Robot *)p; S6 b; R.collide(0, 0); R.forces(); R.solve(tau, 0, R.q.data(), R.qd.data(), b); std::copy(R.qdd.begin(), R.qdd.end(), qdd); double t[6] = {b.v.x, b.v.y, b.v.z, b.w.x, b.w.y, b.w.z}; std::memcpy(base, t, sizeof t); }
void rb_inverse(void *p, const double *qdd, const double *base, int contact, double *tau, double *wrench) { ((Robot *)p)->inverse(qdd, {vec(base + 3), vec(base)}, contact, tau, wrench); }
int rb_hits(void *p, double *o, int cap) { auto &H = ((Robot *)p)->hits; int n = 0; for (auto &h : H) { if (n == cap) break; double t[7] = {(double)h.link, h.p.x, h.p.y, h.p.z, h.f.x, h.f.y, h.f.z}; std::memcpy(o + 7 * n++, t, sizeof t); } return n; }
// out: kinetic, potential, momentum 3, turning momentum about the world origin 3, mass, centre of mass 3
void rb_sums(void *p, double *o) { auto &R = *(Robot *)p; double K = 0, U = 0, m = 0; V P, H, C; for (auto &l : R.L) { S6 h = l.I * l.vel; V c = l.o + l.R * l.c; if (l.up >= 0 || R.freebase) { K += .5 * dot(h, l.vel); P = P + h.v; H = H + h.w + cross(l.o, h.v); } U += l.m * G * c.z; m += l.m; C = C + l.m * c; } double t[12] = {K, U, P.x, P.y, P.z, H.x, H.y, H.z, m, C.x / m, C.y / m, C.z / m}; std::memcpy(o, t, sizeof t); }
void rb_place(void *p, int link, double *o) { auto &l = ((Robot *)p)->L[link]; o[0] = l.o.x; o[1] = l.o.y; o[2] = l.o.z; std::memcpy(o + 3, l.R.a, 72); o[12] = l.vel.w.x; o[13] = l.vel.w.y; o[14] = l.vel.w.z; o[15] = l.vel.v.x; o[16] = l.vel.v.y; o[17] = l.vel.v.z; }
}
