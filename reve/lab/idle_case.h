#ifndef REVE_IDLE_CASE_H
#define REVE_IDLE_CASE_H
#include "short_case.h"
#include "../controller/idle.h"

typedef struct {ESBody core;EIHeat thermal;} EIStep;

static inline void ei_step(const EPlan *p,const ESWord *x,EIStep *s,ESAnswer *r) {
    es_step(p,x,&s->core,r);
    if(!r->fault && r->valid) {
        int applied=ei_shift(s->thermal.offset,r->width);
        (void)applied;
    } else if(!r->fault && x->task==EP_RETIRE && s->core.h.part==0u &&
              s->core.h.sequence%20u==0u) {
        ei_slow(&s->thermal,&s->core.h,&s->core.sent);
    }
}
#endif
