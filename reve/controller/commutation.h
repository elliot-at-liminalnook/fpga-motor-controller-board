/* Estimate volt-seconds during the disabled interval from winding current.
   The actuator reports no future motion. Use the measured mean and known
   issued carrier positions. Test a constant-charge approximation against
   the separate nonlinear charge model. No dead-band timing can be reduced. */
#ifndef REVE_COMMUTATION_H
#define REVE_COMMUTATION_H
#include "edge.h"
typedef struct {
    float charge;           /* pair charge for 1 V in A * 1/8-ticks */
    float slew;             /* nominal forced transition, eighth ticks */
    float drop;             /* conducting reverse voltage */
    float delay;            /* propagation, eighth ticks */
    unsigned shape;         /* 0 anticipate sign, 1 add charge, 2 add ripple */
} ETransition;

static inline int e_transition_ok(const ETransition *t) {
    return t && t->shape<=2 && e_in(t->charge,.001f,100.f) && e_in(t->slew,0.f,160.f) &&
        e_in(t->drop,0.f,5.f) && e_in(t->delay,0.f,320.f);
}
/* Drive the normalized pole from 0 to 1. Positive aiding current charges it.
   Integrate the linear charge trajectory, partial progress at turn-on,
   reverse clamp at either rail and forced ramp of the remaining fraction. */
static inline float e_delay(const ETransition *t,float aid,float bus,int gap) {
    float q=t->charge*bus;
    float drop=t->drop/bus;
    float high=(aid>=0.f)?1.f+drop:drop;
    float rate=(aid>=0.f?aid:-aid)/q;
    float duration=rate*gap;
    float frac=duration>high?high:duration;
    float sign=aid>=0.f?1.f:-1.f;
    float progress=.5f*frac*gap;
    if(duration>high)progress=high*(gap-.5f*high/rate);
    return gap-sign*progress+.5f*t->slew*(1.f-sign*frac);
}
static inline unsigned e_anticipate(const ETransition *t,const ETiming *p,const EMotion *m,
      const ETracker *g,const EFrame *row,const unsigned widths[3],unsigned k,int out[3]) {
    if(!e_transition_ok(t) || !e_accept_timing(p) || !e_motion_valid(m) ||
       !e_in(row->bus,2.f,120.f) || !e_in(row->turn,-.5f,.5f) || k>=3 ||
       !e_in(row->age,0.f,1.f))return EC_OUTSIDE;
    float d[3];
    for(int j=0;j<3;j++) {
        if(widths[j]<EC_MIN || widths[j]>EC_MAX)return EC_OUTSIDE;
        d[j]=widths[j]*(1.f/1400.f);
    }
    float lead=row->age+(k+.5f)/3.f;
    EPair axis=e_mul(row->axis,e_rot(row->turn*lead));
    axis.y*=g->phase_sign;
    EPair amp=row->current;
    amp.y*=g->phase_sign;
    float center[3];
    e_phases(e_mul(axis,amp),center);
    for(int j=0;j<3;j++) {
        float ripple=0.f;
        if(t->shape==2) {
            // At the leading edge of pulse j, subtract its uniform
            // average. The trailing ripple has equal opposite sign.
            float integral[3];
            for(int leg=0;leg<3;leg++) {
                float open=d[leg]-d[j];
                integral[leg]=.5f*((open>0.f?open:0.f)-d[leg]*(1.f-d[j]));
            }
            EPair norm=e_clarke(integral[0],integral[1],integral[2]);
            EPair dq=e_mul(norm,e_inv(axis));
            EPair delta=e_mul(axis,e_xy(dq.x/m->q,dq.y/m->u));
            float v[3];
            e_phases(delta,v);
            ripple=v[j]*(row->bus/3.f);
        }
        float correction;
        if(!t->shape) {
            correction=center[j]>0.f?(float)p->dead:(center[j]<0.f?-(float)p->dead:0.f);
        } else {
            float up=e_delay(t,-(center[j]+ripple),row->bus,p->dead);
            float down=e_delay(t,center[j]-ripple,row->bus,p->dead);
            correction=up-down;
        }
        if(!e_in(correction,-1000.f,1000.f))return EC_OUTSIDE;
        out[j]=(int)e_limit(correction+(correction>=0.f?.5f:-.5f),-768.f,768.f);
    }
    return 0;
}
#endif
