#pragma once
#include <cmath>
#include <algorithm>
#include <stdexcept>

// Differential response in equivalent current units. A shunt with transfer
// inductance presents i + (L/R)di/dt. An optional buffered single pole
// precedes a first-order amplifier. Input is linear within each substep.
// The input filter is conceptual. It assumes no gain change or loading.
namespace inline_shunt {
struct Receiver {
    double tau_l=0.,filter=0.,amp=150e-9;
    double x=0.,y=0.;
    void setup(double L,double R,double pole,double lag) {
        if(!(R>0. && L>=0. && pole>=0. && lag>0.))
            throw std::logic_error("shunt receiver");
        tau_l=L/R;filter=pole;amp=lag;x=0.;y=0.;
    }
    void step(double lo,double hi,double dt,bool freeze=false) {
        if(dt<1.e-15)return;
        double slope=(hi-lo)/dt;
        double a=-std::expm1(-dt/amp);
        double offset=(tau_l-filter)*slope;
        double transient=filter>0. ? x-lo-offset:0.;
        double residual=0.;
        if(filter>0.) {
            double e=-std::expm1(-dt/filter);
            if(std::abs(filter-amp)<=amp*1.e-7)
                residual=transient*(dt/amp)*(1.-a);
            else residual=transient*(a-e)*filter/(filter-amp);
            x=hi+offset+transient*(1.-e);
        } else x=hi+offset;
        if(!freeze)y+=(lo+offset-y)*a+slope*(dt-amp*a)+residual;
    }
};
struct Monitor {
    Receiver model;
    double held=0.,until=-1.,last=-1.,previous=-1.,pulse=0.,rearm=3.e-6;
    double max_step=0.,peak=0.,voltage=0.,amps=0.;
    unsigned edges=0,close=0,suppressed=0,captured=0,present=0,inside=0;
    int behavior=0;
    // 0 no output hold, 1 hold output only, 2 hold amplifier state.
    void prepare(int mode,double hold_s,double reset_s) {
        if(!(mode>=0 && mode<=2 && hold_s>=0. && hold_s<reset_s))
            throw std::logic_error("hold assumptions");
        behavior=mode;pulse=hold_s;rearm=reset_s;
    }
    double read(double t) const {
        return behavior && t+1.e-14<until ? held:model.y;
    }
    void ramp(double t,double duration,double start,double end) {
        if(duration<1.e-15)return;
        double split=std::clamp(until-t,0.,duration);
        double middle=start+(end-start)*split/duration;
        if(split>0.)model.step(start,middle,split,behavior==2);
        if(duration>split)model.step(middle,end,duration-split);
        peak=std::max(peak,std::abs(read(t+duration)));
    }
    void advance(double t,double dt,double current,double node,double bus,bool conducting) {
        const bool crossing=(voltage>.5*bus)!=(node>.5*bus);
        if(crossing) {
            // A newly commanded transistor forces the voltage at turn-on.
            // During dead time the winding current charges the switch node.
            double f=conducting ? 0.:std::clamp((.5*bus-voltage)/(node-voltage),0.,1.);
            double mid=amps+(current-amps)*f;
            double edge=t+dt*f;
            ramp(t,dt*f,amps,mid);
            ++edges;
            if(edge-previous<3.e-6)++close;
            previous=edge;
            if(behavior && edge-last+1.e-14>=rearm) {
                held=model.y;
                until=edge+pulse;
                last=edge;
                ++present;
            } else if(behavior)++suppressed;
            ramp(edge,dt*(1.-f),mid,current);
        } else ramp(t,dt,amps,current);
        amps=current;voltage=node;
    }
    double sample(double t) {
        ++captured;
        if(behavior && t+1.e-14<until)++inside;
        double v=read(t);
        max_step=std::max(max_step,std::abs(v-model.y));
        return v;
    }
};
} // namespace inline_shunt
