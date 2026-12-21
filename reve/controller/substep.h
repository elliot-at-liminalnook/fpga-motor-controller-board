/* Scaled centered pulse counts. Keep the nominal frequency, dead time
   and minimum on/off time fixed. Widths here count fractions of a 168 MHz
   edge. Rise-to-fall time covers twice that distance. */
#ifndef REVE_SUBSTEP_H
#define REVE_SUBSTEP_H
#include "commutation.h"

static inline unsigned e_subpulse(unsigned scale,const EDrive *p,EHistory *s,
             EAction *a,EPair volts,float inverse,float turn,unsigned slot) {
    if(!scale || scale>16u || scale&(scale-1u) || p->half!=1400u ||
        p->guard!=112u || slot>=3u)return E_PROFILE;
    EDrive timer=*p;
    timer.half*=scale;
    timer.guard*=scale;
    return e_widths(&timer,s,a,volts,inverse,turn,slot);
}

static inline unsigned e_subpredict(unsigned scale,const ETransition *t,const ETiming *p,
      const EMotion *m,const ETracker *g,const EFrame *row,const unsigned widths[3],
      unsigned k,int out[3]) {
    /* Model 1 evaluates the transition from midpoint current. Only
       model 2 uses pulse fractions for a within-carrier ripple correction. */
    if(!scale || scale>16u || scale&(scale-1u) || t->shape>1u)return EC_OUTSIDE;
    unsigned coarse[3];
    for(int j=0;j<3;j++) {
        if(widths[j]<EC_MIN*scale || widths[j]>EC_MAX*scale)return EC_OUTSIDE;
        coarse[j]=(widths[j]+scale/2)/scale;
    }
    return e_anticipate(t,p,m,g,row,coarse,k,out);
}

static inline unsigned e_subtime(unsigned scale,const ETiming *p,EError *s,
                unsigned width,int direction,unsigned *out,unsigned *clipped) {
    if(!scale || scale>16u || scale&(scale-1u) || !e_accept_timing(p) ||
       p->sense || (p->strategy!=EC_NONE && p->strategy!=EC_PREDICT) ||
       s->loss< -EC_NUDGE || s->loss>EC_NUDGE || direction< -1 || direction>1)return EC_OUTSIDE;
    int step=EC_STEP/(int)scale,min_count=EC_MIN*(int)scale,max_count=EC_MAX*(int)scale;
    if(width<(unsigned)min_count || width>(unsigned)max_count ||
       s->carry < -(step/2) || s->carry>step/2)return EC_OUTSIDE;
    int area=(int)width*step+(p->strategy==EC_NONE?0:s->loss)+s->carry;
    int n=(area+step/2)/step;
    *clipped=(unsigned)(n<min_count || n>max_count);
    s->carry=*clipped?0:area-step*n;
    *out=(unsigned)(n<min_count?min_count:(n>max_count?max_count:n));
    return 0;
}
#endif
