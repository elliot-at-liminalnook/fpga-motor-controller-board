#include "effect.h"

void effect_trace(const struct Scale *c,int frames,int count,
                  const struct Word *readings,int claim,int wait,int *out,long long *result) {
    struct Agreement t;
    effect_start(&t,c);
    int k=0;
    for(int j=0;j<frames;j++) {
        const struct Word *b=0;
        if(k<count && readings[k].frame==j)b=&readings[k++];
        effect_update(&t,c,j,b,claim==j,wait);
        if(b)result[k-1]=t.last;
    }
    if(!t.cause && k<count && readings[k].frame<frames)effect_fail(&t,frames,EFFECT_TIME);
    out[0]=t.trip;out[1]=t.cause;out[2]=t.report;out[3]=t.effect;out[4]=t.samples;
}
