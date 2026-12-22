#ifndef REVE_EFFORT_H
#define REVE_EFFORT_H

/* Optional outer effort task. Every invocation corresponds to exactly
   one fresh 500 us interval. Commands and estimates are in output N m.
   Source velocity and acceleration here mean derivatives of REQUESTED
   torque. They may be computed from a signed authorized command segment.
   Physical response must enter only through the local observation. */
#include <stdint.h>

typedef struct {
    float cap,eta;                   /* limit and authorized scale */
    float precision;                 /* input dead band, N m */
    float kp,ki,track,breakaway;     /* ki already includes interval */
    float lead_s,inertia_s2;         /* delay and reflected inertia/stiffness */
} EJMode;

typedef struct {
    unsigned serial,authorized,valid;
    float target,rate,curvature,measured;
} EJWord;

typedef struct {
    unsigned step,error,clipped;
    float integral,last;
} EJStore;

enum { EJ_DENY=1, EJ_CLOCK=2, EJ_SETUP=4, EJ_SENSE=8, EJ_RANGE=16, EJ_MATH=32 };
static inline int ej_in(float x,float lo,float hi) {return x>=lo && x<=hi;}
static inline float ej_bound(float x,float lo,float hi) {
    return x<lo?lo:(x>hi?hi:x);
}
static inline unsigned ej_cut(EJStore *s,unsigned e) {
    if(!s->error)s->error=e;
    s->last=0.f;
    return s->error;
}
static inline int ej_profile(const EJMode *m) {
    return m && ej_in(m->cap,.001f,1000.f) && ej_in(m->eta,.7f,1.f)
        && ej_in(m->precision,0.f,.05f*m->cap) && ej_in(m->kp,0.f,3.f)
        && ej_in(m->ki,0.f,.3f) && ej_in(m->track,0.f,1.f)
        && ej_in(m->breakaway,0.f,2.f) && ej_in(m->lead_s,0.f,.003f)
        && ej_in(m->inertia_s2,0.f,.00002f);
}
static inline unsigned ej_update(const EJMode *m,const EJWord *x,EJStore *s) {
    if(!s)return EJ_DENY;
    if(s->error)return ej_cut(s,s->error);
    if(!x || x->authorized!=1u)return ej_cut(s,EJ_DENY);
    if(x->serial!=s->step || s->step==0xffffffffu)return ej_cut(s,EJ_CLOCK);
    if(!ej_profile(m))return ej_cut(s,EJ_SETUP);
    if(x->valid!=1u || !ej_in(x->measured,-3.f*m->cap,3.f*m->cap))
        return ej_cut(s,EJ_SENSE);
    float peak=m->cap;
    if(!ej_in(x->target,-peak,peak) || !ej_in(x->rate,-2000.f*peak,2000.f*peak)
       || !ej_in(x->curvature,-4.e6f*peak,4.e6f*peak))return ej_cut(s,EJ_RANGE);
    if(!ej_in(s->integral,-peak,peak))return ej_cut(s,EJ_MATH);
    float a=x->target*m->eta;
    float b=ej_bound(x->target/m->eta,-peak,peak);
    float lo=a<b?a:b;
    float hi=a<b?b:a;
    float e=x->target-x->measured;
    float delta=x->rate*m->lead_s+x->curvature*m->inertia_s2;
    /* Under compression a rising command must pay friction at the
       upper authority boundary. At constant force pay only measured
       error. Smooth the choice over a finite increment. */
    float change=.0005f*(x->rate+m->lead_s*x->curvature);
    float gate=m->precision+1.e-7f;
    float amount=ej_bound(change/gate,-1.f,1.f);
    float goal=x->target+delta;
    float margin=amount>=0.f?hi-x->target:x->target-lo;
    float ff=goal+m->breakaway*amount*margin;
    float raw=ff+m->kp*e;
    float next=s->integral+m->ki*e;
    float trial=raw+next;
    if(!ej_in(trial,-256.f*peak,256.f*peak))return ej_cut(s,EJ_MATH);
    if((trial<=hi || e<0.f) && (trial>=lo || e>0.f))s->integral=ej_bound(next,-peak,peak);
    float total=raw+s->integral;
    float out=ej_bound(total,lo,hi);
    if(out!=total) {
        s->clipped++;
        s->integral=ej_bound(s->integral+(out-total)*m->track,-peak,peak);
    }
    s->step++;
    s->last=out;
    return 0u;
}
#endif
