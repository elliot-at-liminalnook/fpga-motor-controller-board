#ifndef REVE_IDLE_H
#define REVE_IDLE_H
#include "common.h"

typedef struct {unsigned last,seen;int offset;} EIHeat;

/* One slow suggestion per millisecond. A failed motion indication must
   not turn a torque command on. Width limits remain local to each issue. */
static inline void ei_slow(EIHeat *m,const EPHistory *s,const EPIssue *w) {
    const ESharing setting={720,64,1600,32.f};
    unsigned code=s->control.shaft.input.last.turn;
    unsigned step=(code-m->last)&65535u;
    unsigned known=m->seen;
    if(step>32768u)step=65536u-step;
    m->last=code;
    m->seen=known>=1u && step<=32u?(known>=2u?3u:2u):1u;
    m->offset=m->seen>=3u && !s->fault && w->valid==1u?
        eb_offset(&setting,0,w->stat,s->command):0;
}

/* All or none. Input widths must already have passed ep_issue. */
static inline int ei_shift(int delta,unsigned v[3]) {
    if((unsigned)delta+720u>1440u)return 0;
    unsigned a=v[0]+(unsigned)delta;
    unsigned b=v[1]+(unsigned)delta;
    unsigned c=v[2]+(unsigned)delta;
    if(a-EP_GUARD>EP_CODES-2*EP_GUARD ||
       b-EP_GUARD>EP_CODES-2*EP_GUARD ||
       c-EP_GUARD>EP_CODES-2*EP_GUARD)return 0;
    v[0]=a;v[1]=b;v[2]=c;
    return delta;
}
#endif
