#pragma once
#include "base.hpp"

namespace study {
// Exact RL response to one centered pulse (or the part falling in this
// substep). All times in units of the current integration interval h.
struct Pulse {
    const double scale,a,d,b,H,rise,fall,end,mean;
    Pulse(double z,double source_over_R,double duty,int part,int refine)
        : scale(z),a(clamp(.5*(1.-duty)*refine-part,0.,1.)),
          d(clamp(.5*(1.+duty)*refine-part,0.,1.)-a),b(max(0.,1.-a-d)),
          H(source_over_R),rise(-std::expm1(-scale*d)),
          fall(std::exp(-scale*b)),end(H*rise*fall),
          mean(H*d-end/scale) {}
    struct Result {
        double last,peak,dc,ms;
    };
    // Integrate each interval independently. dc = mean source current
    // multiplied by winding resistance and signed voltage / resistance.
    // Caller applies R and duration. ms is the mean squared current.
    Result apply(double current,double e_over_R) const {
        double draw=0.,ms=0.,high=abs(current);
        auto piece=[&](double width,double drive) {
            if(width<=0.) return;
            double m=drive-e_over_R;
            double z=scale*width;
            double step=-std::expm1(-z);
            double decay=step/scale;
            double q=current-m;
            double ia=m*width+q*decay;
            ms+=m*m*width+decay*q*(2.*m+q*(1.-.5*step));
            draw+=drive*ia;
            current-=q*step;
            high=max(high,abs(current));
        };
        piece(a,0.);
        piece(d,H);
        piece(b,0.);
        return {current,high,draw,ms};
    }
};
}
