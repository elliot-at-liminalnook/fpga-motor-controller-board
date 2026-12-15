#pragma once
#include "effort.hpp"
#include "motor.hpp"
#include "trim.hpp"
#include <iostream>
#include <iomanip>

// Common output torque fixture for transistor-level timing comparisons.
// One instance per axis. The outer controller is ordinary host C++.
// It reads the decoded torque-producing current from the control path.
namespace dyno {
struct Fixture {
    effort::Stand stand;
    effort::Drive task;
    effort::Capture sensor;
    torque_guard::Monitor watch;
    int mode=0,guard=0,updates=0,stage=-1,reason=0;
    double target=0.,estimated=0.,angle=0.,u=0.,seen=0.,recorded=0.;
    double start=0.,nominal=0.,change=0.,level=0.,Hz=50.;
    double time=0.,peak=0.,moment=0.,shaft=0.,flow=0.,limit_error=0.;
    std::string event;
    int last=-1,quantized=0,source_word=0;
    double wire_A=0.,high[3]{},low[3]{},current[3]{},previous[3]{},voltage[3]{};
    double balance=0.,link_error=0.,copper=0.,electronics=0.;
    int transmit(int k,int proposed,double units_per_amp) {
        source_word=0;
        wire_A=proposed/units_per_amp;
        if(k<2 || !(guard&1) || task.trip>=0)return proposed;
        int target=int(std::nearbyint(requested(((k-2)/10)*10*effort::h)*units_per_amp/nominal));
        source_word=target;
        int cap=int(std::nearbyint(stand.s.limit*units_per_amp));
        int safe=trim::encode(target,proposed,trim::profile(stand.s.authority_eta),cap);
        if(safe!=proposed)++quantized;
        wire_A=safe/units_per_amp;
        return safe;
    }
    void read(std::istream& in,drive::Motor& machine,double cap,double span,double bus) {
        auto& p=machine.p;
        effort::Setting s;
        s.J=p.inertia;s.KT=p.Kt;s.gear=p.gear;s.authority_eta=p.efficiency;
        s.limit=cap;s.bus=bus;
        int loss;
        if(!(in>>mode>>guard>>level>>change>>s.play>>s.fixture>>s.noise>>loss>>s.drag
              >>s.span>>s.sensitivity>>event>>stage>>Hz))
            throw std::invalid_argument("dynamometer arguments");
        effort::need(std::abs(level)+std::abs(change)<=cap*s.nominal() && stage>=20 &&
               (loss==0 || loss==1) && (mode==0 || mode==2) && Hz>0. && Hz<=250.,
               "dynamometer scale");
        s.play*=effort::pi/180.;s.efficiency=loss ? p.efficiency:1.;
        s.method=mode;s.guard=guard;s.ki=5.;s.kp=.05;
        s.flat=6.*.37/s.sensitivity+.00025*span*s.nominal();
        machine.p.efficiency=1.;
        stand.setup(s);task.setup(s);
        nominal=s.nominal();start=.060;
    }
    double requested(double at) const {
        double x=std::clamp((at-.005)/.035,0.,1.);
        return level*x*x*(3.-2.*x)+(at+1.e-12>=start ?
               change*std::sin(effort::tau*Hz*(at-start)):0.);
    }
    // The caller supplies current indicated by the preceding control frame
    // and the most recently available output angle, in radians.
    double begin(int k,double indicated,double load_q) {
        using namespace effort;
        auto& s=stand.s;
        const bool inject=k>=stage;
        time=h*k;
        peak=moment=shaft=flow=0.;
        for(int j=0;j<3;++j)low[j]=high[j]=current[j]=voltage[j]=0.;
        const double pitch=effort::tau/(4096.*s.gear);
        angle=s.position(stand.body.rotor.q);
        estimated=nominal*indicated;
        sensor.drop=inject && event=="missing";
        seen=sensor.torque;
        recorded=sensor.estimated;
        if(inject && event=="invert")seen=-seen;
        if(inject && event=="half")seen*=.5;
        if(inject && event=="common") {seen*=.5;recorded*=.5;}
        if(sensor.ready!=updates) {
            watch.append({sensor.angle,seen,recorded},s.window,.1*s.J,s.authority_eta,pitch,
                        s.flat,s.relative,s.inertia_error,0.);
            updates=sensor.ready;
        }
        if(k%10==0)target=requested(time);
        bool lost=k>=20 && (!sensor.ready || time-sensor.last>.00020834);
        bool disagreement=std::abs(std::remainder(angle-load_q,effort::tau))*s.gear>364.*effort::tau/65536.;
        int faults=(lost ? 1 : 0) | (sensor.channel.overload ? 2 : 0) |
                   (((guard&2) && watch.flag) ? 4 : 0) | (((guard&4) && disagreement) ? 8 : 0);
        u=task.clock(k,target,angle,angle,seen,recorded,faults!=0,time-sensor.at);
        if(task.trip==k)reason=faults;
        if(k>=2 && (guard&1) && task.trip<0) {
            const double t=requested(((k-2)/10)*10*h);
            double x=t<0. ? -u:u;
            limit_error=std::max({limit_error,std::abs(t)*s.authority_eta-x,x-std::abs(t)/s.authority_eta});
            need(limit_error<1.e-10,"uncontrolled force correction");
        }
        return u/nominal;
    }
    // Advance the mechanical load with electromagnetic torque calculated
    // by the physical winding model. Replace its imposed shaft trajectory.
    void advance(drive::Motor& motor,double dt,unsigned switches) {
        using namespace effort;
        auto& y=stand;
        double m=motor.output_Nm;
        double load=y.reaction(),transmitted=y.link();
        y.step(m,0.,dt);
        for(int j=0;j<3;++j) {
            if(switches&(1u<<j))low[j]+=dt/h;
            if(switches&(8u<<j))high[j]+=dt/h;
            current[j]+=.5*(previous[j]+motor.i[j])*dt/h;
            previous[j]=motor.i[j];
            voltage[j]+=motor.winding_v[j]*dt/h;
        }
        const auto& e=motor.e;
        copper=e.winding;
        electronics=e.electric_losses()-e.winding-e.wire;
        balance=e.dc-e.electric_losses()-e.floating-motor.field()-e.shaft;
        link_error=e.shaft-y.body.drive;
        double measured=.5*(transmitted+y.link());
        time+=dt;
        sensor.advance(time,measured,estimated,y.s.position(y.body.rotor.q),y.s);
        shaft+=dt*measured/h;
        moment+=dt*.5*(load+y.reaction())/h;
        flow+=dt*m/h;
        peak=std::max(peak,std::abs(y.reaction()));
        motor.joint.q=y.body.rotor.q;
        motor.joint.w=y.body.rotor.w;
    }
    void report(const std::string& key,unsigned axis,int k,double actual,double reading,
                double phase_peak,bool active,unsigned bits,double supplied,int timed=0,unsigned parse=0,
                unsigned control=0,unsigned edges=0) {
        auto& b=stand.body;
        effort::need(std::abs(time-(k+1)*effort::h)<1.e-11,"load trace timing");
        effort::need(std::abs(nominal*actual-flow)<1.e-7,"q current to shaft");
        if(active)last=k;
        std::cout<<key<<" "<<axis<<" "<<k<<" "<<target<<" "<<u<<" "<<actual<<" "<<reading
            <<" "<<phase_peak<<" "<<flow<<" "<<shaft<<" "<<moment<<" "<<peak<<" "<<seen
            <<" "<<recorded<<" "<<b.rotor.q<<" "<<b.rotor.w<<" "<<b.output.q<<" "<<b.output.w
            <<" "<<stand.mech_error<<" "<<task.trip<<" "<<reason<<" "<<watch.worst
            <<" "<<task.trimmed<<" "<<active<<" "<<bits<<" "<<supplied<<" "<<timed<<" "<<quantized
            <<" "<<parse<<" "<<control<<" "<<edges<<" "<<wire_A<<" "<<source_word
            <<" "<<balance<<" "<<link_error<<" "<<copper<<" "<<electronics;
        for(auto* column:{current,voltage,high,low})
            for(int j=0;j<3;++j)std::cout<<" "<<column[j];
        std::cout<<"\n";
    }
};
} // namespace dyno
