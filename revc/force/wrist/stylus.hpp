#pragma once
#include "direction.hpp"
#include "../../plant/loadcell.hpp"
#include <array>
#include <iomanip>
#include <ostream>

namespace stylus {
struct Properties {
#define Q(name,v) double name=v;
#include "stylus.def"
#undef Q
    void read(std::istream& in) {
#define Q(name,v) if(!(in>>name) || !std::isfinite(name))throw std::invalid_argument(#name);
#include "stylus.def"
#undef Q
        if(!(carrier>.0001 && outboard>=0. && outboard<carrier && disk>=1.e-6 && centre>0. && viscous>=0. &&
            dry>=0. && yield_um>0. && stroke>0. && stop_k>0. && stop_c>=0. &&
            skin>0. && loss>=0. && back>=0. && support>0. && catch_b>=0. &&
            ohm>0. && inductance>0. && BL>0. && curve>=0. && curve<=1.3 &&
            gain>=0. && noise>=0. && sensitivity>0. && transport>=0. &&
            transport<1./7200. && pitch>=0. && pos_noise>=0. &&
            i_pitch>=0. && v_step>=0. && v_step<=.05 && v_gain>0. &&
            extra>=0. && extra<=60. && extra==int(extra) && seed>=1. && seed<=4.e9 &&
            wall>0. && drag>=0. && onset>=0. && raw_max>0. &&
            t0>=0. && t0<1. && (integration==0. || integration==1.)))
            throw std::invalid_argument("stylus assumptions");
    }
};

struct Line {
#define Y(name) double name=0.;
#include "readout.def"
#undef Y
    void write(std::ostream& out) const {
#define Y(name) if(!std::isfinite(name))throw std::logic_error(#name);out<<name<<' ';
#include "readout.def"
#undef Y
        out<<'\n';
    }
};

struct ADC {
    // Same five length-64 boxes and second averaging stage as strain::Channel.
    // Sample the continuous mechanics at 921.6 kHz, then delay one delivery.
    strain::Filter filter{};
    strain::Channel stream{};
    double step=0.,due=-1.,output=0.,next=0.;
    int serial=0;
    bool lost=false,overload=false;
    void prepare(const Properties& p) {
        stream.seed=unsigned(p.seed);
        step=p.t0;
    }
    void tick(double value,double t,double dt,const Properties& p) {
        constexpr double lsb=5.e6/128./8388608.;
        step+=dt*921600.;
        while(step>=1.) {
            step-=1.;
            double v;
            if(filter.push(cap(value,p.raw_max),v)) {
                double raw=p.sensitivity*(p.gain*v+p.zero+t*p.gradient)+stream.random()*p.noise;
                next=quantize(cap(raw,34375.),lsb)/p.sensitivity;
                overload|=(std::abs(raw)>34375.);
                due=t+p.transport-step/921600.;
            }
        }
        if(due>=0. && t>=due) {
            due=-1.;
            if(!lost){output=next;++serial;}
        }
    }
};

struct Tool {
    Properties p{};
    Servo servo{};
    Bounds guard{};
    ADC pressure{};
    strain::Channel position_noise{};
    Reading reading{};
    std::array<Reading,62> buffer{};
    Action action{};
    double time=0.,requested=0.,applied=0.,pending=0.;
    double y=0.,v=0.,z=0.,w=0.,amps=0.,stick=0.;
    double initial=0.,input=0.,copper=0.,loss=0.,rub=0.,hitting=0.;
    double support_work=0.,object_work=0.,contacts=0.;
    int first=-1;
    Line out{};
    void configure(std::istream& in) {
        p.read(in);
        servo.prepare(in);
        pressure.prepare(p);
        position_noise.seed=unsigned(p.seed)^0xbdb18d3du;
    }
    double total()const{return p.carrier+p.disk;}
    double magnetic(double x) const {
        // Position sensitivity inferred from continuous-force shape only.
        // Reuse the same constant in the back EMF and the mechanical force.
        double a=cap(x/.00475,1.);
        return p.BL*(1.-p.curve*square(a)*(.42+a*(.055+.10*a)));
    }
    double over(double x)const{return x-cap(x,p.stroke);}
    double cushion(double d)const{
        return .5*(p.skin*d*d+p.back*square(std::max(0.,d-p.support)));
    }
    double elastic(double x)const{
        return .5*(p.centre*x*x+p.stop_k*square(over(x)))+p.bias*x;
    }
    double preload()const{return p.dry?.5*stick*stick*(p.yield_um*1.e-6)/p.dry:0.;}
    double physical(double housing,double endpoint)const{
        return .5*(p.carrier*v*v+p.disk*w*w+p.wall*square(std::max(0.,z-endpoint)))+
               elastic(y-housing)+preload()+cushion(y-z);
    }
    double ground(double wall,double rate,double& drag) const {
        double d=z-wall;
        if(d<=0.){drag=0.;return 0.;}
        double slope=p.onset>0.?std::min(1.,d/p.onset):1.;
        drag=p.drag*std::max(0.,w-rate)*slope;
        return d*p.wall+drag;
    }
    double normal(double relative,double speed)const{
        return p.skin*relative+p.loss*speed+
              (relative>p.support?p.back*(relative-p.support)+p.catch_b*std::max(0.,speed):0.);
    }
    double yielding(double dx) {
        // One Maxwell slider. Energy stores up to half the breakaway
        // force times the slip distance. Excess displacement dissipates.
        if(p.dry==0.)return 0.;
        double k=p.dry/(p.yield_um*1.e-6);
        double last=stick;
        stick=cap(last+k*dx,p.dry);
        if(std::abs(stick)<p.dry || !dx)return .5*(stick+last);
        double slip=dx-(stick-last)/k;
        rub+=std::max(0.,slip*stick);
        return stick+.5*(last-stick)*std::clamp(1.-slip/dx,0.,1.);
    }
    void start(int j,double base,double wall,Action command,bool grant=true) {
        if(!j)initial=physical(base,wall)+.5*p.inductance*amps*amps;
        out=Line{};
        out.light=1.e12;
        out.j=j;
        action=command;
        pressure.lost=action.fault==1;
        double i=quantize(amps+p.i_bias,p.i_pitch);
        double sensed=quantize(y-base+p.pos_bias+p.pos_noise*position_noise.random(),p.pitch);
        int cursor=j%int(buffer.size());
        buffer[cursor]={sensed,i,pressure.output,pressure.serial};
        reading=buffer[(cursor+int(buffer.size())-int(p.extra))%buffer.size()];
        if(action.fault==2)reading.force=0.;
        if(action.fault==3)reading.force=-reading.force;
        if(action.fault==4)reading.position=-reading.position;
        if(action.fault==5)reading.amps=-reading.amps;
        requested=servo.compute(reading,command.target,j);
        double output=requested+(action.fault==6?.05:0.);
        guard.check(servo.plan,j,reading,grant && action.fault!=7,
                    command.target,requested,output,servo.command);
        applied=guard.denied>=0?0.:pending;
        pending=quantize(output,p.v_step)*p.v_gain;
        if(action.fault==8)applied+=.08;
        out.wire_A=i;
        out.blind=pressure.lost;
    }

    // Return the force tending to accelerate the carrier and the exposed
    // plate as a unit. Its negative acts on the arm's tool housing.
    double advance(double base,double rate,double wall,double wall_speed,double dt) {
        double x=y-base,u=v-rate;
        double distance=y-z,dv=v-w;
        double rate_stop=over(x)*u>0.?p.stop_c*u:0.;
        double speed_loss=p.viscous*u+rate_stop;
        double spring=p.centre*x+p.bias+p.stop_k*over(x)+speed_loss+yielding(u*dt);
        double fine=normal(distance,dv);
        double visc=p.loss*dv+(distance>p.support?p.catch_b*std::max(0.,dv):0.);
        double damping=0.,contact=ground(wall,wall_speed,damping);
        double K=magnetic(x);
        double half=.5*dt/(p.inductance+.5*dt*p.ohm);
        double midpoint=amps+half*(applied-K*u-p.ohm*amps);
        double force=K*midpoint-spring;
        amps=midpoint+(midpoint-amps);
        input+=dt*applied*midpoint;
        copper+=dt*p.ohm*square(midpoint);
        loss+=dt*(speed_loss*u+visc*dv);
        hitting+=dt*damping*(w-wall_speed);
        support_work+=dt*force*rate;
        object_work-=dt*contact*wall_speed;
        out.heavy=std::max(out.heavy,std::max(0.,distance-p.support));
        out.limit=std::max(out.limit,std::abs(over(x)));
        out.travel=std::max(out.travel,std::abs(x));
        out.max_speed=std::max(out.max_speed,std::abs(u));
        out.max_i=std::max(out.max_i,std::abs(amps));
        // The load cell also drives the retainer supporting the
        // suspension. Its co-moving mass belongs to the carrier.
        double seen=fine+p.outboard*(force-fine)/p.carrier;
        out.clip=std::max(out.clip,double(std::abs(seen)>p.raw_max));
        out.cell+=dt*seen;
        out.peak_cell=std::max(out.peak_cell,std::abs(seen));
        out.force_at_back=std::max(out.force_at_back,std::abs(fine));
        out.react=std::max(out.react,std::abs(force));
        out.direct+=dt*contact;
        out.internal+=dt*force;
        out.sensed+=dt*fine;
        out.peak=std::max(out.peak,contact);
        out.light=std::min(out.light,contact);
        if(contact>0.) {
            if(first<0)first=int(out.j);
            contacts+=dt;
        }
        out.restrained+=dt*(over(x)!=0.);
        time+=dt;
        pressure.tick(seen,time,dt,p);
        double next_v=v+(force-fine)*dt/p.carrier;
        double next_w=w+(fine-contact)*dt/p.disk;
        // With forces evaluated at the old displacement, advance with
        // the new velocity. Centring the velocity alone adds energy to
        // a spring. Keep that failed formula for a numerical regression.
        if(p.integration) {
            y+=dt*next_v;z+=dt*next_w;
        } else {
            y+=.5*dt*(v+next_v);z+=.5*dt*(w+next_w);
        }
        v=next_v;w=next_w;
        return force;
    }
    void finish(double base,double rate,double wall) {
        const auto& c=servo;
        out.mode=c.phase;out.target=action.target;
        out.request=c.command;out.voltage=applied;
        out.current=amps;out.measured=reading.amps;
        out.trip=guard.denied;out.reason=guard.reason;out.arrived=c.arrived;
        out.force=out.direct/frame;out.sensed/=frame;out.cell/=frame;
        out.indicated=reading.force;out.estimate=c.estimate;out.count=reading.serial;
        out.relative=y-base;out.speed=v-rate;out.position=reading.position;
        out.filtered=c.speed;out.goal=c.goal;
        out.face=z;out.face_w=w;out.head=y;out.head_w=v;out.base=base;out.base_w=rate;
        out.level=wall;out.coupled=out.internal/frame;
        out.electrical=input;out.copper=copper;out.winding=.5*p.inductance*amps*amps;
        out.mechanical=physical(base,wall);
        out.friction=rub;out.losses=loss;out.collision=hitting;
        out.residual=initial+input+support_work+object_work-
            (copper+loss+hitting+rub+out.mechanical+out.winding);
        out.touch=first;out.contact_time=contacts;
        out.warning=pressure.overload;
        out.arm_work=support_work;out.bench_work=object_work;
        out.controller=requested;
    }
};
} // namespace stylus
