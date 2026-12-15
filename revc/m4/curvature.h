// Retain the original latch and checks. Test additional motion
// bounds at one update and three updates on each side of the sample.
#pragma once
#include "angle_guard.h"

typedef struct {
    AngleState base;
    unsigned recent[6],head,filled;
} CurveState;

enum ExtraReason { ANGLE_LOCAL=32u, ANGLE_HISTORY=64u };

static inline void curve_check(const AnglePacket* in,CurveState* state,AngleResult* out) {
    angle_check(in,&state->base,out);
    if(out->stop || !(in->checks&ANGLE_RATE))return;
    int movement=out->movement;
    unsigned rate=(unsigned)(movement<0 ? -movement : movement);
    int single=20+(int)(rate/32u);
    if(out->change>single || out->change< -single)state->base.cause|=ANGLE_LOCAL;
    unsigned at=state->head;
    if(rate<=64u && state->filled==6u) {
        unsigned middle=state->recent[at<3u?at+3u:at-3u];
        int prior=angle_difference(middle,state->recent[at]);
        int present=angle_difference(in->angle,middle);
        int delta=present-prior;
        if(delta>26 || delta< -26)state->base.cause|=ANGLE_HISTORY;
    }
    out->stop=state->base.cause;
    if(out->stop)return;
    state->recent[at]=in->angle;
    state->head=at==5u?0u:at+1u;
    if(state->filled<6u)++state->filled;
}
