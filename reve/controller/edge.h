/* Capture and compensate terminal timing. All units are one eighth of a
   168 MHz counter tick. State for a single phase, updated once per carrier.
   Never joins two pulses or authorizes a drive, even with a valid capture. */
#ifndef REVE_EDGE_H
#define REVE_EDGE_H
#include "motion.h"

enum { EC_HALF=1400, EC_MIN=112, EC_MAX=1288, EC_PERIOD=22400,
       EC_STEP=16, EC_NUDGE=768, EC_OUTSIDE=1024, EC_EDGE=2048 };
enum { EC_NONE, EC_SIGN, EC_BLOCK, EC_SLOT, EC_PREDICT, EC_RESIDUAL };
typedef struct {
    unsigned strategy;          /* EC_BLOCK consumes history to aperture close */
    unsigned sense;             /* use measured width in the voltage history */
    int dead;                   /* nominal gap in eighth ticks */
    int factor;                 /* 1024 plus a relative diode correction */
    int memory;                 /* 256 means unit correction, 0 disabled */
} ETiming;
typedef struct {
    int rise,fall;              /* absolute within carrier in eighth ticks */
    unsigned seen;              /* two crossings, correct order, epoch match */
} EEdges;
typedef struct {
    int loss,carry;
} EError;
typedef struct {
    int width,center,error;
} EReadback;

static inline int e_accept_timing(const ETiming *p) {
    return p && p->strategy<=EC_RESIDUAL && p->sense<=1 && p->memory>=0 && p->memory<=256 &&
           p->dead>=0 && p->dead<=440 && p->factor>=768 && p->factor<=1536;
}
static inline int e_signed_step(int v,int divisor) {
    return v<0?-((-v+divisor/2)/divisor):(v+divisor/2)/divisor;
}
static inline unsigned e_adjust(const ETiming *p,EError *s,unsigned width,int polarity,
                                unsigned *out,unsigned *clipped) {
    if(!e_accept_timing(p) || width<EC_MIN || width>EC_MAX || s->carry< -8 || s->carry>8 ||
       s->loss< -EC_NUDGE || s->loss>EC_NUDGE || polarity< -1 || polarity>1)return EC_OUTSIDE;
    int offset=s->loss;
    if(p->strategy==EC_NONE)offset=0;
    if(p->strategy==EC_SIGN)offset=e_signed_step(polarity*p->dead*p->factor,1024);
    int total=(int)width*EC_STEP+offset+s->carry;
    int ticks=(total+8)/EC_STEP;
    *clipped=(unsigned)(ticks<EC_MIN || ticks>EC_MAX);
    s->carry=*clipped ? 0:total-EC_STEP*ticks;
    *out=(unsigned)(ticks<EC_MIN?EC_MIN:(ticks>EC_MAX?EC_MAX:ticks));
    return 0;
}
static inline unsigned e_readback(const ETiming *p,const EEdges *e,unsigned width,EReadback *r) {
    if(!e_accept_timing(p) || width<EC_MIN || width>EC_MAX)return EC_OUTSIDE;
    if(!e || e->seen!=2 || e->rise<=0 || e->fall>=EC_PERIOD ||
       e->rise>=e->fall || e->rise>=EC_HALF*8 || e->fall<=EC_HALF*8) return EC_EDGE;
    int start=e->rise-(EC_HALF-(int)width)*8;
    int finish=e->fall-(EC_HALF+(int)width)*8;
    if(start< -128 || start>800 || finish< -128 || finish>800)return EC_EDGE;
    int error=e_signed_step((finish-start)*p->factor,1024);
    if(error< -EC_NUDGE || error>EC_NUDGE)return EC_EDGE;
    r->width=(int)width*EC_STEP+error;
    r->center=e_signed_step(start+finish,2);
    r->error=error;
    return 0;
}
static inline unsigned e_update(const ETiming *p,EError *s,int surprise) {
    if(!e_accept_timing(p) || s->loss< -EC_NUDGE || s->loss>EC_NUDGE ||
       surprise< -EC_NUDGE || surprise>EC_NUDGE)return EC_OUTSIDE;
    s->loss+=e_signed_step((-surprise-s->loss)*p->memory,256);
    return 0;
}
/* Actual voltage and centroid for the three complete carriers that ended
   at the aperture. Only the measured bus is available to the controller. */
typedef struct {
    float scale;
    EReadback phase[3];
} ETerminal;
static inline unsigned e_replace(const ECycle *p,EMotionState *s,const ETerminal *signals) {
    if(!signals || p->drive.carriers!=3u || p->drive.half!=EC_HALF || p->drive.guard!=EC_MIN)
        return E_PROFILE;
    EPair code[3];
    float moment[3]={0.f,0.f,0.f};
    for(unsigned h=0;h<3;h++) {
        float rail=signals[h].scale;
        if(!e_in(rail,p->drive.bus_min,p->drive.bus_max))return E_POWER;
        float pole[3];
        for(unsigned k=0;k<3;k++) {
            const EReadback *g=&signals[h].phase[k];
            if(g->width<=0 || g->width>=EC_PERIOD || g->center< -128 || g->center>800)
                return EC_EDGE;
            pole[k]=g->width*(rail/(float)EC_PERIOD);
            moment[k]+=pole[k]*(float)g->center;
        }
        code[h]=e_clarke(pole[0],pole[1],pole[2]);
        code[h].y*=p->tracker.phase_sign;
    }
    // Opposite shifts preserve total area and change ascending weight
    // by sum(v * center)/(9*period), including a common pulse shift.
    EPair move=e_scale(e_clarke(moment[0],moment[1],moment[2]),.5f/(float)EC_PERIOD);
    move.y*=p->tracker.phase_sign;
    s->last=e_sub(code[0],move);
    s->past[0]=code[1];
    s->past[1]=e_add(code[2],move);
    return 0;
}
#endif
