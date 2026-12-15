#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>

// A proposed separate current observer. Its inputs exclude winding truth,
// the main processor's position estimate and the duty request it computes.
// All currents use the same peak phase convention. Thresholds are hypotheses.
struct Referee {
    enum Source: unsigned { REPORT=1u, MAGNITUDE=2u, ROTOR=4u, DATA=8u };
    struct Reading {
        double copy[2];    // Signed phase reports received from the controller
        double local[2];   // Mean of separate U, V conversions
        double limit;      // Independently received signed effort in amperes
        unsigned position; // 12-bit counter tapped before controller processing
        bool valid;
    };
    struct Check {
        double diff=0.,amplitude=0.,q=0.,d=0.;
        double minimum=0.,maximum=0.,envelope=0.;
        unsigned warning=0,immediate=0,stop=0;
    };
    // Hysteresis uses the current request and five past 50 us values.
    double recent[6]={};
    unsigned slot=0,prior=0,latched=0;
    Check observe(const Reading& x,double span) {
        Check y;
        if(!(span>0. && std::isfinite(span)))throw std::logic_error("observer span");
        bool valid=x.valid && x.position<4096 && std::abs(x.limit)<=span;
        for(unsigned j=0;j<2;++j)
            valid&=std::isfinite(x.local[j]) && std::isfinite(x.copy[j]);
        if(!valid) {
            latched|=DATA;
            y.stop=latched;
            y.immediate=DATA;
            return y;
        }
        recent[slot]=x.limit;
        slot=(slot+1)%6;
        y.minimum=*std::min_element(recent,recent+6);
        y.maximum=*std::max_element(recent,recent+6);
        y.envelope=std::max(std::abs(y.minimum),std::abs(y.maximum));
        // Agreement of two independent digital conversions. A sign or
        // scaling error inside the main controller can affect all five
        // of its current channels simultaneously.
        for(unsigned k=0;k<2;++k) {
            double delta=std::abs(x.copy[k]-x.local[k]);
            double v=std::abs(x.local[k]);
            y.diff=std::max(y.diff,delta);
            if(delta>.012*span+.04*v)y.warning|=REPORT;
            if(delta>.05*span+.10*v)y.immediate|=REPORT;
        }
        // Magnitude requires no phase or position from the motor controller.
        // The neutral is floating and the phase sum is assumed to be zero.
        double a=x.local[0],b=(x.local[0]+2.*x.local[1])/std::sqrt(3.);
        y.amplitude=std::hypot(a,b);
        double rad=(7u*x.position%4096)*(6.28318530717958647693/4096.);
        y.q=std::cos(rad)*b-std::sin(rad)*a;
        y.d=std::cos(rad)*a+std::sin(rad)*b;
        double low=.025*span+.08*y.envelope,high=.05*span+.15*y.envelope;
        double directional=std::max({y.minimum-y.q,y.q-y.maximum,std::abs(y.d)});
        if(y.amplitude>y.envelope+low)y.warning|=MAGNITUDE;
        if(y.amplitude>y.envelope+high)y.immediate|=MAGNITUDE;
        if(directional>low)y.warning|=ROTOR;
        if(directional>high)y.immediate|=ROTOR;
        latched|=y.immediate|(y.warning&prior);
        prior=y.warning;
        y.stop=latched;
        return y;
    }
};
