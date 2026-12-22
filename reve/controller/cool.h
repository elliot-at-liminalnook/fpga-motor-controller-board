#ifndef REVE_COOL_H
#define REVE_COOL_H
#include <stdint.h>

/* Heavy research profile, 500 ms validity. No entitlement to energize.
   The application has to qualify its separate ordinary-effort limits.
   A '1' result declines this burst. A '0' invalidates the profile. */
enum { EC_WITHDRAW=0,EC_LOWER=1,EC_ROOM=2 };
typedef struct {uint32_t epoch;unsigned ready,withdrawn;} ECState;

static inline unsigned ec_room(ECState *s,uint32_t epoch,unsigned valid,unsigned age_ms,
      unsigned qualified,unsigned gear,unsigned shared,float measured,float *peak) {
    *peak=0.f;
    if(s->withdrawn || (s->ready && s->epoch+1u!=epoch) ||
        valid!=1u || age_ms>100u || qualified!=1u || (gear!=8u && gear!=12u) ||
        shared>1u || !(measured>=-40.f && measured<125.f)) {
        s->withdrawn=1u;return EC_WITHDRAW;
    }
    s->epoch=epoch;s->ready=1u;
    float watts=gear==8u?(shared?79.f:34.f):(shared?49.f:19.f);
    /* Upper slope without cooling. Positive overestimate while hot.
       The installed capacity, contact, calibration, ambient and lag
       assumptions must hold over the complete horizon. */
    float rate=watts/(shared?40.f:10.f);
    float boundary=measured+1.f+rate*(.70001f+.001f*(float)age_ms);
    float steady=gear==8u?1.8f:1.f;
    float high=gear==8u?6.4f:3.1f;
    /* 1.5103 K/W chip to board, assumed 5 K/W local spreading.
       Carry 0.2 K for intrinsic within-pulse timing, plus 0.01 K
       for the previous tail and roundoff at the decision. */
    *peak=boundary+6.5103f*high+.21f;
    if(boundary+6.5103f*steady+.21f>125.f){
        s->withdrawn=1u;return EC_WITHDRAW;
    }
    return *peak<=125.f?EC_ROOM:EC_LOWER;
}
#endif
