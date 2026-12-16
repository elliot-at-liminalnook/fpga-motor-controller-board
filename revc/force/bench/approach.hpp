#pragma once
#include "pickup.hpp"

namespace touch {
// A freely moving part picks up momentum when one side arrives early.
// Let the second side continue exploring. Limit the first side until
// both have felt contact. No access to true position or force.
struct Approach {
    const Routine& c;
    struct Indication {
        double count=0.,impulse=0.,mean=0.;
        bool latched=false;
        void read(const Routine& law,double measured) {
            mean+=(measured-mean)*(dt/law.rendezvous_s);
            count=measured>=law.detect_N ? count+dt : 0.;
            // Only a sustained excess over the noise allowance counts.
            impulse=max(0.,impulse+(measured-law.detect_N)*dt);
            if(count+1.e-13>=law.confirm_s && impulse>=law.budget_Ns) latched=true;
        }
    } a,b;
    double elapsed=0.,shared=0.,ready=0.;
    bool permit=false,denied=false,together=false;
    explicit Approach(const Routine& law) : c(law) {
        require(c.entry_ff>=0. && c.rendezvous_s>=dt && c.rendezvous_N>=0. && whole(c.wait_seek,0.,1.)
                && whole(c.origin,0.,1.) && whole(c.landing,0.,2.) && c.probe_scale>0. && c.budget_Ns>=0.
                && c.probe_N>0. && c.probe_N<=c.entry_cap && c.detect_N>0. && c.confirm_s>=dt
                && c.gentle_N>=0. && c.gentle_N<c.entry_cap && c.wait_s>=0.
                && c.ease_s>=dt && c.ready_s>=dt && c.ready_N>0.,
                "two-sided light approach");
    }
    void set(Frame& x,Frame& y,double l,double r) {
        if(!c.landing || permit) return;
        a.read(c,l); b.read(c,r);
        if(a.latched && b.latched) {
            if(!c.rendezvous_N || min(a.mean,b.mean)>=c.rendezvous_N || together) {
                elapsed+=dt;
                together=together || elapsed>=c.wait_s;
            } else elapsed=0.;
            if(together) {
                const double t=clamp((elapsed-c.wait_s)/c.ease_s,0.,1.);
                shared=t*t*(3.-2.*t);
            }
        }
        ready=min(l,r)>=c.ready_N ? ready+dt : 0.;
        if(x.target>c.entry_cap) {
            if(shared==1. && ready+1.e-13>=c.ready_s && !denied) {
                permit=true;
                return;
            }
            denied=true;
        }
        if(denied) {
            x.target=y.target=0.;
            x.withdraw=y.withdraw=1.;
            return;
        }
        const double gentle=min(c.gentle_N,x.target);
        const double wanted=shared==1. ? x.target : gentle+shared*(x.target-gentle);
        const double search=c.landing==2. ? min(x.target,c.probe_N) : x.target;
        x.target=a.latched ? wanted : search;
        y.target=b.latched ? wanted : search;
    }
    double scale(bool left) const {
        bool waiting=c.wait_seek && !together;
        return c.landing==2. && (waiting || !(left ? a : b).latched) && !denied ? c.probe_scale : 0.;
    }
    void report(Capture& p) const {
        p.land_a=a.latched;
        p.land_b=b.latched;
        p.joined=shared;
        p.denied=denied;
    }
};
} // namespace touch
