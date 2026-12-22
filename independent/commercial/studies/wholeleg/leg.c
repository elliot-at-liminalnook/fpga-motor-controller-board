/* A leg in its own plane: body, thigh, shin, foot, and a floor under heel and toe. OUR SIMULATION. SPDX-License-Identifier: MIT
 * x forward, z up, angles about +y as in openstack/robot, so a positive turn moves a hanging link's end backwards. Unknowns: body x, z, tilt, then one angle a joint, child minus parent.
 * Method: mass matrix from the speed of every link's centre (its Jacobian), solved directly. openstack/robot does the same job recursively in 3D, so the two share no formula except the floor's.
 * One call moves on by h with constant joint torques, in n explicit midpoint steps. Work done by each cause is added up along the way: E(t) - E(0) must equal the sum. */
#include <math.h>
#include <string.h>
#define L 4            /* links: 0 body, 1 thigh, 2 shin, 3 foot */
#define U (L + 2)
#define G 9.81
typedef struct { double m[L], cx[L], cz[L], I[L], px[L], pz[L];      /* mass, centre in the link's axes, inertia about it, place of the link's joint in its parent's axes */
  double fx[2], fz, r, k, b, mu, kt, ct, lo[L], hi[L], sk, sc;       /* heel and toe centre in the foot's axes, radius; floor law of openstack/robot, for both sides of the foot together; end stops */
  double q[U], v[U], s[2]; int held; double work[4], load[2], fric[2]; } leg;      /* state; stretch of each friction spring; work of: joints, floor, end stops, whoever holds the body (0) */
int leg_size(void) { return sizeof(leg); }
int leg_doubles(void) { return (int)((sizeof(leg) - 16) / 8); }

typedef struct { double x[L], z[L], X[L], Z[L], w[L]; } pose;        /* joint and centre of each link, turning speed */
static void look(const leg *g, const double *q, const double *v, pose *p) {
  double a = q[2], w = v[2]; double c = cos(a), s = sin(a); p->x[0] = q[0]; p->z[0] = q[1];
  for (int i = 0; i < L; ++i) {
    if (i) { p->x[i] = p->x[i - 1] + c * g->px[i] + s * g->pz[i]; p->z[i] = p->z[i - 1] - s * g->px[i] + c * g->pz[i]; a += q[2 + i]; w += v[2 + i]; c = cos(a); s = sin(a); }
    p->w[i] = w; p->X[i] = p->x[i] + c * g->cx[i] + s * g->cz[i]; p->Z[i] = p->z[i] - s * g->cx[i] + c * g->cz[i]; } }
/* speed of a point of link i: x' = vx + sum v_j (z - z_j), z' = vz - sum v_j (x - x_j) over the joints up to i */
static void speed(const pose *p, const double *v, int i, double x, double z, double *vx, double *vz) { *vx = v[0]; *vz = v[1]; for (int j = 0; j <= i; ++j) { *vx += v[2 + j] * (z - p->z[j]); *vz -= v[2 + j] * (x - p->x[j]); } }
static void push(const pose *p, int i, double x, double z, double fx, double fz, double *f) { f[0] += fx; f[1] += fz; for (int j = 0; j <= i; ++j) f[2 + j] += fx * (z - p->z[j]) - fz * (x - p->x[j]); }

/* mass matrix, and the generalised force of gravity and of turning (what is left when nothing accelerates) */
static void mass(const leg *g, const pose *p, double M[U][U], double *f) {
  memset(M, 0, U * U * sizeof(double)); double ax = 0, az = 0;      /* acceleration of joint i when no unknown accelerates */
  for (int i = 0; i < L; ++i) {
    if (i) { const double w2 = p->w[i - 1] * p->w[i - 1]; ax -= w2 * (p->x[i] - p->x[i - 1]); az -= w2 * (p->z[i] - p->z[i - 1]); }
    const double w2 = p->w[i] * p->w[i], m = g->m[i], gx = ax - w2 * (p->X[i] - p->x[i]), gz = az - w2 * (p->Z[i] - p->z[i]); push(p, i, p->X[i], p->Z[i], -m * gx, -m * (gz + G), f);
    double jx[U] = {1, 0}, jz[U] = {0, 1}; for (int j = 0; j <= i; ++j) { jx[2 + j] = p->Z[i] - p->z[j]; jz[2 + j] = -(p->X[i] - p->x[j]); }
    for (int a = 0; a < i + 3; ++a) for (int b = 0; b < i + 3; ++b) M[a][b] += m * (jx[a] * jx[b] + jz[a] * jz[b]) + (a > 1 && b > 1 ? g->I[i] : 0); } }

static void solve(double M[U][U], double *f, int from) {             /* Cholesky on the unknowns from..U-1 */
  for (int j = from; j < U; ++j) { for (int k = from; k < j; ++k) M[j][j] -= M[j][k] * M[j][k]; M[j][j] = sqrt(M[j][j]); for (int i = j + 1; i < U; ++i) { for (int k = from; k < j; ++k) M[i][j] -= M[i][k] * M[j][k]; M[i][j] /= M[j][j]; } }
  for (int i = from; i < U; ++i) { for (int k = from; k < i; ++k) f[i] -= M[i][k] * f[k]; f[i] /= M[i][i]; } for (int i = U - 1; i >= from; --i) { for (int k = i + 1; k < U; ++k) f[i] -= M[k][i] * f[k]; f[i] /= M[i][i]; }
  for (int i = 0; i < from; ++i) f[i] = 0; }

/* everything that pushes: joints, stops, floor -> accelerations. ds: how long the friction springs have been stretching since s was stored */
static void accel(leg *g, const double *q, const double *v, const double *tau, double ds, double keep, double *a, double pw[4]) {
  pose p; look(g, q, v, &p); double M[U][U], f[U] = {0}; mass(g, &p, M, f); pw[0] = pw[1] = pw[2] = pw[3] = 0;
  for (int i = 1; i < L; ++i) { f[2 + i] += tau[i - 1]; pw[0] += tau[i - 1] * v[2 + i]; const double x = q[2 + i], o = x > g->hi[i] ? x - g->hi[i] : x < g->lo[i] ? x - g->lo[i] : 0; if (o != 0) { double t = -g->sk * o - g->sc * v[2 + i]; if (t * o > 0) t = 0; f[2 + i] += t; pw[2] += t * v[2 + i]; } }
  double th = 0; for (int i = 0; i < L; ++i) th += q[2 + i]; const double c = cos(th), s = sin(th);
  for (int k = 0; k < 2; ++k) { const double x = p.x[L - 1] + c * g->fx[k] + s * g->fz, z = p.z[L - 1] - s * g->fx[k] + c * g->fz, d = g->r - z; g->load[k] = g->fric[k] = 0; if (d <= 0) { if (keep > 0) g->s[k] = 0; continue; }
    const double at = z - g->r + .5 * d; double vx, vz; speed(&p, v, L - 1, x, at, &vx, &vz); const double fn = g->k * d * fmax(0, 1 - g->b * vz), lim = g->mu * fn; double ft = -g->kt * (g->s[k] + ds * vx) - g->ct * vx; const int slip = fabs(ft) > lim; if (slip) ft = copysign(lim, ft);
    if (keep > 0) { if (slip) { double t = -(ft + g->ct * vx) / g->kt, top = lim / g->kt; g->s[k] = fmin(top, fmax(-top, t)); } else g->s[k] += keep * vx; }
    push(&p, L - 1, x, at, ft, fn, f); pw[1] += ft * vx + fn * vz; g->load[k] = fn; g->fric[k] = ft; }
  solve(M, f, g->held ? 3 : 0); memcpy(a, f, sizeof f); }

int leg_step(leg *g, double h, int n, const double *tau, double *turned) {      /* turned: how far each joint moved, rad */
  const double d = h / n; double q0[U]; memcpy(q0, g->q, sizeof q0);
  for (int k = 0; k < n; ++k) { double a[U], q[U], v[U], w[4]; accel(g, g->q, g->v, tau, 0, 0, a, w); for (int i = 0; i < U; ++i) { q[i] = g->q[i] + .5 * d * g->v[i]; v[i] = g->v[i] + .5 * d * a[i]; }
    accel(g, q, v, tau, .5 * d, d, a, w); for (int i = 0; i < U; ++i) { g->q[i] += d * v[i]; g->v[i] += d * a[i]; } for (int i = 1; i < 4; ++i) g->work[i] += d * w[i]; }
  for (int i = 1; i < L; ++i) { turned[i - 1] = g->q[2 + i] - q0[2 + i]; g->work[0] += tau[i - 1] * turned[i - 1]; }
  for (int i = 0; i < U; ++i) if (!(fabs(g->v[i]) < 1e4)) return 1;
  return 0; }
/* o: kinetic, potential, momentum x z, turning momentum about the world origin, mass, centre x z, hip x z, sole centre x z, foot tilt */
void leg_sums(const leg *g, double *o) { pose p; look(g, g->q, g->v, &p); memset(o, 0, 13 * sizeof *o); double th = 0;
  for (int i = 0; i < L; ++i) { double vx, vz; speed(&p, g->v, i, p.X[i], p.Z[i], &vx, &vz); const double m = g->m[i]; o[0] += .5 * m * (vx * vx + vz * vz) + .5 * g->I[i] * p.w[i] * p.w[i]; o[1] += m * G * p.Z[i]; o[2] += m * vx; o[3] += m * vz; o[4] += m * (p.Z[i] * vx - p.X[i] * vz) + g->I[i] * p.w[i]; o[5] += m; o[6] += m * p.X[i]; o[7] += m * p.Z[i]; th += g->q[2 + i]; }
  o[6] /= o[5]; o[7] /= o[5]; o[8] = p.x[1]; o[9] = p.z[1]; o[10] = p.x[L - 1] + sin(th) * (g->fz - g->r); o[11] = p.z[L - 1] + cos(th) * (g->fz - g->r); o[12] = th; }
void leg_mass(const leg *g, const double *q, const double *v, double *M, double *f) { pose p; look(g, q, v, &p); double A[U][U]; memset(f, 0, U * sizeof *f); mass(g, &p, A, f); memcpy(M, A, sizeof A); }
void leg_accel(leg *g, const double *tau, double *a) { double w[4]; accel(g, g->q, g->v, tau, 0, 0, a, w); }
