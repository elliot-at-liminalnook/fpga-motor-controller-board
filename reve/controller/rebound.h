#ifndef REVE_REBOUND_H
#define REVE_REBOUND_H
/* Optional local vertical accommodation on a separately authorized support.
   Inputs at 1 kHz. Force in N, upward offset in um, request in mm/s.
   Cannot grant a motion mode, start a grip, rearm or override a veto. */
typedef struct {
    unsigned frame,valid,granted,act,age;
    float force,offset;
} ESupportWord;
typedef struct {
    float gain,center,limit;
    unsigned wait,span,max_age;
} ESupportPlan;
typedef struct {
    unsigned next,fault,on,count;
    float sum,recent[48],reference,speed;
} ESupport;
enum { ES_ORDER=1,ES_MISSING=2,ES_BOUNDS=4,ES_MODE=8,ES_START=16,ES_LOSS=32 };

static inline int es_in(float a,float lo,float hi) {return a>=lo && a<=hi;}
static inline unsigned es_fail(ESupport *s,unsigned code) {
    if(!s->fault)s->fault=code;
    s->speed=0.f;
    return s->fault;
}
static inline unsigned es_move(ESupport *s,const ESupportPlan *p,const ESupportWord *x) {
    if(!s)return ES_MODE;
    if(s->fault)return es_fail(s,s->fault);
    if(!x || x->granted!=1u)return es_fail(s,ES_LOSS);
    if(!p || !es_in(p->gain,0.f,10.f) || !es_in(p->center,10.f,60.f) ||
       !es_in(p->limit,.10f,12.f) || p->wait<10 || p->wait>75 ||
       p->span<=p->wait || p->span>500u || !p->max_age || p->max_age>2u)
        return es_fail(s,ES_MODE);
    if(x->frame!=s->next || s->next>=0xfffffff0u || x->act>1u || s->on>1u)
        return es_fail(s,ES_ORDER);
    if(x->valid!=1u || x->age>p->max_age)return es_fail(s,ES_MISSING);
    if(!es_in(x->force,-7.64f,7.64f) || !es_in(x->offset,-150.f,150.f) ||
       !es_in(s->sum,-400.f,400.f) || !es_in(s->speed,-12.f,12.f))
        return es_fail(s,ES_BOUNDS);
    unsigned n=s->next++;
    if(!s->on && !x->act) {
        unsigned old=n%48u;
        if(!es_in(s->recent[old],-7.64f,7.64f))return es_fail(s,ES_BOUNDS);
        s->sum+=x->force-s->recent[old];
        s->recent[old]=x->force;
        s->speed=0.f;
        return 0;
    }
    if(!x->act)return es_fail(s,ES_LOSS);
    if(!s->on){
        if(n<48u || s->count)return es_fail(s,ES_START);
        s->on=1u;
        float ref=s->sum;
        /* Leave the last eight samples out of the mean. */
        for(unsigned i=1;i<=8;i++)ref-=s->recent[(n-i)%48u];
        s->reference=ref*.025f;
    }
    if(!es_in(s->reference,.4f,4.8f) || s->count>=0xfffffff0u)
        return es_fail(s,ES_START);
    unsigned k=s->count++;
    float change=x->force-s->reference;
    float target=-p->center*.001f*x->offset;
    if(k>=p->wait && k<p->span)target-=p->gain*change;
    /* Fade the outward command, leaving space for the actuator to coast.
       Position and velocity remain subject to an independent check. */
    float top=(120.f-x->offset)*.15f;
    float bottom=(-120.f-x->offset)*.15f;
    if(target>top)target=top;
    if(target<bottom)target=bottom;
    if(target>p->limit)target=p->limit;
    if(target< -p->limit)target=-p->limit;
    s->speed=target;
    return 0;
}
#endif
