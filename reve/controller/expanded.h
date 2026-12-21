/* Time-critical current sums, predecoded to signed 1/32-ADC codes.
   The expanded tables require protected, validated, immutable memory.
   A sentinel suppresses the whole group even when valid samples cancel. */
#ifndef REVE_EXPANDED_H
#define REVE_EXPANDED_H
#include "gather.h"
enum { EX_BAD=4194304 };
typedef struct { int offset[4096]; } EXTable;

static inline int ex_expand(const ECorrection *a,EXTable table[3]) {
    if(!e_map_ok(a))return 0;
    for(unsigned j=0;j<3;j++) {
        for(int k=0;k<4096;k++) {
            int v=e_correct(a,j,k-2048);
            /* e_measure rejects +65535 at the upper rail. */
            table[j].offset[k]=(v<=-65536 || v>=65535)?EX_BAD:v;
        }
    }
    return 1;
}
/* 25 * 4194304 < 2^31. Even a single bad sample with 24 maximally
   negative good readings sums above 25 * 65535. The high bits of the
   transfer are checked before returning. Do not use rejected totals. */
static inline unsigned ex_sum(const EXTable *u,const EXTable *v,const EXTable *w,
                              const EGData *x,EGTotal *result) {
    unsigned first=x->from,n=x->number;
    if(first>=25u || !n || n>25u-first || x->mapped!=1u) {
        result->rejected=1u;
        return 1u;
    }
    const EXTable *lookup[3]={u,v,w};
    unsigned bad=0u;
    for(unsigned j=0;j<3;j++) {
        int sum=0;
        const uint16_t *b=&x->x[j][first];
        const int *m=lookup[j]->offset;
        for(unsigned k=0;k<n;k++) {
            unsigned raw=b[k];
            bad|=raw;
            sum+=m[raw&4095u];
        }
        result->sum[j]=sum;
        if(sum>25*65535)bad|=4096u;
    }
    result->rejected=bad>4095u;
    return result->rejected;
}
#endif
