// Additional lab-only hook. The existing turn observer owns voltage
// estimation. No injected-onset or physical-motion input to ew_test.
#include "../../reve/controller/rolling.h"
#include <algorithm>
#include <cstring>
#include <vector>

namespace watch_wheel {
struct Test {
    EWMode mode{};
    EWState history{};
    unsigned enabled=0;
    double static_A=0.,onset=0.,loss=0.;
    bool denied()const{return history.reason!=0;}
    void observe(unsigned tick,int sign,unsigned count,float increment,float current) {
        if(!enabled)return;
        EWInput x{tick,count,sign,increment,current};
        ew_test(&history,&mode,&x);
    }
};
static thread_local Test room{};
}

extern "C" void rolling_start(const EWMode* mode,double lock_A,double fault_tick,double scale) {
    auto& a=watch_wheel::room;
    a={};
    if(mode){a.mode=*mode;a.enabled=1;}
    a.static_A=lock_A;
    a.onset=fault_tick;
    a.loss=scale;
}

// The faster grid runs several versions against the same readouts.
// Index reports the first command that would see a withdrawal, including
// the observation delay. -1 means none.
extern "C" int rolling_scores(const EWMode* modes,int n,int sign,const double *measure,
                     int steps,int *answer) {
    if(n<1 || n>4000 || steps<0 || steps>50000)return -1;
    std::vector<EWState> v(n);
    std::fill(answer,answer+n,-1);
    for(int i=0;i<steps;i++) {
        auto s=measure+3*i;
        EWInput x{unsigned(i),unsigned(s[0]),sign,float(s[1]),float(s[2])};
        for(int k=0;k<n;k++)if(answer[k]<0) {
            unsigned why=ew_test(&v[k],&modes[k],&x);
            if(why && why!=EW_MOTION)return int(why);
            if(why)answer[k]=i+1;
        }
    }
    return 0;
}
