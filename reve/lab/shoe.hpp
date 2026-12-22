#pragma once
// Signs refer to positive compression speed. A positive brake force
// extends the rack. The same solver follows gravity and power loss.
#include "heave.hpp"

namespace shoe {
using land::Physical;
using rotary::need;
struct Ratings {
    double nominal,r1,r2,rmax,delay,rise,factor;
};
struct Log {
    double first=-1.,last=-1.,max_rpm=0.,first_rpm=0.,joules=0.,high=0.,slides=0.,
        locked=0.,wander=0.,power=0.,demand=0.,error=0.,minimum=1.,stationary=0.,raised=0.;
};

struct Friction {
    Ratings d;
    Log log{};
    static constexpr double eps=1.e-9;
    double trial(Physical &p,const Physical &before,double h,double assist,double load,double resistance){
        p=before;
        p.next(assist+resistance,load,h);
        return p.x.speed();
    }
    double advance(Physical &p,double t,double h,double assist,double load,double torque,
                    int depth=0){
        // Enforce dry friction without adding an artificial spring when
        // speed crosses zero. Split until the first stop then solve stick.
        if(torque==0.){
            p.next(assist,load,h);return 0.;
        }
        need(depth<4 && h>0.,"stick / slip recursion");
        auto before=p;
        double v=p.x.speed(),force=0.;
        if(std::abs(v)<=eps){
            // Lock at the force that yields zero relative velocity.
            // Reuse a secant on the monotone scalar velocity response.
            double free=trial(p,before,h,assist,load,0.);
            if(std::abs(free)<1.e-13){
                log.locked+=h;return 0.;
            }
            force=std::copysign(torque,free);
            double sat=trial(p,before,h,assist,load,force);
            if(sat*free<=0.){
                double prev=0.,y=free;
                for(int k=0;k<8 && std::abs(sat)>1.e-13;k++){
                    double next=std::clamp(force-sat*(force-prev)/(sat-y),-torque,torque);
                    prev=force;y=sat;force=next;
                    sat=trial(p,before,h,assist,load,force);
                }
                need(std::abs(sat)<eps,"static solution");
                log.locked+=h;
            } else if(log.locked>0.)log.raised+=h;
        } else {
            force=std::copysign(torque,v);
            double active=trial(p,before,h,assist,load,force);
            if(active*v<0. && std::abs(active)>eps){
                double lo=0.,hi=h;
                for(int k=0;k<36;k++){
                    double half=(lo+hi)*.5;
                    if(trial(p,before,half,assist,load,force)*v>0.)lo=half;
                    else hi=half;
                }
                double first=(lo+hi)*.5;
                trial(p,before,first,assist,load,force);
                need(std::abs(p.x.speed())<eps,"first rest");
                account(p,before,t,first,force);
                double last=advance(p,t+first,h-first,assist,load,torque,depth+1);
                return std::abs(force)>std::abs(last)?force:last;
            }
        }
        account(p,before,t,h,force);
        return force;
    }
    void account(const Physical& p,const Physical& before,double t,double h,double torque){
        double f=p.r.transform();
        double delta=f*(p.x.displacement()-before.x.displacement());
        double work=delta*torque;
        need(work>=-2.e-9,"negative friction");
        log.joules+=work;
        log.wander+=std::abs(delta)/f;
        log.high=std::max(log.high,std::abs(torque));
        log.power=std::max(log.power,work/h);
        if(std::max(std::abs(before.x.speed()),std::abs(p.x.speed()))>eps){
            log.last=t+h;
            log.slides+=h;
        }
    }
    double move(Physical &p,double t,double h,double assist,double load,double &friction){
        double f=p.r.transform();
        double rate=std::abs(p.x.speed())*f*(30./std::numbers::pi);
        log.max_rpm=std::max(log.max_rpm,rate);
        double range=rate<=d.r1?1.:rate<=d.r2?.85:.7;
        double ramp=d.rise>0.?std::clamp(.9*(t+.5*h-d.delay)/d.rise,0.,1.):1.;
        double torque=d.nominal*d.factor*ramp*range;
        if(torque>0.){
            log.minimum=std::min(log.minimum,range);
            if(log.first<0.){log.first=t;log.first_rpm=rate;}
        }
        if(rate>d.rmax)log.error=1.;
        double value=advance(p,t,h,assist,load,torque);
        log.demand=std::max(log.demand,torque);
        if(std::abs(p.x.speed())>eps)log.stationary=0.;
        else if(torque>0.)log.stationary+=h;
        friction=log.joules;
        return f*value;
    }
};
}

extern "C" int brake_run(const double *rotor,int a,const double *rig,int b,const double *design,
            int c,const double *initial,int e,int elapsed,int length,double *waves,int k,int *stop,
            const double *ratings,int n,double *stats,int m){
    try{
        if(length<=0 || length>80000 || elapsed<0 || k*sizeof(double)!=sizeof(heave::Series) ||
           m*sizeof(double)!=sizeof(shoe::Log))return -2;
        shoe::Friction pad{rotary::load<shoe::Ratings>(ratings,n)};
        auto d=rotary::load<heave::Design>(design,c);
        if(d.stiffness!=0. || d.resistance!=0.)return -3;
        int count=heave::run(rotary::load<rotary::Motor>(rotor,a),
             rotary::load<land::Rig>(rig,b),d,rotary::load<heave::Start>(initial,e),
             elapsed,length,waves,stop,&pad);
        std::memcpy(stats,&pad.log,sizeof(pad.log));
        return count;
    }catch(const std::exception& ex){
        std::fprintf(stderr,"brake problem %s\n",ex.what());return -1;
    }
}
