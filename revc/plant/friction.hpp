#pragma once
#include "servo.hpp"

// Keep the original position task and its limits. Near a stop choose a
// continuous drive correction between the two steady motion directions.
namespace friction {
inline double scale(double request, double motion, double efficiency) {
    if(!(efficiency>0. && efficiency<=1. && std::isfinite(request) &&
         std::isfinite(motion))) throw std::invalid_argument("transmission estimate");
    const double travel=std::clamp(request<0. ? -motion:motion,-1.,1.);
    return 1.+travel*(travel>=0. ? 1./efficiency-1. : 1.-efficiency);
}

inline double update(servo::Controller& axis, uint16_t position, servo::Target ref,
                     double band, double estimated_eta) {
    if(!(band>=0. && std::isfinite(band)))
        throw std::invalid_argument("friction transition");
    auto& g=axis.gains;
    g.efficiency=estimated_eta;
    g.check();
    axis.update(position,ref);
    if(band==0.)return axis.amps;
    const double travel=(ref.q-axis.q+ref.w/(servo::tau*g.bandwidth))/band;
    const double raw=axis.request*scale(axis.request,travel,g.efficiency)/g.kt;
    axis.amps=std::clamp(raw,-g.limit,g.limit);
    axis.saturated=axis.amps!=raw;
    return axis.amps;
}
}
