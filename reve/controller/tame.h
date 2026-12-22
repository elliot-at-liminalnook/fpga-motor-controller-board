/* Blend two offline goals. This changes only the prepared current table.
   The field observer, grant, ±20% correction reserve, angle and pulse law
   retain their original coefficients. Build in scratch, publish only if
   successful and never update a live plan in place. */
#ifndef REVE_TAME_H
#define REVE_TAME_H
#include "prepared.h"

static inline unsigned et_blend(EPlan *d,float turn,float current,float share) {
    if(!d || !e_in(share,0.f,1.f) || !e_in(turn,.01f,.45f) ||
           !e_in(current,.1f,100.f) || !e_in(current,0.f,d->margin))return 0;
    const ECycle *c=&d->p.cycle;
    EField v=c->field;
    if(v.mode!=7u || !e_legal_field(&v) ||
          !e_in(d->margin,0.f,c->drive.ceiling/1.2f))return 0;
    float E=c->drive.back*turn;
    float x=E+2.f*current*v.ohms;
    float y=6.f*turn*d->p.motion.q*current;
    if(!e_in(E,.001f,1000.f) || !e_in(x,E,2000.f) || !e_in(y,0.f,2000.f))return 0;
    for(unsigned j=0;j<4u;++j) {
        float w=j<2u?y:2.f*y;
        float a=E/(x*x+w*w);
        /* Terms are -5,+7,-11,+13. Negative sequence contributes the
           conjugate to the real harmonic seen in rotor coordinates. */
        EPair z=e_xy((1.f-share)+share*a*x,(j&1u?-1.f:1.f)*share*a*w);
        v.c[j]=e_mul(v.c[j],z);
    }
    for(unsigned j=0;j<EP_LUT;++j) {
        EPair unit=e_unit(j*(1.0471975511966f/(float)EP_LUT));
        float goal=1.f+e_current_change(e_shape_voltage(&v,unit).x);
        if(!e_in(goal,.8f,1.2f))return 0;
        d->shape[j].goal=goal;
    }
    d->shape[EP_LUT].goal=d->shape[0].goal;
    return 1;
}
#endif
