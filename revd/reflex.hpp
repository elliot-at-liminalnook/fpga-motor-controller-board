// Offline one-kilohertz request shaping. Inputs are the two deployed,
 // delayed measurements, prior request and arm state. No plant fields.
#pragma once
#include <algorithm>
#include <cmath>
namespace rescue {
struct Plan {
    double margin;       // ratio > 1 for adaptive target, zero for constant
    double horizon_ms;   // normal force lead, ms
    double reserve;      // below hard 7.5 N evaluation threshold
    double cancel;       // maximum temporary request reduction
    double floor;        // minimum catch setting in N
    double soften;       // soft cap to prevent abrupt changes
};
thread_local Plan cfg{};
struct Action {
    double previous=0.,filtered=0.,demand=0.,goal=0.;
    bool valid=false;
    int age=0;
    double next(double last,double tracked,double observed,double estimate,double rate,
                double high,double base,bool reacting) {
        using std::min; using std::max; using std::clamp;
        if(!reacting) {
            previous=estimate;valid=true;
            return last;
        }
        if(!valid || !(tracked>.4) || !std::isfinite(observed) || !std::isfinite(estimate))
            return base;
        double change=clamp(estimate-previous,-.65,.65);
        previous=estimate;
        filtered+=.50*(change-filtered);
        if(age==0) goal=cfg.margin?clamp(cfg.floor,base,high):high;
        // During the first few reactions the motor has not yet moved
        // appreciably. Use the last steady 4.5 N as the normal load.
        // A falling reading on a moving hand is ambiguous. Limit authority.
        if(cfg.margin && age<4) {
            double bound=base*tracked/max(observed,.2*tracked);
            goal=clamp(max(goal,bound*cfg.margin),base,high);
        }
        if(!age++) demand=last;
        double slope=cfg.soften?min(rate*.001,.10+cfg.soften*(goal-demand)):rate*.001;
        demand=min(goal,demand+slope);
        double over=estimate+cfg.horizon_ms*max(0.,filtered)-(7.5-cfg.reserve);
        double correction=cfg.cancel?clamp(over,0.,cfg.cancel):0.;
        return clamp(demand-correction,max(base,last-rate*.001),min(high,last+rate*.001));
    }
};
}
extern "C" int d_reflex(int n,const double* data) {
    if(n!=6) return 1;
    rescue::cfg=touch::unpack<rescue::Plan>(data,n);
    return 0;
}
extern "C" void d_predict(int n,const double* x,double* out) {
    rescue::Action f;
    double r=4.5;
    for(int k=0;k<n;++k) {
        r=f.next(r,x[0],x[1],x[2],x[3],x[4],4.5,x[5]>0.);
        out[k]=r; x+=6;
    }
}
