// Experimental angle-rate reconstruction for the arithmetic test.
// Model one sample period as one time unit. Preserve the incremental
// error relative to a recent word to avoid unbounded phase growth.
#pragma once

typedef struct {
    unsigned order;
    float position,speed,acceleration;
} TrackTuning;
typedef struct {
    unsigned started,last;
    float phase,velocity,acceleration;
} TrackState;

static __attribute__((always_inline)) inline int estimate_displacement(const TrackTuning* tune,TrackState* q,
        unsigned angle,float lead,float* distance,float* projection) {
    if(tune->order==0u)return 1;
    if((tune->order!=2u && tune->order!=3u) || angle>65535u ||
       !(lead>0.f && lead<2.f) || !(tune->position>0.f && tune->position<=1.f) ||
       !(tune->speed>0.f && tune->speed<2.f) ||
       !(tune->acceleration>=0.f && tune->acceleration<=1.f) ||
       (tune->order==2u && tune->acceleration!=0.f))return 0;
    if(!q->started) {
        q->last=angle;
        q->started=1u;
        q->phase=q->velocity=q->acceleration=0.f;
    }
    int step=(int)((angle-q->last+32768u)&65535u)-32768;
    q->last=angle;
    // Correct the predicted phase, speed and optional acceleration with
    // the discrepancy between this encoder reading and the prediction.
    float ahead=q->phase+q->velocity+.5f*q->acceleration;
    float error=(float)step-ahead;
    q->phase=-(1.f-tune->position)*error;
    q->velocity=q->velocity+q->acceleration+tune->speed*error;
    q->acceleration=q->acceleration+tune->acceleration*error;
    // Estimate the speed at the middle of the commanded period, then
    // integrate the estimated motion to the same instant for commutation.
    float advance=(q->velocity+.5f*q->acceleration*lead)*lead+q->phase;
    *projection=advance;
    *distance=4.f*(q->velocity+q->acceleration*lead);
    return *distance>= -24576.f && *distance<=24576.f &&
           advance> -12288.f && advance<12288.f;
}
