#pragma once
// One 50 us sample. Counts are electrical turns / 65536. The primary
// here is a 4096-count mechanical input, giving steps of 112 units.
#include "angle_guard.h"
static __attribute__((always_inline)) inline unsigned frame_jump(
        const unsigned positions[4],unsigned n,unsigned angle,unsigned check_change) {
    if(!n)return 0u;
    unsigned last=positions[(n+3u)&3u];
    int speed=angle_difference(angle,last);
    if(speed>8192 || speed< -8192)return 1u;
    if(!check_change || n==1u)return 0u;
    int diff=speed-angle_difference(last,positions[(n+2u)&3u]);
    return diff>336 || diff< -336;
}
