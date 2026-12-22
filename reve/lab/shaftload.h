/* Independent dry-friction rotor. Midpoint viscous discretization,
   proximal dry contact at the end, explicit conservative torque. */
#ifndef REVE_SHAFTLOAD_H
#define REVE_SHAFTLOAD_H
#include <math.h>
#include "../controller/lesson.h"

typedef struct {
    double inertia,viscous,slide,bias,tooth,waves,phase,spring,excess,loosen;
    double K,supply,readout,proxy,direction,grant_A;
} EFly;
typedef struct {
    double x,v,accel,energy,lost,worst,source,link;
} EDisk;
enum { LAB_FIELDS=17 };
static inline double el_disturb(const EFly *p,double x,double t) {
    return p->bias+p->tooth*sin(p->phase+p->waves*x)+p->spring*sin(x)
           +(t>=.59&&t<.66?p->excess:0.);
}
static inline void el_step(const EFly *p,EDisk *z,double t,double dt,double electromagnetic){
    double J=p->inertia*(t>.49?1.+p->loosen:1.);
    double pull=electromagnetic-el_disturb(p,z->x+.5*z->v*dt,t);
    double prior=z->v;
    double free=(J-.5*dt*p->viscous)*prior+dt*pull;
    double next=copysign(fmax(0.,fabs(free)-dt*p->slide),free)/(J+.5*dt*p->viscous);
    double mid=.5*(prior+next),dx=dt*mid;
    z->energy+=electromagnetic*dx;
    z->lost+=dx*(mid*p->viscous+p->slide*(next>0.?1.:(next<0.?-1.:0.)));
    z->accel=(next-prior)/dt;
    z->x+=dx;z->v=next;
}

static inline int el_command(const ELesson *p,ELearner *v,unsigned i,const double *request,
                             double shaft,float *amps) {
    EMove x={(float)request[0],(float)request[1],(float)request[2],
             (float)shaft,i,1u,request[3]==1.?1u:0u};
    return (int)el_move(p,v,&x,amps);
}
static inline void el_write(double *out,const EDisk *z,double x,double speed,double readout,
    double torque,double amps,double est,double q,double u,double cost,double error,double limit){
    double entry[LAB_FIELDS]={x,speed,readout,torque,amps,est,q,u,cost,z->energy,z->lost,
        z->worst,z->source,z->link,error,limit,z->v};
    for(int k=0;k<LAB_FIELDS;++k)out[k]=entry[k];
}
#endif
