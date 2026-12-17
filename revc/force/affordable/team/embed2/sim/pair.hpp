#pragma once
#include "control.hpp"
#include "../../../../bench/object.hpp"

namespace study {
// Local planar translation with the original force study's contact solver.
// Arm height and friction are imposed by the experiment, never controller inputs.
struct SamplePair {
    double arm,height,speed,center,slideL,slideR,floor,shear,reading,balance;
    double command,left,right,peak,xL,xR,gapL,gapR,travel,trip,alarm,opening,estimated,amps;
};
double curve(double s) {
    s=clamp(s,0.,1.);
    return s*s*s*(10.+s*(-15.+6.*s));
}
struct Supervisor {
    double level=0.,previous=0.,value=0.,request=0.;
    int low=0;
    bool alarm=false,open=false;
    void update(int k, bool placing, double observed,double rate) {
        // 1 kHz delayed shear channel. No access to friction, mass, support or height.
        value=observed;
        if(k>=38000 && !alarm && !open) {
            if(k==38000) level=value;
            bool descending=placing && k>=53000;
            if(value<level*(descending?.50:.88)) ++low;
            else { low=0; level+=.004*(value-level); }
            if(low>=2 && level>.4) {
                if(descending) open=true;
                else alarm=true;
            }
        }
        if(open) request=0.;
        else if(alarm) request=min(6.9,request+rate*.001);
        else request=4.5*curve((k*dt-.440)/.22)+gf*(1.-curve((k*dt-.440)/.22));
    }
};

template<class Axis> void run_pair(const Program& a,const Program& b,const double* v,
           int n,int width,double* out) {
    Axis left(a),right(b);
    touch::Object obj{};
    obj.mass=v[0]; obj.weight=9.80665; obj.refine=v[9]; obj.translation=1.;
    obj.viscous=.1;
    auto skin=[&](double k){
        return touch::Shear{0.,k,2.,v[3],.12,.55,.12,1.};
    };
    auto ls=skin(v[4]),rs=skin(v[5]);
    touch::Block block(obj,ls,rs);
    touch::Capture s{};
    touch::Motion motion{};
    Noise sensor(v[10],17281);
    Supervisor sup;
    double previous=0.,delayed=0.;
    const bool place=v[8]>=0.;
    for(int i=0;i<n;++i) {
        double t=(i+1)*dt;
        motion.lift=.020*curve(t-.9);
        if(place) motion.lift-=.021*curve((t-2.65-v[8])/.80);
        double drop=i>=44000 ? v[11] : 1.;
        motion.mu_a=v[1]*drop;motion.mu_b=v[2]*drop;
        if(i%20==0) {
            sup.update(i,place,v[13]?delayed:0.,v[12]);
            delayed=previous;
            previous=.001*std::round((s.shear_a+s.shear_b+.010*sensor.unit())*1000.);
        }
        Frame u{};u.target=sup.request;u.withdraw=sup.open;u.supply=1.;
        u.surface=v[6]+s.center;
        u.surface_inc=dt*s.lateral;
        auto x=left.step(u);
        u.surface=v[7]-s.center;
        u.surface_inc=-u.surface_inc;
        auto y=right.step(u);
        s=block.move(motion,x.actual,y.actual,0.);
        const double travel=max({abs(x.x),abs(y.x),abs(x.finger),abs(y.finger),
                                  abs(x.carrier),abs(y.carrier)});
        emit(SamplePair{motion.lift,s.height,s.speed,s.center,s.slip_a,s.slip_b,s.floor,
            s.shear_a+s.shear_b,sup.value,s.balance_J,sup.request,x.actual,y.actual,
            max(x.peak,y.peak),x.finger,y.finger,v[6]+s.center-x.finger,v[7]-s.center-y.finger,
            travel,max({x.digital,y.digital,x.over,y.over}),double(sup.alarm),double(sup.open),
            x.estimated,x.q},width,out+i*width);
    }
}
}
extern "C" int grip(int count,const double* f,int size,const double* maps,
                    int count2,const double* g,int size2,const double* maps2,
                    const double* config,int n,int width,double* data,char* why,unsigned length) {
    try {
        auto a=study::parse(count,f,size,maps);
        auto b=study::parse(count2,g,size2,maps2);
        touch::require(a.r.legacy==b.r.legacy && n>0 && n<=100000,"pair profiles");
        if(a.r.legacy) study::run_pair<study::Original>(a,b,config,n,width,data);
        else study::run_pair<study::Candidate>(a,b,config,n,width,data);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(why,length,"%s",e.what());return 1;
    }
}
