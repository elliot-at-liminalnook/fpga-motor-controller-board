#ifndef REVE_MATERIAL_H
#define REVE_MATERIAL_H

/* Optional inverse for a clamped, driven elastic mechanism. 2 kHz.
   The outer command, trims, current ceiling and independent trip remain
   active. Reset by explicit start from a qualified unstrained condition. */
#include "effort.h"

enum { EM_INTERVAL=1, EM_SPRINGS=2, EM_SIZE=18 };

typedef struct {
    float bias,ratio;
    float weight[EM_SIZE];
    float beta,gain;
    unsigned kind;
} EMFit;

typedef struct {
    float prior;
    float active[EM_SIZE];
} EMMemory;

static inline float em_abs(float a){return a<0.f?-a:a;}

static inline int em_validate(const EMFit *f){
    if(!f || !ej_in(f->bias,.001f,100.f) || !ej_in(f->ratio,0.f,.00002f)
       || !ej_in(f->beta,0.f,.25f) || !ej_in(f->gain,0.f,1.4f)
       || (f->kind!=EM_INTERVAL && f->kind!=EM_SPRINGS))return 0;
    float sum=0.f;
    for(int i=0;i<EM_SIZE;i++){
        if(!ej_in(f->weight[i],0.f,1.f))return 0;
        sum+=f->weight[i];
    }
    return sum<=1.f;
}

static inline float em_step(const EMFit* f,EMMemory* a,float x,float pressure) {
    /* Constant and pressure-dependent stops in units of bias load.
       Each clipped displacement stands for a range of elastic motion. */
    const float k[EM_SIZE/2]={1000.f,1000.f/3.f,100.f,100.f/3.f,10.f,10.f/3.f,1.f,1.f/3.f,.1f};
    float force=0.f;
    float step=x-a->prior;
    for(unsigned i=0;i<EM_SIZE;i++){
        float h=i<EM_SIZE/2?1.f:pressure;
        float z=ej_bound(a->active[i]+step*k[i%(EM_SIZE/2)],-h,h);
        a->active[i]=z;
        force+=z*f->weight[i];
    }
    a->prior=x;
    return force*f->bias;
}

static inline unsigned em_move(const EJMode* p,const EJWord *x,const EMFit* f,EMMemory* a,EJStore* s) {
    if(!s)return EJ_DENY;
    if(s->error)return ej_cut(s,s->error);
    if(!p || !a || !em_validate(f) || p->breakaway!=0.f || p->cap>20.f*f->bias)
        return ej_cut(s,EJ_SETUP);
    if(!ej_in(a->prior,-32.f,32.f))return ej_cut(s,EJ_MATH);
    for(int i=0;i<EM_SIZE;i++)if(!ej_in(a->active[i],-20.f,20.f))return ej_cut(s,EJ_MATH);
    if(!ej_profile(p))return ej_cut(s,EJ_SETUP);
    EJMode base=*p;
    base.inertia_s2=f->ratio;
    unsigned err=ej_update(&base,x,s);
    if(err)return err;
    float r=x->target;
    float u=s->last;
    float delta;
    if(f->kind==EM_INTERVAL){
        /* Rising and falling on the same side use different efficiencies. */
        float dq=.0005f*(x->rate+p->lead_s*x->curvature);
        float move=ej_bound(dq/(1.e-7f+p->precision),-1.f,1.f);
        float drag=2.f*f->beta/(move*r>=0.f?1.f-f->beta:1.f+f->beta);
        delta=move*em_abs(r)*drag;
    } else {
        /* Only the request and bounded proposal determine the history.
           No measured signal or unrestrained motion can be used to push
           harder than the pre-existing signed envelope. */
        float deflection=(r+(p->lead_s-.00021827f)*x->rate)/f->bias;
        if(!ej_in(deflection,-32.f,32.f))return ej_cut(s,EJ_RANGE);
        float pressure=(em_abs(u)+em_abs(r))*(.5f/f->bias);
        delta=em_step(f,a,deflection,pressure);
    }
    float y=u+f->gain*delta;
    if(!ej_in(y,-32.f*p->cap,32.f*p->cap))return ej_cut(s,EJ_MATH);
    float e=r*p->eta;
    float b=ej_bound(r/p->eta,-p->cap,p->cap);
    s->last=ej_bound(y,e<b?e:b,e<b?b:e);
    if(y!=s->last){
        ++s->clipped;
        s->integral=ej_bound(s->integral+(s->last-y)*p->track,-p->cap,p->cap);
    }
    return 0;
}
#endif
