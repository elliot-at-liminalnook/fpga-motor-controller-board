/* Specialize the converted sums of expanded.h for the 12-sample law.
   This is for handed-over data only. The caller must validate progress,
   ownership, sequence and memory ordering before exposing a buffer. */
#ifndef REVE_STRIP_H
#define REVE_STRIP_H
#include "expanded.h"

enum { EL_TAIL=6, EL_EARLY=7, EL_CENTER=12 };
typedef struct { uint16_t raw[3][2][25]; } ELRing;
typedef struct { unsigned part,bank,ready,active; } ELSpan;

/* Mask before indexing. Propagate malformed high bits and the explicit
   sentinel through every reduction. No signed sum exceeds 12*2^22. */
static inline unsigned el_total(const int *map,const uint16_t *data,
                                unsigned n,int *result) {
    unsigned bad=0;
    int sum=0;
#ifdef __clang__
#pragma clang loop unroll(full)
#endif
    for(unsigned i=0;i<n;i++) {
        unsigned item=data[i];
        bad|=item;
        sum+=map[item&4095u];
    }
    *result=sum;
    return bad|(sum>25*65535?4096u:0u);
}

static inline unsigned el_group(const EXTable *x,const EXTable *y,const EXTable *z,
                              const ELRing *r,unsigned bank,unsigned start,
                              unsigned n,EGTotal *output) {
    unsigned all=el_total(x->offset,&r->raw[0][bank][start],n,&output->sum[0]);
    all|=el_total(y->offset,&r->raw[1][bank][start],n,&output->sum[1]);
    all|=el_total(z->offset,&r->raw[2][bank][start],n,&output->sum[2]);
    output->rejected=all>4095u;
    return output->rejected;
}

static inline unsigned el_strip(const EXTable *x,const EXTable *y,const EXTable *z,
                             const ELRing *r,const ELSpan *s,EGTotal *output) {
    if(s->active==1 && s->bank<2 && s->ready<=25) {
        if(s->part==EL_TAIL && s->ready==25)
            return el_group(x,y,z,r,s->bank,19,6,output);
        if(s->part==EL_EARLY && s->ready>=7)
            return el_group(x,y,z,r,s->bank,0,7,output);
        if(s->part==EL_CENTER && s->ready>=19)
            return el_group(x,y,z,r,s->bank,7,12,output);
    }
    output->sum[0]=0;output->sum[1]=0;output->sum[2]=0;
    output->rejected=1;
    return 1;
}
#endif
