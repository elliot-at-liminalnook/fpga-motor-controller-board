#ifndef REVE_SPEED_WINDOW_H
#define REVE_SPEED_WINDOW_H
#include <stdint.h>

// Local inhibit proposal for a 20 kHz / 14-bit position stream. A caller
// must establish sensor rate, direction, wrap and acceleration bounds.
typedef struct {
    uint16_t past[8];
    uint32_t next;
    unsigned fill,index,fault,over;
} ERotation;

static inline unsigned er_veto(ERotation *v, unsigned maximum, unsigned position,
                               uint32_t serial, unsigned fresh, unsigned require) {
    if(v->fault)return v->fault;
    if(fresh!=1u || position>=16384u || maximum==0u || maximum>=4096u || require<1u || require>5u ||
       (v->fill && serial!=v->next))return v->fault=2u;
    if(v->fill==8u){
        unsigned count=(position-v->past[v->index])&16383u;
        if(count>8192u)count=16384u-count;
        v->over=count>maximum?v->over+1u:0u;
        if(v->over>=require)return v->fault=1u;
    } else v->fill++;
    v->past[v->index]=(uint16_t)position;
    v->index=(v->index+1u)&7u;
    v->next=serial+1u;
    return 0;
}
#endif
