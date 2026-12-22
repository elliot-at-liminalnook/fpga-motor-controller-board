/* Moving support with a real coasting electrical state. Reuse only the
   independent vertical contact predictor, never the D detector code. */
#include "rebound.c"
#include "../controller/damper.h"

typedef struct {
    double mass,k,d,force,r,l,carried;
    double head,age,gain,retain,limit,step,dead,sign,origin,travel,withdraw,locked,inject;
} Coeff;
typedef struct {
    double position,speed,amps,heat,loss,given,drive,arm,initial;
} Cart;
typedef struct {
    double height,speed,slip_l,slip_r,floor,shear,left,right,energy,dissipated,
           position,velocity,amps,copper,loss,draw,transfer,arm_work,balance,
           request,volts,force,read,trigger,asked,base_load,guard,issue,accel;
} CaptureCoil;

static inline double random_half(uint32_t *seed) {
    uint32_t y=*seed;
    y^=y<<13; y^=y>>17; y^=y<<5;
    *seed=y;
    return ((double)y+.5)*(1./4294967296.)-.5;
}
static inline double impulse(uint32_t *seed) {
    double u=0.;
    for(int k=0;k<12;k++)u+=random_half(seed);
    return u;
}

/* Advance object, coil and translating support together. Displacement
   and charge are midpoint values. The carriage carries the base
   acceleration while the reflected coil moves horizontally. */
static int enter(const Coeff *c,const Settings *p,Mass *o,Cart *u,CaptureCoil *sample,
                 double applied,double l,double r,double travel,double acceleration,
                 double h) {
    double ratio=h/(2.*c->l+h*c->r);
    double off=u->amps+ratio*(applied-c->r*u->amps);
    double Z=2.*c->mass/h+c->d+.5*h*c->k+c->force*c->force*ratio;
    double free_force=2.*c->mass/h*u->speed+c->force*off-c->k*u->position-
                      c->carried*acceleration;
    double v=c->locked?0.:free_force/Z;
    double shear=0.;
    Mass trial;
    Vertical result;
    int count;
    for(count=0; count<21;count++) {
        trial=*o;result=(Vertical){0};
        int code=advance(&trial,&result,p,l,r,travel+h*v,h*v,h);
        if(code)return code;
        shear=result.shear*p->parts;
        double next=c->locked?0.:(free_force-shear)/Z;
        if(fabs(next-v)<1.e-13)break;
        v=next;
    }
    if(count==21)return 3;
    *o=trial;
    double mean=off-c->force*ratio*v;
    u->position+=h*v;
    u->speed=2.*v-u->speed;
    u->amps=2.*mean-u->amps;
    u->heat+=h*c->r*mean*mean;
    u->loss+=h*c->d*v*v;
    u->given+=h*applied*mean;
    u->drive-=h*shear*v;
    u->arm-=h*c->carried*acceleration*v;
    sample->floor+=result.floor;
    sample->shear+=result.shear;
    sample->left+=result.left;
    sample->right+=result.right;
    return 0;
}

int e_suspended(const double *config,unsigned parameters,const double *terms,unsigned dims,
                const double *data,unsigned count,unsigned width,double *signals,unsigned columns) {
    if(dims*sizeof(double)!=sizeof(Coeff) || parameters*sizeof(double)!=sizeof(Settings) ||
       columns*sizeof(double)!=sizeof(CaptureCoil) || width*sizeof(double)!=sizeof(Normal))return -1;
    Settings p; Coeff c;
    memcpy(&p,config,sizeof p);
    memcpy(&c,terms,sizeof c);
    if(!(p.parts>=1. && p.parts<=16. && p.parts==floor(p.parts) && c.l>0. &&
         c.mass>0. && c.age>=1. && c.age<16. && c.age==floor(c.age) &&
         p.response>=.1 && p.m>0. && p.kl>0. && p.kr>0.))return -2;
    unsigned steps=(unsigned)p.parts;
    double h=base/steps;
    EDamperPlan plan={(float)c.gain,(float)c.retain,(float)c.limit};
    EDamper device={0};
    Mass o={0};
    Cart u={0};
    double lift=0.,previous=0.,reaction=0.,acceleration=0.;
    double reference=0.,remember=0.,observed=0.,volts=0.,force=0.,read=0.;
    double history[16]={0};
    unsigned alarm=0,veto=0;
    uint32_t random=(uint32_t)c.origin^17281u;
    if(!random)random=0x37bedc19u;
    for(int i=0;i<8;i++)random_half(&random);
    for(unsigned j=0;j<count;j++){
        Normal x;
        memcpy(&x,data+j*width,sizeof x);
        CaptureCoil a={0};
        unsigned n=j/20;
        if(j%20==0){
            // Nominal D sensor, prior interval, 10 mN noise and one-tick delay.
            observed=remember;
            remember=.001*round((reaction+.010*impulse(&random))*1000.);
            if(n>=1900 && !alarm){
                if(n==1900)reference=observed;
                if(observed<.94*reference && reference>.4)alarm=1;
                else reference+=.004*(observed-reference);
            }
            force=reaction+c.head*(acceleration+g);
            history[n&15u]=.001*nearbyint((force-c.head*g+x.noise)*1000.);
            read=history[(n-(unsigned)c.age)&15u];
            unsigned declared=c.age>2.?1u:(unsigned)c.age;
            ESupportWord packet={n,1,1,alarm,declared,(float)read,0.f};
            if(n>=c.withdraw)packet.granted=0;
            if(n>=2250 && c.inject==1.)packet.force=NAN;
            if(n>=2250 && c.inject==2.)packet.age=4;
            if(c.gain && edamp_step(&device,&plan,&packet))veto=1;
            double request=device.volts;
            if(c.inject==3. && n>=2250)request=1.8;
            if(!isfinite(request) || fabs(request)>1.501 || (!alarm && request) ||
                 !packet.granted || !packet.valid || packet.age>2 || fabs(force)>7.649)
                veto=1;
            volts=c.sign*request;
            if(c.step)volts=c.step*round(volts/c.step);
            volts=copysign(fmax(fabs(volts)-c.dead,0.),volts);
        }
        double jump=x.lift-lift;
        double slope=jump/base;
        double base_acc=(slope-previous)/base;
        lift=x.lift;
        previous=slope;
        double drop=j>=p.event?p.loss:1.;
        double before=u.speed;
        for(unsigned m=0;m<steps;m++){
            /* Independent witness in the test model. Withdrawing
               active voltage here leaves a passive resistive path. */
            if(fabs(u.position)>c.travel || fabs(u.amps)>.5)veto=1;
            if(veto)volts=0.;
            int err=enter(&c,&p,&o,&u,&a,volts,x.l*p.f1*drop,x.r*p.f2*drop,jump/steps,
                          base_acc,h);
            if(err)return err;
        }
        reaction=a.shear;
        acceleration=base_acc+(u.speed-before)/base;
        a.height=o.height;a.speed=o.speed;
        a.slip_l=o.cumulative[0];a.slip_r=o.cumulative[1];
        a.energy=o.given-o.land-o.heat-o.energy;a.dissipated=o.heat;
        a.position=u.position;a.velocity=u.speed;a.amps=u.amps;
        a.copper=u.heat;a.loss=u.loss;a.draw=u.given;a.transfer=u.drive;
        a.arm_work=u.arm;a.balance=u.given+u.drive+u.arm-u.heat-u.loss-
            .5*(c.l*u.amps*u.amps+c.k*u.position*u.position+c.mass*u.speed*u.speed);
        a.request=device.volts;a.volts=volts;
        a.force=force;a.read=read;a.trigger=alarm;a.asked=observed;
        a.base_load=device.window.reference;a.guard=veto;a.issue=device.window.fault;
        a.accel=acceleration;
        memcpy(signals+j*columns,&a,sizeof a);
    }
    return 0;
}
