/* Move the prior-voltage and magnetic model into the interval when the
   last reference pulse has not yet been chosen. It does not contribute
   to the next angle aperture. That fact depends on the fixed timing. */
#ifndef REVE_ADVANCE_H
#define REVE_ADVANCE_H
#include "prepared.h"

typedef struct {
    unsigned ready,sequence;
    EPair applied,phase,field;
    float reciprocal,prediction,prior;
} EAhead;

/* Run once after the middle pulse in a frame has been chosen. */
static inline unsigned ea_book(const EPlan *d,EPHistory *s,EAhead *b) {
    if(s->fault)return s->fault;
    if(d->method!=EP_FULL || s->part!=5u || b->ready)return ep_fail(s,E_SEQUENCE);
    const EProgram *p=&d->p;
    EMotionState *m=&s->observer.observer;
    if(p->motion.options!=3u || !e_in(m->turns,-.55f,.55f) ||
       !e_in(m->slope,-.4f,.4f) || m->ready>3u)return ep_fail(s,E_STATE);
    b->sequence=s->sequence+1u;
    EPair area=e_scale(e_add(m->last,e_add(m->past[0],m->past[1])),1.f/3.f);
    EPair up=e_add(e_scale(area,p->cycle.age-1.f/3.f),
                   e_scale(e_sub(m->past[1],m->last),1.f/9.f));
    b->applied=e_add(m->weighted,e_sub(area,up));
    m->weighted=up;
    b->prior=0.f;
    if(m->ready==3u) {
        float advance=m->turns+m->slope;
        float w=e_limit(advance,-.5f,.5f);
        b->prediction=advance;
        b->phase=e_mul(m->axis,e_rot(advance));
        EPair mid=e_mul(b->phase,e_rot(-.5f*w));
        b->field=e_triangle_field(&p->cycle.field,mid,w);
        float power=e_dot(b->field,b->field);
        if(!e_in(power,.04f,4.f))return ep_fail(s,E_BOUNDS);
        b->reciprocal=1.f/(power*p->cycle.drive.back);
        const EForecast *f=&p->prediction;
        /* Move the delay line now. Place the new angular observation
           in the open position only after the next full aperture closes. */
        for(unsigned j=f->count-1u;j>0;j--) {
            float val=s->observer.history[j-1];
            b->prior+=val*f->tap[j];
            s->observer.history[j]=val;
        }
    }
    b->ready=1u;
    return 0;
}

/* Exact timing model as e_heading with reordered sums. Booting at speed
   requires the separate open-voltage alignment protocol. */
static inline unsigned ea_start(const EPlan *d,const EPRequest *m,EPHistory *s,EAhead *b) {
    const EProgram *p=&d->p;
    const ECycle *c=&p->cycle;
    const EMotion *o=&p->motion;
    EMotionState *z=&s->observer.observer;
    if(s->fault)return s->fault;
    if(m->permit!=1u)return ep_fail(s,E_REFUSED);
    if(s->part || m->sequence!=s->sequence+1u || (s->warm && m->now-s->now!=50u) ||
       (s->warm && (b->ready!=1 || b->sequence!=m->sequence)))return ep_fail(s,E_SEQUENCE);
    if(p->init.prepared || d->method!=EP_FULL || o->options!=3u ||
       p->gains.strategy!=1u || !e_in(p->heading.gain,0.f,.40f) ||
       !e_in(p->heading.regularizer,.05f,15.f) || !e_in(p->heading.slope,.001f,.05f))
        return ep_fail(s,E_PROFILE);
    if(!e_in(m->command,-d->margin,d->margin))return ep_fail(s,E_BOUNDS);
    if(!e_in(m->supply,c->drive.bus_min,c->drive.bus_max))return ep_fail(s,E_POWER);
    if(m->current.clip || m->current.taken!=75)return ep_fail(s,E_SAMPLE);
    b->ready=0;
    EEstimate v;
    unsigned result=e_track(&c->tracker,&s->control.shaft,&m->reading,m->now,c->back,&v);
    if(result)return ep_fail(s,result);
    float angle=v.shaft*c->tracker.pairs+c->tracker.phi;
    EPair phase=z->ready<3u?v.axis:b->phase;
    EPair amp=e_stationary(c,&m->current);
    EPair local=e_mul(amp,e_inv(phase));
    EPair flux=e_mul(e_xy(local.x*o->q,local.y*o->u),phase);
    EPair resist=e_scale(e_add(amp,z->iu),.5f*c->field.ohms);
    EPair residual=e_sub(e_sub(b->applied,resist),e_sub(flux,z->flux));
    z->flux=flux;z->iu=amp;
    if(z->ready<3u) {
        z->ready++;
        z->turns=v.turn;z->slope=0.f;
        for(unsigned j=0;j<p->prediction.count;j++)s->observer.history[j]=v.turn;
    } else {
        EPair pair=e_scale(e_mul(residual,e_inv(b->field)),b->reciprocal);
        if(!e_in(pair.x,-4.f,4.f)||!e_in(pair.y,-4.f,4.f))return ep_fail(s,E_SAMPLE);
        float forecast=b->prediction;
        float drift=pair.x-forecast;
        float amount=e_limit(drift,-o->change,o->change);
        float scale=o->quiet*(forecast<0.f?-forecast:forecast)+.000016f;
        float blend=e_limit((drift<0.f?-drift:drift)/scale-.5f,0.f,1.f);
        z->turns=forecast+(o->update+blend*(.81f-o->update))*amount;
        z->slope=e_limit(z->slope+(o->trend+blend*(.47f-o->trend))*amount,-o->change,o->change);
        if(!e_in(z->turns,-.52f,.52f))return ep_fail(s,E_SPEED);
        float speed=z->turns+o->ahead*z->slope;
        float tmp=v.turn+e_limit(o->weight*(speed-v.turn),-o->change,o->change);
        if(!e_in(tmp,-.5f,.5f))return ep_fail(s,E_SPEED);
        s->observer.history[0]=pair.x;
        float turn=b->prior+pair.x*p->prediction.tap[0];
        if(!e_in(turn,-1.2f,1.2f))return ep_fail(s,E_STATE);
        EPair direction=e_mul(e_mul(z->axis,e_rot(z->turns)),e_inv(v.axis));
        if(!e_in(direction.x,.5f,1.01f))return ep_fail(s,E_SPEED);
        float shift=e_limit(o->blend*direction.y,-o->history,o->history);
        float w=pair.x*c->drive.back,skew=pair.y*c->drive.back;
        float q=p->heading.regularizer;
        float trim=p->heading.gain*w*skew/(w*w+q*q);
        float limit=p->heading.slope;
        shift=e_limit(shift+e_limit(trim,-limit,limit),-o->history,o->history)*
              e_fraction(v.turn,p->gains.speed_scale);
        v.turn+=e_limit(o->weight*(turn-v.turn),-o->change,o->change);
        angle+=shift;
        v.axis=e_mul(v.axis,e_rot(shift));
    }
    if(!e_in(v.turn,-.5f,.5f) || !e_in(angle,-205.f,205.f))return ep_fail(s,E_SPEED);
    s->angle=ep_wrap(angle);s->turn=v.turn;s->axis=v.axis;
    z->axis=v.axis;
    s->bus=m->supply;s->invbus=1.f/m->supply;s->command=m->command;
    s->sequence=m->sequence;s->now=m->now;s->part=1u;
    return 0;
}
#endif
