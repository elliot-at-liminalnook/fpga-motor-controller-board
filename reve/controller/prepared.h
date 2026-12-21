/* Split common three-phase pulse law into preparation, issue and retirement.
   Local arithmetic only. Never substitutes for an independent cutoff. All
   times normalized to a 50 us frame except signed edge correction, expressed
   in half-width counts at the chosen timer rate. */
#ifndef REVE_PREPARED_H
#define REVE_PREPARED_H
#include "dispatch.h"

#ifdef EP_CLOCK_480
enum { EP_LUT=128, EP_CODES=4000, EP_GUARD=320 };
#else
enum { EP_LUT=128, EP_CODES=5600, EP_GUARD=448 };
#endif
typedef struct { float x,y,goal; } ESurface;
enum { EP_FULL=0, EP_TRACK=1, EP_COMBINE=2 };
typedef struct {
    EProgram p;
    unsigned method;
    float retain;
    float gain[3],offset[3];
    float shift,age,margin;
    ESurface shape[EP_LUT+1];
} EPlan;

typedef struct {
    ECycleState control;
    EForecastState observer;
    EPair integral;
    EPair residual;    /* previous flux minus copper loss */
    EPair voltage[2];
    float past[EV_STORE];
    float carry[3];
    unsigned warm,fault,sequence,now,part;
    float command,bus,invbus,angle,turn;
    EPair axis;
    float center;
} EPHistory;

typedef struct {
    unsigned now,sequence,permit;
    float command,supply;
    EAngleArrival reading;
    EIntegral current; /* full angle window only */
} EPRequest;

typedef struct {
    /* present carrier before acquiring the short current window */
    EPair read,send,scale;            /* axes at read and send, projected flux */
    EPair shape,feed;
    float target,rate,lo,hi,cut,base;
    float gap,slope,knee,tail;
    float near_gain,far_gain,low,high;
} EPPrep;
typedef struct {
    unsigned sequence,carrier,permit,count,clip;
    int sum[3];                       /* signed sums in lead order */
} EPSample;

typedef struct {
    unsigned valid,limited,width[3];
    float raw,rate;
    EPair current,stat;
    float uncorrected[3];
} EPIssue;

static inline unsigned ep_fail(EPHistory *h,unsigned why) {
    if(!h->fault)h->fault=why;
    return h->fault;
}
/* Build once, outside the periodic path. Allow execution only from an
   immutable validated profile. Caller owns its integrity and memory. */
static inline int ep_plan(EPlan *d,unsigned method,float retain) {
    EProgram *p=&d->p;
    ECycle *c=&p->cycle;
    ECarrier *k=&p->fast;
    if(method>EP_COMBINE || !e_in(retain,0.f,.9999f) ||
       !e_carrier_ok(k) || k->wait || !k->count || !e_motion_valid(&p->motion) ||
       !e_drive_ok(&c->drive) || c->drive.mode!=15u || c->drive.carriers!=3u ||
       c->drive.half!=1400u || c->drive.guard!=112u ||
       !e_in(c->drive.back,.01f,4000.f) || !e_cal_ok(&c->cal) ||
       c->cal.count!=75u || c->cal.rail!=2048 || !e_table_valid(&c->tracker) ||
       !e_legal_field(&c->field) || (c->field.mode!=7u && c->field.mode!=1u) ||
       !e_accept_timing(&p->timing) || p->timing.sense || p->timing.strategy!=EC_PREDICT ||
       !e_transition_ok(&p->edges) || p->edges.shape!=1u ||
       !e_in(c->age-5.f/6.f,-.013f,.013f) || !e_in(c->back,0.f,1.f) ||
       !e_regulator_ok(&p->gains) || !e_forecast_ok(&p->prediction))return 0;
    d->method=method;d->retain=retain;
    for(int kx=0;kx<3;kx++) {
        d->gain[kx]=c->cal.amperes[kx]/k->length;
        d->offset[kx]=-c->cal.zero[kx]*c->cal.amperes[kx];
    }
    float shift=(c->age-5.f/6.f)*3.f-(2u*k->first+k->length-25u)*(1.f/50.f);
    d->shift=shift;
    d->age=(.5f+shift)*(1.f/3.f);
    d->margin=c->drive.ceiling/(c->field.mode&EF_SHAPE ? 1.2f:1.f);
    for(unsigned j=0;j<EP_LUT;j++) {
        EPair v=e_shape_voltage(&c->field,e_unit(j*(1.0471975511966f/(float)EP_LUT)));
        d->shape[j].x=1.f+v.x;d->shape[j].y=v.y;
        d->shape[j].goal=(c->field.mode&EF_SHAPE) ? 1.f+e_current_change(v.x) : 1.f;
    }
    d->shape[EP_LUT]=d->shape[0];
    return 1;
}
static inline ESurface ep_surface(const EPlan *p,float rad) {
    /* PHASE is already range checked before conversion to integer. */
    float t=rad*(.954929658551f*(float)EP_LUT);
    int n=(int)t;
    n-=t<(float)n;
    float x=t-(float)n;
    unsigned j=(unsigned)n&(EP_LUT-1u);
    const ESurface *u=&p->shape[j];
    ESurface r={u[0].x+x*(u[1].x-u[0].x),u[0].y+x*(u[1].y-u[0].y),
                u[0].goal+x*(u[1].goal-u[0].goal)};
    return r;
}
static inline float ep_wrap(float a) {
    int n=(int)(a*.159154943092f);
    return e_wrap((a-n*6.28125f)-n*.00193530718f);
}

static inline unsigned ep_heading(const EPlan *d,const EPRequest *m,EPHistory *s) {
    const EProgram *p=&d->p;
    const ECycle *c=&p->cycle;
    if(s->fault)return s->fault;
    if(m->permit!=1u)return ep_fail(s,E_REFUSED);
    if(s->part || m->sequence!=s->sequence+1u ||
       (s->warm && m->now-s->now!=50u))return ep_fail(s,E_SEQUENCE);
    if(!e_in(m->command,-d->margin,d->margin))return ep_fail(s,E_BOUNDS);
    if(!e_in(m->supply,c->drive.bus_min,c->drive.bus_max))return ep_fail(s,E_POWER);
    EEstimate view;
    EMotionEvent detail;
    detail.projection=0.f;
    unsigned issue;
    if(d->method==EP_FULL) {
        ECycleInput y={m->now,m->sequence,m->permit,m->command,m->supply,&m->current,&m->reading};
        issue=e_heading(c,&s->control,&y,&view,&p->motion,&s->observer,&p->prediction,&detail,
                        &p->init,&p->heading,&p->gains);
    } else {
        issue=e_track(&c->tracker,&s->control.shaft,&m->reading,m->now,c->back,&view);
    }
    if(issue)return ep_fail(s,issue);
    float a=ep_wrap(view.shaft*c->tracker.pairs+c->tracker.phi+detail.projection);
    if(s->warm<9u && p->init.prepared) {
        unsigned k=s->warm/3u;
        if(m->now!=p->init.epoch+50u*k || !e_in(p->init.origin,-3.142f,3.142f) ||
           !e_in(p->init.rate,-.42f,.42f) || !e_in(p->init.accel,-.002f,.002f))
            return ep_fail(s,E_STATE);
        a=ep_wrap(p->init.origin+k*(p->init.rate+.5f*k*p->init.accel));
        float w=p->init.rate+k*p->init.accel;
        EPair unit=e_unit(a);
        if(e_dot(view.axis,unit)<.969f || !e_in(w-view.turn,-p->motion.change,p->motion.change))
            return ep_fail(s,E_SPEED);
        view.axis=unit;view.turn=w;
    }
    if(!e_in(a,-3.142f,3.142f) || !e_in(view.turn,-.5f,.5f))return ep_fail(s,E_STATE);
    s->angle=a;s->turn=view.turn;s->axis=view.axis;
    s->bus=m->supply;s->invbus=1.f/m->supply;s->command=m->command;
    s->sequence=m->sequence;s->now=m->now;s->part=1u;
    return 0;
}

/* These coefficients convert the closed-form difference of two transition
   delays into a linear region followed by a constant minus an inverse.
   The two knees occur at the current needed to reach the diode threshold
   and the opposite rail during the mandatory gap. */
static inline void ep_charge(const EProgram *p,float bus,float inv,EPPrep *d) {
    float b=p->edges.drop*inv,gap=(float)p->timing.dead,slew=p->edges.slew;
    float multiplier=gap/(bus*p->edges.charge);
    d->gap=multiplier;
    d->knee=b;
    d->tail=1.f+b;
    d->slope=(gap+slew)*.25f;
    d->near_gain=b*(gap+.5f*slew)*.25f;
    d->low=.125f*gap*b*b;
    d->far_gain=(1.f+2.f*b)*(gap+.5f*slew)*.25f;
    d->high=.125f*gap*(b*b+(1.f+b)*(1.f+b));
}
static inline float ep_delta(const EPPrep *d,float amp) {
    float x=(amp<0.f?-amp:amp)*d->gap;
    float v;
    if(x<=d->knee)v=d->slope*x;
    else if(x<=d->tail)v=.5f*d->slope*x+d->near_gain-d->low/x;
    else v=d->far_gain-d->high/x;
    v=v>192.f?192.f:v;
    return amp<0.f?-v:v;
}

static inline unsigned ep_prepare(const EPlan *d,EPHistory *s,EPPrep *w) {
    if(s->fault)return s->fault;
    if(s->part<1u || s->part>5u || !(s->part&1u))return ep_fail(s,E_SEQUENCE);
    const EProgram *p=&d->p;
    const EMotion *o=&p->motion;
    const ECycle *c=&p->cycle;
    const ECarrier *t=&p->fast;
    unsigned j=s->part/2u;
    float step=c->age+j*(1.f/3.f)-d->age;
    float turn=s->turn;
    float a=e_wrap(s->angle+step*turn);
    if(d->method==EP_COMBINE && s->warm>9u) {
        float offset=e_wrap(s->center-a);
        float mix=e_fraction(turn,p->gains.speed_scale);
        offset=e_limit(offset*d->retain*mix,-o->history,o->history);
        a=e_wrap(a+offset);
        w->read=e_mul(s->axis,e_rot(step*turn+offset));
    } else w->read=e_mul(s->axis,e_rot(step*turn));
    if(!e_in(a,-3.142f,3.142f) || !e_in(e_dot(w->read,w->read),.999f,1.001f))
        return ep_fail(s,E_STATE);
    s->center=a;
    float arc=turn*(1.f/3.f);
    EPair mid=e_mul(w->read,e_rot(-.5f*arc));
    ESurface z=ep_surface(d,a-.5f*arc);
    EPair gradient=e_mul(mid,e_xy(z.x,z.y));
    float energy=e_dot(gradient,gradient);
    if(!e_in(energy,.04f,4.f))return ep_fail(s,E_BOUNDS);
    w->scale=e_scale(gradient,1.f/(c->drive.back*energy));
    EPair before=e_add(e_scale(s->voltage[0],.5f-d->shift),e_scale(s->voltage[1],.5f+d->shift));
    w->base=e_dot(e_add(before,s->residual),w->scale);
    float sum=0.f;
    /* Sum known taps in advance. No newly calculated sample enters here. */
    for(unsigned i=1;i<t->count;i++)sum+=s->past[i-1]*t->weight[i];
    w->cut=sum;
    w->lo=turn-o->change;w->hi=turn+o->change;
    float goal=s->command;
    float duty_phase=a+(d->age+1.f/6.f)*turn;
    ESurface print=ep_surface(d,duty_phase);
    w->target=goal*ep_surface(d,a).goal;
    w->rate=turn;
    w->shape=e_scale(e_xy(print.x,print.y),c->drive.back);
    w->feed=e_xy(0.f,0.f);
    if(c->field.mode&EF_DERIV) {
        float change=ep_surface(d,duty_phase+.5f*arc).goal-ep_surface(d,duty_phase-.5f*arc).goal;
        w->feed.x=goal*(3.f*o->q*change+c->field.ohms*(print.goal-1.f));
        w->feed.y=o->q*turn*(goal*print.goal-w->target);
    }
    w->send=e_mul(w->read,e_rot((d->age+1.f/6.f)*turn));
    ep_charge(p,s->bus,s->invbus,w);
    s->part++;
    return 0;
}

/* Finish with the new sample. Return before any history move or recording. */
static inline unsigned ep_issue(const EPlan *d,EPHistory *s,const EPPrep *w,
                                 const EPSample *x,EPIssue *y) {
    y->valid=0;
    if(s->fault)return s->fault;
    if(x->permit!=1u)return ep_fail(s,E_REFUSED);
    if(x->carrier>=3u || s->part!=2u*(x->carrier+1u) || x->sequence!=s->sequence)
        return ep_fail(s,E_SEQUENCE);
    const EProgram *p=&d->p;
    const ECarrier *t=&p->fast;
    const EDrive *v=&p->cycle.drive;
    const EMotion *o=&p->motion;
    if(x->clip || x->count!=t->length)return ep_fail(s,E_SAMPLE);
    float a=x->sum[0]*d->gain[0]+d->offset[0];
    float b=x->sum[1]*d->gain[1]+d->offset[1];
    float c=x->sum[2]*d->gain[2]+d->offset[2];
    EPair stat=e_clarke(a,b,c);
    if(p->cycle.tracker.phase_sign<0)stat.y=-stat.y;
    EPair local=e_mul(stat,e_inv(w->read));
    if(!e_in(e_dot(local,local),0.f,v->span*v->span))return ep_fail(s,E_SAMPLE);
    y->stat=stat;y->current=local;
    EPair flux=e_mul(w->read,e_xy(local.x*o->q*3.f,local.y*o->u*3.f));
    EPair r=e_scale(stat,.5f*p->cycle.field.ohms);
    s->residual=e_sub(flux,r);
    float turn=w->rate;
    if(s->warm>=2u) {
        float raw=w->base-e_dot(w->scale,e_add(flux,r));
        float result=w->cut+t->weight[0]*raw;
        if(!e_in(raw,-4.f,4.f) || !e_in(result,-1.2f,1.2f))return ep_fail(s,E_SPEED);
        y->raw=raw;turn=e_limit(result,w->lo,w->hi);
        if(!e_in(turn,-.5f,.5f))return ep_fail(s,E_SPEED);
    } else y->raw=turn;
    y->rate=turn;
    EPair delta=e_xy(w->target-local.x,-local.y);
    EPair ii=e_add(s->integral,e_scale(delta,t->ki));
    EPair desired=e_add(e_add(ii,w->feed),e_xy(delta.x*t->kp_q,delta.y*t->kp_u));
    EPair voltage=e_add(desired,e_scale(e_add(w->shape,
                    e_xy(-o->u*local.y,o->q*local.x)),turn));
    float angle=(d->age+1.f/6.f)*(turn-w->rate);
    EPair send=e_mul(w->send,e_xy(1.f-.5f*angle*angle,angle));
    float duty[3];
    e_phases(e_scale(e_mul(send,voltage),s->invbus),duty);
    float amp[3];
    e_phases(e_mul(send,local),amp);
    float up=duty[0],down=duty[0];
    for(int k=1;k<3;k++) {
        if(duty[k]>up)up=duty[k];
        if(duty[k]<down)down=duty[k];
    }
    float span=up-down;
    unsigned limited=span>.84f;
    float scale=limited?.84f/span:1.f;
    float bias=.5f*(up+down);
    y->limited=limited;
    for(unsigned j=0;j<3;j++) {
        float ideal=.5f+(duty[j]-bias)*scale;
        if(!e_in(ideal,.07999f,.92001f))return ep_fail(s,E_BOUNDS);
        float loss=ep_delta(w,amp[j])*((float)EP_CODES/5600.f);
        float desired_count=ideal*(float)EP_CODES+loss+s->carry[j];
        if(!e_in(desired_count,240.f,5360.f))return ep_fail(s,E_STATE);
        unsigned count=(unsigned)(desired_count+.5f);
        if(count<EP_GUARD) {count=EP_GUARD;y->limited=1u;}
        if(count>EP_CODES-EP_GUARD) {count=EP_CODES-EP_GUARD;y->limited=1u;}
        s->carry[j]=desired_count-count;
        y->uncorrected[j]=(float)count-loss;
        y->width[j]=count;
    }
    if(!limited)s->integral=ii;
    if(p->cycle.tracker.phase_sign<0) {
        unsigned z=y->width[1];y->width[1]=y->width[2];y->width[2]=z;
    }
    s->part+=8;
    y->valid=1;
    return 0;
}

static inline unsigned ep_retire(const EPlan *d,EPHistory *s,const EPIssue *y) {
    if(s->fault)return s->fault;
    if(s->part<10u || s->part>14u || (s->part&1u) || y->valid!=1u)
        return ep_fail(s,E_SEQUENCE);
    unsigned j=(s->part-10u)/2u;
    if(y->limited)for(unsigned k=0;k<3;k++)s->carry[k]=0.f;
    unsigned n=d->p.fast.count;
    if(s->warm<2u)for(unsigned k=0;k<n;k++)s->past[k]=y->raw;
    else {
        for(unsigned k=n-1u;k>0;k--)s->past[k]=s->past[k-1];
        s->past[0]=y->raw;
    }
    if(s->warm<10u)s->warm++;
    s->center=e_wrap(s->center+y->rate*(1.f/3.f));
    EPair actual=e_clarke(y->uncorrected[0],y->uncorrected[1],y->uncorrected[2]);
    s->voltage[1]=s->voltage[0];
    s->voltage[0]=e_scale(actual,s->bus*(1.f/(float)EP_CODES));
    if(d->method==EP_FULL) {
        EMotionState *h=&s->observer.observer;
        if(j==0)h->last=h->past[2];
        h->past[j]=s->voltage[0];
    }
    s->part=j==2 ? 0u:3u+2u*j;
    return 0;
}
#endif
