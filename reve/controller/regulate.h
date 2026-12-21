/* Fixed-period torque production. Normalized q, u = -d winding axes.
   Supports the three-carrier sinusoidal and harmonic comparison. Input
   comes from one complete simultaneous current aperture. The command is
   already bounded by a separate authority. No permission is created here. */
#ifndef REVE_REGULATE_H
#define REVE_REGULATE_H
#include "orient.h"

typedef struct {
    float torque,normal;            /* proportional gains V/A for q, u */
    float speed_scale;              /* 0 disabled, else inverse rad per tick */
    unsigned strategy;              /* 0 fixed, 1 position, 2 and speed */
} ERegulator;

static inline int e_regulator_ok(const ERegulator *p) {
    return p && e_in(p->torque,.00001f,200.f) && e_in(p->normal,.00001f,200.f) &&
           p->strategy<=2u && e_in(p->speed_scale,0.f,50000.f) &&
           (!p->strategy || p->speed_scale>0.f);
}

/* A slow rotor generates little induced voltage. Rely on the encoder for
   angle in this region. Bound the rate weight to avoid a discontinuity. */
static inline float e_fraction(float raw,float scale) {
    float v=e_limit((raw<0.f?-raw:raw)*scale,0.f,1.f);
    return v*v*(3.f-2.f*v);
}

static inline unsigned e_heading(const ECycle *p,ECycleState *h,const ECycleInput *in,
                        EEstimate *m,const EMotion *o,EForecastState *s,
                        const EForecast *f,EMotionEvent *r,const EAlignment *boot,
                        const EHeading *t,const ERegulator *g) {
    if(!e_regulator_ok(g) || !boot || boot->prepared>1u || !t || !e_in(t->gain,0.f,.40f) ||
       !e_in(t->regularizer,.05f,15.f) || !e_in(t->slope,.001f,.05f))return E_PROFILE;
    unsigned issue=e_track(&p->tracker,&h->shaft,in->encoder,in->now,p->back,m);
    if(issue)return E_SAMPLE|(issue<<8);
    EPair before=m->axis;
    if(boot->prepared && s->observer.ready<3u) {
        unsigned k=s->observer.ready;
        if(in->now!=boot->epoch+50u*k || !e_in(boot->origin,-3.142f,3.142f) ||
           !e_in(boot->rate,-.42f,.42f) || !e_in(boot->accel,-.002f,.002f))return E_STATE;
        m->axis=e_unit(boot->origin+k*(boot->rate+.5f*k*boot->accel));
        float omega=boot->rate+k*boot->accel;
        if(e_dot(before,m->axis)<.969f || !e_in(omega-m->turn,-o->change,o->change))
            return E_SPEED;
        m->turn=omega;
    }
    issue=e_flux(p,o,in->capture,&s->observer,m,r);
    if(issue)return issue;
    if(f) {
        issue=e_forecast(f,s,o,m,r);
        if(issue)return issue;
    }
    if(r->usable) {
        float shift=r->projection;
        if(t->gain>0.f) {
            float w=r->angular*p->drive.back;
            float v=r->skew*p->drive.back;
            float raw=t->gain*w*v/(w*w+t->regularizer*t->regularizer);
            float correction=e_limit(raw,-t->slope,t->slope);
            shift=e_limit(r->projection+correction,-o->history,o->history);
            if(raw!=correction || shift!=r->projection+correction)r->trimmed|=16u;
        }
        if(g->strategy) {
            float mix=e_fraction(r->encoder,g->speed_scale);
            shift*=mix;
            if(g->strategy==2u)m->turn=r->encoder+mix*(m->turn-r->encoder);
        }
        if(g->strategy || t->gain>0.f)m->axis=e_mul(before,e_rot(shift));
        s->observer.axis=m->axis;
        r->projection=shift;
    }
    return 0;
}

static inline unsigned e_volts(const ECycle *p,const EFrame *f,EHistory *state,EAction *a,
                            const EMotion *o,const ERegulator *gain) {
    const EDrive *d=&p->drive;
    const EField *m=&p->field;
    if(state->fault)return state->fault;
    if(f->permit!=1u)return E_REFUSED;
    if(f->sequence!=state->previous+1u)return E_SEQUENCE;
    if(!e_drive_ok(d) || d->mode!=15 || d->carriers!=3u || d->half!=1400u ||
          d->guard!=112u || !e_legal_field(m) || m->mode>7u ||
          !e_regulator_ok(gain) || !e_motion_valid(o))return E_PROFILE;
    if(f->observed!=1u || !e_in(e_dot(f->axis,f->axis),.999f,1.001f) ||
       !e_in(e_dot(f->current,f->current),0.f,d->span*d->span) ||
       !e_in(f->age,0.f,1.f))return E_SAMPLE;
    if(!e_in(f->turn,-.5f,.5f))return E_SPEED;
    if(!e_in(f->bus,d->bus_min,d->bus_max))return E_POWER;
    if(!e_in(f->request,-d->ceiling,d->ceiling))return E_BOUNDS;
    if(!e_in(e_dot(state->integral,state->integral),0.f,d->bus_max*d->bus_max*4.f))return E_STATE;
    unsigned shape=m->mode&EF_SHAPE;
    if(shape && !e_in(f->request,-d->ceiling/1.2f,d->ceiling/1.2f))return E_BOUNDS;
    float extra=shape?f->request*e_adapt(m,f->axis):0.f;
    float target=f->request+extra;
    if(!e_in(target,-d->ceiling,d->ceiling))return E_BOUNDS;
    state->previous=f->sequence;
    EPair err=e_sub(e_xy(target,0.f),f->current);
    EPair integral=e_add(state->integral,e_scale(err,d->ki));
    EPair kp=e_xy(gain->torque*err.x,gain->normal*err.y);
    EPair fundamental=e_add(integral,kp);
    fundamental.x+=d->back*f->turn;
    EPair flux=e_xy(o->q*f->current.x,o->u*f->current.y);
    fundamental=e_add(fundamental,e_scale(e_j(flux),f->turn));
    float step=1.f/3.f,inverse=1.f/f->bus;
    float start=0.f;
    if(shape && (m->mode&EF_DERIV))
        start=f->request*e_adapt(m,e_mul(f->axis,e_rot(f->turn*f->age)));
    EPair average=e_xy(0.f,0.f);
    a->limited=a->valid=0;
    for(unsigned n=0;n<3u;n++) {
        float dt=f->age+step*(n+.5f);
        EPair direction=e_mul(f->axis,e_rot(f->turn*dt));
        EPair v=fundamental;
        if(m->mode) {
            EPair q=e_shape_voltage(m,direction);
            if(m->mode&EF_VOLT)v=e_add(v,e_scale(q,d->back*f->turn));
            if(shape && (m->mode&EF_DERIV)) {
                EPair end=e_mul(f->axis,e_rot(f->turn*(dt+.5f*step)));
                float finish=f->request*e_adapt(m,end);
                float current=f->request*e_current_change(q.x);
                v.x+=o->q*3.f*(finish-start)+m->ohms*current;
                v.y+=o->q*f->turn*(current-extra);
                start=finish;
            }
        }
        average=e_add(average,e_scale(v,step));
        unsigned issue=e_widths(d,state,a,e_mul(v,direction),inverse,f->turn,n);
        if(issue)return issue;
    }
    if(a->limited)for(int k=0;k<3;k++)state->remainder[k]=0.f;
    else state->integral=integral;
    a->volts=average;
    a->valid=3u;
    return e_physical(&p->tracker,a);
}

static inline unsigned e_regulate(const ECycle *p,ECycleState *h,const ECycleInput *in,
                           ECycleOutput *out,const EMotion *o,EForecastState *s,
                           const EForecast *f,EMotionEvent *r,
                           const EAlignment *boot,const EHeading *t,const ERegulator *g) {
    EHistory *state=&h->work.control;
    EAction *a=&out->action;
    if(state->fault)return e_latch(state,a,0);
    if(in->permit!=1u)return e_latch(state,a,E_REFUSED);
    EEstimate *m=&out->estimate;
    unsigned issue=e_heading(p,h,in,m,o,s,f,r,boot,t,g);
    if(issue)return e_latch(state,a,issue);
    EFrame value={in->sequence,in->permit,0,in->bus,in->request,{0.f,0.f},m->axis,m->turn,p->age};
    out->frame=value;
    out->kcl=0.f;
    out->frame.observed=(unsigned)e_aperture(p,in->capture,&out->frame,&out->kcl);
    issue=e_volts(p,&out->frame,state,a,o,g);
    if(issue)return e_latch(state,a,issue);
    e_issued(p,a,in->bus,&s->observer);
    return 0;
}
#endif
