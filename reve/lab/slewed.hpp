#pragma once
#include "../controller/rhythm.h"
namespace pacing {
// These test settings determine physical time. The motor control arithmetic
// uses the same 20 kHz normalized interval as the unmodified observer.
struct Parameters {
    int units=0, reversal=0, guard=0;
    double rate=480000000.,seconds=1./480000000.;
    double frame=50.e-6;
    int trim=0;
    void set(int index) {
        int n=units*(reversal!=0 && (index/20)%2 ? -1:1);
        ERPlan plan=er_pattern(n);
        trim=int(er_period(&plan,unsigned(index%20),1))-8000;
        frame=(24000.+trim)*seconds;
    }
    double interval(int slot) const {return seconds*(8000.+(slot==1?trim:0));}
    double base(int slot) const {return seconds*(8000*slot+(slot==2?trim:0));}
};
static thread_local Parameters timing{};
}
extern "C" int set_slew(int units,int reverse,int guard,int ppm) {
    if(units< -8 || units>8 || (reverse&~1) || (guard&~1) ||
       (units && !guard) || ppm< -500 || ppm>500)return -1;
    auto &t=pacing::timing;
    t.rate=480000000.*(1.+1.e-6*ppm);
    t.seconds=1./t.rate;
    t.units=units;t.reversal=reverse;t.guard=guard;
    return 0;
}
