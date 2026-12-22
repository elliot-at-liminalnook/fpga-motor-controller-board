/* Keep 17 candidate period lists in separate protected, DMA-visible
   storage. A runtime check never approves a list after corruption.
   A write during or after the check still needs independent detection. */
#ifndef REVE_PATTERNS_H
#define REVE_PATTERNS_H
#include "pace_table.h"

typedef struct { uint32_t clocks[60]; } EMList;
typedef struct { EMList page[17]; } EMStore;
typedef struct { uint64_t generation; unsigned index,err; } EMChoice;

/* Construct each candidate offline by rounding the cumulative changes. */
static inline int em_initialize(EMStore *store) {
    if(!store)return 0;
    for(int n=-8;n<=8;n++) {
        ERTable temp;
        temp.epoch=1;
        int previous=0,rank=0;
        for(int j=0;j<20;j++) {
            if((j>=2 && j<8)||(j>=12 && j<18))rank++;
            int current=(rank*(n<0?-n:n)+6)/12;
            int extra=(n<0?-1:1)*(current-previous);
            previous=current;
            temp.counts[j*3]=8000;
            temp.counts[j*3+1]=(uint32_t)(8000+extra*16);
            temp.counts[j*3+2]=8000;
        }
        if(er_review(&temp,1,n))return 0;
        for(int k=0;k<60;k++)store->page[n+8].clocks[k]=temp.counts[k];
    }
    return 1;
}

static inline void em_choose(const EMStore *store,const ERLatch *in,ERDomain *s,EMChoice *out) {
    ERPlan p;
    out->generation=0;out->index=17;out->err=ER_STATE;
    if(!s)return;
    if(!store){out->err=s->denied|=ER_STATE;return;}
    out->err=er_follow(s,in,&p);
    if(out->err)return;
    if(p.units< -8 || p.units>8){out->err=s->denied=ER_RANGE;return;}
    unsigned index=(unsigned)(p.units+8);
    const uint32_t *v=store->page[index].clocks;
    unsigned mismatch=0;
    uint32_t mask=p.add|p.cut;
    int diff=p.units<0?-16:16;
    for(unsigned j=0;j<20;j++){
        unsigned width=(uint32_t)(8000+diff*(int)((mask>>j)&1u));
        mismatch|=(v[3*j]^8000u)|(v[3*j+1]^width)|(v[3*j+2]^8000u);
    }
    if(mismatch){out->err=s->denied=ER_LOCAL;return;}
    out->generation=in->epoch;out->index=index;
}
#endif
