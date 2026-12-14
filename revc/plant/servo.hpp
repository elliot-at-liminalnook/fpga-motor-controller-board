#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>

// A proposed local 2 kHz task. This is executable software, separate from
// the RTL. Its only measurement here is the word decoded by the FPGA.
// Positive angles and torques share the motor convention. SI throughout.
namespace servo {
constexpr double tau=6.28318530717958647693;
constexpr double quantum=tau/65536., interval=.0005;
struct Target {
    double q=0.,w=0.,a=0.,load=0.;
};
inline Target move(double t,double T,double distance) {
    if(!(T>0.)) throw std::invalid_argument("segment duration");
    double s=std::clamp(t/T,0.,1.), d=1.-s;
    return {distance*s*s*s*(10.+s*(6.*s-15.)),
            distance*30.*s*s*d*d/T,distance*60.*s*d*(1.-2.*s)/(T*T),0.};
}
struct Gains {
    double J=.2, kt=.64, efficiency=.9, limit=60.;
    double bandwidth=12., damping=.9, cutoff=75., accel=1., scale=1.;
    void check() const {
        if(!(J>0. && kt>0. && efficiency>0. && efficiency<=1. && limit>0.
            && bandwidth>0. && damping>0. && cutoff>0. && cutoff<.5/interval
            && accel>=0. && scale>=0.)) throw std::invalid_argument("outer loop");
    }
    double stiffness() const {return J*(tau*bandwidth)*(tau*bandwidth);}
    double drag() const {return 2.*damping*J*tau*bandwidth;}
};
struct Controller {
    Gains gains{};
    uint16_t previous=0;
    int64_t count=0;
    double q=0.,w=0.,request=0.,amps=0.;
    bool saturated=false;
    // Start at the known index. Unwrap changes shorter than half a turn.
    static int delta(uint16_t sample,uint16_t old) {
        int raw=int(sample)-int(old);
        return raw>32767 ? raw-65536 : raw< -32768 ? raw+65536 : raw;
    }
    double update(uint16_t sample,const Target& ref) {
        int inc=delta(sample,previous);
        previous=sample;count+=inc;q=count*quantum;
        double gain=-std::expm1(-tau*gains.cutoff*interval);
        w+=gain*(inc*quantum/interval-w);
        request=gains.J*gains.accel*ref.a+gains.scale*ref.load+
              gains.stiffness()*(ref.q-q)+gains.drag()*(ref.w-w);
        // At rest use the forward factor to build the requested holding
        // effort. During braking the velocity target changes the conversion.
        double factor=request*ref.w>=0. ? gains.efficiency : 1./gains.efficiency;
        double raw=request/(gains.kt*factor);
        amps=std::clamp(raw,-gains.limit,gains.limit);
        saturated=amps!=raw;
        return amps;
    }
};
// A spring stop acting only on the approaching side. The damper cannot
// pull the joint back to the stop. Contact torque never aids penetration.
struct Wall {
    double start=0.,k=0.,d=0.;
    double moment(double q,double w) const {
        return q>start ? std::max(0.,k*(q-start)+d*w) : 0.;
    }
    double stored(double q) const {
        double compression=std::max(0.,q-start);
        return .5*k*compression*compression;
    }
};
// Dry resistance referred to the rotor side in joint coordinates. When
// the two bodies move together, the resistance produces the specified
// efficiency for both power directions. At zero speed use stick/slip.
inline double mesh_loss(double motor,double load,double efficiency) {
    return ((1.-efficiency)/(1.+efficiency))*(std::abs(motor)+std::abs(load));
}
} // namespace servo
