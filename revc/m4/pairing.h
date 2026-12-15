// Timed, read-only snapshots of two hypothetical DMA streams. Timestamps
// and positions occupy independent circular buffers. The writer must not
// overwrite any available slot, and register snapshots must be coherent.
// This is an experiment with data contracts, not peripheral setup code.
#pragma once
#include "edges.h"

#define RING_SIZE 64u
#define RING_MASK (RING_SIZE-1u)
#define FUTURE 400u
#define BRACKET 48u
#define SKEW 8u
#define MID_AGE 3625u

typedef struct {
    unsigned stamps[RING_SIZE];
    unsigned counts[RING_SIZE];
    unsigned stamp_head,count_head,now,early,late,snapshot,good;
} CapturePacket;
typedef struct {
    unsigned at;
    EdgeHistory tracker;
} Reader;
typedef struct {
    Estimate velocity;
    unsigned angle,records,ambiguous,check;
} Decoded;

enum Check {
    SIGNAL=1u, POSITION=2u, GAP=4u, PAIR=8u, DELAY=16u, ORDER=32u,
    LOST=64u, SIDE=128u, SIZE=256u
};

static inline unsigned snapshot(const Reader* p,const CapturePacket* x,FrameEdges* f,Decoded* out) {
    unsigned checked=x->snapshot;
    if(x->good!=1 || x->stamp_head>=RING_SIZE || x->count_head>=RING_SIZE ||
       p->at>=RING_SIZE || checked>4095u)return SIGNAL;
    const unsigned early=x->early-x->now;
    const unsigned late=x->late-x->now;
    // Leave a guard interval after the frame cut. Both sides of the
    // independent counter read are bounded with the free-running clock.
    if(early<SKEW || late>128u || late-early>BRACKET)return DELAY;
    const unsigned stamps=(x->stamp_head-p->at)&RING_MASK;
    const unsigned counts=(x->count_head-p->at)&RING_MASK;
    if(stamps>EDGE_CAPACITY+2u || counts>EDGE_CAPACITY+2u)return SIZE;
    if(stamps+1u<counts || counts+1u<stamps)return GAP;
    unsigned n=stamps<counts ? stamps:counts;
    unsigned current=p->tracker.last_count;
    unsigned at_read=current;
    unsigned alt=current;
    unsigned previous=0,prior=current;
    unsigned base=x->now-EDGE_TICKS;
    f->used=0;
    out->angle=current;
    // Retain edges later than now in the ring. Their values are available
    // for the independent consistency test but do not enter this window.
    for(unsigned i=0;i<n;++i) {
        unsigned j=(p->at+i)&RING_MASK;
        unsigned stamp=x->stamps[j];
        unsigned pos=x->counts[j];
        unsigned t=stamp-base;
        if(!t || t>EDGE_TICKS+FUTURE || t<=previous)return ORDER;
        unsigned step=(pos-prior)&4095u;
        if(pos>4095u || (step!=1u && step!=4095u))return POSITION;
        prior=pos;
        previous=t;
        if(t<=EDGE_TICKS) {
            if(i>=EDGE_CAPACITY)return SIZE;
            f->edges[i].stamp=stamp;
            f->edges[i].position=pos;
            f->used=i+1;
            current=pos;
            if(t<=EDGE_TICKS-MID_AGE)out->angle=pos;
        }
        if(t<EDGE_TICKS+early-SKEW)alt=at_read=pos;
        else if(t<=EDGE_TICKS+late+SKEW) {
            if(out->ambiguous)return SIDE;
            alt=pos;
            out->ambiguous=1;
        }
    }
    if(stamps>counts) {
        unsigned last=x->stamps[(p->at+n)&RING_MASK]-base;
        if(last<=EDGE_TICKS+late+SKEW || last>EDGE_TICKS+FUTURE || last<=previous)return PAIR;
    }
    if(checked!=at_read && checked!=alt)return LOST;
    f->position=current;
    return 0;
}

static inline void reconstruct(const CapturePacket* x,Reader* p,Decoded* out) {
    FrameEdges f;
    f.now=x->now;
    out->angle=0;out->records=0;out->ambiguous=0;
    out->check=snapshot(p,x,&f,out);
    f.confirmed=out->check==0;
    // collect_edges ignores all uninitialized frame fields on bad input.
    collect_edges(&p->tracker,&f,&out->velocity);
    if(f.confirmed && !p->tracker.fault) {
        p->at=(p->at+f.used)&RING_MASK;
        out->records=f.used;
    } else out->angle=0;
}
