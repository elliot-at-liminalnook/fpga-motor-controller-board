#pragma once
#include "axis.hpp"
#include "pickup.hpp"

namespace touch {
// Differential feedback uses measured motor travel, not object position.
// Keep the average commanded pressure. Use only for opposed contacts,
// never for fingers supporting two independently moving objects.
class Opposed {
    const Routine& c;
    double first=0.,filtered=0.,speed=0.,alpha;
    double bias=0.,goal=0.;
    int frames=0;
public:
    explicit Opposed(const Routine& c) : c(c),alpha(1.-std::exp(-tau*dt*c.center_hz)) {
        require(whole(c.common,0,1) && c.center>=0. && c.viscosity>=0. && c.center_hz>0.
             && c.balance_fraction>=0. && c.balance_fraction<1. && c.balance_limit>=0.,
             "opposed force policy");
    }
    bool active() const { return c.common || c.center || c.viscosity; }

    void steer(Frame& a,Frame& b,Feedback& l,Feedback& r) {
        if(!active()) return;
        require(a.target==b.target && a.target>=0. && a.target<=c.limit,
             "opposed axes need equal approved pressures");
        goal=a.target;
        // Project the previous low-frequency drift estimates onto the
        // closing direction only. Both normal loops then get the same
        // follow motion. Local high-frequency dynamics remain separate.
        if(c.common) l.drift=r.drift=.5*(l.drift+r.drift);
        double room=min({c.balance_fraction*goal,c.balance_limit,c.limit-goal});
        bias=clamp(c.center*filtered+c.viscosity*speed,-room,room);
        a.target-=bias;
        b.target+=bias;
    }
    void receive(const Trace& a,const Trace& b,const Loop& l,const Loop& r) {
        if(!active()) return;
        double x=.5*(a.encoder/l.kinematic-b.encoder/r.kinematic);
        if(!frames++) first=x;
        double change=alpha*(x-first-filtered);
        filtered+=change;
        speed+=alpha*(change/dt-speed);
    }
    void report(Capture& p) const {
        p.separation=filtered;
        p.split_N=bias;
        p.grip_goal=goal;
    }
};
} // namespace touch
