#ifndef REVE_TRANSITION_H
#define REVE_TRANSITION_H
#include <stdint.h>
/* Offline ordinary reference shaping. Signed phase mA at 20 kHz.
   Caller supplies the authorized movement interval for this whole tick.
   Any return of zero invalidates drive, including an interrupted reversal.
   The external stop always wins and never waits for this update. */
typedef struct { uint32_t step,fault; int32_t current; uint64_t time; } EShapeState;
typedef struct {
    uint64_t time,end;
    uint32_t step,permit,increment;
    int32_t floor,ceiling,goal;
} EShapeRequest;

static inline unsigned es_reference(EShapeState *s,const EShapeRequest *q,int32_t *out) {
    if(out)*out=0;
    if(!s)return 0;
    if(s->fault || !out || !q || q->permit!=1u || s->step==UINT32_MAX ||
        q->step!=s->step+1u || q->time>UINT64_MAX-50000u ||
        (s->step && q->time!=s->time+50u) || q->end<q->time+50u ||
        !q->increment || q->increment>120000u ||
        q->floor< -60000 || q->ceiling>60000 || q->goal<q->floor || q->goal>q->ceiling ||
        s->current<q->floor || s->current>q->ceiling) {
        s->fault=1u;return 0;
    }
    int32_t dx=q->goal-s->current;
    int32_t limit=(int32_t)q->increment;
    s->current+=dx>limit?limit:(dx< -limit?-limit:dx);
    s->step=q->step;s->time=q->time;
    *out=s->current;
    return 1u;
}
#endif
