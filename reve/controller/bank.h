/* Acquisition concept. Only consume a bank after three observed writer
   positions. Position 0..49 means committed halfwords modulo two banks.
   It requires separately bounded timing, stop, transfer integrity and a
   barrier on a noncached region. DMA NDTR alone is not this guarantee.
   The 25 halfwords run from sample 19 through 18 of the next pulse. */
#ifndef REVE_BANK_H
#define REVE_BANK_H
#include "panel.h"
#include "report.h"

typedef struct {
    ETSource slot[2];
} EVBanks;
typedef struct {
    unsigned part,index,expected,ok;
    unsigned seen[3];
} EVReady;

/* The expected pulse number starts at zero in this replay. 64-bit
   session and sample numbering belong in the outer command guard. */
static inline unsigned ev_consume(const EXTable *x,const EXTable *y,const EXTable *z,
                                 const EVBanks *r,const EVReady *s,EGTotal *out){
    unsigned k=s->expected&1u;
    const ETLine *row=r->slot[k].raw;
    unsigned lo=50,hi=0;
    if(s->part==EL_TAIL){lo=6;hi=22;}
    if(s->part==EL_EARLY){lo=13;hi=26;}
    if(s->part==EL_CENTER){lo=25;hi=31;}
    unsigned error=s->ok!=1u || s->expected!=s->index;
    for(unsigned t=0;t<3;t++){
        unsigned local=s->seen[t];
        unsigned count=k ? (local<25?local+25:local-25) :local;
        error|=local>=50 || count<lo || count>hi;
    }
    if(error){
        out->sum[0]=0;out->sum[1]=0;out->sum[2]=0;
        return out->rejected=1;
    }
    /* The row now belongs to both the controller and et_send. No copy
       into a distinct telemetry buffer. prefix can use row.v[1..13]. */
#define EV_BLOCK(a,n) do { \
    unsigned bad=ev_line(x->offset,&row[0].v[a],n,&out->sum[0]); \
    bad|=ev_line(y->offset,&row[1].v[a],n,&out->sum[1]); \
    bad|=ev_line(z->offset,&row[2].v[a],n,&out->sum[2]); \
    return out->rejected=(bad>4095u); \
} while(0)
    if(s->part==EL_TAIL)EV_BLOCK(1,6);
    if(s->part==EL_EARLY)EV_BLOCK(7,7);
    EV_BLOCK(14,12);
#undef EV_BLOCK
}
#endif
