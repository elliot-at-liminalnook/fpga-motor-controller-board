#include "../m4/tracker.h"
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

static unsigned checked=0,turns=0;
static double worst_rate=0.,worst_phase=0.;

static void require(bool value) {
    if(!value)throw std::logic_error("rate estimator arithmetic");
}
static TrackTuning gains(unsigned order,float pole) {
    float b=1.f-pole;
    if(order==2)return {2u,1-pole*pole,b*b,0.f};
    return {3u,1-pole*pole*pole,1.5f*b*b*(1+pole),b*b*b};
}
static void trace(TrackTuning g,double speed,double start,double phase) {
    // Independent unwrapped coordinates integrated in double precision.
    TrackState state{};
    double p=0.,v=0.,a=0.,last=0.;
    for(int k=0;k<800;k++) {
        double t=k*.00005;
        double ideal=start+speed*k+40.*std::sin(500.*t+phase);
        double observed=std::round(ideal/7.)*7.;
        if(k==0)p=observed;
        else if(std::floor(observed/65536.)!=std::floor(last/65536.))++turns;
        last=observed;
        double forecast=p+v+.5*a;
        double error=observed-forecast;
        p=forecast+g.position*error;
        v=v+a+g.speed*error;
        a=a+g.acceleration*error;
        float lead=1.25f;
        float out=0.,angle=0.;
        require(estimate_displacement(&g,&state,unsigned(int(observed))&65535u,lead,&out,&angle));
        double target=p-observed+lead*v+.5*lead*lead*a;
        worst_rate=std::max(worst_rate,std::abs(out/4.-(v+lead*a)));
        worst_phase=std::max(worst_phase,std::abs(angle-target));
        ++checked;
    }
}
int main() {
    for(unsigned model:{2u,3u})
        for(float pole:{.5f,.75f,.875f,.9375f})
            for(double rate:{-1460.,-312.,-1.,0.,1.,87.,1459.})
                for(double phase:{0.,.1,.3,2.})
                    trace(gains(model,pole),rate,65525.,phase);
    require(worst_rate<.01 && worst_phase<.02 && turns>1000);
    TrackState state{};
    auto tuned=gains(2,.75f);
    float v=2.f,x=1.f;
    TrackTuning off{};
    require(estimate_displacement(&off,&state,0,1.f,&v,&x) && v==2.f && x==1.f);
    require(!estimate_displacement(&tuned,&state,65536,1.f,&v,&x));
    require(!estimate_displacement(&tuned,&state,0,0.f,&v,&x));
    require(!estimate_displacement(&tuned,&state,0,std::numeric_limits<float>::infinity(),&v,&x));
    tuned.speed=std::numeric_limits<float>::quiet_NaN();
    require(!estimate_displacement(&tuned,&state,0,1.f,&v,&x));
    tuned=gains(3,.5f);
    require(estimate_displacement(&tuned,&state,0,1.f,&v,&x));
    require(!estimate_displacement(&tuned,&state,32767,1.f,&v,&x));
    std::cout<<"{\"frames\":"<<checked<<",\"wraps\":"<<turns
             <<",\"max_rate_counts\":"<<worst_rate<<",\"max_phase_counts\":"<<worst_phase
             <<",\"invalid\":5}\n";
}
