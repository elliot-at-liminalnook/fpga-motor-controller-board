/* Optional calibrated 12-bit path. Output counts are in 1/32 code.
   Commission only in a validation fixture. No scale or identity check is
   implied by conversion. Validate the complete table before using it.
   Runtime raw limits remain active independently of this table. */
#ifndef REVE_LINEARIZE_H
#define REVE_LINEARIZE_H
#include "observe.h"

typedef struct { short delta[3][4096]; } ECorrection;

static inline int e_correct(const ECorrection *table,unsigned k,int raw) {
    if(k>=3 || raw< -2045 || raw>2045) return 65536;
    int delta=table->delta[k][raw+2048];
    if(delta== -32768) return 65536;
    return raw*32+delta;
}
static inline int e_map_ok(const ECorrection *table) {
    for(unsigned k=0;k<3;++k) {
        int prev=0;
        for(int raw=-2048;raw<2048;++raw) {
            int d=table->delta[k][raw+2048];
            if(raw< -2045 || raw>2045) {
                if(d!= -32768)return 0;
                continue;
            }
            int diff=d-prev;
            if(d< -5120 || d>5120 || (raw!=-2045 && (diff< -16 || diff>16)))return 0;
            if(!raw && (d< -1024 || d>1024))return 0;
            prev=d;
        }
    }
    return 1;
}
static inline void e_read_codes(EIntegral *a,const ECalibration *cal,
                                const ECorrection *table,const unsigned sample[3]) {
    int scaled[3];
    for(unsigned i=0;i<3;++i)
        scaled[i]=sample[i]>4095u ? 65536:e_correct(table,i,(int)sample[i]-2048);
    e_measure(a,cal,scaled);
}
#endif
