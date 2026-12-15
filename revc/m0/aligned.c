// Decoder proposal only. Release of a profile happens elsewhere.
#include "../m4/biss.h"

typedef struct {unsigned pairs,offset,reverse,session;} Calibration;
typedef struct {BissWords sample; unsigned session,fresh;} PositionFrame;
typedef struct {unsigned reason,oriented,old;} Resolved;

void resolve(const PositionFrame* f,Resolved* out,const Calibration* c) {
    out->oriented=out->old=0;
    out->reason=16;
    if(c->pairs<1 || c->pairs>32 || c->offset>262143 || c->reverse>1 ||
       !f->session || c->session!=f->session || f->fresh!=1)return;
    BissResult r;
    unsigned status=biss_read(&f->sample,&r);
    out->reason=status;
    if(status)return;
    if(r.warning){out->reason=32;return;}
    out->old=r.angle;
    // Position and offset are both fractions of one turn in 18 bits.
    // Multiply the mechanical reading first. Offset is electrical.
    unsigned v=c->pairs*r.position;
    unsigned field=(c->reverse ? 0u-v:v)+c->offset;
    out->oriented=((field+2u)>>2)&65535u;
}
