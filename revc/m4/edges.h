// Offline capture experiment. One timestamp and the post-transition counter
// for each encoder edge since the preceding read. The separate, coherent
// timer snapshot supplies the final count even when no edges arrived.
// Unsigned subtraction is modulo 2^32. All live records span under 26 ms.
#pragma once
#define EDGE_CAPACITY 24u
#define EDGE_TICKS 8400u
#define EDGE_TRACK 840000u
#define EDGE_FAST 31733u
#define EDGE_MIN 1200u
#define EDGE_BAD 2147483647

typedef struct {
    unsigned stamp,position;
} Edge;
typedef struct {
    Edge edges[EDGE_CAPACITY];
    unsigned now,position,used,confirmed;
} FrameEdges;
typedef struct {
    unsigned times[5],at,filled,last_time,last_count,reverse,period,fault;
} EdgeHistory;
typedef struct {
    int span;
    unsigned age,status;
} Estimate;

enum EdgeResult {
    EDGE_WAIT=1u, EDGE_SLOW=2u, EDGE_OK=3u, EDGE_MISSING=4u,
    EDGE_ORDER=8u, EDGE_STEP=16u, EDGE_PACE=32u, EDGE_RANGE=64u
};

static inline void edge_start(EdgeHistory* h,unsigned stamp,unsigned position) {
    h->at=h->filled=h->period=h->reverse=0;
    h->last_time=stamp;
    h->last_count=position;
    h->fault=position>4095u ? (unsigned)EDGE_RANGE:0u;
}

static inline void unavailable(EdgeHistory* h,Estimate* out,unsigned reason) {
    if(!h->fault)h->fault=reason;
    out->span=EDGE_BAD;
    out->age=0;
    out->status=h->fault;
}

static inline unsigned edge_late(const EdgeHistory* h,unsigned ticks) {
    return h->filled==5 && h->period<=EDGE_FAST && ticks>h->period/2u+14u;
}

static inline void collect_edges(EdgeHistory* h,const FrameEdges* in,Estimate* out) {
    // Late, corrupt or absent records are errors. Slow captures have a
    // separate status. The caller may suppress speed compensation on those
    // frames, but must retain all other independent permissions and limits.
    if(h->fault || in->confirmed!=1 || in->used>EDGE_CAPACITY ||
       in->now-h->last_time!=EDGE_TICKS || in->position>4095u) {
        unavailable(h,out,EDGE_MISSING);return;
    }
    unsigned stamp=h->last_time;
    for(unsigned j=0;j<in->used;++j) {
        const Edge* e=&in->edges[j];
        if(e->stamp==stamp || e->stamp-stamp>in->now-stamp) {
            unavailable(h,out,EDGE_ORDER);return;
        }
        stamp=e->stamp;
        unsigned delta=(e->position-h->last_count)&4095u;
        if(e->position>4095u || (delta!=1u && delta!=4095u)) {
            unavailable(h,out,EDGE_STEP);return;
        }
        unsigned sense=delta==4095u;
        if(h->filled) {
            unsigned elapsed=stamp-h->times[h->at];
            if(edge_late(h,elapsed) ||
               (h->filled==5 && h->period<=EDGE_FAST &&
                (sense!=h->reverse || elapsed+14u<h->period/8u))) {
                unavailable(h,out,EDGE_PACE);return;
            }
            if(elapsed>EDGE_TRACK || sense!=h->reverse)h->filled=0;
        }
        h->reverse=sense;
        h->last_count=e->position;
        h->at=h->at==4 ? 0 : h->at+1;
        h->times[h->at]=stamp;
        if(h->filled<5)++h->filled;
        if(h->filled==5) {
            unsigned oldest=h->at==4 ? 0 : h->at+1;
            h->period=stamp-h->times[oldest];
            if(h->period<EDGE_MIN) {
                unavailable(h,out,EDGE_RANGE);return;
            }
        }
    }
    if(in->position!=h->last_count) {
        unavailable(h,out,EDGE_STEP);return;
    }
    h->last_time=in->now;
    out->span=0;
    out->age=h->filled ? in->now-h->times[h->at]:0;
    if(edge_late(h,out->age)) {
        unavailable(h,out,EDGE_PACE);return;
    }
    if(out->age>EDGE_TRACK)h->filled=0;
    if(h->filled<5)out->status=EDGE_WAIT;
    else if(h->period>EDGE_TRACK)out->status=EDGE_SLOW;
    else {
        out->span=h->reverse ? -(int)h->period : (int)h->period;
        out->status=EDGE_OK;
    }
}
