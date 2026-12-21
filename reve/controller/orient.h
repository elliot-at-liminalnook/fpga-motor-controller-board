/* Proposed synchronization and voltage-vector cross correction.
   A record is advisory, never a restart or spinning-drive authorization.
   Reference checks and a separate deadline monitor belong to the issuer. */
#ifndef REVE_ORIENT_H
#define REVE_ORIENT_H
#include "forecast.h"

typedef struct {
    unsigned prepared;            /* independently aligned projection present */
    unsigned epoch;               /* local aperture close, us */
    float origin,rate,accel;       /* electrical angle, increment, change */
} EAlignment;
typedef struct {
    float gain,regularizer;        /* finite, voltage floor in V */
    float slope;                   /* maximum phase correction per update */
} EHeading;

static inline unsigned e_orient(const ECycle *p,ECycleState *h,const ECycleInput *in,
                           ECycleOutput *out,const EMotion *o,EForecastState *s,
                           const EForecast *f,EMotionEvent *r,
                           const EAlignment *boot,const EHeading *t) {
    EHistory *control=&h->work.control;
    EAction *a=&out->action;
    if(control->fault)return e_latch(control,a,0);
    if(in->permit!=1)return e_latch(control,a,E_REFUSED);
    if(!boot || boot->prepared>1 || !t || !e_in(t->gain,0.f,.40f) ||
       !e_in(t->regularizer,.05f,15.f) || !e_in(t->slope,.001f,.05f))
        return e_latch(control,a,E_PROFILE);
    EEstimate *m=&out->estimate;
    unsigned issue=e_track(&p->tracker,&h->shaft,in->encoder,in->now,p->back,m);
    if(issue)return e_latch(control,a,E_SAMPLE|(issue<<8));
    EPair before=m->axis;
    if(boot->prepared && s->observer.ready<3u) {
        unsigned k=s->observer.ready;
        if(in->now!=boot->epoch+50u*k || !e_in(boot->origin,-3.142f,3.142f) ||
           !e_in(boot->rate,-.42f,.42f) || !e_in(boot->accel,-.002f,.002f))
            return e_latch(control,a,E_STATE);
        float offset=boot->origin+k*(boot->rate+.5f*k*boot->accel);
        float omega=boot->rate+k*boot->accel;
        m->axis=e_unit(offset);
        if(e_dot(before,m->axis)<.969f || !e_in(omega-m->turn,-o->change,o->change))
            return e_latch(control,a,E_SPEED);
        m->turn=omega;
    }
    issue=e_flux(p,o,in->capture,&s->observer,m,r);
    if(issue)return e_latch(control,a,issue);
    if(f) {
        issue=e_forecast(f,s,o,m,r);
        if(issue)return e_latch(control,a,issue);
    }
    if(t->gain>0.f && r->usable) {
        /* The predicted and sensed voltage vectors should be parallel.
           Change sign consistently across a mechanical reversal. */
        float w=r->angular*p->drive.back;
        float v=r->skew*p->drive.back;
        float raw=t->gain*w*v/(w*w+t->regularizer*t->regularizer);
        float correction=e_limit(raw,-t->slope,t->slope);
        float aligned=e_limit(r->projection+correction,-o->history,o->history);
        if(raw!=correction || aligned!=r->projection+correction)r->trimmed|=16u;
        m->axis=e_mul(before,e_rot(aligned));
        s->observer.axis=m->axis;
        r->projection=aligned;
    }
    issue=e_feedback(p,h,in,m,out);
    if(!issue)e_issued(p,a,in->bus,&s->observer);
    return issue;
}
#endif
