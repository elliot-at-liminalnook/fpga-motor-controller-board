#ifndef REVE_DAMPER_H
#define REVE_DAMPER_H
/* Optional voltage output, restricted to an already permitted linear drive.
   Force change in newtons. No position or simulated load enters this path.
   Independent current cutoff, travel and authorization are additional.
   A zero request has no defined protective or braking action. */
#include "rebound.h"

typedef struct {
    float gain,retain,max_voltage;
} EDamperPlan;

typedef struct {
    ESupport window;
    float filtered,volts;
} EDamper;

static inline unsigned edamp_step(EDamper *d,const EDamperPlan *p,const ESupportWord *m) {
    if(!d)return ES_MODE;
    d->volts=0.f;
    if(!m || !p || !es_in(p->gain,0.f,3.f) || !es_in(p->retain,0.f,.985f) ||
       !es_in(p->max_voltage,.01f,1.5f) || !es_in(d->filtered,-13.f,13.f))
        return es_fail(&d->window,ES_MODE);
    ESupportWord notice=*m;
    notice.offset=0.f;
    const ESupportPlan fixed={0.f,20.f,1.f,22,200,2};
    if(es_move(&d->window,&fixed,&notice))return d->window.fault;
    if(!d->window.on || d->window.count<=22u || d->window.count>200u) {
        d->filtered=0.f;
        return 0;
    }
    d->filtered+=(notice.force-d->window.reference-d->filtered)*(1.f-p->retain);
    float out=-p->gain*d->filtered;
    d->volts=out>p->max_voltage?p->max_voltage:out< -p->max_voltage?-p->max_voltage:out;
    return 0;
}
#endif
