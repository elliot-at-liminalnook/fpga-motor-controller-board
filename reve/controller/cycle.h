/* Link the actual angle, ADC observation, control, modulation and phase
   mapping. This node receives a separate local permission every update.
   No communications, independent cutoff, joint or calibration source here. */
#ifndef REVE_CYCLE_H
#define REVE_CYCLE_H
#include "track.h"
#include "field.h"

typedef struct {
    EDrive drive;
    EField field;
    ECalibration cal;         /* physical lead order */
    ETracker tracker;
    float back,age;           /* observation midpoint to close, to pulse latch */
} ECycle;
typedef struct {
    ETrackState shaft;
    EFieldHistory work;
} ECycleState;
typedef struct {
    unsigned now,sequence,permit;
    float request,bus;
    const EIntegral *capture;
    const EAngleArrival *encoder;
} ECycleInput;
typedef struct {
    EFrame frame;
    EEstimate estimate;
    EAction action;
    float kcl;                /* current sum residual for a three-wire star */
} ECycleOutput;

static inline int e_cycle_legal(const ECycle *c) {
    return e_drive_ok(&c->drive) && e_legal_field(&c->field) &&
        e_table_valid(&c->tracker) && e_cal_ok(&c->cal) &&
        e_in(c->back,0.f,1.f) && e_in(c->age,c->back,1.f);
}
static inline unsigned e_physical(const ETracker *g,EAction *out) {
    if(out->valid>E_MAX_CARRIERS){out->valid=0;return E_STATE;}
    if(g->phase_sign<0)for(unsigned k=0;k<out->valid;k++) {
        unsigned t=out->width[k][2];
        out->width[k][2]=out->width[k][1];
        out->width[k][1]=t;
    }
    return 0;
}
static inline int e_aperture(const ECycle *p,const EIntegral *a,EFrame *f,float *kcl) {
    if(!a || !e_cal_ok(&p->cal))return 0;
    const ECalibration *c=&p->cal;
    EPair basis=f->axis;
    float sign=(float)p->tracker.phase_sign;
    basis.y*=sign;
    if(!e_average(c,a,basis,sign*f->turn,1,&f->current))return 0;
    f->current.y*=sign;
    *kcl=0.f;
    float scale=1.f/c->count;
    for(int j=0;j<3;j++) *kcl+=(a->sum[j]*scale-c->zero[j])*c->amperes[j];
    return 1;
}
static inline unsigned e_feedback(const ECycle *p,ECycleState *h,const ECycleInput *in,
                                 const EEstimate *estimate,ECycleOutput *out) {
    EFrame *f=&out->frame;
    EAction *a=&out->action;
    EFrame next={in->sequence,in->permit,0,in->bus,in->request,{0.f,0.f},
                estimate->axis,estimate->turn,p->age};
    *f=next;
    out->kcl=0.f;
    f->observed=(unsigned)e_aperture(p,in->capture,f,&out->kcl);
    unsigned problem=e_modulate(&p->drive,&p->field,f,&h->work,a);
    if(problem)return problem;
    return e_physical(&p->tracker,a);
}
static inline unsigned e_cycle(const ECycle *p,ECycleState *h,const ECycleInput *in,
                               ECycleOutput *out) {
    EHistory *control=&h->work.control;
    EAction *a=&out->action;
    if(control->fault)return e_latch(control,a,0);
    if(in->permit!=1)return e_latch(control,a,E_REFUSED);
    unsigned r=e_track(&p->tracker,&h->shaft,in->encoder,in->now,p->back,&out->estimate);
    if(r)return e_latch(control,a,E_SAMPLE|(r<<8));
    return e_feedback(p,h,in,&out->estimate,out);
}
#endif
