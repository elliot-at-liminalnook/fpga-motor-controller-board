/* Same byte layout and rejection semantics as strip.h. The caller owns
   the transfer progress checks, coherent data and verified tables. */
#ifndef REVE_PANEL_H
#define REVE_PANEL_H
#include "strip.h"

/* Small compiler boundaries reduce live register pressure on this target.
   They emit no fence and provide NO data coherence or freshness guarantee. */
#define EV_INLINE static inline __attribute__((always_inline))
EV_INLINE unsigned ev_line(const int *m,const uint16_t *src,unsigned n,int *result) {
    unsigned flags=0;
    int sum=0;
#ifdef __clang__
#pragma clang loop unroll(full)
#endif
    for(unsigned j=0;j<n;j++) {
        unsigned value=src[j];
        flags|=value;
        sum+=m[value&4095u];
        if(j%2u)__asm__("" : "+r"(flags),"+r"(sum) :: "memory");
    }
    *result=sum;
    return flags|(sum>25*65535?4096u:0u);
}

EV_INLINE unsigned ev_sum(const EXTable *x,const EXTable *y,const EXTable *z,
                           const ELRing *r,unsigned k,unsigned a,unsigned n,EGTotal *out) {
    unsigned bad=ev_line(x->offset,&r->raw[0][k][a],n,&out->sum[0]);
    bad|=ev_line(y->offset,&r->raw[1][k][a],n,&out->sum[1]);
    bad|=ev_line(z->offset,&r->raw[2][k][a],n,&out->sum[2]);
    return out->rejected=(bad>4095u);
}
#undef EV_INLINE

static inline unsigned ev_panel(const EXTable *x,const EXTable *y,const EXTable *z,
                          const ELRing *r,const ELSpan *s,EGTotal *out) {
    if(s->active==1 && s->bank<2 && s->ready<=25){
        if(s->part==EL_TAIL && s->ready==25)return ev_sum(x,y,z,r,s->bank,19,6,out);
        if(s->part==EL_EARLY && s->ready>=7)return ev_sum(x,y,z,r,s->bank,0,7,out);
        if(s->part==EL_CENTER && s->ready>=19)return ev_sum(x,y,z,r,s->bank,7,12,out);
    }
    out->sum[0]=0;out->sum[1]=0;out->sum[2]=0;
    return out->rejected=1;
}
#endif
