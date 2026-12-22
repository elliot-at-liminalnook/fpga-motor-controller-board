#ifndef REVE_COMMON_H
#define REVE_COMMON_H
#include "prepared.h"

/* Research shift for a floating star, 480 MHz controller clock.
   Compute the next offset after sending this pulse. */
typedef struct {int range,weight,change;float threshold;} ESharing;

static inline int eb_setting(const ESharing *rule) {
    return EP_CODES==4000 && rule->range>=0 && rule->range<=800 &&
        rule->weight>=0 && rule->weight<=200 && rule->change>=1 && rule->change<=1600 &&
        e_in(rule->threshold,30.f,60.f);
}

static inline int eb_offset(const ESharing *rule,int previous,EPair stat,float demand) {
    if(!eb_setting(rule)||!e_in(demand,-60.f,60.f)||previous < -800 || previous>800 ||
       !e_in(stat.x,-200.f,200.f)||!e_in(stat.y,-200.f,200.f))return 0;
    float amps[3];
    e_phases(stat,amps);
    // hi+lo has the sign of the larger loaded polarity.
    float hi=amps[0],lo=hi;
    for(int j=1;j<3;++j){
        hi=amps[j]>hi?amps[j]:hi;
        lo=amps[j]<lo?amps[j]:lo;
    }
    int limit=rule->range;
    int next=(int)(-(hi+lo)*(float)rule->weight);
    if(demand<rule->threshold && demand>-rule->threshold)next=0;
    next=next>limit?limit:(next< -limit?-limit:next);
    int count=rule->change;
    return next>previous+count?previous+count:(next<previous-count?previous-count:next);
}

static inline unsigned eb_apply(int offset,unsigned valid,unsigned w[3]) {
    if(valid!=1 || offset < -800 || offset>800 || EP_CODES!=4000)return 0;
    int lo=offset,hi=offset;
    // Intersect the three admissible intervals with the proposed shift.
    for(int j=0;j<3;++j) {
        if(w[j]<EP_GUARD || w[j]>EP_CODES-EP_GUARD)return 0;
        int left=EP_GUARD-(int)w[j],right=(EP_CODES-EP_GUARD)-(int)w[j];
        if(lo<left)lo=left;
        if(hi>right)hi=right;
    }
    int shift=offset>0?hi:lo;
    for(int j=0;j<3;++j)w[j]=(unsigned)((int)w[j]+shift);
    return 1;
}
#endif
