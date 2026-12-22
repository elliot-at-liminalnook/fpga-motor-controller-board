#ifndef REVE_PARK_H
#define REVE_PARK_H
#include "common.h"
/* A measured command can leave the parked condition at any time.
   Return toward centered pulses with the normal rate bound. */
static inline int eb_park(const EPHistory *h,const EPIssue *w,int previous) {
    const ESharing parked={720,64,80,32.f};
    if(h->fault || w->valid!=1u)return 0;
    float effort=e_in(h->turn,-.006f,.006f)?h->command:0.f;
    return eb_offset(&parked,previous,w->stat,effort);
}
#endif
