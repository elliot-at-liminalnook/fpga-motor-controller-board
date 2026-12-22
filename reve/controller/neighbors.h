#pragma once
#include "plausible.h"
/* One absolute position update every third optical sample. count=0 on
   reset. The owner of this function independently enforces sample order. */
typedef struct {
    EMotionHistory idle;
    uint16_t base,other,last,reference;
    unsigned changes,age;
} ENeighbors;

/* The original 31-tick optical history is also sufficient for the 18-tick lookback. */
static inline unsigned en_observe(ENeighbors *s,unsigned bits,uint16_t absolute,
                                  uint16_t optical) {
    const EMotionRule idle={4u,2u,31u};
    if(!s || (bits!=12u && bits!=14u))return 4u;
    unsigned pitch=1u<<(16u-bits);
    if((absolute&(pitch-1u)) || s->idle.index>31u || s->idle.count>32u)return 4u;
    unsigned cold=s->idle.count==0;
    unsigned reason=em_wrong(&s->idle,&idle,absolute,optical);
    if(cold || (absolute!=s->base && (s->changes ? absolute!=s->other :
                                   em_gap(absolute,s->base)!=pitch))) {
        s->base=absolute;
        s->other=absolute;
        s->reference=optical;
        s->changes=0;
        s->age=0;
    } else if(absolute!=s->last) {
        if(!s->changes)s->other=absolute;
        if(s->changes<4u)s->changes++;
    }
    s->last=absolute;
    if(s->age<20u)s->age++;
    if(s->age>18u && s->changes>=4u) {
        uint16_t previous=s->idle.delay[(s->idle.index+32u-1u-18u)&31u];
        if(em_gap(previous,s->reference)>=3u)reason|=2u;
    }
    return reason;
}
