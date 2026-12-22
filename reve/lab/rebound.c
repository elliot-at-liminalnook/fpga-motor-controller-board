/* Independent contact replay. With parallel faces and fixed grip after the
   alarm, vertical motion does not affect normal dynamics or centering.
   Inputs are forces recorded in a separate closed grip simulation. */
#include "../controller/rebound.h"
#include <math.h>
#include <stdint.h>
#include <string.h>

typedef struct {double lift,l,r,alarm,noise;} Normal;
typedef struct {double m,kl,kr,f1,f2,kinetic,loss,viscous,event,parts;
    double gain,center,limit,wait,span;
    double response,delay,head,fraction,skew,adc,quantum,drift,polarity,injection;
    double outlier,defect;} Settings;
typedef struct {
    double height,speed,floor,slip_l,slip_r,shear,position,velocity,command,accel,reading,
           reference,raw,load,work,energy,indicated,status,denied,left,right,loss,
           weighted,stored,ground;
} Vertical;
typedef struct {double elastic; int moving;} Face;
typedef struct {double load,travel,heat;Face next;} Try;
typedef struct {
    Face pad[2];
    double height,speed,energy;
    double cumulative[2],heat,given,land,reference,support_work;
} Mass;

static inline double bound(double x,double capacity) {return fmin(capacity,fmax(x,-capacity));}
static inline int direction(double x){return (x>0.)-(x<0.);}

/* Return the mean force over a time slice. When a static limit is crossed,
   use elastic loading to that point and kinetic traction over the rest.
   Account for lost stored energy on a fall in available friction. */
static inline Try contact(Face saved, double dz,double cap,double k,double ratio,double visc){
    double initial=bound(saved.elastic,cap*(saved.moving?ratio:1.));
    double limit=cap;
    if(saved.moving && direction(dz)==saved.moving)limit*=ratio;
    double force=initial+k*dz;
    double mean;
    int sign=0;
    if(fabs(force)>limit) {
        double at=copysign(limit,force);
        double fraction=dz?fmax(0.,fmin(1.,(at-initial)/(dz*k))):0.;
        force=copysign(cap*ratio,force);
        mean=force+(0.5*(initial+at)-force)*fraction;
        if(cap>0.)sign=direction(dz);
    }else mean=.5*(initial+force);
    double drag=bound(visc*dz,fmax(0.,limit-fabs(mean)));
    double elastic=(force-saved.elastic)/k;
    return (Try){mean+drag,cap?dz-elastic:0.,(mean+drag)*dz-.5*(force+saved.elastic)*elastic,
                 {force,sign}};
}

static const double g=9.80665;
static const double base=5.e-5;
static inline int advance(Mass *o,Vertical *out,const Settings *p,double left,double right,
                          double z,double added,double h) {
    /* Fixed-point solve on vertical movement, bracket near a slip change. */
    double free_step=h*o->speed-h*h*g*.5;
    double low=fmax(-o->height,free_step-.5*h*h*(left+right)/p->m)-1.e-14;
    double high=fmax(-o->height,free_step+.5*h*h*(left+right)/p->m)+1.e-14;
    double rise=free_step;
    Try a,b;
    double top=0.,v=0.,real=0.;
    int i;
    for(i=0;i<72;i++){
        double d=z-rise;
        a=contact(o->pad[0],d,left,p->kl,p->kinetic,p->viscous/h);
        b=contact(o->pad[1],d,right,p->kr,p->kinetic,p->viscous/h);
        top=a.load+b.load;
        v=o->speed+h*(top/p->m-g);
        real=.5*h*(o->speed+v);
        double trial=fmax(-o->height,real);
        if(fabs(trial-rise)<1.e-16)break;
        if(i<9)rise=trial;
        else{
            if(trial>rise)low=rise;
            else high=rise;
            rise=(low+high)*.5;
        }
    }
    if(i>=72 || a.heat< -1.e-9 || b.heat< -1.e-9)return 2;
    if(real< -o->height){
        o->land+=.5*o->speed*o->speed*p->m-(top-g*p->m)*o->height;
        out->floor+=-v*p->m/base;
        o->height=o->speed=0.;
    }else{
        o->height+=real;
        o->speed=v;
    }
    o->cumulative[0]+=a.travel;
    o->cumulative[1]+=b.travel;
    o->heat+=a.heat+b.heat;
    o->given+=top*z;
    o->support_work+=added*(top-o->reference);
    o->pad[0]=a.next;
    o->pad[1]=b.next;
    o->energy=.5*(a.next.elastic*a.next.elastic/p->kl+b.next.elastic*b.next.elastic/p->kr)+
          p->m*(g*o->height+.5*o->speed*o->speed);
    out->shear+=top/p->parts;
    out->left+=a.load/p->parts;
    out->right+=b.load/p->parts;
    return 0;
}

typedef struct {unsigned seen,held,first;} Veto;
static unsigned permit(Veto *a,unsigned i,const ESupportWord *x,float command,
                      double independent_um,double speed,double absolute,unsigned limit) {
    /* Separate behavioral witness. A diagnostic limit only. No authority
       to create a start, infer restraint, or hold a load after withdrawal. */
    if(a->held)return a->held;
    if(!x->granted || x->valid!=1u || x->age>2u || x->frame!=i)a->held=1;
    if(x->act && !a->seen){a->seen=1;a->first=i;}
    if(!isfinite(command) || fabs(command)>12.01 || !isfinite(absolute) || fabs(absolute)>7.649 ||
       fabs(speed)>.0122 || fabs(independent_um)>150.)a->held=2;
    if(fabs(command)>.001 && (!a->seen || !x->act || i-a->first<10 || i-a->first>limit))a->held=3;
    return a->held;
}

int e_rebound(const double *config,unsigned dims,const double *data,unsigned count,unsigned width,
              double *signals,unsigned columns) {
    if(dims*sizeof(double)!=sizeof(Settings) || columns*sizeof(double)!=sizeof(Vertical)
       || width*sizeof(double)!=sizeof(Normal) || count<100 || count>100000)return -1;
    Settings p;
    memcpy(&p,config,sizeof p);
    if(!(p.parts>=1. && p.parts<=16. && p.parts==floor(p.parts) &&
         p.delay>=1. && p.delay<=20. && p.skew>=0. && p.skew<=10. &&
         p.response>=.1 && p.m>0. && p.kl>0. && p.kr>0.))return -2;
    ESupportPlan plan={(float)p.gain,(float)p.center,(float)p.limit,
                       (unsigned)p.wait,(unsigned)p.span,2};
    ESupport state={0};
    Mass o={0};
    Veto veto={0};
    double signal[32]={0},accel[32]={0};
    double offset=0.,rate=0.,demand=0.,display=0.,filtered=0.,apparent=0.;
    double nominal=0.,work=0.,active_force=0.;
    double h=base/p.parts;
    double tau=p.response*.001;
    double u=-expm1(-h/tau);
    double filter=p.adc>0.?-expm1(-1./p.adc):1.;
    for(unsigned j=0;j<count;j++){
        Normal x;
        memcpy(&x,data+j*width,sizeof x);
        Vertical r={0};
        int status=0;
        unsigned t=j/20;
        if(j%20==0){
            unsigned slot=t&31u;
            double a=(demand-rate)/tau;
            accel[slot]=a;
            double measured=accel[(t-(unsigned)p.skew)&31u];
            apparent=active_force+p.head*(g+a);
            double net=apparent-p.head*(g+p.fraction*measured)+p.drift*t*.001;
            filtered+=filter*(net-filtered);
            signal[slot]=.001*nearbyint((filtered+x.noise)*1000.);
            display=signal[(t-(unsigned)p.delay)&31u];
            double loc=offset*1.e6;
            if(p.quantum>0.)loc=p.quantum*nearbyint(loc/p.quantum);
            /* A deliberate lie in the declared age is a separate adversary. */
            unsigned delay=(unsigned)(p.delay>2.?1.:p.delay);
            ESupportWord word={t,1u,1u,(unsigned)x.alarm,delay,(float)display,(float)loc};
            if(t>=p.outlier) {
                if(p.defect==1.)word.age=3;
                if(p.defect==2.)word.granted=0;
                if(p.defect==3.)word.offset=200.f;
                if(p.defect==4.)word.force=NAN;
                if(p.defect==5.)word.frame--;
                if(p.defect==6.)word.act=0;
                if(p.defect==7.)word.valid=0;
            }
            status=(int)es_move(&state,&plan,&word);
            float command=state.speed;
            if(p.injection>=1. && t>=p.outlier)command=(float)p.injection;
            unsigned e=permit(&veto,t,&word,command,offset*1.e6,rate,apparent,650);
            work+=(display-state.reference)*rate*.001;
            demand=e || status?0.:p.polarity*command*.001;
            o.reference=state.reference;
        }
        double loss=j>=p.event?p.loss:1.;
        double step=(x.lift-nominal)/p.parts;
        double before=offset;
        nominal=x.lift;
        double weight=1.,weight_total=0.;
        for(unsigned m=0;m<(unsigned)p.parts;m++) {
            double change=demand-rate;
            double delta=h*demand-tau*change*u;
            offset+=delta;
            rate+=u*change;
            double prev=r.shear;
            int err=advance(&o,&r,&p,x.l*p.f1*loss,x.r*p.f2*loss,step+delta,delta,h);
            if(err)return err;
            r.weighted+=(r.shear-prev)*p.parts*weight;
            weight_total+=weight;
            weight*=(1.-u);
        }
        r.weighted/=weight_total;
        r.stored=o.energy;r.ground=o.land;
        double sample=(offset-before)/base;
        active_force=r.shear;
        r.height=o.height;r.speed=o.speed;
        r.slip_l=o.cumulative[0];r.slip_r=o.cumulative[1];
        r.position=offset;r.velocity=rate;r.command=demand;r.accel=(demand-rate)/tau;
        r.reading=display;r.reference=o.reference;r.raw=apparent;
        r.load=sample;
        r.work=o.support_work;r.indicated=work;
        r.energy=o.given-o.land-o.heat-o.energy;r.loss=o.heat;
        r.denied=veto.held;r.status=state.fault;
        memcpy(signals+j*columns,&r,sizeof r);
    }
    return 0;
}
