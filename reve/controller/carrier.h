/* A 60 kHz winding regulator between 20 kHz angle and command updates.
   No board I/O or permissions. The host cannot write a duty directly. */
#ifndef REVE_CARRIER_H
#define REVE_CARRIER_H
#include "regulate.h"
#include "commutation.h"

enum { EV_STORE=48 };
typedef struct {
    unsigned wait,count;
    float kp_q,kp_u,ki,weight[EV_STORE];    /* normalized for one carrier */
    unsigned first,length;                 /* current codes in [first,first+length) */
} ECarrier;
typedef struct {
    EHistory update;
    EPair recent[3];                        /* newest issued vector first */
    EPair flux,current;
    float speed[EV_STORE];
    unsigned depth;
} ECarrierState;
typedef struct {
    EFrame frame;                 /* phase at center of current window */
    EAction drive;                /* normalized, then mapped physical */
    EPair residual;
    float raw,rate;
} ECarrierOutput;

static inline int e_carrier_ok(const ECarrier *c) {
    if(!c || c->wait>1u || c->count>EV_STORE || !e_in(c->kp_q,.00001f,200.f) ||
       !c->length || c->length>25u || c->first>12u ||
       2u*c->first+c->length<25u || 2u*c->first+c->length>26u ||
       !e_in(c->kp_u,.00001f,200.f) || !e_in(c->ki,.000001f,100.f))return 0;
    float dc=0.f,norm=0.f;
    for(unsigned k=0;k<c->count;k++) {
        dc+=c->weight[k];
        norm+=c->weight[k]*c->weight[k];
    }
    return !c->count || (e_in(dc,.9999f,1.0001f) && e_in(norm,0.f,10.f));
}

static inline unsigned e_fast_speed(const ECycle *p,const EMotion *o,
      const ECarrier *t,ECarrierState *s,const ECalibration *cal,
      const EIntegral *cur,ECarrierOutput *y) {
    EFrame *f=&y->frame;
    // Center each phase at its own calibrated zero before any transform.
    float a[3];
    for(unsigned j=0;j<3;j++)
        a[j]=(cur->sum[j]*(1.f/cal->count)-cal->zero[j])*cal->amperes[j];
    EPair stat=e_clarke(a[0],a[1],a[2]);
    stat.y*=p->tracker.phase_sign;
    EPair local=e_mul(stat,e_inv(f->axis));
    EPair flux=e_mul(e_xy(local.x*(3.f*o->q),local.y*(3.f*o->u)),f->axis);
    unsigned delay=t->wait;
    float shift=(p->age-5.f/6.f)*3.f-(2u*t->first+t->length-25u)*(1.f/50.f);
    EPair applied=e_add(e_scale(s->recent[delay],.5f-shift),
                        e_scale(s->recent[delay+1],.5f+shift));
    EPair resist=e_scale(e_add(stat,s->current),.5f*p->field.ohms);
    EPair difference=e_sub(e_sub(applied,resist),e_sub(flux,s->flux));
    s->current=stat;
    s->flux=flux;
    y->rate=f->turn;y->raw=f->turn;
    y->residual=difference;
    // Wait for two actual neighboring means. Associate them with the
    // corresponding prior issued slots, including a full-slot delay.
    if(s->depth<2u+delay) {
        ++s->depth;
        for(unsigned k=0;k<t->count;k++)s->speed[k]=f->turn;
        return 0;
    }
    if(s->depth!=2u+delay)return E_STATE;
    EPair mid=e_mul(f->axis,e_rot(-f->turn/6.f));
    EPair gradient=e_triangle_field(&p->field,mid,f->turn/3.f);
    float power=e_dot(gradient,gradient);
    if(!e_in(power,.04f,4.f))return E_BOUNDS;
    float w=e_dot(difference,gradient)/(power*p->drive.back);
    if(!e_in(w,-4.f,4.f))return E_SAMPLE;
    y->raw=w;
    float ahead=0.f;
    for(unsigned k=0;k<t->count;k++) {
        ahead+=t->weight[k]*w;
        float before=s->speed[k];
        s->speed[k]=w;w=before;
    }
    if(!e_in(ahead,-1.2f,1.2f))return E_SPEED;
    f->turn+=e_limit(ahead-f->turn,-o->change,o->change);
    y->rate=f->turn;
    return e_in(f->turn,-.5f,.5f)?0u:(unsigned)E_SPEED;
}

static inline unsigned e_carrier(const ECycle *p,const EMotion *o,const ECarrier *t,
           ECarrierState *s,const ECycleInput *in,const EEstimate *reference,
           const EIntegral *samples,unsigned j,ECarrierOutput *y) {
    EHistory *state=&s->update;
    EAction *a=&y->drive;
    a->limited=a->valid=0;
    if(state->fault)return e_latch(state,a,0);
    if(in->permit!=1u)return e_latch(state,a,E_REFUSED);
    unsigned step=3u*in->sequence+j-2u;
    if(j>=3u || state->previous+1u!=step)return e_latch(state,a,E_SEQUENCE);
    const EDrive *d=&p->drive;
    const EField *m=&p->field;
    if(t->wait>1u || t->count>EV_STORE || !e_carrier_ok(t) || !e_drive_ok(d) ||
       d->mode!=15u || d->carriers!=3u || d->half!=1400u || d->guard!=112u ||
       !e_legal_field(m) || m->mode>7u || !e_motion_valid(o) || !e_cal_ok(&p->cal) ||
       p->cal.count!=75u || !e_in(p->age-5.f/6.f,-.013f,.013f))
        return e_latch(state,a,E_PROFILE);
    if(!e_in(in->bus,d->bus_min,d->bus_max))return e_latch(state,a,E_POWER);
    if(!e_in(in->request,-d->ceiling,d->ceiling))return e_latch(state,a,E_BOUNDS);
    if(!samples || samples->taken!=t->length || samples->clip ||
       !e_in(reference->turn,-.5f,.5f) || !e_in(e_dot(reference->axis,reference->axis),.999f,1.001f))
        return e_latch(state,a,E_SAMPLE);
    if(!e_in(e_dot(state->integral,state->integral),0.f,d->bus_max*d->bus_max*4.f))
        return e_latch(state,a,E_STATE);
    EFrame *f=&y->frame;
    f->sequence=step;f->request=in->request;f->bus=in->bus;f->permit=in->permit;
    f->age=p->age-5.f/6.f+(.5f+t->wait)*(1.f/3.f)-(2u*t->first+t->length-25u)*(1.f/150.f);
    float offset=p->age+j*(1.f/3.f)-f->age;
    f->turn=reference->turn;
    f->axis=e_mul(reference->axis,e_rot(offset*f->turn));
    ECalibration cal=p->cal;
    cal.count=t->length;
    if(t->count) {
        unsigned issue=e_fast_speed(p,o,t,s,&cal,samples,y);
        if(issue)return e_latch(state,a,issue);
    } else y->rate=f->turn;
    float order=(float)p->tracker.phase_sign;
    EPair aligned=f->axis;
    aligned.y*=order;
    float arc=order*f->turn/3.f;
    if(t->length!=25u) arc*=t->length*(1.f/25.f);
    f->observed=(unsigned)e_average(&cal,samples,aligned,arc,1,&f->current);
    f->current.y*=order;
    if(!f->observed || !e_in(e_dot(f->current,f->current),0.f,d->span*d->span))
        return e_latch(state,a,E_SAMPLE);
    int shape=m->mode&EF_SHAPE;
    float request=f->request;
    if(shape && !e_in(request,-d->ceiling/1.2f,d->ceiling/1.2f))return e_latch(state,a,E_BOUNDS);
    float extra=shape?request*e_adapt(m,f->axis):0.f;
    if(!e_in(request+extra,-d->ceiling,d->ceiling))return e_latch(state,a,E_BOUNDS);
    EPair delta=e_sub(e_xy(request+extra,0.f),f->current);
    EPair integral=e_add(state->integral,e_scale(delta,t->ki));
    EPair v=e_add(integral,e_xy(delta.x*t->kp_q,delta.y*t->kp_u));
    v.x+=d->back*f->turn;
    v=e_add(v,e_scale(e_j(e_xy(o->q*f->current.x,o->u*f->current.y)),f->turn));
    float turn=f->turn;
    EPair center=e_mul(f->axis,e_rot(turn*(f->age+1.f/6.f)));
    if(m->mode) {
        EPair harmonic=e_shape_voltage(m,center);
        if(m->mode&EF_VOLT)v=e_add(v,e_scale(harmonic,turn*d->back));
        if(shape && (m->mode&EF_DERIV)) {
            EPair end=e_mul(f->axis,e_rot(turn*(f->age+1.f/3.f)));
            EPair onset=e_mul(f->axis,e_rot(turn*f->age));
            float change=request*(e_adapt(m,end)-e_adapt(m,onset));
            float mid=request*e_current_change(harmonic.x);
            v.x+=3.f*o->q*change+m->ohms*mid;
            v.y+=o->q*turn*(mid-extra);
        }
    }
    a->volts=v;
    unsigned why=e_widths(d,state,a,e_mul(v,center),1.f/f->bus,turn,0);
    if(why)return e_latch(state,a,why);
    if(!a->limited)state->integral=integral;
    else for(unsigned k=0;k<3;++k)state->remainder[k]=0.f;
    state->previous=step;
    a->valid=1;
    unsigned *width=a->width[0];
    EPair actual=e_clarke((float)width[0],(float)width[1],(float)width[2]);
    s->recent[2]=s->recent[1];s->recent[1]=s->recent[0];
    s->recent[0]=e_scale(actual,f->bus/1400.f);
    return e_physical(&p->tracker,a);
}
#endif
