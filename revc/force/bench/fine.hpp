#pragma once
#include "base.hpp"

namespace touch {
// A supplementary voltage command. Use the motor angle and force
// estimate already available at the previous sampling boundary. No
// physical contact state or realised electrical parameters enter here.
struct Fine {
    const Loop& c;
    const double smooth,watch,roll;
    double middle=0.;
    double zero=0., last=0., scale=0., first=0., second=0., speed=0.;
    double err=0., travel=0., arm=0., low_x=0.;
    bool pressed=false, on=false, blocked=false, full=false, ready=false;
    std::array<double,33> queue{};
    bool light=false;
    int clock=0;
    std::array<double,33> memory{};
    double slow_t=0.,slow_e=0.,fast_t=0.,fast_e=0.,starting=0.;
    // Update sensitivity only from changes correlated with our own command.
    // Exclude absolute offset and filter out most of the fast modes.
    void learn(double step,double sensed) {
        memory[clock]=step;
        double ref=memory[(clock+33-int(c.fine_wait))%33];
        double deviation=ref-sensed;
        const double lp=-std::expm1(-tau*dt*65.), hp=-std::expm1(-tau*dt*6.);
        fast_t+=lp*(ref-fast_t);
        fast_e+=lp*(deviation-fast_e);
        slow_t+=hp*(fast_t-slow_t);
        slow_e+=hp*(fast_e-slow_e);
        double x=(fast_t-slow_t)/c.fine_span, y=(fast_e-slow_e)/c.fine_span;
        double descent=clamp(x*y/(.25+x*x),-.30,.30);
        scale=clamp(scale+starting*c.fine_learn*dt*descent,.69*starting,1.56*starting);
    }
    explicit Fine(const Loop& law) :c(law),smooth(-std::expm1(-tau*dt*c.fine_filter)),
        watch(-std::expm1(-tau*dt*c.fine_hz)),
        roll(c.fine_roll ? -std::expm1(-tau*dt*c.fine_roll) : 1.) {
        require(c.fine_roll>=0. && c.fine_roll<=8000., "secondary pressure filter");
        require(c.fine_gain>=0. && c.fine_gain<=5000. &&
           c.fine_filter>0. && c.fine_filter<=8000. && c.fine_hz>0. && c.fine_hz<=8000. &&
           c.fine_bound>=0. && c.fine_bound<=12. && (!c.fine_gain || c.fine_bound)
           && whole(c.fine_lag,0,32) && whole(c.fine_steps,4,65536) && c.fine_trip>0. &&
           c.fine_touch>=0. && c.fine_touch<=5000. && c.fine_plan>=0. && c.fine_plan<=1. &&
           whole(c.fine_wait,0,32) && c.fine_learn>=0. && c.fine_learn<=150. &&
           (!c.fine_learn || (c.fine_span>=1.e-4 && c.fine_span<=.045)), "fine drive parameters");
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
            light=c.fine_touch && zero<=.1;
            if(light) scale=c.fine_touch;
            first=second=speed=err=middle=0.;
            clock=0;
            queue.fill(0.);
            memory.fill(0.);
            starting=scale;
            slow_t=slow_e=fast_t=fast_e=0.;
        }
        blocked|=!valid || zero<=0. || target<=0. || abs(target-zero)>.045 ||
                    abs(measured-target)>c.fine_trip;
        ready=!blocked;
        if(!ready) return 0.;
        if(c.fine_learn && !light) learn(target-zero,measured-zero);
        first+=smooth*(target-zero-first);
        double v=smooth*(first-second)/dt;
        second+=dt*v;
        double a=(v-speed)/dt;
        speed=v;
        if(c.fine_roll) middle+=roll*(target-measured-middle);
        else middle=target-measured;
        double change=watch*(middle-err);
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
