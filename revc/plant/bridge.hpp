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
struct Holdoff {
    bool state=false,pending=false;
    double left=0.;
    unsigned swallowed=0;
    bool update(bool next,double rising,double falling,double ns) {
        if (next!=pending) {
            if (pending && !state) ++swallowed;
            pending=next;
            left=next?rising:falling;
        }
        if (pending!=state) {
            if (left<.5*ns) state=pending;
            else left-=ns;
        }
        return state;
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
    double shunt_uOhm=500.;
    void update(unsigned index,const Options& opt,unsigned raw,bool allow,bool block,
                bool enable,double i,double dt_ns) {
        bool low_raw=allow && (raw&1), high_raw=allow && (raw&8);
        double slew=opt.tau_ns>0 ? -std::expm1(-dt_ns/opt.tau_ns) : 1.;
        bool delay_lo=cap[0].update(low_raw,slew,opt.rise,opt.fall);
        bool delay_hi=cap[1].update(high_raw,slew,opt.rise,opt.fall);
        bool inhibit_lo=block || high_raw || delay_hi;
        bool inhibit_hi=block || low_raw || delay_lo;
        bool want[2]={enable && low_raw && delay_lo && !inhibit_lo,
                      enable && high_raw && delay_hi && !inhibit_hi};
        for (int s=0;s<2;s++) {
            const auto& device=sites[index][s];
            bool old=gate[s].state;
            bool next=opt.pin_only
                ? (enable && allow && !block && (raw&(s?8:1)))
                : gate[s].update(want[s],
                    opt.driver_ns+opt.turn_on_scale*interpolate3(device.on,i),
                    opt.driver_ns+opt.turn_off_scale*interpolate3(device.off,i),dt_ns);
            gate[s].state=next;
            if (next && !old) {
                ++on_events;
                if ((s && i>0) || (!s && i<0)) {
                    ++hard_events;
                    // A separate diagnostic, never added to the C*V^2 estimate.
                    energy_events_uJ+=interpolate3(device.excess_uJ,i);
                }
            }
        }
        low=gate[0].state;
        high=gate[1].state;
        if (high && low) throw std::logic_error("simultaneous conduction commands");
    }
    double sense(unsigned index,const Options& opt,double i,double dt_ns) {
        const Site& contact=sites[index][high || (!low && i<0)];
        shunt_uOhm=opt.sense==Options::COLD ? contact.cold_uOhm :
                   opt.sense==Options::HOT ? contact.hot_uOhm : 500.;
        // 10 ohms on each input, differential 1 nF. At positive phase
        // current the analog input is negative. Comparator has 10 ohm/220 pF.
        input_mv+=(-i*shunt_uOhm*.001-input_mv)*(-std::expm1(-dt_ns/20.));
        oc_A+=(i-oc_A)*(-std::expm1(-dt_ns/2.2));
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
    unsigned step(unsigned gates,bool allow,bool block,bool wake,
                  const double* phase,double dt_ns) {
        conducting=0;
        for (unsigned j=0;j<6;j++) {
            int shift=(j/3)*6+(j%3);
            auto& leg=legs[j];
            leg.update(j,opt,(gates>>shift)&9,allow,block,wake,phase[j],dt_ns);
            if (leg.high) conducting|=8<<shift;
            if (leg.low) conducting|=1<<shift;
        }
        return conducting;
    }
    unsigned read(const double* phase,double* sensors,double dt_ns) {
        unsigned health=3;
        for (unsigned j=0;j<6;j++) {
            sensors[j]=legs[j].sense(j,opt,phase[j],dt_ns);
            if (!legs[j].ok) health&=~(1u<<(j/3));
        }
        return health;
    }
};
} // namespace bench
