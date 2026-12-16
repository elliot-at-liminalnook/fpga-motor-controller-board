#pragma once
#include "base.hpp"

namespace touch {
// One local reference on the base of the finger. Its acceleration
// comes from an independent sample stream, never the contact solver.
// Force sensing and load support need two distinct mass estimates.
struct BaseMotion {
    const Loop& c;
    const double speed_gain, bias_gain, smooth;
    double prior=0., slope=0.;
    bool active=false;
    double accel=0., correction=0., force=0., offset=0., speed=0.;
    explicit BaseMotion(const Loop& law) : c(law),
       speed_gain(-std::expm1(-tau*dt*c.sag_hz)),
       bias_gain(-std::expm1(-tau*dt*c.trim_hz)),
       smooth(-std::expm1(-tau*dt*c.base_hz)) {}
    // Invert the planned extension of a symmetric hardening spring.
    double extension(double f) const {
        return 2.*f/(c.sag_k+std::sqrt(sq(c.sag_k)+2.*c.sag_curve*abs(f)));
    }
    void update(double reading,double target) {
        // Limit the influence of any one reference. This clamp does
        // not detect a wrong sign, orientation, freeze or small bias.
        if(c.time_lead) {
            if(!active) { prior=reading; active=true; }
            double delta=smooth*(reading-prior);
            prior+=delta;
            slope+=smooth*(delta/dt-slope);
            reading+=clamp(c.time_lead*slope,-1.,1.);
        }
        accel+=bias_gain*(clamp(reading,-19.6133,19.6133)-accel);
        correction=c.trim_mass*accel;
        force=c.carry_mass*accel;
        if(c.sag) {
            double aim=c.sag*(extension(target+force)-extension(target));
            speed=clamp(speed_gain*(aim-offset)/dt,-c.sag_speed,c.sag_speed);
            offset+=dt*speed;
        }
    }
};
} // namespace touch
