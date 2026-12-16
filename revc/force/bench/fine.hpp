#pragma once
#include "base.hpp"

namespace touch {
// A supplementary voltage command. Use the motor angle and force
// estimate already available at the previous sampling boundary. No
// physical contact state or realised electrical parameters enter here.
struct Fine {
    const Loop& c;
    const double smooth,watch;
    double zero=0., last=0., scale=0., first=0., second=0., speed=0.;
    double err=0., travel=0., arm=0., low_x=0.;
    bool pressed=false, on=false, blocked=false, full=false, ready=false;
    std::array<double,33> queue{};
    int clock=0;
    explicit Fine(const Loop& law) :c(law),smooth(-std::expm1(-tau*dt*c.fine_filter)),
        watch(-std::expm1(-tau*dt*c.fine_hz)) {
        require(c.fine_gain>=0. && c.fine_gain<=5000. &&
           c.fine_filter>0. && c.fine_filter<=8000. && c.fine_hz>0. && c.fine_hz<=8000. &&
           c.fine_bound>=0. && c.fine_bound<=12. && (!c.fine_gain || c.fine_bound)
           && whole(c.fine_lag,0,32) && whole(c.fine_steps,4,65536) && c.fine_trip>0. &&
           c.fine_plan>=0. && c.fine_plan<=1., "fine drive parameters");
    }
    double execute(double enable,double target,double measured,double position,bool valid) {
        require(whole(enable,0,1) && (!enable || c.fine_gain),"fine mode selection");
        full=false;
        if(!enable) {
            // Retain the unloaded end of the compression measurement.
            // Freeze before traversing the band around our 1 gf touch.
            if(valid && target>0. && target<.012 && measured>.003 && measured<.016) {
                if(!pressed) low_x=position;
                low_x+=.012*(position-low_x);
                pressed=true;
            }
            if(target<=0.) pressed=false;
            ready=blocked=on=false;
            last=target;
            return 0.;
        }
        if(!on) {
            zero=last;
            on=true;
            travel=zero>1. && pressed ? clamp((position-low_x)/(zero-.00980665),0.,.004) : 0.;
            scale=c.fine_gain*clamp(1.+c.fine_load*(travel-.000775),.42,2.6);
            first=second=speed=err=0.;
            clock=0;
            queue.fill(0.);
        }
        blocked|=!valid || zero<=0. || target<=0. || abs(target-zero)>.045 ||
                    abs(measured-target)>c.fine_trip;
        ready=!blocked;
        if(!ready) return 0.;
        first+=smooth*(target-zero-first);
        double v=smooth*(first-second)/dt;
        second+=dt*v;
        double a=(v-speed)/dt;
        speed=v;
        double change=watch*(target-measured-err);
        err+=change;
        double drive=scale*(c.fine_ff*second+c.fine_vel*v+c.fine_acc*a+
                           c.fine_p*err+c.fine_d*change/dt);
        full=abs(drive)>c.fine_bound;
        double code=c.fine_steps*clamp(drive/c.fine_bound,-1.,1.);
        queue[clock]=std::nearbyint(code)*c.fine_bound/c.fine_steps;
        double out=queue[(clock+33-int(c.fine_lag))%33];
        clock=(clock+1)%33;
        return out;
    }
};
} // namespace touch
