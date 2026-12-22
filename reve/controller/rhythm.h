#ifndef REVE_RHYTHM_H
#define REVE_RHYTHM_H
#include <stdint.h>

/* One independent hardware epoch capture per millisecond. The edge is
   scheduled 100 us BEFORE the application, so no future sample is needed.
   Inputs are snapshots in 480 MHz timer counts, modulo 2^32. Separate
   hardware must veto missing clock, stalled writer, loss of power or stop.
   None of these outputs can arm a drive or extend a command. */
enum { ER_PHASE=1u, ER_LOCAL=2u, ER_MARKER=4u, ER_QUALITY=8u,
       ER_EPOCH=16u, ER_SESSION=32u, ER_RANGE=64u, ER_STATE=128u };
typedef struct {
    uint64_t session,next;
    uint32_t last,marker,interval,denied;
} ERDomain;
typedef struct {
    uint64_t session,epoch;
    uint32_t status,bound_ns,edge,start;
} ERLatch;
typedef struct {
    int32_t units;
    uint32_t add,cut;
} ERPlan;

static inline unsigned er_origin(ERDomain *d,uint64_t session,uint64_t first) {
    /* Offline only after a new startup. Identity persistence is external. */
    if(!d)return ER_STATE;
    ERDomain blank={session,first,0,0,0,0};
    *d=blank;
    if(!session || !first || first==UINT64_MAX)d->denied=ER_SESSION;
    return d->denied;
}

/* Twelve eligible triplets, leaving both half-millisecond boundaries
   untouched. Maximum eight changes of one ADC clock per millisecond. */
static inline ERPlan er_pattern(int units) {
    ERPlan p={units,0,0};
    if(units>8 || units< -8)return p; /* invalid, never feed the timer */
    unsigned value=(unsigned)(units<0?-units:units);
    unsigned mask=0,carry=6u;
    for(unsigned j=2;j<18;j++) {
        if(j>=8u && j<12u)continue;
        carry+=value;
        if(carry>=12u){mask|=1u<<j;carry-=12u;}
    }
    if(units<0)p.cut=mask;
    else p.add=mask;
    return p;
}
static inline unsigned er_period(const ERPlan *p,unsigned frame,unsigned slot) {
    if(!p || frame>=20u || slot>=3u || p->units< -8 || p->units>8)return 0;
    if(slot!=1u)return 8000u;
    uint32_t bit=1u<<frame;
    return 8000u+16u*(unsigned)!!(p->add&bit)-16u*(unsigned)!!(p->cut&bit);
}
static inline unsigned er_window(uint32_t delta,uint32_t half) {
    return delta+half<=2u*half;
}
static inline unsigned er_follow(ERDomain *d,const ERLatch *x,ERPlan *out) {
    if(out){ERPlan blank={0,0,0};*out=blank;}
    if(!d)return ER_STATE;
    if(d->denied)return d->denied;
    if(!x || !out || !d->session || !d->next)return d->denied=ER_STATE;
    if(x->session!=d->session)d->denied|=ER_SESSION;
    if(x->epoch!=d->next || d->next==UINT64_MAX)d->denied|=ER_EPOCH;
    /* Status: identity of timing source, link qualification, capture present.
       Stamped uncertainty is an external contract, not inferable locally. */
    if(x->status!=7u || x->bound_ns>1200u)d->denied|=ER_QUALITY;
    if(d->interval) {
        if(x->start-d->last!=d->interval || !er_window(d->interval-480000u,128u)
                  || d->interval%16u)d->denied|=ER_LOCAL;
        if(!er_window(x->edge-d->marker-480000u,1440u))d->denied|=ER_MARKER;
    }
    uint32_t err=x->edge+48000u-x->start;
    if(!er_window(err,1440u))d->denied|=ER_PHASE;
    if(d->denied)return d->denied;
    int32_t diff=(int32_t)(err+1440u)-1440;
    int32_t mag=((diff<0?-diff:diff)+8)/16;
    if(mag>8)mag=8;
    *out=er_pattern(diff<0?-mag:mag);
    d->interval=(uint32_t)(480000+16*out->units);
    d->marker=x->edge;
    d->last=x->start;
    d->next++;
    return 0;
}
#endif
