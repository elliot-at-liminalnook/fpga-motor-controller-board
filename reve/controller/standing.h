#pragma once
#include <stdint.h>
/* V3, mode 5. Single-writer guard for a previously approved local behavior.
   The caller supplies the last independent boot watermark and the result
   of manual startup. No diagnostic message can grant an extension.
   Times in microseconds. Session installation never changes in operation. */

enum { EG_BIND=1u,EG_SOURCE=2u,EG_CLOCK=4u,EG_END=8u,EG_FIRST=16u,
       EG_PACKET=32u,EG_LATE=64u,EG_REPLAY=128u,EG_GAP=256u,EG_TERMINAL=512u };
enum { EG_WINDOW=945u,EG_LIMIT_US=32000u,EG_FRAME=48u };
typedef struct {
    uint64_t session,first;
    uint32_t axis,profile,duration;
} EGIdentity;
typedef struct {
    EGIdentity id;
    uint64_t previous,clock,last,local;
    uint32_t step,applied,refused,fault;
} EGState;
typedef struct {
    uint64_t time,local;
    uint32_t qualified,received,status,length;
    uint64_t finished;
    uint8_t data[EG_FRAME];
} EGTour;
typedef struct {
    uint32_t available,accepted,error,reason,epoch,remaining;
} EGVerdict;

static inline uint64_t eg_load(const uint8_t *p,unsigned n) {
    uint64_t x=0;
    for(unsigned k=0;k<n;k++)x|=((uint64_t)p[k])<<(8*k);
    return x;
}
static inline uint32_t eg_crc(const uint8_t *p) {
    uint32_t y=UINT32_MAX;
    for(unsigned k=0;k<44u;k++){
        y^=p[k];
        for(unsigned j=0;j<8u;j++)y=(y>>1)^((0u-(y&1u))&0xedb88320u);
    }
    return ~y;
}

static inline int eg_bound(const EGIdentity *id) {
    return id && id->axis && id->axis<=254u && id->profile && id->profile<=254u &&
           id->first>=1000u && id->first<=UINT64_MAX-EG_LIMIT_US &&
           id->first%1000u==0u && id->session &&
           (id->duration==2000u || id->duration==12000u || id->duration==32000u);
}

/* This routine belongs to the separately interlocked offline startup path.
   Reinitializing an existing live application is outside the API. */
static inline unsigned eg_init(EGState *s,const EGIdentity *p,uint64_t watermark,
                               unsigned startup) {
    if(!s)return EG_BIND;
    EGState empty={{0,0,0,0,0},0,0,0,0,0,0,0,0};
    *s=empty;
    if(!eg_bound(p) || p->session<=watermark || startup!=1u)return s->fault=EG_BIND;
    s->id=*p;
    return 0;
}

static inline unsigned eg_message(const EGState *s,const EGTour *t) {
    if(t->status || t->length!=EG_FRAME || t->received!=1u)return EG_PACKET;
    if((s->step&1u) || t->finished<t->time-1000u ||
       t->finished>t->time-(1000u-EG_WINDOW))return EG_LATE;
    const uint8_t *p=t->data;
    if(eg_crc(p)!=eg_load(p+44,4))return EG_PACKET;
    if(p[0]!=0x31 || p[1]!=s->id.axis || p[2]!=5 || p[3]!=s->id.profile ||
       eg_load(p+4,8)!=s->id.session)return EG_BIND;
    if(eg_load(p+12,4)!=s->step/2u+1u || eg_load(p+16,8)!=t->time)return EG_REPLAY;
    /* No position, velocity, feedforward, stiffness or damping override. */
    for(unsigned i=24;i<44;i++)if(p[i])return EG_PACKET;
    return 0;
}

static inline unsigned eg_cycle(EGState *s,const EGTour *t,EGVerdict *out) {
    if(!out){
        if(s)s->fault|=EG_BIND;
        return EG_BIND;
    }
    EGVerdict empty={0,0,0,0,0,0};
    *out=empty;
    if(!s)return out->reason=EG_BIND;
    if(s->fault)return out->reason=s->fault;
    if(!t || !eg_bound(&s->id))return out->reason=s->fault=EG_BIND;
    uint64_t now=t->time;
    if(t->qualified!=1u)s->fault|=EG_SOURCE;
    if(now>UINT64_MAX-EG_LIMIT_US || t->local>UINT64_MAX-EG_LIMIT_US ||
       s->step==UINT32_MAX)s->fault|=EG_TERMINAL;
    if(!s->step){
        if(now!=s->id.first)s->fault|=EG_CLOCK;
    } else {
        if(now<=s->previous || now-s->previous!=500u || t->local<=s->clock ||
           t->local-s->clock<499u || t->local-s->clock>501u)s->fault|=EG_CLOCK;
        if(!s->applied || now<s->last || t->local<s->local ||
           now-s->last>=s->id.duration || t->local-s->local>=s->id.duration)
            s->fault|=EG_END;
    }
    /* Expiry wins even if a new packet is ready at this boundary. */
    if(s->fault)return out->reason=s->fault;
    unsigned issue=t->received?eg_message(s,t):EG_GAP;
    if(!issue) {
        s->last=now;s->local=t->local;
        s->applied=s->step/2u+1u;
        out->accepted=1u;
    } else {
        out->error=issue;
        if(t->received && s->refused!=UINT32_MAX)s->refused++;
        if(!s->applied)return out->reason=s->fault=EG_FIRST;
    }
    s->previous=now;s->clock=t->local;s->step++;
    uint32_t robot=(uint32_t)(now-s->last);
    uint32_t device=(uint32_t)(t->local-s->local);
    out->epoch=s->applied;
    out->remaining=s->id.duration-(robot>device?robot:device);
    /* An independent timer must cut the authority even between ticks.
       Do not ask for a partial half millisecond. */
    if(out->remaining<500u)return out->reason=s->fault=EG_END;
    out->available=1u;
    return 0;
}
