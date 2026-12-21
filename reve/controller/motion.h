/* Compare the voltage budget of two adjacent current records with the
   rotating magnet's fitted field. Uses commanded widths and measured bus.
   No direct terminal measurement. This shares errors with current control.
   Valid for three carriers per update, 75 readings ending after carrier 2. */
#ifndef REVE_MOTION_H
#define REVE_MOTION_H
#include "cycle.h"

typedef struct {
    float q,u;             /* normalized inductances Lq/T, Ld/T */
    float update,trend,ahead,weight,blend;
    float change,history;  /* bound on single estimate and directional arc */
    unsigned options;      /* 1 use prior position, 2 schedule speed filter */
    float quiet;           /* relative innovation at high speed */
} EMotion;

typedef struct {
    EPair last;            /* carrier 3 from an adjacent selected block */
    EPair past[3];         /* commands, physical widths, normalized frame */
    EPair weighted;        /* previous ascending voltage triangle */
    EPair flux,iu,axis;
    float turns,slope;
    unsigned ready;
} EMotionState;

typedef struct {
    EPair estimated_V;
    EPair transfer;
    float previous_error,encoder,angular,skew,projection;
    unsigned usable,trimmed;
} EMotionEvent;

static inline int e_motion_valid(const EMotion *o) {
    return e_in(o->q,.0001f,2000.f) && e_in(o->u,.0001f,2000.f) &&
           e_in(o->update,0.f,1.f) && e_in(o->trend,0.f,1.f) &&
           e_in(o->ahead,0.f,4.f) && e_in(o->weight,0.f,1.f) &&
           e_in(o->blend,0.f,.99999f) && e_in(o->change,.0001f,.40f) &&
           e_in(o->history,.001f,.35f) && o->options<=3u &&
           e_in(o->quiet,.001f,.25f);
}
/* Squared sinc gain of the triangle. Use recurrence and a small series. */
static inline float e_triangle_gain(float rad) {
    float h=.5f*rad;
    if(h<.25f && h>-.25f) {
        float q=h*h;
        return 1.f+q*(-1.f/3.f+q*(2.f/45.f-q*(1.f/315.f)));
    }
    EPair z=e_rot(h*.25f);
    z=e_mul(z,z);
    float k=2.f*z.x*z.y/h;
    return k*k;
}
static inline EPair e_triangle_field(const EField *p,EPair phase,float turn) {
    EPair q=e_mul(phase,e_mul(phase,phase)),a=e_mul(q,q),b=e_mul(a,a);
    EPair w=e_xy(e_triangle_gain(turn),0.f);
    w=e_add(w,e_scale(e_mul(e_inv(a),p->c[0]),e_triangle_gain(5.f*turn)));
    w=e_add(w,e_scale(e_mul(a,p->c[1]),e_triangle_gain(7.f*turn)));
    w=e_add(w,e_scale(e_mul(e_inv(b),p->c[2]),e_triangle_gain(11.f*turn)));
    w=e_add(w,e_scale(e_mul(b,p->c[3]),e_triangle_gain(13.f*turn)));
    return e_mul(w,phase);
}
static inline EPair e_stationary(const ECycle *p,const EIntegral *x) {
    float r[3],inv=1.f/p->cal.count;
    for(unsigned k=0;k<3;k++)r[k]=(x->sum[k]*inv-p->cal.zero[k])*p->cal.amperes[k];
    EPair v=e_clarke(r[0],r[1],r[2]);
    v.y*=p->tracker.phase_sign;
    return v;
}
static inline void e_issued(const ECycle *p,const EAction *a,float supply,EMotionState *s) {
    /* Timer columns in physical order. Bus integrated as a held observation. */
    float v=supply/(float)p->drive.half;
    s->last=s->past[2];
    for(unsigned k=0;k<3;k++) {
        EPair z=e_clarke((float)a->width[k][0],(float)a->width[k][1],(float)a->width[k][2]);
        z.y*=p->tracker.phase_sign;
        s->past[k]=e_scale(z,v);
    }
}
static inline unsigned e_flux(const ECycle *p,const EMotion *o,const EIntegral *a,
                             EMotionState *s,EEstimate *now,EMotionEvent *r) {
    if(!e_motion_valid(o) || p->drive.carriers!=3u || p->drive.half!=1400u ||
       p->drive.guard<112 || p->cal.count!=75u || !e_cal_ok(&p->cal) ||
       !e_in(p->age-5.f/6.f,-.013f,.013f) || !e_in(p->drive.back,.01f,4000.f))
        return E_PROFILE;
    if(!a || a->clip || a->taken!=p->cal.count)return E_SAMPLE;
    r->encoder=now->turn;r->usable=0;r->trimmed=0;
    if(!e_in(s->turns,-.55f,.55f) || !e_in(s->slope,-.4f,.4f) ||
       s->ready>3u || !e_in(e_dot(now->axis,now->axis),.999f,1.001f))
        return E_STATE;
    float forecast=s->turns+s->slope;
    EPair phase=now->axis;
    if((o->options&1u) && s->ready==3u)phase=e_mul(s->axis,e_rot(forecast));
    EPair amp=e_stationary(p,a);
    EPair local=e_mul(amp,e_inv(phase));
    EPair flux=e_mul(e_xy(local.x*o->q,local.y*o->u),phase);
    // Each pulse is symmetric. Its integral against a linear weight equals
    // its area times that weight at the center. No integration of duty
    // across a partial high pulse is needed within the guard band.
    EPair area=e_scale(e_add(s->last,e_add(s->past[0],s->past[1])),1.f/3.f);
    EPair up=e_add(e_scale(area,p->age-1.f/3.f),
                   e_scale(e_sub(s->past[1],s->last),1.f/9.f));
    EPair applied=e_add(s->weighted,e_sub(area,up));
    EPair resist=e_scale(e_add(amp,s->iu),.5f*p->field.ohms);
    EPair residual=e_sub(e_sub(applied,resist),e_sub(flux,s->flux));
    s->flux=flux;s->iu=amp;s->weighted=up;
    if(s->ready<3u) {
        ++s->ready;
        s->turns=now->turn;s->slope=0.f;s->axis=now->axis;
        return 0;
    }
    float turn=(o->options&1u)?e_limit(forecast,-.5f,.5f):now->turn;
    EPair mid=e_mul(phase,e_rot(-.5f*turn));
    EPair g=e_triangle_field(&p->field,mid,turn);
    float energy=e_dot(g,g);
    if(!e_in(energy,.04f,4.f))return E_BOUNDS;
    EPair z=e_scale(e_mul(residual,e_inv(g)),1.f/(p->drive.back*energy));
    if(!e_in(z.x,-4.f,4.f) || !e_in(z.y,-4.f,4.f))return E_SAMPLE;
    r->estimated_V=residual;r->transfer=g;r->angular=z.x;r->skew=z.y;r->usable=1;
    float change=z.x-forecast;
    float limited=e_limit(change,-o->change,o->change);
    if(change!=limited)r->trimmed|=1;
    float follow=o->update,delta_gain=o->trend;
    if(o->options&2u) {
        float scale=o->quiet*(forecast<0.f?-forecast:forecast)+.000016f;
        float gain=e_limit((change<0.f?-change:change)/scale-.5f,0.f,1.f);
        follow+=gain*(.81f-follow);
        delta_gain+=gain*(.47f-delta_gain);
    }
    s->turns=forecast+follow*limited;
    s->slope=e_limit(s->slope+delta_gain*limited,-o->change,o->change);
    float fused=s->turns+o->ahead*s->slope;
    float amount=o->weight*(fused-now->turn);
    r->previous_error=amount;
    float adjustment=e_limit(amount,-o->change,o->change);
    if(adjustment!=amount)r->trimmed|=2;
    if(o->weight>0.f && !e_in(s->turns,-.52f,.52f))return E_SPEED;
    float rate=now->turn+adjustment;
    if(!e_in(rate,-.5f,.5f))return E_SPEED;
    float arc=0.f;
    if(o->blend>0.f) {
        if(!e_in(s->turns,-.52f,.52f))return E_SPEED;
        EPair next=e_mul(s->axis,e_rot(s->turns));
        EPair relative=e_mul(next,e_inv(now->axis));
        if(!e_in(relative.x,.5f,1.01f))return E_SPEED;
        float shift=o->blend*relative.y;
        arc=e_limit(shift,-o->history,o->history);
        if(arc!=shift)r->trimmed|=4;
        now->axis=e_mul(now->axis,e_rot(arc));
    }
    r->projection=arc;
    s->axis=now->axis;
    now->turn=rate;
    return 0;
}

static inline unsigned e_move(const ECycle *p,ECycleState *h,const ECycleInput *in,
                               ECycleOutput *out,const EMotion *o,EMotionState *s,EMotionEvent *r) {
    EHistory *control=&h->work.control;
    EAction *a=&out->action;
    if(control->fault)return e_latch(control,a,0);
    if(in->permit!=1)return e_latch(control,a,E_REFUSED);
    unsigned status=e_track(&p->tracker,&h->shaft,in->encoder,in->now,p->back,&out->estimate);
    if(status)return e_latch(control,a,E_SAMPLE|(status<<8));
    status=e_flux(p,o,in->capture,s,&out->estimate,r);
    if(status)return e_latch(control,a,status);
    status=e_feedback(p,h,in,&out->estimate,out);
    if(!status)e_issued(p,a,in->bus,s);
    return status;
}
#endif
