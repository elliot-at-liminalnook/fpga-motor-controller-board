#ifndef REVE_STANCE_H
#define REVE_STANCE_H
/* Example 2 kHz landing response inside a separately commissioned and granted mode.
   Positive effort extends the mechanism. Input compression in metres.
   The result cannot support an unpowered load. */
typedef struct {
    float kg,rate,damping,N_A,limit_A,hold_A,touch_m,rest_m;
    unsigned max_ticks;
} EFootPlan;
typedef struct {
    unsigned sequence,age_us,valid,permission;
    float compression;
} EFootSample;
typedef struct {
    unsigned sequence,alarm,start,fault;
    float last,speed,amps;
} EFoot;
enum { EL_PLAN=1,EL_SAMPLE=2,EL_LOSS=4,EL_MECHANICAL=8,EL_INTERNAL=16 };

static inline int el_legal(float a,float lo,float hi){return a>=lo && a<=hi;}
static inline unsigned el_stop(EFoot *s,unsigned why){
    s->amps=0.f;
    if(!s->fault)s->fault=why;
    return s->fault;
}
static inline unsigned el_update(EFoot *s,const EFootPlan *p,const EFootSample *x){
    if(!s)return EL_INTERNAL;
    if(s->fault)return el_stop(s,s->fault);
    if(!p || !el_legal(p->kg,.5f,16.f) || !el_legal(p->rate,15.f,100.f) ||
        !el_legal(p->damping,.2f,1.4f) || !el_legal(p->N_A,.5f,15.f) ||
        !el_legal(p->limit_A,.1f,60.f) || !el_legal(p->hold_A,.1f,p->limit_A) ||
        !el_legal(p->touch_m,.00008f,.002f) || !el_legal(p->rest_m,.010f,.050f) ||
        p->max_ticks>400u)return el_stop(s,EL_PLAN);
    if(!x || x->permission!=1u)return el_stop(s,EL_LOSS);
    if(x->valid!=1u || x->sequence!=s->sequence || x->age_us>1000u ||
       s->sequence>=0xfffffff0u)return el_stop(s,EL_SAMPLE);
    if(!el_legal(x->compression,-.005f,.065f))return el_stop(s,EL_MECHANICAL);
    if(!el_legal(s->speed,-12.f,12.f) || !el_legal(s->last,-.005f,.065f) ||
       s->alarm>1u || s->start>s->sequence)return el_stop(s,EL_INTERNAL);
    float delta=s->sequence?x->compression-s->last:0.f;
    s->last=x->compression;
    s->speed+=.40f*(delta*2000.f-s->speed);
    unsigned k=s->sequence++;
    if(!s->alarm && s->last>=p->touch_m){s->alarm=1u;s->start=k;}
    if(!s->alarm){s->amps=0.f;return 0;}
    float acceleration=9.80665f+p->rate*(p->rate*(s->last-p->rest_m)+2.f*p->damping*s->speed);
    float want=p->kg*acceleration/p->N_A;
    float top=(k-s->start<p->max_ticks)?p->limit_A:p->hold_A;
    s->amps=want<0.f?0.f:(want>top?top:want);
    return 0;
}
#endif
