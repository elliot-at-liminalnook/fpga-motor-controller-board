// Offline check before using a serial angle in the current loop.
// Time, counts, freshness and calibration arrive from the host fixture.
#pragma once

typedef struct {
    unsigned angle,reference,sequence,clock,good,checks;
} AnglePacket;
typedef struct {
    unsigned cause,samples,previous,sequence,clock,checks;
    int difference;
} AngleState;
typedef struct {
    unsigned stop;
    int movement,change,separation;
} AngleResult;

enum AngleFailure {
    ANGLE_DATA=1u, ANGLE_REPLAY=2u, ANGLE_FAST=4u, ANGLE_ACCEL=8u, ANGLE_DIFFER=16u
};
enum AngleTest {
    ANGLE_RATE=1u, ANGLE_OTHER=2u
};
enum AngleProposal {
    ANGLE_SPEED=1536, ANGLE_CHANGE=64, ANGLE_DISAGREE=256
};

static inline int angle_difference(unsigned a,unsigned b) {
    return (int)((a-b+32768u)&65535u)-32768;
}

static inline void angle_check(const AnglePacket* in,AngleState* h,AngleResult* out) {
    out->stop=h->cause;
    out->movement=out->change=out->separation=0;
    if(h->cause)return;
    unsigned check=in->checks;
    unsigned second=check&ANGLE_OTHER;
    unsigned expected=second?3u:1u;
    if(!check || check>3 || in->good!=expected || in->angle>65535u ||
       (second && in->reference>4095u) || (h->samples && check!=h->checks))
        h->cause=ANGLE_DATA;
    else if(h->samples && (in->sequence-h->sequence!=1u || in->clock-h->clock!=8400u))
        h->cause=ANGLE_REPLAY;
    if(h->cause) {out->stop=h->cause;return;}

    // 4096 positions per motor turn, 7 electrical turns per motor turn.
    if(second) {
        int e=angle_difference(in->angle,in->reference*112u);
        out->separation=e;
        if(e>ANGLE_DISAGREE || e< -ANGLE_DISAGREE)h->cause|=ANGLE_DIFFER;
    }
    int diff=0;
    if((check&ANGLE_RATE) && h->samples) {
        diff=angle_difference(in->angle,h->previous);
        out->movement=diff;
        if(diff>ANGLE_SPEED || diff< -ANGLE_SPEED)h->cause|=ANGLE_FAST;
        if(h->samples>=2u) {
            int change=diff-h->difference;
            out->change=change;
            if(change>ANGLE_CHANGE || change< -ANGLE_CHANGE)h->cause|=ANGLE_ACCEL;
        }
    }
    out->stop=h->cause;
    if(h->cause)return;
    h->previous=in->angle;
    h->difference=diff;
    h->sequence=in->sequence;
    h->clock=in->clock;
    h->checks=check;
    if(h->samples<2u)++h->samples;
}
