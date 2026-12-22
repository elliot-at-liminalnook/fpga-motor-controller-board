#ifndef REVE_TIME_EVIDENCE_H
#define REVE_TIME_EVIDENCE_H
#include <stdint.h>

/* Times in ns. One local free-running oscillator against the master.
   round = local_receive - master_send; back = local_send - master_receive.
   Store the interval at local send. The caller must validate identity,
   sequence, real age and every physical bound by independent means. */
enum { EW_INPUT=1, EW_EMPTY=2, EW_UNKNOWN=4, EW_WRONG=8 };
typedef struct {
    uint32_t sequence,prior,future,turn,stamps,paths,rate,down_min,up_min;
    int32_t round,back,proposed;
} EWObservations;
typedef struct {
    uint32_t sequence;
    int32_t low,high;
} EWHistory;
typedef struct {
    int32_t center;
    uint32_t radius,quality;
} EWInterval;

static inline int ew_drift(uint32_t dt,uint32_t ppm) {
    return (int)(((uint64_t)dt*ppm+999999u)/1000000u);
}
static inline uint32_t ew_bound(EWHistory *history,const EWObservations *r,EWInterval *step) {
    if(!step)return EW_INPUT;
    step->quality=0;step->radius=UINT32_MAX;step->center=0;
    if(!r || !r->sequence || r->sequence==UINT32_MAX ||
       r->prior>2000000u || r->future>2000000u || r->turn>1000000u ||
       r->stamps>500u || r->paths>1000u || r->rate>500u ||
       r->down_min>500000u || r->up_min>500000u ||
       r->round< -100000000 || r->round>100000000 ||
       r->back< -100000000 || r->back>100000000 ||
       r->proposed< -100000000 || r->proposed>100000000)
        return EW_INPUT;
    int low=r->back+(int)r->up_min-(int)r->stamps;
    int high=r->round-(int)r->down_min+(int)r->stamps+ew_drift(r->turn,r->rate);
    if(history && history->sequence){
        if(history->sequence+1u!=r->sequence || !r->prior ||
           history->low>history->high ||
           history->low< -101000000 || history->high>101000000)return EW_INPUT;
        int drift=ew_drift(r->prior,r->rate);
        if(low<history->low-drift)low=history->low-drift;
        if(high>history->high+drift)high=history->high+drift;
    }
    if(low>high)return EW_EMPTY;
    if(history) {
        history->sequence=r->sequence;
        history->low=low;history->high=high;
    }
    int center=low+(high-low)/2;
    int cost=ew_drift(r->future,r->rate)+(int)r->paths;
    int a=r->proposed-low;
    int b=high-r->proposed;
    step->center=center;
    step->radius=(unsigned)(high-center+cost);
    step->quality=(unsigned)((a>b?a:b)+cost);
    if(step->radius>1200u)return EW_UNKNOWN;
    return step->quality<=1200u ? 0u:(uint32_t)EW_WRONG;
}
#endif
