/* Optional field harmonics. Host calibration supplies signed voltage ratios.
   All arithmetic here uses normalized phase order. A fault clears validity.
   This algorithm is downstream of a permit and has no independent authority. */
#ifndef REVE_FIELD_H
#define REVE_FIELD_H
#include "current.h"
enum { EF_VOLT=1, EF_SHAPE=2, EF_DERIV=4, EF_LOW=8 };
typedef struct {
    EPair c[4];                 /* measured -5,7,-11,13 voltage ratios */
    float alpha;                /* low pass applied to back voltage only */
    float ohms;                 /* drive and winding series path */
    unsigned mode;
} EField;

typedef struct {
    EHistory control;
    float filtered;
    unsigned ready;
} EFieldHistory;

static inline int e_legal_field(const EField *p) {
    if(p->mode>=16u || !e_in(p->alpha,0.f,1.f) || !e_in(p->ohms,0.f,100.f))
        return 0;
    for(unsigned i=0;i<4;i++)if(!e_in(e_dot(p->c[i],p->c[i]),0.f,.04f))return 0;
    return 1;
}
static inline EPair e_shape_voltage(const EField *p,EPair unit) {
    EPair z=e_mul(e_mul(unit,unit),unit);
    EPair p6=e_mul(z,z),p12=e_mul(p6,p6);
    EPair l=e_add(e_mul(p->c[0],e_inv(p6)),e_mul(p->c[1],p6));
    EPair h=e_add(e_mul(p->c[2],e_inv(p12)),e_mul(p->c[3],p12));
    return e_add(l,h);
}
static inline float e_current_change(float error) {
    return e_limit(1.f/e_limit(1.f+error,.5f,1.5f),.8f,1.2f)-1.f;
}
static inline float e_adapt(const EField *m,EPair axis) {
    return e_current_change(e_shape_voltage(m,axis).x);
}
static inline unsigned e_modulate(const EDrive *p,const EField *m,const EFrame *f,
                                 EFieldHistory *s,EAction *a) {
    EHistory *h=&s->control;
    if(!m->mode)return e_control(p,f,h,a);
    if(h->fault)return e_latch(h,a,0);
    if(!e_legal_field(m) || !(p->mode&E_ADVANCE) || !(p->mode&E_DECOUPLE) ||
       !e_in(s->filtered,-.51f,.51f))return e_latch(h,a,E_PROFILE);
    if(f->permit!=1)return e_latch(h,a,E_REFUSED);
    if(!e_in(f->request,-p->ceiling,p->ceiling))return e_latch(h,a,E_BOUNDS);
    if(!e_in(e_dot(f->axis,f->axis),.999f,1.001f))return e_latch(h,a,E_SAMPLE);
    EFrame stage=*f;
    float base=f->request;
    int shape=m->mode&EF_SHAPE;
    float correction=shape ? base*e_adapt(m,f->axis):0.f;
    stage.request+=correction;
    // Reserve the maximum correction in the command grant, never borrow
    // current headroom from an inactive sensor or the other motor.
    if(shape && !e_in(base,-p->ceiling/1.2f,p->ceiling/1.2f))
        return e_latch(h,a,E_BOUNDS);
    EPair sum=h->integral;
    float prior[3]={h->remainder[0],h->remainder[1],h->remainder[2]};
    // Reuse all checks and PI state updates. The immutable baseline also
    // generates provisional widths. Never send those provisional widths.
    unsigned issue=e_control(p,&stage,h,a);
    if(issue)return issue;
    a->valid=0;
    for(int k=0;k<3;++k)h->remainder[k]=prior[k];
    float filtered=s->ready?s->filtered+m->alpha*(f->turn-s->filtered):f->turn;
    s->ready=1;
    s->filtered=filtered;
    float rate=(m->mode&EF_LOW)?filtered:f->turn;
    float step=1.f/p->carriers;
    float inverse=1.f/f->bus;
    EPair fundamental=a->volts;
    EPair average=e_xy(0.f,0.f);
    float start=0.f;
    if(shape)start=base*e_adapt(m,e_mul(f->axis,e_rot(f->turn*f->age)));
    for(unsigned n=0;n<p->carriers;n++) {
        float dt=f->age+step*(n+.5f);
        EPair u=e_mul(f->axis,e_rot(f->turn*dt));
        EPair g=e_shape_voltage(m,u);
        EPair v=fundamental;
        v.x+=p->back*(rate-f->turn);
        if(m->mode&EF_VOLT)v=e_add(v,e_scale(g,p->back*rate));
        if(shape && (m->mode&EF_DERIV)) {
            EPair end=e_mul(f->axis,e_rot(f->turn*(dt+.5f*step)));
            float finish=base*e_adapt(m,end);
            float middle=base*e_current_change(g.x);
            v.x+=p->inductive*p->carriers*(finish-start)+m->ohms*middle;
            v.y+=p->inductive*f->turn*(middle-correction);
            start=finish;
        }
        average=e_add(average,e_scale(v,step));
        issue=e_widths(p,h,a,e_mul(v,u),inverse,f->turn,n);
        if(issue)return e_latch(h,a,issue);
    }
    if(a->limited) {
        h->integral=sum;
        for(int k=0;k<3;++k)h->remainder[k]=0.f;
    }
    a->volts=average;
    a->valid=p->carriers;
    return E_OK;
}
#endif
