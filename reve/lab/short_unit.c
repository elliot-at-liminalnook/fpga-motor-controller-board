/* Mutation and identity tests on arithmetic captured from closed loops. */
#define EP_CLOCK_480
#define EP_BOOK
#include "short_case.h"
#include <math.h>
#include <string.h>

static int refused(const EPlan *p,const ESBody *s,const ESWord *x,const ESWord *retry) {
    ESBody state=*s;ESAnswer r={0};
    es_step(p,x,&state,&r);
    if(r.valid || !r.fault || !state.h.fault)return 0;
    unsigned saved=state.h.fault;
    es_step(p,retry,&state,&r);
    return !r.valid && r.fault==saved && state.h.fault==saved;
}

int replay_one(const EPlan *p,const ESWord *x,const ESBody *s) {
    ESWord bad=*x;
    int cases=0;
    if(x->task==EP_ANGLE) {
        bad.header.command=p->p.cycle.drive.ceiling*2.f;
        if(!refused(p,s,&bad,x))return -1;
        bad=*x;bad.header.current.clip=1;
        if(!refused(p,s,&bad,x))return -2;
        bad=*x;bad.header.permit=0;
        if(!refused(p,s,&bad,x))return -3;
        bad=*x;bad.header.reading.received++;
        if(!refused(p,s,&bad,x))return -4;
        cases+=4;
        if(s->h.warm) {
            ESBody q=*s;
            ++q.future.sequence;
            if(!refused(p,&q,x,x))return -5;
            q=*s;q.future.ready=0;
            if(!refused(p,&q,x,x))return -6;
            cases+=2;
        }
    }
    if(x->task==EP_ISSUE) {
        bad.sample.sequence++;
        if(!refused(p,s,&bad,x))return -7;
        bad=*x;bad.sample.count--;
        if(!refused(p,s,&bad,x))return -8;
        bad=*x;bad.sample.clip=1u;
        if(!refused(p,s,&bad,x))return -9;
        bad=*x;bad.sample.permit=0u;
        if(!refused(p,s,&bad,x))return -10;
        bad=*x;bad.sample.carrier=(bad.sample.carrier+1u)%3u;
        if(!refused(p,s,&bad,x))return -11;
        ESBody q=*s;q.prep.scale.x=NAN;
        if(q.h.warm>=2u) {
            if(!refused(p,&q,x,x))return -12;
            cases++;
        }
        q=*s;q.h.carry[2]=NAN;
        if(!refused(p,&q,x,x))return -13;
        cases+=6;
    }
    if(x->task==EP_RETIRE && s->h.part==12u) {
        /* The held third pulse belongs to an earlier frame. Its value has
           already been copied into 'last'. No future reading is available. */
        ESBody changed=*s,ref=*s;
        changed.h.observer.observer.past[2]=e_xy(NAN,NAN);
        ESAnswer r={0},y={0};
        es_step(p,x,&changed,&r);es_step(p,x,&ref,&y);
        if(r.fault || y.fault || memcmp(&ref.future,&changed.future,sizeof(EAhead)))return -14;
        cases++;
    }
    if(x->task==EP_PREP || x->task==EP_RETIRE) {
        ESBody q=*s;
        ESAnswer r={0};
        es_step(p,x,&q,&r);
        if(r.fault || !refused(p,&q,x,x))return -15;
        cases++;
    }
    return cases;
}

float verify_drop(void) {
    EProgram p={0};EPPrep k={0};
    float highest=0.f;
    for(int j=0;j<4;j++) {
        p.edges=(ETransition){(float)(1+j),.5f+j*13.2f,(float)j,0.f,1u};
        p.timing.dead=19+131*j;
        for(int bus=6;bus<61;bus+=3) {
            ep_charge(&p,(float)bus,1.f/bus,&k);
            for(int i=-3200;i<=3200;i++) {
                float a=i/300.f;
                float first=e_delay(&p.edges,-a,(float)bus,p.timing.dead);
                float last=e_delay(&p.edges,a,(float)bus,p.timing.dead);
                float expect=.25f*e_limit(first-last,-768.f,768.f);
                float diff=fabsf(ep_delta(&k,a)-expect);
                if(!isfinite(diff))return -1.f;
                if(diff>highest)highest=diff;
            }
        }
    }
    return highest;
}
