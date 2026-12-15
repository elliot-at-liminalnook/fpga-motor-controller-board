#pragma once
#include "base.hpp"

namespace touch::layer {
#include "indent.inc"

// Fit exactly through the load at both ends with a local power law.
// Integrating that same law gives stored energy. An out-of-domain case
// must not silently clamp force at a contact edge.
struct Coating {
    int mode;
    double scale_x, scale_f;
    explicit Coating(const World& w):mode(int(w.contact_law)),scale_x(1.),scale_f(1.) {
        if(mode) {
            scale_x=w.film*w.film/w.indenter;
            scale_f=w.elasticity/(1.-sq(mode==2 ? .5 : .49))*w.film*scale_x;
        }
    }
    double response(double x,bool energy=false) const {
        if(x<=0.) return 0.;
        const double z=x/scale_x;
        const auto& row=curves[mode-1];
        if(z<=std::ldexp(1.,low_power)) {
            const double s=std::ldexp(z,-low_power);
            const double f=scale_f*row[0].force*s*std::sqrt(s);
            return energy ? f*x/2.5 : f;
        }
        const double u=(std::log2(z)-low_power)*divisions;
        require(u>=0. && u<npoints-1.,"layer domain");
        const int j=int(u);
        const auto& point=row[j];
        const double f=point.force*std::exp2((u-j)*point.power/divisions);
        if(!energy) return scale_f*f;
        const double start=std::exp2(low_power+double(j)/divisions);
        return scale_f*scale_x*(point.energy+(f*z-point.force*start)/(1.+point.power));
    }
};
} // namespace touch::layer
