#pragma once
#include <limits>
#include "base.hpp"
#include "control.hpp"
#include "../../plant/motor.hpp"

namespace touch {
// Independent phase-domain integration during each mechanical interval.
// This uses the original Revision C floating-neutral / pole charge model.
struct Switched {
    const World& w;
    const Loop& c;
    drive::Motor motor;
    struct Event { double t; unsigned open,close; };
    std::array<Event,120> events{};
    unsigned used=0, next=0;
    unsigned gates=56;   // initial high all three, no line voltage
    double now=0., previous=-1., high=0., low=0., largest=0.;
    int near=0, count=0;
    double charge=0., diode=0., closest=1.;
    const bool active;
    explicit Switched(const World& world, const Loop& loop, Vector start)
        : w(world), c(loop), active(w.switched!=0.) {
        if(!active) return;
        require(w.switched==1. && c.drive!=0. && w.pole_nf>=0.
            && w.pole_nf<=50. && w.switch_r>=0. && w.feed>=w.switch_r
            && w.prop_ns>=0. && w.aperture_ns>=0. && whole(w.edge_steps,1,16),
            "switch model settings");
        auto& p=motor.p;
        p.mode=drive::Spec::DYNO;
        p.R=w.r; p.L=w.l; p.Kt=w.kt;
        p.gear=1.; p.efficiency=1.; p.viscous=0.;
        p.poles=int(w.poles); p.pole_C=w.pole_nf*1.e-9;
        p.switch_R=w.switch_r; p.shunt_R=0.; p.wire_R=w.feed-w.switch_r;
        p.diode_V=w.diode; p.diode_R=w.switch_r;
        p.check();
        motor.i=start.phases();
        motor.caps.v.fill(w.bus);
    }
    void begin(const Drive& drive) {
        used=next=0;
        now=0.; high=-1.e10; low=1.e10; largest=0.; near=count=0; closest=1.;
        previous-=dt;
        if(drive.stop) {gates=0; return;}
        require(gates==56, "incomplete carrier");
        double period=dt/c.carrier;
        for(int cycle=0;cycle<int(c.carrier);++cycle) {
            double base=period*cycle+w.prop_ns*1.e-9;
            for(unsigned j=0;j<3;++j) {
                double hi=.5*period*drive.duty(cycle,j);
                double down=base+hi+(j==0 ? w.skew_ns*1.e-9 : 0.);
                double up=base+period-hi;
#ifdef FORCE_CLOCKED
                // External edges relative to the observed valley strobe.
                // w.prop_ns is the additional driver latency. w.dead
                // gives total effective blanking including digital time.
                down+=2./36000000.;
                up+=3./36000000.;
#endif
                require(down>period*cycle && down+w.dead<up && up+w.dead<period*(cycle+1),
                        "transition timing");
                events[used++]={down,8u<<j,0};
                events[used++]={down+w.dead,0,1u<<j};
                events[used++]={up,1u<<j,0};
                events[used++]={up+w.dead,0,8u<<j};
            }
        }
        std::sort(events.begin(),events.begin()+used,[](auto a,auto b){
            return a.t<b.t || (a.t==b.t && a.open>b.open);
        });
    }

    Vector winding() const {
        auto& a=motor.i;
        return {a[0],(a[1]-a[2])/root3};
    }

    void until(double end, double bus, CurrentSense& adc, double& integral) {
        while(now<end-1.e-17) {
            if(next<used && events[next].t<=now+1.e-17) {
                Event edge=events[next++];
                gates=(gates&~edge.open)|edge.close;
                require(!(gates&(gates>>3)),"overlap");
                previous=edge.t;
                continue;
            }
            double limit=next<used ? min(end,events[next].t) : end;
            double step=(limit-now)/w.edge_steps;
            for(int j=0;j<int(w.edge_steps);++j) {
                Vector initial=winding();
                motor.step(gates,bus,0.,step);
                Vector after=winding();
                if(w.inline_adc) adc.receiver.advance(motor,gates,bus,step);
                else adc.follow(initial,after,step);
                largest=max(largest,drive::maxabs(motor.i));
                integral+=step*motor.iq;
                Vector axis=Vector::axis(motor.joint.q*motor.p.poles);
                double q=after.dot(axis);
                high=max(high,max(q,motor.iq));
                low=min(low,min(q,motor.iq));
            }
            now=limit;
        }
        now=end;
    }
    double segment(double bus, CurrentSense& adc, int part, int k, double h,
                   double t, double speed, double angle, double kt) {
        motor.p.Kt=kt;
        motor.joint.q=angle/w.poles;
        motor.joint.w=speed;
        double integral=0.;
        double sampling=w.sample_phase*w.refine;
        if(part==int(sampling)) {
            until(t+(sampling-part)*h,bus,adc,integral);
            adc.sample(adc.filtered);
            double future=next<used ? events[next].t : 1.;
            double distance=max(0.,min(now-previous,future-now));
            closest=min(closest,distance);
            if(distance<w.aperture_ns*1.e-9) ++near;
            ++count;
        }
        until(t+h,bus,adc,integral);
        require(abs(now-(k+1)*h)<1.e-13,"carrier elapsed");
        return integral/h;
    }
    void verify() const {
        require(next==used && count==int(c.samples) && abs(now-dt)<1.e-12,
                "incomplete event schedule");
    }
};
} // namespace touch
