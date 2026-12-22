#ifndef REVE_TOUCHDOWN_H
#define REVE_TOUCHDOWN_H
/* Offline scheduled landing law. The start is a separate host decision.
   An internal timed activation is never evidence of actual contact. */
#include "stance.h"
typedef struct {
    unsigned scheduled,pull_ticks,respond_tick;
    float retract_A;
} EArrival;
static inline unsigned e_touchdown(EFoot *s,const EFootPlan *plan,const EFootSample *x,
                                    const EArrival *a) {
    if(!s)return EL_INTERNAL;
    if(!a || a->scheduled>1u || a->pull_ticks>a->respond_tick || a->respond_tick>50u ||
       !plan || !el_legal(a->retract_A,0.f,plan->limit_A) ||
       (!a->scheduled && (a->pull_ticks || a->respond_tick || a->retract_A!=0.f)))
        return el_stop(s,EL_PLAN);
    const unsigned k=s->sequence;
    if(a->scheduled && k==a->respond_tick) {
        s->alarm=1u;
        s->start=k;
    }
    unsigned reason=el_update(s,plan,x);
    if(reason || !a->scheduled)return reason;
    if(k<a->respond_tick){
        s->alarm=0u;
        s->start=0u;
        s->amps=k<a->pull_ticks?-a->retract_A:0.f;
    }
    return 0;
}
#endif
