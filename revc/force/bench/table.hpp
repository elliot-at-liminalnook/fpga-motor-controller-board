#pragma once
#include "pickup.hpp"

namespace touch {
// A bounded wrist command for the final approach to a support. The law
// sees the two delivered vertical forces. It never sees floor contact.
class TableReturn {
    const Routine& c;
    double z=0.,ready=0.,sum=0.,prev_l=0.,prev_r=0.,same=0.;
    int count=0;
    bool fault=false;
public:
    explicit TableReturn(const Routine& rule):c(rule) {
        require(!c.place_at || (whole(c.place_at,10000.,2000000.)
              && whole(c.place_until,c.place_at+1.,2000000.) && c.place_room>0.
              && whole(c.weigh_at,0.,c.place_at-800.) && c.place_ratio>0. && c.place_speed>0. && c.place_rest>=0.),
              "weight transfer policy");
    }
    void command(int j,Motion& p,double l,double r,int age) {
        if(!c.place_at) return;
        const int at=int(c.place_at);
        // The last 40 ms of steady carriage, 380 to 340 ms before
        // the final correction. The hand then descends in 320 ms.
        // A longer approach supplies a separate window start.
        const int weigh=c.weigh_at ? int(c.weigh_at) : at-7600;
        if(j>=weigh && j<weigh+800) {
            sum+=l+r;
            ++count;
        }
        if(j>=weigh && j<c.place_until) {
            same=(l==prev_l && r==prev_r) ? same+dt : 0.;
            prev_l=l;
            prev_r=r;
            if(age<0 || age*dt>.006 || same>.006 || abs(l+r)>6.) fault=true;
        }
        if(j>=at && j<c.place_until) {
            if(!count || sum/count<.035) fault=true;
            if(!fault) {
                double e=l+r-c.place_rest;
                double rate=clamp(-c.place_ratio*e,-c.place_speed,c.place_speed);
                z+=rate*dt;
                if(abs(z)>c.place_room) {
                    z=clamp(z,-c.place_room,c.place_room);
                    fault=true;
                }
                ready=abs(e)<.025 ? ready+dt : 0.;
            }
        }
        p.lift+=z;
    }
    void report(Capture& q) const {
        q.place_m=z;
        q.place_weight=count ? sum/count : 0.;
        q.place_fault=fault;
        q.place_done=!fault && ready>=.01;
    }
};
} // namespace touch
