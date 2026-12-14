#pragma once
#include "sites.hpp"
#include "permission.hpp"
#include <algorithm>
#include <cmath>

namespace bench {
inline double interpolate3(const double (&values)[3],double ampere) {
    double a=std::clamp(std::abs(ampere),15.,60.);
    if (a<30.) return values[0]+(values[1]-values[0])*(a-15.)/15.;
    return values[1]+(values[2]-values[1])*(a-30.)/30.;
}
struct Transitions {
    struct Edge { double at; unsigned mask; bool active; };
    Edge edges[24];
    unsigned before=0,count=0;
    void add(double at,unsigned mask,bool active) {
        if(count>=24 || !std::isfinite(at) || at<0.) throw std::logic_error("edge timing");
        unsigned i=count++;
        while (i && (edges[i-1].at>at ||
               (edges[i-1].at==at && !active && edges[i-1].active))) {
            edges[i]=edges[i-1]; --i;
        }
        edges[i]={at,mask,active};
    }
};
struct Holdoff {
    bool state=false,pending=false;
    double left=0.;
    unsigned swallowed=0;
    void advance(double at,double ns,unsigned bit,Transitions& changes) {
        if(pending==state || ns<0) return;
        if(left>ns) { left-=ns; return; }
        state=pending; changes.add(at+left,bit,state); left=0.;
    }
    void schedule(bool want,double at,double ns,unsigned bit,Transitions& changes,
                  double rise,double fall) {
        if(want==pending) { advance(0.,ns,bit,changes); return; }
        advance(0.,at,bit,changes);
        if(pending && !state) ++swallowed;
        pending=want;
        left=want?rise:fall;
        advance(at,ns-at,bit,changes);
    }
};
struct Options {
    double tau_ns=1000., driver_ns=90., turn_on_scale=1., turn_off_scale=1.;
    double rise=.5725, fall=.3045;
    double comparator_ns=320.;
    int corner=1; // 0 earliest, 1 nominal, 2 latest.
    enum Sense { NOMINAL,COLD,HOT } sense=NOMINAL;
    bool pin_only=false;
};
struct Leg {
    RC cap[2];
    Holdoff gate[2];
    bool high=false,low=false,ok=true;
    double input_mv=0.,oc_A=0.,over_ns=0.,energy_events_uJ=0.;
    unsigned on_events=0,hard_events=0;
    double shunt_uOhm=500.,previous_i=0.;
    void update(unsigned index,const Options& opt,unsigned raw,bool allow,bool block,
                bool enable,double i,double dt_ns,double slew,Transitions& changes) {
        bool value[2]={allow && (raw&1),allow && (raw&8)};
        double ready=0.;
        for(int s=0;s<2;s++) {
            bool old=cap[s].high;
            double start=cap[s].voltage;
            bool after=cap[s].update(value[s],slew,opt.rise,opt.fall);
            if (old!=after && opt.tau_ns>0.) {
                double edge=opt.tau_ns*(after ? std::log((1.-start)/(1.-opt.rise))
                                             : std::log(start/opt.fall));
                ready=std::max(ready,std::clamp(edge,0.,dt_ns));
            }
        }
        // For a constant input word over dt, the only possible delayed
        // transition is enable. Loss of the raw request disables immediately.
        for(int s=0;s<2;s++) {
            const auto& dev=sites[index][s];
            bool want=enable && value[s] && !block &&
                (opt.pin_only || (cap[s].high && !value[1-s] && !cap[1-s].high));
            unsigned bit=(s?8:1)<<((index/3)*6+(index%3));
            auto& g=gate[s];
            if(g.pending==want) {
                if(g.pending!=g.state) g.advance(0.,dt_ns,bit,changes);
                continue;
            }
            double on=opt.pin_only?0.:opt.driver_ns+opt.turn_on_scale*interpolate3(dev.on,i);
            double off=opt.pin_only?0.:opt.driver_ns+opt.turn_off_scale*interpolate3(dev.off,i);
            g.schedule(want,(want && !opt.pin_only)?ready:0.,dt_ns,bit,changes,on,off);
            if (want) {
                ++on_events;
                if ((s && i>0) || (!s && i<0)) {
                    ++hard_events;
                    // A separate diagnostic, never added to the C*V^2 estimate.
                    energy_events_uJ+=interpolate3(dev.excess_uJ,i);
                }
            }
        }
        low=gate[0].state;
        high=gate[1].state;
        if(high && low) throw std::logic_error("simultaneous conduction commands");
    }
    double sense(unsigned index,const Options& opt,double i,double dt_ns,unsigned state,
                 double k1,double k2) {
        const Site& contact=sites[index][(state&8) || (!(state&1) && i<0)];
        shunt_uOhm=opt.sense==Options::COLD ? contact.cold_uOhm :
                   opt.sense==Options::HOT ? contact.hot_uOhm : 500.;
        // 10 ohms on each input, differential 1 nF. At positive phase
        // current the analog input is negative. Comparator has 10 ohm/220 pF.
        // Exact exponential solution for linear current within each interval.
        double slope=(i-previous_i)/dt_ns;
        input_mv+=(previous_i*(-shunt_uOhm*.001)-input_mv)*k1
                    +slope*(-shunt_uOhm*.001)*(dt_ns-20.*k1);
        oc_A+=(previous_i-oc_A)*k2+slope*(dt_ns-2.2*k2);
        previous_i=i;
        const double* limits=oc_A<0?contact.from_A:contact.into_A;
        if (std::abs(oc_A)>limits[opt.corner]) over_ns+=dt_ns;
        else over_ns=0;
        ok=over_ns<opt.comparator_ns;
        return input_mv;
    }
};
struct Bridge {
    Options opt;
    Leg legs[6];
    unsigned conducting=0;
    Transitions moves;
    unsigned step(unsigned gates,bool allow,bool block,bool wake,
                  const double* phase,double dt_ns) {
        moves.before=conducting; moves.count=0;
        conducting=0;
        double slew=opt.tau_ns>0 ? -std::expm1(-dt_ns/opt.tau_ns) : 1.;
        for (unsigned j=0;j<6;j++) {
            int shift=(j/3)*6+(j%3);
            auto& leg=legs[j];
            leg.update(j,opt,(gates>>shift)&9,allow,block,wake,phase[j],dt_ns,slew,moves);
            if (leg.high) conducting|=8<<shift;
            if (leg.low) conducting|=1<<shift;
        }
        return conducting;
    }
    unsigned read(const double* phase,double* sensors,double dt_ns,unsigned switches=0) {
        unsigned health=3;
        double k1=-std::expm1(-dt_ns/20.),k2=-std::expm1(-dt_ns/2.2);
        for (unsigned j=0;j<6;j++) {
            int shift=(j/3)*6+(j%3);
            sensors[j]=legs[j].sense(j,opt,phase[j],dt_ns,(switches>>shift)&9,k1,k2);
            if (!legs[j].ok) health&=~(1u<<(j/3));
        }
        return health;
    }
};
} // namespace bench
