#pragma once
#include "shaftload.h"

// The last direction field is unused by the bridge (the rotating sensor
// supplies its own polarity). Use it here as the true radial zero error.
static inline void el_tilt(const EFly *p,EDisk *z,double t,double dt,double torque) {
    const double x=z->x+.5*z->v*dt;
    EFly q=*p;
    q.bias+=q.spring*(sin(x+p->direction)-sin(x));
    el_step(&q,z,t,dt,torque);
}
#define el_step el_tilt
#include "shaftmotor.hpp"
#undef el_step
