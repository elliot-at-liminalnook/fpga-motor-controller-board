/* Add a bounded range of ADC transfers. Every channel uses its own
   16-bit ring. DMA readiness and timeliness have to be checked separately.
   A final negative sign bit means at least one invalid or clipped reading. */
#ifndef REVE_GATHER_H
#define REVE_GATHER_H
#include "linearize.h"
#include <stdint.h>

typedef struct {
    uint16_t x[3][25];
    unsigned from,number,mapped;
} EGData;
typedef struct {
    int sum[3];   /* signed codes or 1/32 codes */
    unsigned rejected;
} EGTotal;

static inline unsigned eg_segment(const ECorrection *cal,const EGData *x,
                                  unsigned a,unsigned n,EGTotal *total) {
    unsigned bad=0;
    if(x->mapped) {
        for(unsigned j=0;j<3;j++) {
            int sum=0;
            for(unsigned t=a;t<a+n;t++) {
                unsigned raw=x->x[j][t];
                int delta=cal->delta[j][raw&4095u];
                /* Invalid and rail entries must not create a valid sum.
                   Full table checked separately before activation. */
                int value=(int)(raw*32)-65536+delta;
                bad|=(unsigned)(delta+32767);
                bad|=(unsigned)(4095u-raw);
                bad|=(unsigned)(value+65535)|(unsigned)(65534-value);
                sum+=value;
            }
            total->sum[j]=sum;
        }
    } else {
        for(unsigned j=0;j<3;j++) {
            unsigned sum=0;
            for(unsigned t=a;t<a+n;t++) {
                unsigned u=x->x[j][t];
                sum+=u;
                bad|=(u-1u)|(4094u-u);
            }
            total->sum[j]=(int)sum-(int)(n*2048u);
        }
    }
    total->rejected=bad>>31;
    return total->rejected;
}

static inline unsigned eg_add(const ECorrection *cal,const EGData *x,EGTotal *total) {
    if(x->from>=25u || x->number==0 || x->number>25u-x->from || x->mapped>1u) {
        total->rejected=1;
        return 1;
    }
    return eg_segment(cal,x,x->from,x->number,total);
}
#endif
