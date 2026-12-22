#ifndef REVE_STAMP_H
#define REVE_STAMP_H
#include "standing.h"

/* A snapshot carries a DATE for actual current acquisition. Never fill
   the output measurement with a current-derived torque estimate.
   Other channels need their own capture time or an invalid indicator. */
enum { EW_NONE=0,EW_OUTPUT_uNm=1,EW_NORMAL_uN=2,EW_SHEAR_uN=3,
       EW_ACTIVE=4,EW_CUT=8,EW_HOLD=16,EW_RETURN=32 };
typedef struct {
    uint64_t session,aperture_ns;
    uint32_t epoch,applied;
    int32_t current_mA,observation;
    uint16_t supply_mV,shaft,age_us,bound_ns;
    uint8_t axis,profile,flags;
} EWState;

static inline void ew_store(uint8_t *dest,unsigned n,uint64_t value) {
    for(unsigned j=0;j<n;j++){dest[j]=(uint8_t)value;value>>=8;}
}

static inline int ew_valid(const EWState *r) {
    if(!r || !r->session || !r->aperture_ns || !r->axis || r->axis>254 ||
       !r->profile || r->profile>254 || !r->epoch || r->applied>r->epoch ||
       r->flags>63 || (r->flags&EW_ACTIVE && (r->flags&EW_CUT || !r->applied)) ||
       (r->flags&EW_HOLD && !(r->flags&EW_ACTIVE)) ||
       !r->bound_ns || r->shaft>=16384)return 0;
    return r->flags&3u ? r->age_us!=65535u : !r->observation && r->age_us==65535u;
}

static inline unsigned ew_encode(uint8_t *p,unsigned n,const EWState *r) {
    if(!p || n!=48 || !ew_valid(r))return 0;
    p[0]=0x32;p[1]=r->axis;p[2]=r->flags;p[3]=r->profile;
    ew_store(p+4,8,r->session);
    ew_store(p+12,4,r->epoch);
    ew_store(p+16,8,r->aperture_ns);
    ew_store(p+24,4,(uint32_t)r->current_mA);
    ew_store(p+28,2,r->supply_mV);
    ew_store(p+30,2,r->shaft);
    ew_store(p+32,4,(uint32_t)r->observation);
    ew_store(p+36,4,r->applied);
    ew_store(p+40,2,r->age_us);
    ew_store(p+42,2,r->bound_ns);
    ew_store(p+44,4,eg_crc(p));
    return 1;
}
#endif
