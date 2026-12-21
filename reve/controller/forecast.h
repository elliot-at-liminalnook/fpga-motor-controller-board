/* A short history separates the raw electrical estimate from voltage
   prediction. Revalidate the taps off-line before installing a profile.
   This logic may reduce authority. It never grants a current or travel limit. */
#ifndef REVE_FORECAST_H
#define REVE_FORECAST_H
#include "motion.h"
enum { E_LOOK=24 };
typedef struct {
    unsigned count;
    float tap[E_LOOK];
} EForecast;
typedef struct {
    EMotionState observer;
    unsigned primed;
    float history[E_LOOK];
} EForecastState;

static inline int e_forecast_ok(const EForecast *o) {
    if(!o || o->count<1 || o->count>E_LOOK)return 0;
    float mean=0.f,norm=0.f;
    for(unsigned n=0;n<o->count;n++) {
        mean+=o->tap[n];
        norm+=o->tap[n]*o->tap[n];
    }
    return e_in(mean,.9999f,1.0001f) && e_in(norm,0.f,10.f);
}
static inline unsigned e_forecast(const EForecast *o,EForecastState *s,const EMotion *m,
                           EEstimate *speed,EMotionEvent *event) {
    if(!o || o->count<1 || o->count>E_LOOK || s->primed>1u)return E_PROFILE;
    if(!event->usable) {
        if(s->primed || !e_forecast_ok(o))return E_STATE;
        for(unsigned j=0;j<o->count;j++)s->history[j]=event->encoder;
        return 0;
    }
    s->primed=1;
    float estimate=0.f,x=event->angular;
    for(unsigned j=0;j<o->count;j++) {
        estimate+=o->tap[j]*x;
        float last=s->history[j];
        s->history[j]=x;
        x=last;
    }
    if(!e_in(estimate,-1.2f,1.2f))return E_STATE;
    float delta=m->weight*(estimate-event->encoder);
    float adjust=e_limit(delta,-m->change,m->change);
    if(adjust!=delta)event->trimmed|=8u;
    event->previous_error=delta;
    speed->turn=event->encoder+adjust;
    return e_in(speed->turn,-.5f,.5f)?0u:(unsigned)E_SPEED;
}
static inline unsigned e_predict(const ECycle *p,ECycleState *h,const ECycleInput *in,
                               ECycleOutput *out,const EMotion *o,EForecastState *s,
                               const EForecast *f,EMotionEvent *r) {
    EHistory *control=&h->work.control;
    EAction *a=&out->action;
    if(control->fault)return e_latch(control,a,0);
    if(in->permit!=1)return e_latch(control,a,E_REFUSED);
    unsigned issue=e_track(&p->tracker,&h->shaft,in->encoder,in->now,p->back,&out->estimate);
    if(issue)return e_latch(control,a,E_SAMPLE|(issue<<8));
    issue=e_flux(p,o,in->capture,&s->observer,&out->estimate,r);
    if(issue)return e_latch(control,a,issue);
    if(f) {
        issue=e_forecast(f,s,o,&out->estimate,r);
        if(issue)return e_latch(control,a,issue);
    }
    issue=e_feedback(p,h,in,&out->estimate,out);
    if(!issue)e_issued(p,a,in->bus,&s->observer);
    return issue;
}
#endif
