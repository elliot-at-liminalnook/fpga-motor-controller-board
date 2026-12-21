/* Offline field-oriented current controller. No peripheral code. A separate
   interlock must veto every pulse asynchronously. Zero valid means all
   gates forbidden, never an instruction to drive the low side. */
#ifndef REVE_CURRENT_H
#define REVE_CURRENT_H
#include "observe.h"

enum { E_SPIN=1, E_CARRY=2, E_ADVANCE=4, E_DECOUPLE=8 };
enum { E_OK=0, E_REFUSED=1, E_SEQUENCE=2, E_SAMPLE=4, E_SPEED=8,
       E_POWER=16, E_PROFILE=32, E_STATE=64, E_BOUNDS=128 };

typedef struct {
    unsigned mode;              // experiment options, fixed for the run
    unsigned carriers, half, guard;
    float kp, ki;               // V/A, V/A per control tick
    float back, inductive;      // Kt/(1.5*pairs*T), L/T
    float ceiling, span;        // authorized request, measurement sanity bound
    float bus_min, bus_max;
} EDrive;

typedef struct {
    unsigned sequence, permit, observed;
    float bus, request;
    EPair current;              // q,u mean in phase-peak amperes
    EPair axis;                 // measured q direction at effective sample time
    float turn, age;            // electrical radians per tick, age in ticks at latch
} EFrame;

typedef struct {
    unsigned previous, fault;
    EPair integral;
    float remainder[3];
} EHistory;

typedef struct {
    unsigned valid, limited;
    unsigned width[E_MAX_CARRIERS][3];
    EPair volts;
} EAction;

static inline int e_drive_ok(const EDrive *p) {
    return p->mode<16 && p->carriers>=1 && p->carriers<=E_MAX_CARRIERS &&
        p->half>=100 && p->half<=65535 && p->guard>=1 && p->guard<=p->half/4 &&
        e_in(p->kp,.00001f,200.f) && e_in(p->ki,.000001f,100.f) &&
        e_in(p->back,0.f,4000.f) && e_in(p->inductive,.0001f,2000.f) &&
        e_in(p->span,.01f,500.f) && e_in(p->ceiling,.001f,p->span) &&
        e_in(p->bus_min,1.f,150.f) && e_in(p->bus_max,p->bus_min,150.f);
}
static inline unsigned e_latch(EHistory *s, EAction *a, unsigned why) {
    a->valid=0;
    s->fault|=why;
    s->integral=e_xy(0.f,0.f);
    for(unsigned k=0;k<3;++k) s->remainder[k]=0.f;
    return s->fault;
}
static inline unsigned e_widths(const EDrive *p, EHistory *s, EAction *a,
                               EPair volts, float inv_bus, float turn, unsigned slot) {
    float x[3];
    e_phases(e_scale(volts,inv_bus),x);
    float hi=x[0],lo=x[0];
    for(unsigned k=1;k<3;++k) {
        if(x[k]>hi) hi=x[k];
        if(x[k]<lo) lo=x[k];
    }
    const float timer=(float)p->half, floor=(float)p->guard;
    const float room=1.f-2.f*(floor/timer);
    float scale=1.f;
    if(hi-lo>room) {
        scale=room/(hi-lo);
        a->limited=1;
    }
    float center=.5f*(hi+lo), radius=.5f*(hi-lo)*scale;
    float n=(float)p->carriers, m=(p->mode&E_ADVANCE) ? 1.f:n;
    float h=turn*(.5f/n);
    float gain=(p->mode&E_SPIN) ? h*h*(1.f/6.f) : 0.f;
    for(unsigned k=0;k<3;++k) {
        float r=(x[k]-center)*scale;
        float d=.5f+r;
        float corrected=d+gain*((m*m-1.f)*r+d*d*d-(.125f+1.5f*radius*radius));
        float wanted=corrected*timer;
        if(!e_in(wanted,-timer,timer+timer) ||
           !e_in(s->remainder[k],-.51f,.51f)) return E_STATE;
        if(wanted<floor || wanted>timer-floor) {
            a->limited=1;
            wanted=e_limit(wanted,floor,timer-floor);
        }
        // Carry quantization only. Never store a debt for unavailable voltage.
        float sum=wanted+s->remainder[k];
        unsigned width=(unsigned)(sum+.5f);
        if(width<p->guard) width=p->guard;
        if(width>p->half-p->guard) width=p->half-p->guard;
        a->width[slot][k]=width;
        s->remainder[k]=(p->mode&E_CARRY) ? sum-(float)width : 0.f;
    }
    return E_OK;
}

static inline unsigned e_control(const EDrive *p, const EFrame *f, EHistory *s, EAction *a) {
    a->valid=0;
    a->limited=0;
    if(s->fault) return e_latch(s,a,0);
    if(f->permit!=1) return e_latch(s,a,E_REFUSED);
    if(f->sequence!=s->previous+1u) return e_latch(s,a,E_SEQUENCE);
    if(!e_drive_ok(p)) return e_latch(s,a,E_PROFILE);
    if(f->observed!=1 || !e_in(e_dot(f->axis,f->axis),.999f,1.001f) ||
       !e_in(e_dot(f->current,f->current),0.f,p->span*p->span) ||
       !e_in(f->age,0.f,1.5f)) return e_latch(s,a,E_SAMPLE);
    if(!e_in(f->turn,-.5f,.5f) ||
       (p->mode&E_ADVANCE && f->age>1.f)) return e_latch(s,a,E_SPEED);
    if(!e_in(f->bus,p->bus_min,p->bus_max)) return e_latch(s,a,E_POWER);
    if(!e_in(f->request,-p->ceiling,p->ceiling)) return e_latch(s,a,E_BOUNDS);
    if(!e_in(e_dot(s->integral,s->integral),0.f,p->bus_max*p->bus_max*4.f))
        return e_latch(s,a,E_STATE);
    s->previous=f->sequence;
    EPair err=e_sub(e_xy(f->request,0.f),f->current);
    EPair integ=e_add(s->integral,e_scale(err,p->ki));
    EPair v=e_add(integ,e_scale(err,p->kp));
    v.x+=p->back*f->turn;
    if(p->mode&E_DECOUPLE)
        v=e_add(v,e_scale(e_j(f->current),p->inductive*f->turn));
    a->volts=v;
    float inv=1.f/f->bus;
    const unsigned count=(p->mode&E_ADVANCE)?p->carriers:1u;
    for(unsigned j=0;j<count;++j) {
        float ahead=f->age+(j+.5f)/count;
        EPair target=e_mul(f->axis,e_rot(f->turn*ahead));
        unsigned fault=e_widths(p,s,a,e_mul(v,target),inv,f->turn,j);
        if(fault) return e_latch(s,a,fault);
    }
    for(unsigned j=count;j<p->carriers;++j)
        for(unsigned k=0;k<3;++k) a->width[j][k]=a->width[0][k];
    if(!a->limited) s->integral=integ;
    else for(unsigned k=0;k<3;++k) s->remainder[k]=0.f;
    a->valid=p->carriers;
    return E_OK;
}
#endif
