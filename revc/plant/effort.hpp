#pragma once
#include "link.hpp"
#include "loadcell.hpp"
#include "servo.hpp"
#include "torque_guard.hpp"
#include <cstdint>
#include <array>
#include <cstdlib>
#include <stdexcept>
#include <string>

// Outer effort comparison at a clamped joint or against a finite spring.
// SI units. The input is geared motor moment before gearbox friction.
// The load signal is torque across the gear. The test stand reads the
// independent reaction on the distal side of the output inertia.
namespace effort {
constexpr double pi=servo::tau/2., tau=servo::tau;
constexpr double h=.00005;
constexpr double rate=1./h;
constexpr double adc=921600.;

inline void need(bool ok,const char* reason) {
    if(!ok)throw std::logic_error(reason);
}
struct Setting {
    int method=0,bits=12;
    double J=.2,KT=.08,gear=8.,limit=60.,efficiency=.9;
    double R=.047,L=.000016,bus=48.,drag=0.,feedback=1.;
    double stiffness=175.,zeta=.12,play=0.,fixture=0.,mass=1.,rotor=1.;
    double span=50.,sensitivity=100.,noise=0.,bias=0.;
    double kp=.05,ki=5.,filter=90.,damp=.5,cutoff=1000.,leak=5.;
    double moment_gain=1.,motor_gain=1.,resolution=0.;
    bool reaction=false;
    int guard=0,window=18;
    double authority_eta=.9,flat=.05,relative=.01,inertia_error=.1,extra=0.;
    // 0 direct, 1 smoothed reference, 2 torque feedback, 3 slow angle,
    // 4 fast angle, 5 velocity from measured torque deflection,
    // 6 motor minus link effort, 7 the same with dc rejection.
    double nominal() const {return KT*gear;}
    double cap() const {return limit*nominal();}
    double tuned() const {return .09*J*std::pow(tau*175.,2);}
    double damping() const {return 2.*damp*std::sqrt(.1*J*tuned());}
    void check() const {
        need(guard>=0 && guard<=7 && (!guard || (method==2 && !reaction)) &&
             window>0 && window<=72 && authority_eta>0. && authority_eta<=1. &&
             flat>=0. && relative>=0. && inertia_error>=0. && extra>=0.,"observer gates");
        need(method>=0 && method<=7 && bits>=0 && bits<=30 && J>0. && KT>0. && gear>=1.
             && limit>0. && efficiency>0. && efficiency<=1. && R>0. && L>0. && bus>0.
             && drag>=0. && feedback>0. && stiffness>0. && zeta>=0. && play>=0.
             && fixture>=0. && mass>0. && rotor>0. && span>0. && sensitivity>0.
             && noise>=0. && kp>=0. && ki>=0. && filter>0. && damp>=0.
             && cutoff>0. && leak>0. && resolution>=0.,"effort settings");
    }
    double position(double x) const {
        // Zero bits denotes an ideal continuous reading in a reference run.
        if(!bits)return x;
        double width=tau/(std::ldexp(1.,bits)*gear);
        return std::round(x/width)*width;
    }
};

struct Stand {
    Setting s{};
    suspension::Device body{};
    double spring=0.,damper=0.,absorbed=0.,applied=0.,mech_error=0.,fracture=0.;
    void setup(const Setting& spec) {
        s=spec;s.check();
        body={};body.gravity=0.;body.variable=false;
        body.Jr=.1*s.J*s.rotor;body.Jo=.9*s.J*s.mass;
        body.link={.09*s.J*std::pow(tau*s.stiffness,2),.18*s.J*s.zeta*tau*s.stiffness,s.play,false};
        body.stationary(0.,0.,false);
        spring=s.J*std::pow(tau*s.fixture,2);
        damper=.5*s.J*tau*s.fixture;
    }
    double link() const {return -body.link.coupling(body.rotor,body.output);}
    double reaction() const {
        return s.fixture ? spring*body.output.q+damper*body.output.w : link();
    }
    void step(double torque,double external,double dt) {
        const double loss=servo::mesh_loss(torque,link(),s.efficiency)+s.drag;
        auto old=body.output;
        double contact=0.;
        if(s.fixture) {
            // Explicit midpoint of the damped test stand reaction.
            double a=(link()+external-reaction())/body.Jo;
            contact=spring*(old.q+dt*.5*old.w)+damper*(old.w+dt*.5*a);
        }
        body.advance(dt,torque,external-contact,loss,s.fixture ? 0.:1e9);
        if(!s.fixture)need(body.output.q==0. && body.output.w==0.,"clamp slipped");
        double travel=body.output.q-old.q;
        absorbed+=damper*travel*travel/dt;
        applied+=external*travel;
        // The stand energy and the joint energy have independent signs.
        mech_error=body.error(0.)+body.external+.5*spring*body.output.q*body.output.q+absorbed-applied+fracture;
    }
};

// The analog comparison uses the same filter order as the contact trials.
// Feed the current-derived estimate and strain signal through separate but
// time-aligned paths. The required synchronization is an assumption here.
struct Capture {
    strain::Channel channel{};
    strain::Filter motor{},position{};
    double angle=0.,pending_angle=0.;
    double last=0.,at=0.,tx=0.,torque=0.,estimated=0.,pending_motor=0.,pending_torque=0.;
    uint64_t count=0;
    int ready=0;
    bool drop=false;
    void finish(double t) {
        if(tx>0. && t+1.e-13>=tx) {
            if(!drop) {
                torque=pending_torque;estimated=pending_motor;angle=pending_angle;
                last=tx;at=tx-20.e-6-189.5/adc;++ready;
            }
            tx=0.;
        }
    }
    void advance(double end,double signal,double input,double rotor,const Setting& s) {
        while(double(count+1)<=end*adc+1.e-8) {
            ++count;
            double now=count/adc;
            finish(now);
            double x=0.,y=0.,q_angle=0.;
            bool a=channel.filter.push(signal,x),b=motor.push(input,y);
            bool c=position.push(rotor,q_angle);
            need(a==b && a==c,"unequal measurement windows");
            if(!a)continue;
            need(tx==0.,"converter collision");
            double value=(x*s.moment_gain+s.bias)*s.sensitivity+s.noise*channel.random();
            constexpr double q=5.e6/128./8388608.;
            pending_torque=std::nearbyint(value/q)*q/s.sensitivity;
            channel.overload|=std::abs(pending_torque)>s.span || std::abs(value)>34375.;
            pending_motor=y*s.motor_gain;
            pending_angle=q_angle;
            tx=now+20.e-6;
        }
        finish(end);
    }
};

struct Drive {
    Setting s{};
    double request=0.,setpoint=0.,hold=0.,filtered=0.,integral=0.,raw=0.,damping=0.;
    double first=0.,speed=0.,position=0.,alpha=0.,leak=0.,prev=0.,torque_age=0.;
    double commanded=0.,largest=0.,highest=0.;
    double filter1=0.,filter2=0.;
    std::array<double,2> delay{};
    int trip=-1,limited=0,accepted=0,trimmed=0;
    void setup(const Setting& spec) {
        s=spec;s.check();
        alpha=-std::expm1(-tau*s.cutoff*h*(s.method==4 ? 1:10));
        leak=std::exp(-tau*s.leak*10*h);
    }
    void estimate(double angle,double moment,double motor) {
        if(s.method>=6) {
            const double acc=(motor-moment)/(.1*s.J);
            const double v=leak*first+(1.-leak)*acc/(tau*s.leak);
            speed=s.method==7 ? leak*(speed+v-first) : v;
            first=v;
        } else if(s.method==3 || s.method==5) {
            double input=s.method==3 ? angle : moment/s.tuned();
            speed+=alpha*((input-prev)/(10*h)-speed);
            prev=input;
        }
    }
    double clock(int k,double target,double rotor,double held_angle,double sensed,
                 double motor,bool lost,double age) {
        const auto kind=s.method;
        if(lost && kind>=2 && trip<0)trip=k;
        if(trip>=0) {commanded=0.;return 0.;}
        double next=delay[k%2];
        if(k%10==0) {
            ++accepted;
            request=target;torque_age=age;
            if(kind==1) {
                double smooth=-std::expm1(-tau*s.filter*10*h);
                filter1+=smooth*(target-filter1);
                filter2+=smooth*(filter1-filter2);
                request=filter2;
            }
            setpoint=target;
            if(kind>=2) {
                estimate(held_angle,sensed,motor);
                double error=target-sensed;
                double i=integral+tau*s.ki*10*h*error;
                double check=kind==4 ? 0. : s.damping()*speed;
                double trial=target+s.kp*error+i-check;
                // Hold the accumulator if an error pushes farther into a
                // saturated command. Also bound the accumulator itself.
                torque_guard::Bound limits={-s.cap(),s.cap()};
                if(s.guard&1)limits=torque_guard::authority(target,s.authority_eta,s.cap());
                if((trial<=limits.hi || error<0.) && (trial>=limits.lo || error>0.))
                    integral=std::clamp(i,-s.cap(),s.cap());
                damping=check;
                request=target+s.kp*error+integral-check;
                if(s.guard&1) {
                    double adjusted=limits.clamp(request);
                    if(adjusted!=request)++trimmed;
                    request=adjusted;
                }
            }
        }
        delay[k%2]=request;
        hold=next;
        if(kind==4) {
            damping=s.damping()*speed;
            speed+=alpha*((rotor-position)/h-speed);
            position=rotor;
        }
        raw=next-(kind==4 ? damping:0.);
        largest=std::max(largest,std::abs(raw));
        highest=std::max(highest,std::abs(damping));
        commanded=std::clamp(raw,-s.cap(),s.cap());
        if(commanded!=raw)++limited;
        return commanded;
    }
};
} // namespace effort
