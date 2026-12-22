#ifndef REVE_LAND_CHECK_H
#define REVE_LAND_CHECK_H
#include "observation.h"
#if defined(__cplusplus) && defined(__GNUC__)
// standing.h uses the C enum constant EG_GAP as the unsigned fallback.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wextra"
#endif
#include "standing.h"
#if defined(__cplusplus) && defined(__GNUC__)
#pragma GCC diagnostic pop
#endif

/* Offline veto-only experiment. Installed profile 83 uses a 12:1 M8325s
   and an 8 kg load. Its constants are not user-settable via this protocol.
   A matching result is necessary, never sufficient to authorize a pulse.
   External expiry, independent electrical veto and load support are separate. */
enum { EY_ORDER=1u,EY_GRANT=2u,EY_SENSOR=4u,EY_RANGE=8u,EY_GOAL=16u,
       EY_SHAPE=32u,EY_FAULT=64u,EY_DONE=128u };
typedef struct {
    EVStream sensor;
    EGState lease;
    int32_t position,speed,proposed,prior,shaped;
    uint32_t ticks,alarm,first,reason;
} EYCheck;
typedef struct {
    uint32_t k;
    const EGTour *grant;
    const EVFrame *sense;
    int32_t request_mA,applied_mA;
    uint32_t independent_ok;
} EYRead;

static inline unsigned ey_begin(EYCheck *s,const EGIdentity *identity,uint64_t previous,
                                unsigned boot,uint32_t sensor_binding){
    if(!s)return EY_FAULT;
    if(!identity || identity->duration!=2000u || identity->profile!=83u ||
       !sensor_binding || eg_init(&s->lease,identity,previous,boot))
        return s->reason=EY_GRANT;
    EVStream stream={identity->first-500u,sensor_binding,4u,1u,500u,495u,505u,0u,0u};
    s->sensor=stream;
    s->position=0;s->speed=0;s->proposed=0;s->prior=0;s->shaped=0;
    s->ticks=0;s->alarm=0;s->first=0;
    return s->reason=0u;
}

static inline int32_t ey_round(int64_t numer,int32_t denom){
    return (int32_t)((numer+(numer<0?-(denom/2):denom/2))/denom);
}
static inline int ey_agree(int32_t received,int32_t target,int32_t cap){
    return received>=0 && received<=cap && received>=target-2 && received<=target+2;
}

/* One call per 50 us, including periods with no new observer message.
   A separate hardware timebase must withdraw permission on missing calls. */
static inline unsigned ey_reject(EYCheck *s,const EYRead *p){
    if(!s)return EY_FAULT;
    if(s->reason)return s->reason;
    if(!p||p->independent_ok!=1u)return s->reason=EY_FAULT;
    if(s->ticks>=8000u)return s->reason=EY_DONE;
    if(p->k!=s->ticks || s->lease.id.profile!=83u || s->lease.id.duration!=2000u ||
       s->sensor.kind!=4u || s->sensor.period!=500u || s->sensor.earliest!=495u ||
       s->sensor.latest!=505u || s->alarm>1u || s->first>s->ticks/10u ||
       s->speed< -12000000 || s->speed>12000000 || s->position< -5000 ||
       s->position>65000 || s->shaped<0 || s->shaped>31500 ||
       s->prior<0 || s->prior>31500 || s->proposed<0 || s->proposed>31500)
        return s->reason=EY_ORDER;
    unsigned j=s->ticks/10u,phase=s->ticks%10u;
    if(!phase){
        EGVerdict receipt;
        EVSample reading;
        if(!p->grant || s->lease.step!=j || eg_cycle(&s->lease,p->grant,&receipt) ||
           !receipt.available)return s->reason=EY_GRANT;
        if(!p->sense || p->sense->now!=p->grant->time ||
           s->sensor.next!=j+1u || ev_watch(&s->sensor,p->grant->time) ||
           ev_take(&s->sensor,p->sense,&reading))return s->reason=EY_SENSOR;
        int32_t u=reading.value[0];
        if(u< -5000 || u>65000 || u%20 || reading.value[1] ||
           reading.value[2] || reading.value[3])return s->reason=EY_RANGE;
        // Integer micrometres per second. Nominal velocity filter retains 3/5.
        s->speed=j?ey_round(3LL*s->speed+4000LL*(u-s->position),5):0;
        s->position=u;
        if(s->speed< -12000000 || s->speed>12000000)return s->reason=EY_RANGE;
        if(!s->alarm && u>=200){s->alarm=1u;s->first=j;}
        s->prior=s->proposed;
        // µm/s² to mA via 8 kg, 140 mm radius and 0.083 N·m/A at 12:1.
        int64_t accel=9806650LL+484LL*(u-25000)+44LL*s->speed;
        int32_t want=ey_round(280*accel,249000);
        int32_t ceiling=j-s->first<400u?31500:20000;
        s->proposed=!s->alarm||want<0?0:want>ceiling?ceiling:want;
        if(!ey_agree(p->request_mA,s->proposed,ceiling))return s->reason=EY_GOAL;
    }else if(p->grant || p->sense)return s->reason=EY_ORDER;
    // Two intervals of local scheduling precede a maximum 8 A change per update.
    int32_t dest=phase<2u?s->prior:s->proposed;
    int32_t diff=dest-s->shaped;
    s->shaped+=diff>8000?8000:diff< -8000?-8000:diff;
    if(!ey_agree(p->applied_mA,s->shaped,31500))return s->reason=EY_SHAPE;
    ++s->ticks;
    return 0u;
}
#endif
