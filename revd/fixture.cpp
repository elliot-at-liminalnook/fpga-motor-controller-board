// Offline D experiment. Keep C's complete motor, instrumentation and contact
// equations. Only the fixture, supervisor and recorded observations change.
#include <memory>
#include "pair.hpp"
#include "visco.hpp"
namespace revd {
using namespace study;
struct Setup {
    double m, muL, muR, kinetic, kL, kR, gapL, gapR;
    double delay, refine, seed, drop, rate, shear;
    double drag, ks, shift, fall_time, tau, noise, trigger, samples;
    double max_request, pulse, duration, delay_ms, drift, leak, gain, base;
    double ms, unload, pattern, bias, kick_limit;
    Layer polymer;
};
struct Extra {
    SamplePair record;
    double shearL,shearR,slipForce,additionalA,sourceJ,heatJ,maxA,marginJ,estimatedR,
           motorL,motorR,encoderL,encoderR,allowed,padL,padR,integrator,loss;
};
struct Supervisor {
    double level=0.,value=0.,request=0.;
    double extra=0.,low=0.;
    int first=-1;
    bool alarm=false,open=false;
    // Controller inputs: public task type and schedule, delayed shear,
    // previous observed normal force and a policy. No mass/friction inputs.
    void update(int k, bool placing,double observed,double estimate,
                double rate,double threshold,int samples,double high,
                double pulse,int duration,double base,double limit) {
        value=observed;
        if(k>=38000 && !alarm && !open) {
            if(k==38000) level=value;
            bool descending=placing && k>=53000;
            if(value<level*(descending?.50:threshold)) ++low;
            else { low=0; level+=.004*(value-level); }
            if(low>=samples && level>.4) {
                if(descending) open=true;
                else {alarm=true;first=k;}
            }
        }
        if(open) request=0.;
        else if(alarm) request=min(high,request+rate*.001);
        else request=base*curve((k*dt-.440)/.22)+gf*(1.-curve((k*dt-.440)/.22));
        extra=alarm && k-first<20*duration && estimate<limit ? pulse : 0.;
    }
};
template<class Axis> void trial(const Program& a,const Program& b,const Setup& v,
                              int n,int width,double* out) {
    require(whole(v.samples,1,20) && whole(v.delay_ms,0,30) && whole(v.duration,0,30) &&
            v.max_request>=v.base && v.max_request<=7.5 && v.base>0. && v.base<=6. &&
            v.rate>0. && v.trigger>0. && v.trigger<1. && v.noise>=0. && v.fall_time>=0. &&
            v.pulse>=0. && v.pulse<=.25 && v.drag>=0. && v.ms>=.001 &&
            v.tau>=0. && v.unload>=0. && v.shear>=0. && v.shear<=1.,
            "invalid fixture settings");
    require(!a.r.legacy || v.pulse==0.,"reference current override not supported");
    Axis left(a), right(b);
    touch::Object object{};
    object.mass=v.m; object.weight=9.80665; object.refine=v.refine; object.translation=1.;
    object.viscous=.1;
    auto skin=[&](double k){
        return touch::Shear{v.pattern,v.ks*k,v.drag,v.kinetic,.12,.55,.12,1.};
    };
    auto ls=skin(v.kL),rs=skin(v.kR);
    bool alternate=v.polymer.equilibrium>0.;
    touch::Block original(object,ls,rs);
    // Construct the alternate only when requested. Both use the exact
    // same axis implementation and event supervisor.
    std::unique_ptr<Slide> slide;
    if(alternate) slide=std::make_unique<Slide>(object,ls,rs,v.polymer);
    touch::Capture s{};
    touch::Motion move{};
    Noise noise(v.seed,17281);
    Supervisor c;
    double buffer[32]{}, estimate=0., observed=0., last=0.;
    const int interval=int(std::round(fs*v.ms));
    bool placing=v.delay>=0.;
    for(int i=0;i<n;++i) {
        double t=(i+1)*dt;
        move.lift=.020*curve(t-.9);
        if(placing) move.lift-=.021*curve((t-2.65-v.delay)/.80);
        double event=i*dt-(2.2+v.shift);
        double progress=event<0. ? 0. : v.fall_time ? curve(event/v.fall_time) : 1.;
        double loss=progress==1. ? v.drop : 1.+(v.drop-1.)*progress;
        move.mu_a=v.muL*loss;move.mu_b=v.muR*loss;
        // Optional unannounced downward load or upward unload. No actuator cue.
        if(v.unload) move.down=-v.unload*(curve(event/.008)-curve((event-.060)/.008));
        if(i%interval==0) {
            double force=s.shear_a+s.shear_b;
            double input=force*v.gain+v.bias+v.drift*t+v.leak*estimate;
            double alpha=v.tau>0.? -std::expm1(-dt*interval/v.tau):1.;
            last=v.tau ? last+alpha*(input-last):input;
            observed=.001*std::round((last+v.noise*noise.unit())*1000.);
        }
        if(i%20==0) {
            buffer[(i/20)%32]=observed;
            double value=v.shear?buffer[(i/20+32-int(v.delay_ms))%32]:0.;
            c.update(i,placing,value,estimate,v.rate,v.trigger,int(v.samples),v.max_request,
                     v.pulse,int(v.duration),v.base,v.kick_limit);
        }
        Frame u{};
        u.target=c.request;u.withdraw=c.open;u.supply=1.;
        // The exploratory pulse has a finite authority even on a stuck reading.
        // Qualification of independent hardware vetoes is still open.
        bool allowed=c.alarm && c.first>=0 && i-c.first<int(20*v.duration)
                     && !c.open && std::isfinite(estimate) && estimate<v.kick_limit;
        u.current=allowed ? c.extra : 0.;
        u.surface=v.gapL+s.center;
        u.surface_inc=dt*s.lateral;
        // The frozen fixture does not excite the optional six-axis beam port.
        auto x=left.step(u);
        u.surface=v.gapR-s.center;
        u.surface_inc=-u.surface_inc;
        auto y=right.step(u);
        estimate=max(x.estimated,y.estimated);
        s=alternate ? slide->move(move,x.actual,y.actual,0.) :
                      original.move(move,x.actual,y.actual,0.);
        const double travel=max({abs(x.x),abs(y.x),abs(x.finger),abs(y.finger),
                                  abs(x.carrier),abs(y.carrier)});
        SamplePair row{move.lift,s.height,s.speed,s.center,s.slip_a,s.slip_b,s.floor,
            s.shear_a+s.shear_b,c.value,s.balance_J,c.request,x.actual,y.actual,
            max(x.peak,y.peak),x.finger,y.finger,v.gapL+s.center-x.finger,v.gapR-s.center-y.finger,
            travel,max({x.digital,y.digital,x.over,y.over}),double(c.alarm),double(c.open),
            x.estimated,x.q};
        emit(Extra{row,s.shear_a,s.shear_b,s.strip_a+s.strip_b,u.current,x.source+y.source,
              x.heat+y.heat,max(x.max_amp,y.max_amp),min(x.margin,y.margin),y.estimated,
              x.x,y.x,x.encoder,y.encoder,double(allowed),s.bulk_a,s.bulk_b,
              alternate?slide->numerical:0.,s.heat_J},width,out+i*width);
    }
}
}
extern "C" int d_grip(int count,const double* f,int size,const double* maps,
                    int count2,const double* g,int size2,const double* maps2,
                    const double* config,int parameters,int n,int width,double* data,
                    char* why,unsigned length) {
    try {
        auto a=study::parse(count,f,size,maps);
        auto b=study::parse(count2,g,size2,maps2);
        touch::require(a.r.legacy==b.r.legacy && n>0 && n<=150000,"pair profiles");
        auto v=touch::unpack<revd::Setup>(config,parameters);
        if(a.r.legacy) revd::trial<study::Original>(a,b,v,n,width,data);
        else revd::trial<study::Candidate>(a,b,v,n,width,data);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(why,length,"%s",e.what());return 1;
    }
}
