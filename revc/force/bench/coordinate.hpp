#pragma once
#include "axis.hpp"
#include "approach.hpp"

namespace touch {
// Differential feedback uses measured motor travel, not object position.
// Keep the average commanded pressure. Use only for opposed contacts,
// never for fingers supporting two independently moving objects.
class Opposed {
    const Routine& c;
    Approach contact;
    double first=0.,filtered=0.,speed=0.,alpha;
    double bias=0.,goal=0.;
    int frames=0;
public:
    explicit Opposed(const Routine& c) : c(c),contact(c),alpha(1.-std::exp(-tau*dt*c.center_hz)) {
        require(c.low_share>=0. && c.low_share<=c.balance_fraction && c.low_until>=0.
                && c.high_from>c.low_until,"pressure allocation");
        require(whole(c.common_stroke,0,1) && whole(c.common,0,1) && c.center>=0. && c.viscosity>=0. && c.center_hz>0.
             && c.balance_fraction>=0. && c.balance_fraction<1. && c.balance_limit>=0.,
             "opposed force policy");
    }
    double compression() const {
        // The differential correction relocates a free object. It does
        // not predict a change of compression of that object.
        bool busy=c.landing && (contact.shared<1. || contact.denied);
        return c.common_stroke && active() && !busy ? goal : -1.;
    }
    double forecast() const {
        return c.landing && contact.shared<1. ? c.entry_ff : 1.e5;
    }
    double scale(bool left) const { return contact.scale(left); }
    bool active() const { return c.common || c.center || c.viscosity || c.landing; }

    void steer(Frame& a,Frame& b,Feedback& l,Feedback& r,double adjustment=0.) {
        if(!active()) return;
        require(a.target==b.target && a.target>=0. && a.target<=c.limit,
             "opposed axes need equal approved pressures");
        goal=a.target;
        const double wanted=goal+adjustment;
        a.target=b.target=wanted;
        // Project the previous low-frequency drift estimates onto the
        // closing direction only. Both normal loops then get the same
        // follow motion. Local high-frequency dynamics remain separate.
        if(c.common) l.drift=r.drift=.5*(l.drift+r.drift);
        contact.set(a,b,l.est,r.est);
        double fraction=c.balance_fraction;
        if(c.low_share && goal<c.high_from) {
            // Limit the disturbance from centring relative to the
            // external task, leaving headroom for firmer manipulation.
            double t=clamp((goal-c.low_until)/(c.high_from-c.low_until),0.,1.);
            fraction=c.low_share+t*t*(3.-2.*t)*(fraction-c.low_share);
        }
        double room=min({fraction*wanted,c.balance_limit,max(0.,c.limit-wanted)});
        if(c.landing) room=contact.denied ? 0. : room*contact.shared;
        bias=clamp(c.center*filtered+c.viscosity*speed,-room,room);
        a.target-=bias;
        b.target+=bias;
    }
    void receive(const Trace& a,const Trace& b,const Loop& l,const Loop& r) {
        if(!active()) return;
        double x=.5*(a.encoder/l.kinematic-b.encoder/r.kinematic);
        if(!frames++ || (c.landing && c.origin && contact.shared<.5)) first=x;
        double change=alpha*(x-first-filtered);
        filtered+=change;
        speed+=alpha*(change/dt-speed);
    }
    void report(Capture& p) const {
        contact.report(p);
        p.separation=filtered;
        p.split_N=bias;
        p.grip_goal=goal;
    }
};
} // namespace touch
