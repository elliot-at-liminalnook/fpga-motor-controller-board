/* Freestanding float vector operations. u is the axis in the direction of
   increasing electrical angle from q. u = -d in the usual d,q convention.
   The positive q basis is the direction of phase back voltage at positive speed. */
#ifndef REVE_VECTOR_H
#define REVE_VECTOR_H

typedef struct { float x,y; } EPair;

static inline EPair e_xy(float x,float y) {
    EPair z={x,y}; return z;
}
static inline EPair e_add(EPair a, EPair b) { return e_xy(a.x+b.x,a.y+b.y); }
static inline EPair e_sub(EPair a, EPair b) { return e_xy(a.x-b.x,a.y-b.y); }
static inline EPair e_scale(EPair a, float k) { return e_xy(a.x*k,a.y*k); }
static inline EPair e_j(EPair a) { return e_xy(-a.y,a.x); }
static inline EPair e_inv(EPair a) { return e_xy(a.x,-a.y); }
static inline EPair e_mul(EPair a, EPair b) {
    return e_xy(a.x*b.x-a.y*b.y, a.x*b.y+a.y*b.x);
}
static inline float e_dot(EPair a, EPair b) { return a.x*b.x+a.y*b.y; }
static inline EPair e_clarke(float a,float b,float c) {
    return e_xy((2.f*a-b-c)*(1.f/3.f),(b-c)*.5773502691896258f);
}
static inline void e_phases(EPair a, float v[3]) {
    v[0]=a.x;
    v[1]=-.5f*a.x+.8660254037844386f*a.y;
    v[2]=-.5f*a.x-.8660254037844386f*a.y;
}
// Rotation increment, only for |rad| <= 1.0. No lookup tables or libm.
static inline EPair e_rot(float a) {
    float t=a*a;
    float c=1.f+t*(-.5f+t*(1.f/24.f+t*(-1.f/720.f+t*(1.f/40320.f-t/3628800.f))));
    float s=a*(1.f+t*(-1.f/6.f+t*(1.f/120.f+t*(-1.f/5040.f+t/362880.f))));
    return e_xy(c,s);
}
static inline int e_in(float x,float lo,float hi) { return x>=lo && x<=hi; }
static inline float e_limit(float x,float lo,float hi) {
    return x<lo ? lo : (x>hi ? hi : x);
}
#endif
