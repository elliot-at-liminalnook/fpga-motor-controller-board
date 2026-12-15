#pragma once
// Independent *model* of a latched current veto. Each signed comparator
// needs its own uninterrupted dwell. Evaluate at integration endpoints.
// No credit for time before a crossing has first been observed.
#include <array>
#include <algorithm>
#include <cmath>
#include <ostream>
#include <stdexcept>

struct PhaseVeto {
    double positive=0.,negative=0.,wait=0.;
    std::array<double,6> first{};
    int phase=0;
    bool fallback=false;
    double at=-1.,since=-1.,level=0.,slope=0.,max_after=0.,peak=0.;
    PhaseVeto() {first.fill(-1.);}
    void configure(double p,double n,double seconds) {
        if(!((p==0. && n==0. && seconds==0.) || (p>0. && n>0. && seconds>=0.)))
            throw std::logic_error("invalid trip");
        positive=p;negative=n;wait=seconds;
    }
    bool observe(const std::array<double,3>& old,const std::array<double,3>& i,
                 double time,double dt,bool original) {
        if(!(dt>0. && time>=0.))throw std::logic_error("bad step");
        for(int k=0;k<3;k++) {
            slope=std::max(slope,std::abs(i[k]-old[k])/dt);
            peak=std::max(peak,std::abs(i[k]));
            if(at>=0.)max_after=std::max(max_after,std::abs(i[k]));
        }
        if(at>=0.)return true;
        if(positive>0.)for(int j=0;j<6;j++) {
            int k=j%3;
            int sign=j<3?1:-1;
            double current=i[k]*sign;
            if(current<(j<3?positive:negative))first[j]=-1.;
            else {
                if(first[j]<0.)first[j]=time;
                if(time-first[j]+1.e-15>=wait) {
                    phase=(k+1)*sign;at=time;since=first[j];
                    level=i[k];max_after=std::abs(i[k]);
                    return true;
                }
            }
        }
        if(original) {
            at=time;
            fallback=true;
            max_after=std::max({std::abs(i[0]),std::abs(i[1]),std::abs(i[2])});
        }
        return original;
    }
    void write(std::ostream& out) const {
        out<<" "<<phase<<" "<<fallback<<" "<<at<<" "<<since<<" "<<level
           <<" "<<slope<<" "<<peak<<" "<<max_after;
    }
};
