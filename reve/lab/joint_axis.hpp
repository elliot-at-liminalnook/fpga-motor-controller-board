#pragma once
#include "rotary.hpp"
#include "../controller/effort.h"
#include "../../revc/plant/effort.hpp"
#include "../../revc/plant/trim.hpp"

namespace joined {
using effort::need;
constexpr double dt=effort::h;
struct Trial {
    double cap_A,units,scale,KT,J,gear,eta,eff;
    double mass,rotor,frequency,zeta,gap,fixture,drag;
    double span,conversion,noise,zero,gain,seed;
    double delay,fault,stage,law,parts;
    double precision,kp,ki,track,breakaway,lead,inertia;
};
struct Readings {
    double target,sent,constrained,delivered,feedback,estimated,age,angle,output;
    double average,peak,indicated,normal,force,amplitude,volts,thermal,shaft;
    double input,link,reaction,top,stretch,rotor,load,speed,velocity;
    double balance,update,discrepancy,clipped,reason,drive,watch,traction;
    double authorized,clamp,lag,delay,alive,actual,rotor_work,electrical;
};
struct Stand {
    Trial v;
    EJMode p{};
    EJStore memory{};
    effort::Drive legacy{};
    effort::Stand body{};
    effort::Capture sensor{};
    torque_guard::Monitor monitor{};
    double h=0.,scale=0.,speed=0.;
    double energy=0.;
    int trigger=0,seen=0;
    double pitch=0.;
    // One bounded local queue for the declared command delay.
    struct Entry { double requested,accepted; } held{},queue[64]{};
    explicit Stand(Trial settings):v(settings) {
        effort::Setting s;
        s.method=2;s.guard=7;s.KT=v.KT;s.gear=v.gear;s.limit=v.cap_A;
        s.efficiency=v.eff;s.authority_eta=v.eta;
        s.J=v.J;s.mass=v.mass;s.rotor=v.rotor;
        s.stiffness=v.frequency;s.zeta=v.zeta;s.fixture=v.fixture;
        s.play=v.gap;s.drag=v.drag;
        s.span=v.span;s.sensitivity=v.conversion;s.noise=v.noise;
        s.bias=v.zero;s.moment_gain=v.gain;
        s.flat=6.*.37/s.sensitivity+.00025*v.scale*s.nominal();
        pitch=effort::tau/(4096.*v.gear);
        body.setup(s);legacy.setup(s);
        sensor.channel.seed=uint32_t(v.seed);
        scale=v.KT*v.gear;
        need(v.law>=0 && v.law<=2 && v.parts>=1. && v.parts<=12. &&
             v.delay>=0 && v.delay<=63 && v.units>0. && v.scale>=v.cap_A &&
             v.stage>=20 && v.fault>=0 && v.fault<=8,"task configuration");
        p={float(s.cap()),float(v.eta),float(v.precision),float(v.kp),
           float(v.ki),float(v.track),float(v.breakaway),float(v.lead),float(v.inertia)};
        need(ej_profile(&p),"effort law values");
        h=dt/v.parts;
    }
    // Read two separate ideal quantized encoders for the old mechanical
    // guard. Their installation on a real mechanism remains an open item.
    double check_task(int k,const double *command,Readings& y) {
        const auto &s=body.s;
        auto& z=body.body;
        int fault=k>=v.stage?int(v.fault):0;
        double time=k*dt;
        double q0=s.position(z.rotor.q);
        double q1=std::nearbyint(z.output.q*8192./effort::tau)*(effort::tau/8192.);
        if(fault==5)q1+=.010;
        if(fault==6)q0=0.;
        double link=sensor.torque;
        double origin=sensor.estimated;
        if(fault==1)link=-link;
        if(fault==2 || fault==4)link*=.5;
        if(fault==4)origin*=.5;
        sensor.drop=fault==3;
        if(sensor.ready!=seen) {
            monitor.append({sensor.angle,link,origin},s.window,.1*s.J,v.eta,pitch,
                           s.flat,s.relative,s.inertia_error,0.);
            seen=sensor.ready;
        }
        bool loose=std::abs(std::remainder(q0-q1,effort::tau))*v.gear>364.*effort::tau/65536.;
        bool lost=k>=20 && (!seen || time-sensor.last>.00020834);
        int status=(lost?1:0)|(sensor.channel.overload?2:0)|(monitor.flag?4:0)|(loose?8:0);
        if(fault==7)status|=16;
        if(fault==8)status|=32;
        if(!trigger)trigger=status;
        y.target=command[0];y.feedback=link;y.estimated=origin;y.age=time-sensor.at;
        y.angle=q0;y.output=q1;y.watch=monitor.worst;
        if(trigger)return 0.;
        // No request may be issued before the first observation.
        if(!seen && command[0]!=0.){trigger=1;return 0.;}
        if(v.law==0.) {
            // The legacy fixture holds a requested value inside Drive.
            // Its internal two ticks of transport are replaced below by
            // one common delay for all three candidates.
            legacy.clock(k,command[0],q0,q0,link,origin,false,y.age);
        }
        if(k%10==0) {
            double next=command[0];
            if(v.law==0.)next=legacy.request;
            if(v.law==2.) {
                EJWord m{unsigned(k/10),1u,1u,float(command[0]),float(command[1]),
                         float(command[2]),float(link)};
                if(ej_update(&p,&m,&memory)){
                    trigger=int(memory.error)*1024;return 0.;
                }
                next=memory.last;
            }
            held=Entry{command[0],next};
        }
        queue[k&63]=held;
        Entry candidate=queue[(k+64-int(v.delay))&63];
        auto limits=torque_guard::authority(candidate.requested,v.eta,s.cap());
        // No shared rounding routine with the controller.
        double value=limits.clamp(candidate.accepted);
        need(std::abs(candidate.accepted-value)<=s.cap()*1.e-6,"command outside authority");
        int raw=int(std::nearbyint(value/scale*v.units));
        int cap=int(std::floor(v.cap_A*v.units));
        int target=int(std::nearbyint(candidate.requested/scale*v.units));
        int encoded=trim::encode(target,std::clamp(raw,-cap,cap),trim::profile(v.eta),cap);
        y.sent=held.accepted;y.constrained=value;
        y.clamp=raw!=encoded;
        y.authorized=target/v.units;
        y.delivered=encoded/v.units;
        y.clipped=v.law==0.?legacy.trimmed:memory.clipped;
        return y.delivered;
    }
    void update(rotary::Axis& axis,int k,const double *command,Readings& out) {
        auto& z=body.body;
        double request=check_task(k,command,out);
        auto &t=axis.settings;
        const double rate=z.rotor.w*v.gear;
        double alpha=(rate-speed)/dt;
        double now=dt*k;
        speed=rate;
        double at=z.rotor.q*v.gear;
        bench::Record m{};
        if(!trigger) {
            m=axis.next(at,speed,alpha,request,t.V,t.V);
            if(axis.fault)trigger=128;
            if(m.peak>t.current_limit)trigger|=256;
        }
        out.average=m.q;out.peak=m.peak;out.indicated=m.read_q;out.normal=m.read_u;
        out.force=m.torque;out.amplitude=m.instant;out.volts=m.net_W;
        out.thermal=m.dissipated_W;out.shaft=m.shaft_W;out.balance=m.balance;
        out.reason=trigger;out.drive=axis.fault;out.alive=!trigger;
        out.lag=m.limited;out.delay=v.delay;
        double estimated=0.;
        if(!trigger) {
            // Estimate shaft moment from the measured vector and the
            // calibrated field map without using its physical counterpart.
            auto& r=axis.pulse->state.h;
            auto pattern=ep_surface(&axis.pulse->plan,r.angle);
            estimated=scale*(pattern.x*m.read_q+pattern.y*m.read_u);
            out.actual=axis.pulse->state.prep.target;
        }
        double applied=m.torque*v.gear;
        out.input=applied;
        energy+=dt*m.shaft_W;
        for(int j=0;j<int(v.parts);++j) {
            double before=body.reaction(),transmission=body.link();
            body.step(applied,0.,h);
            double measured=.5*(transmission+body.link());
            double truth=.5*(before+body.reaction());
            sensor.advance(now+(j+1)*h,measured,estimated,body.s.position(z.rotor.q),body.s);
            out.link+=measured/v.parts;
            out.reaction+=truth/v.parts;
            out.top=std::max(out.top,std::abs(body.reaction()));
        }
        out.stretch=z.rotor.q-z.output.q;out.rotor=z.rotor.q;
        out.load=z.output.q;out.velocity=z.output.w;out.speed=z.rotor.w;
        out.update=body.mech_error;
        out.discrepancy=energy-z.drive;
        out.traction=z.transmission;
        out.rotor_work=z.drive;out.electrical=energy;
    }
};
}
extern "C" int joint_task(const rotary::Buffers *rotor,const double *t,int size,
               const double *command,int n,int cols,double *results,int width) {
    try{
        if(n<=0 || n>200000 || width*sizeof(double)!=sizeof(joined::Readings) || cols!=3)return -2;
        rotary::Axis axis(*rotor);
        joined::Stand joint(rotary::load<joined::Trial>(t,size));
        for(int j=0;j<n;j++) {
            joined::Readings r{};
            joint.update(axis,j,command+cols*j,r);
            std::memcpy(results+j*width,&r,sizeof(r));
        }
        return 0;
    }catch(const std::exception &ex) {
        std::fprintf(stderr,"outer fixture: %s\n",ex.what());
        return -1;
    }
}

#include "joint_reference.hpp"
