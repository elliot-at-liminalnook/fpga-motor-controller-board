/* Two independent current estimates. All three inputs must share the same
   sample times. A missing sample invalidates the capture, never pad with zero. */
#ifndef REVE_OBSERVE_H
#define REVE_OBSERVE_H
#include "vector.h"

enum { E_MAX_SAMPLES=128, E_MAX_CARRIERS=5 };
typedef struct {
    unsigned count;              // uniformly spaced readings per update
    int rail;                    // signed converter half span, up to 17 bits
    float zero[3], amperes[3];   // residual codes, amperes per code
} ECalibration;

typedef struct {
    int sum[3], moment[3];
    unsigned taken, clip;
} EIntegral;

static inline void e_begin(EIntegral *a) {
    for(unsigned k=0;k<3;++k) a->sum[k]=a->moment[k]=0;
    a->taken=a->clip=0;
}
static inline int e_cal_ok(const ECalibration *p) {
    if(!p->count || p->count>E_MAX_SAMPLES || p->rail<128 || p->rail>65536) return 0;
    for(unsigned k=0;k<3;++k)
        if(!e_in(p->zero[k],-.05f*p->rail,.05f*p->rail) ||
           !e_in(p->amperes[k]*p->rail,.05f,500.f)) return 0;
    return 1;
}
/* Consume codes centered at nominal zero. The 128-point absolute weight
   sum for the first moment is 8192. 32-bit signed arithmetic has room. */
static inline void e_measure(EIntegral *a, const ECalibration *p, const int code[3]) {
    if(a->taken>=p->count || p->count>E_MAX_SAMPLES) {a->clip|=8;return;}
    int weight=(int)(2*a->taken+1)-(int)p->count;
    for(unsigned k=0;k<3;++k) {
        if(code[k]<=-p->rail || code[k]>=p->rail-1) a->clip|=1u<<k;
        else {
            a->sum[k]+=code[k];
            a->moment[k]+=code[k]*weight;
        }
    }
    ++a->taken;
}
/* Short-arc projection. The first moment retains correlation between changing
   rotor angle and ripple. The next correction assumes a constant even part.
   Unit phasor center is the q axis at the center of the effective aperture. */
static inline int e_average(const ECalibration *p, const EIntegral *a,
                            EPair center, float rotation, int use_moment, EPair *qu) {
    if(a->taken!=p->count || a->clip || !p->count ||
       !e_in(rotation,-.5f,.5f)) return 0;
    float n_inv=1.f/p->count;
    float x[3], y[3];
    for(unsigned k=0;k<3;++k) {
        x[k]=(a->sum[k]*n_inv-p->zero[k])*p->amperes[k];
        y[k]=a->moment[k]*p->amperes[k];
    }
    EPair v=e_clarke(x[0],x[1],x[2]);
    if(use_moment) {
        EPair moment=e_clarke(y[0],y[1],y[2]);
        float second=(1.f-n_inv*n_inv)*(1.f/24.f)*rotation*rotation;
        v=e_sub(e_scale(v,1.f-second),e_scale(e_j(moment),.5f*n_inv*n_inv*rotation));
    }
    *qu=e_mul(v,e_inv(center));
    return 1;
}

/* Compare to revc/cycle_mean.py. Fourth-order windings integral for a
   centered ideal high pulse. Only valid for zero effective aperture offset,
   isotropic linear motor, constant speed, known width and known voltage.
   a=R*T/L, b=electrical rotation, w=bus*T/L per carrier. Inputs i0,i1
   are stationary two-axis endpoint measurements in amperes. */
static inline int e_endpoints(EPair i0, EPair i1, EPair middle, const float duty[3],
                              float a, float b, float w, EPair *qu) {
    if(!e_in(a,0.f,.5f) || !e_in(b,-.5f,.5f) || !e_in(w,0.f,2000.f)) return 0;
    EPair z=e_xy(a,b), z3=e_mul(z,e_mul(z,z));
    EPair g=e_add(e_xy(.5f,0.f),e_sub(e_scale(z,1.f/12.f),e_scale(z3,1.f/720.f)));
    EPair half=e_rot(.5f*b), inv=e_inv(middle);
    EPair left=e_mul(i0,e_mul(inv,half)), right=e_mul(i1,e_mul(inv,e_inv(half)));
    EPair ends=e_add(left,e_mul(g,e_sub(right,left)));
    float re[3],im[3];
    for(unsigned k=0;k<3;++k) {
        float d=duty[k], t=d*d;
        if(!e_in(d,0.f,1.f)) return 0;
        EPair c=e_scale(e_sub(z,e_scale(e_inv(z),t)),1.f/24.f);
        EPair h=e_add(e_scale(e_inv(z),3.f*(b*b-a*a)*t),e_scale(z,10.f*a*a));
        EPair delta=e_sub(e_scale(h,t),e_scale(z3,7.f));
        EPair v=e_scale(e_add(c,e_scale(delta,1.f/5760.f)),w*d);
        re[k]=v.x; im[k]=v.y;
    }
    EPair adj=e_add(e_clarke(re[0],re[1],re[2]),e_j(e_clarke(im[0],im[1],im[2])));
    *qu=e_add(ends,e_mul(inv,adj));
    return 1;
}
#endif
