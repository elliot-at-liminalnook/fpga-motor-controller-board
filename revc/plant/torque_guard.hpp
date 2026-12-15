#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>

// A proposed supervisory plausibility test, in joint coordinates. No
// instantaneous speed estimate. The same sample clock and filter apply
// to motor torque inferred from current, shaft torque and rotor position.
namespace torque_guard {
struct Bound {
    double lo,hi;
    double clamp(double value) const {return std::clamp(value,lo,hi);}
};
inline Bound authority(double target,double efficiency,double cap) {
    if(!(efficiency>0. && efficiency<=1. && cap>0. && std::isfinite(target)
         && std::abs(target)<=cap))throw std::logic_error("torque request range");
    // Forward and back-driven efficiency hypotheses bound permitted trim.
    // Allocate no force-loop authority at a zero target.
    double a=target*efficiency,b=target/efficiency;
    return {std::max(-cap,std::min(a,b)),std::min(cap,std::max(a,b))};
}

struct Observation {
    double q,shaft,estimated;
};

struct Monitor {
    // Evaluate a second difference of positions and the weighted integral
    // of applied moment over the same interval. Width is half the window.
    static constexpr unsigned maximum=72,capacity=2*maximum+1;
    std::array<Observation,capacity> y{};
    unsigned at=0,filled=0,flag=0,consecutive=0;
    double worst=0.,peak=0.,spread=0.;
    const Observation& back(unsigned j) const {
        return y[at>=j ? at-j : at+capacity-j];
    }

    // Inertia and angle uncertainty are referred to the output. Inputs
    // represent a coherent signal history, not hardware fault coverage.
    void append(Observation z,unsigned n,double J,double eta,double pitch,
                double uncertainty,double fractional,double inertia_error,double drag) {
        if(!(n>0 && n<=maximum && eta>0. && eta<=1. && J>0. && pitch>=0. &&
             uncertainty>=0. && fractional>=0. && inertia_error>=0. && drag>=0. &&
             std::isfinite(z.q) && std::isfinite(z.shaft) && std::isfinite(z.estimated)))
            throw std::logic_error("torque observer input");
        at=at+1==capacity ? 0:at+1;
        y[at]=z;
        if(filled<capacity)++filled;
        if(filled<=2*n)return;
        double dt=n/7200.;
        double acceleration_term=J*(z.q-2.*back(n).q+back(2*n).q)/(dt*dt);
        double torque=0.,other=0.;
        for(unsigned j=1;j<2*n;++j) {
            double weight=double(std::min(j,2*n-j))/(n*n);
            const auto& s=back(j);
            torque+=weight*(s.estimated-s.shaft);
            other+=weight*(std::abs(s.estimated)+std::abs(s.shaft));
        }
        // Encoder error at three endpoints, torque tracking error,
        // Coulomb friction estimate and uncertain reflected inertia.
        double quant=2.*J*pitch/(dt*dt);
        double bound=uncertainty+drag+(1.+inertia_error)*quant+
            inertia_error*std::abs(acceleration_term)+((1.-eta)/(1.+eta)+fractional)*other;
        double error=std::abs(torque-acceleration_term);
        peak=std::max(peak,error);
        spread=std::max(spread,bound);
        worst=std::max(worst,error/(bound+1.e-15));
        if(error>bound+1.e-12) {
            if(consecutive<2)++consecutive;
            if(consecutive>=2)flag=1;
        } else consecutive=0;
    }
};
} // namespace torque_guard
