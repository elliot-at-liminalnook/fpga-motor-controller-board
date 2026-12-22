#pragma once
/* Independent motion evidence, sampled once per switching period. No
   knowledge of true angle, motor constants, future packets or commanded speed.
   A separate freshness watchdog remains mandatory for both input sources. */
#include <stdint.h>

typedef struct {
    uint16_t origin,code,count,index;
    uint16_t delay[32];
} EMotionHistory;
typedef struct {
    uint16_t band;     /* primary counts expressed in 1/65536 mechanical turn */
    uint16_t steps;    /* optical counter increments */
    uint16_t wait;     /* 0 to 31 carrier periods */
} EMotionRule;

static inline unsigned em_gap(uint16_t current,uint16_t reference) {
    uint16_t step=(uint16_t)(current-reference);
    return step<32768u ? step : 65536u-step;
}
static inline unsigned em_wrong(EMotionHistory *s,const EMotionRule *r,
                                uint16_t magnetic,uint16_t optical) {
    if(!s || !r || r->band>128u || !r->steps || r->steps>64u ||
       r->wait>31u || s->index>31u || s->count>32u)return 1u;
    s->delay[s->index]=optical;
    if(s->count==0u || em_gap(magnetic,s->code)>r->band) {
        s->origin=optical;
        s->code=magnetic;
        s->count=1u;
    } else if(s->count<32u)s->count++;
    uint16_t delayed=s->delay[(s->index+32u-r->wait)&31u];
    s->index=(uint16_t)((s->index+1u)&31u);
    return s->count>r->wait && em_gap(delayed,s->origin)>=r->steps;
}
