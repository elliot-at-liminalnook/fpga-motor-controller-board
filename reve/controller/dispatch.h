/* Execute one axis in separate angle, winding and pulse operations.
   This is a software boundary. The independent veto must act even if
   these functions or the processor stop executing. No restart entry. */
#ifndef REVE_DISPATCH_H
#define REVE_DISPATCH_H
#include "carrier.h"

typedef struct {
    ECycle cycle;
    EMotion motion;
    EForecast prediction;
    EAlignment init;
    EHeading heading;
    ERegulator gains;
    ECarrier fast;
    ETiming timing;
    ETransition edges;
} EProgram;

typedef struct {
    unsigned now,sequence,permit;
    float command,supply;
    EAngleArrival reading;
    EIntegral current;
} EMessage;

typedef struct {
    ECycleState node;
    EForecastState observer;
    ECarrierState motor;
    EError error[3];
    EEstimate estimate;
    EAction pending;
    unsigned fault,part,mode;
    unsigned now,sequence;
    float command,supply;
} EMachine;

typedef struct {
    unsigned valid,limited;
    unsigned widths[3][3];      /* physical, already corrected */
    unsigned clipped;
    float q,u,turn;
} EApplied;

static inline unsigned e_abort(EMachine *s,EApplied *out,unsigned why) {
    s->fault|=why;
    out->valid=0;
    e_latch(&s->node.work.control,&s->pending,why);
    e_latch(&s->motor.update,&s->pending,why);
    for(unsigned j=0;j<3;j++) {
        s->error[j].carry=0;s->error[j].loss=0;
    }
    return s->fault;
}

static inline unsigned e_correct_edge(const EProgram *p,EMachine *s,EApplied *out,
                  const EFrame *f,const EAction *pulse,unsigned j) {
    if(p->timing.sense || p->timing.strategy!=EC_PREDICT || j>=3)return E_PROFILE;
    int pred[3];
    unsigned status=e_anticipate(&p->edges,&p->timing,&p->motion,&p->cycle.tracker,
                                  f,pulse->width[j],j,pred);
    if(status)return status;
    for(unsigned k=0;k<3u;k++) {
        unsigned clipped=0;
        s->error[k].loss=pred[k];
        status=e_adjust(&p->timing,&s->error[k],pulse->width[j][k],0,
                         &out->widths[j][k],&clipped);
        if(status)return status;
        out->clipped|=clipped;
    }
    return 0;
}

static inline int e_ordered(EMachine *s,const EMessage *m,unsigned mode) {
    return m->sequence==s->sequence+1u && ((!s->mode && !s->sequence) ||
                     (s->mode==mode && m->now-s->now==50u));
}

static inline void e_set_command(EMachine *s,const EMessage *m) {
    s->sequence=m->sequence;s->now=m->now;
    s->command=m->command;s->supply=m->supply;
}

static inline ECycleInput e_input(const EMessage *m) {
    ECycleInput d={m->now,m->sequence,m->permit,m->command,m->supply,&m->current,&m->reading};
    return d;
}

/* One 20 kHz call. The paired functions below are a separate implementation
   option. The application must select one before initialization and keep it. */
static inline unsigned e_three(const EProgram *p,const EMessage *m,EMachine *s,EApplied *out) {
    out->valid=out->limited=out->clipped=0;
    if(s->fault || m->permit!=1u)return e_abort(s,out,s->fault?s->fault:(unsigned)E_REFUSED);
    if(s->part || !e_ordered(s,m,1) || s->motor.update.previous)return e_abort(s,out,E_SEQUENCE);
    s->mode=1;
    ECycleInput d=e_input(m);
    ECycleOutput y;
    EMotionEvent r;
    unsigned status=e_regulate(&p->cycle,&s->node,&d,&y,&p->motion,&s->observer,
         p->prediction.count?&p->prediction:0,&r,&p->init,&p->heading,&p->gains);
    if(status)return e_abort(s,out,status);
    for(unsigned j=0;j<3;j++) {
        status=e_correct_edge(p,s,out,&y.frame,&y.action,j);
        if(status)return e_abort(s,out,status);
    }
    e_set_command(s,m);
    s->estimate=y.estimate;
    out->turn=y.frame.turn;out->q=y.frame.current.x;out->u=y.frame.current.y;
    out->limited=y.action.limited;out->valid=3;
    return 0;
}

/* Slow observer receives the full aperture. It never issues an enable. */
static inline unsigned e_angle_work(const EProgram *p,const EMessage *m,EMachine *s,EApplied *out) {
    out->valid=out->limited=out->clipped=0;
    if(s->fault || m->permit!=1u)return e_abort(s,out,s->fault?s->fault:(unsigned)E_REFUSED);
    if(s->part || !e_ordered(s,m,2) || s->node.work.control.previous)
        return e_abort(s,out,E_SEQUENCE);
    s->mode=2;
    ECycleInput d=e_input(m);
    EMotionEvent r;
    unsigned status=e_heading(&p->cycle,&s->node,&d,&s->estimate,&p->motion,&s->observer,
           p->prediction.count?&p->prediction:0,&r,&p->init,&p->heading,&p->gains);
    if(status)return e_abort(s,out,status);
    e_set_command(s,m);
    s->part=1;
    return 0;
}

/* One carrier, including charge compensation. Never submit a pulse after
   a missed, repeated or reordered slot or loss of the external permission. */
static inline unsigned e_one(const EProgram *p,const EMessage *m,unsigned j,EMachine *s,EApplied *out) {
    out->valid=out->limited=out->clipped=0;
    if(s->fault || m->permit!=1u)return e_abort(s,out,s->fault?s->fault:(unsigned)E_REFUSED);
    if(s->mode!=2u || j>=3u || s->part!=j+1u || m->sequence!=s->sequence || m->now!=s->now ||
       m->command!=s->command || m->supply!=s->supply)return e_abort(s,out,E_SEQUENCE);
    ECycleInput d=e_input(m);
    ECarrierOutput z;
    unsigned status=e_carrier(&p->cycle,&p->motion,&p->fast,&s->motor,&d,&s->estimate,
                              &m->current,j,&z);
    if(status)return e_abort(s,out,status);
    status=e_correct_edge(p,s,out,&z.frame,&z.drive,0);
    if(status)return e_abort(s,out,status);
    for(unsigned k=0;k<3;k++)s->pending.width[j][k]=z.drive.width[0][k];
    if(j==2) {
        e_issued(&p->cycle,&s->pending,m->supply,&s->observer.observer);
        s->part=0;
    } else ++s->part;
    out->q=z.frame.current.x;out->u=z.frame.current.y;out->turn=z.frame.turn;
    out->limited=z.drive.limited;out->valid=1;
    return 0;
}
#endif
