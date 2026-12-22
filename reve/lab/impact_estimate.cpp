// Fast ranking only. No encoder, current loop, switching, source or monitor.
#include "landing.hpp"
#include "../controller/touchdown.h"
#include <cstring>

namespace approach {
struct Estimate {
    double peak,travel,last,speed,end_low,end_high,touch,alarm,effort,complete,stop;
};
struct Choice {double scheduled,until,respond,pull,rate,zeta,ceiling;};
struct Gear {land::Rig r;double torque_per_A,zero,slope;};
constexpr double dt=1./10000.;
inline Estimate drop(const Gear &axis,Choice c) {
    using namespace land;
    const Rig &r=axis.r;
    Physical model(r);
    EFoot state{};
    EArrival law{unsigned(c.scheduled),unsigned(c.until),unsigned(c.respond),float(c.pull)};
    EFootPlan plan{8.f,float(c.rate),float(c.zeta),float(.083*12./.14),
                   float(c.ceiling),20.f,.0002f,.025f,400};
    Estimate a{0.,0.,0.,0.,100.,-100.,-1.,-1.,-1.,0.,0.};
    double previous=0.,amps=0.,command=0.,target=0.;
    bool down=true;
    for(unsigned k=0;k<4000;k++){
        if(k%5==0){
            double read=std::round((previous*axis.slope+axis.zero)/.00002)*.00002;
            EFootSample x{k/5,500,1,1,float(read)};
            previous=model.x.displacement();
            if(e_touchdown(&state,&plan,&x,&law)!=0){a.stop=2;break;}
            if(state.alarm&&a.alarm<0.)a.alarm=k;
            command=state.amps;
        } else if(k%5==1) target=command;
        amps+=std::clamp(target-amps,-16.,16.);
        if(amps>0.&&a.effort<0.)a.effort=k;
        model.next(amps*axis.torque_per_A,0.,dt);
        const Pair &m=model.x;
        if(model.force>0.&&a.touch<0.)a.touch=k;
        a.peak=std::max(a.peak,model.force);
        a.travel=std::max(a.travel,m.displacement());
        a.last=m.displacement();
        if(a.last<-.005||a.last>.065){a.stop=1;break;}
        if(k>=3600){
            a.speed=std::max(a.speed,std::abs(m.up));
            a.end_low=std::min(a.end_low,a.last);
            a.end_high=std::max(a.end_high,a.last);
            down=down && m.foot>0.;
        }
    }
    a.complete=(!a.stop&&a.touch>=0.&&a.alarm>=0.&&a.effort>=0.&&
        (c.scheduled||a.alarm>a.touch)&&down&&a.speed<.03&&a.end_low>=.020&&a.end_high<=.030);
    return a;
}
}
extern "C" int sweep_landings(int axes,const double *rig,int nr,int choices,
                       const double *laws,int nl,double *results,int n) {
    using namespace approach;
    if(axes<1||choices<1||nr*sizeof(double)!=sizeof(Gear)||
            nl*sizeof(double)!=sizeof(Choice)||n*sizeof(double)!=sizeof(Estimate))return -1;
    try{
        for(int i=0;i<axes;i++){
            Gear mechanism;
            std::memcpy(&mechanism,rig+nr*i,sizeof(Gear));
            for(int j=0;j<choices;j++){
                Choice cfg;
                std::memcpy(&cfg,laws+nl*j,sizeof(Choice));
                Estimate t=drop(mechanism,cfg);
                std::memcpy(results+(i*choices+j)*n,&t,sizeof(t));
            }
        }
    }catch(...){return -2;}
    return 0;
}
