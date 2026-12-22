#ifndef REVE_PACE_TABLE_H
#define REVE_PACE_TABLE_H
#include "rhythm.h"

/* Offline timing proposal, CPU cycle counts rather than device registers.
   Do not publish across a clock loss, wrong bank, or active DMA access.
   The gateway must withdraw on ANY invalid schedule, including stale data. */
typedef struct {
    uint64_t epoch;
    uint32_t counts[60];
} ERTable;
static inline unsigned er_prepare(const ERDomain *d,const ERPlan *p,ERTable *dest) {
    if(!dest || !d || !p || d->denied || !d->session || d->next<=1u ||
        p->units< -8 || p->units>8 || d->interval!=(uint32_t)(480000+16*p->units))
        return ER_STATE;
    ERPlan test=er_pattern(p->units);
    if(p->add!=test.add || p->cut!=test.cut)return ER_RANGE;
    ERTable temp;
    temp.epoch=d->next-1u;
    for(unsigned k=0;k<60u;k++)temp.counts[k]=er_period(p,k/3u,k%3u);
    *dest=temp;
    return 0;
}

/* Recheck a full epoch against the requested signed count using a separate
   cumulative nearest-integer construction. The independent electrical
   observer must still monitor actual motion, clock and timing. */
static inline unsigned er_review(const ERTable *src,uint64_t id,int n) {
    if(!src || !id || src->epoch!=id || n< -8 || n>8)return ER_EPOCH;
    unsigned pos=0;
    int sum=0;
    for(unsigned k=0;k<60;k++){
        unsigned frame=k/3u;
        uint32_t word=src->counts[k];
        if(word!=7984u && word!=8000u && word!=8016u)return ER_RANGE;
        if(k%3u!=1u || frame<2u || frame>=18u || (frame>=8u && frame<12u)) {
            if(word!=8000u)return ER_RANGE;
        } else {
            ++pos;
            sum+=((int)word-8000)/16;
            int sign=n<0?-1:1;
            int target=(int)pos*sign*n;
            if(sign*sum!=(target+6)/12)return ER_LOCAL;
        }
    }
    return sum==n ? 0u:(unsigned)ER_LOCAL;
}
#endif
