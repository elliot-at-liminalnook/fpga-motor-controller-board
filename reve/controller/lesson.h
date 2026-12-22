/* Bounded local position and velocity experiment, 2 kHz. Simulation only.
   A persistent fault requires an external restart and an entirely new record. */
#ifndef REVE_LESSON_H
#define REVE_LESSON_H
#include "vector.h"
typedef struct {
    float kp,kd,torque_per_amp,allowed_A;  /* motor radians, seconds, N m */
    float inertia,viscous,sliding,offset;  /* optional profile, zero disables */
} ELesson;
typedef struct {
    float position,velocity,acceleration;  /* host segment at the present tick */
    float sense;                           /* unwrapped measured shaft position */
    unsigned index,verified,grant;         /* observation and independent veto */
} EMove;
typedef struct { float last,rate;unsigned next,fault; } ELearner;

static inline unsigned el_move(const ELesson *p,ELearner *v,const EMove *x,float *amps) {
    *amps=0.f;
    if(v->fault)return v->fault;
    if(x->verified!=1u||x->grant!=1u)return v->fault=1u;
    if(x->index!=v->next||x->index>=4000u)return v->fault=2u;
    if(!e_in(p->kp,.2f,50.f)||!e_in(p->kd,.001f,.25f)||
       !e_in(p->torque_per_amp,.005f,1.f)||!e_in(p->allowed_A,.1f,12.f)||
       !e_in(p->inertia,0.f,.003f)||!e_in(p->viscous,0.f,.02f)||
       !e_in(p->sliding,0.f,.06f)||!e_in(p->offset,-.04f,.04f))return v->fault=3u;
    if(!e_in(x->velocity,-22.f,22.f)||!e_in(x->acceleration,-650.f,650.f)||
       !e_in(x->position,-.85f,.85f)||!e_in(x->sense,-1.f,1.f)||
       !e_in(v->last,-1.f,1.f)||!e_in(v->rate,-32.f,32.f))return v->fault=4u;
    float travel=x->sense-v->last;
    if(!e_in(travel,-.035f,.035f))return v->fault=5u;
    float rate=v->rate+.26f*(2000.f*travel-v->rate);
    if(!e_in(rate,-28.f,28.f))return v->fault=6u;
    /* Put feedforward on the scheduled trajectory. A learned correction
       has no access to the safety grant or independent switch command. */
    float sign=e_limit(x->velocity*1.25f,-1.f,1.f);
    float add=p->inertia*x->acceleration+p->viscous*x->velocity+p->sliding*sign+p->offset;
    float limit=p->allowed_A*p->torque_per_amp;
    float trim=e_limit(add,-.7f*limit,.7f*limit);
    float effort=p->kp*(x->position-x->sense)+p->kd*(x->velocity-rate)+trim;
    *amps=e_limit(effort/p->torque_per_amp,-p->allowed_A,p->allowed_A);
    v->last=x->sense;v->rate=rate;v->next=x->index+1u;
    return 0u;
}
#endif
