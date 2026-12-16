#pragma once
#include "base.hpp"

namespace touch {
// An accelerometer on the moving end of the beam reads specific force,
// including local vibration and the projection of gravity. Each acquisition
// has a finite travel time. No future force samples enter this model.
struct Distal {
    static constexpr unsigned cap=48;
    static constexpr double gravity=9.80665;
    struct Message { double arrival, value; };
    const World& w;
    const Loop& c;
    Noise noise;
    std::array<Message,cap> q{};
    int in=0,out=0,acquired=0;
    const double limit,lsb,gain,decay,white,roll;
    double state=0.,jitter=0.,peak=0.;
    double stamp=-1.,value=0.,recovered=0.,correction=0.;
    bool rail=false,ready=false,clip=false;

    Distal(const World& world, const Loop& policy, double h)
        : w(world),c(policy),noise(w.seed,0xa7454a3cu),
          limit(gravity*w.foot_g),lsb(limit/32768.),
          gain(tau*w.foot_bw),decay(-std::expm1(-gain*h)),
          white(std::sqrt(max(0.,1.-sq(w.foot_rho)))),
          roll(c.trim_hz_foot ? -std::expm1(-tau*dt*c.trim_hz_foot) : 1.) {
        require((!w.foot_rate || (w.beam_k && w.foot_rate>=500. && w.foot_rate<=20000.))
                && w.foot_phase>=0. && w.foot_phase<1.
                && w.foot_bw>0. && w.foot_bw<20000. && w.foot_us>=0. && w.foot_us<=2000.
                && w.foot_g>=1. && w.foot_g<=64. && abs(w.foot_gain)<=2.
                && w.foot_noise>=0. && abs(w.foot_rho)<1., "distal accelerometer");
        require(c.attached>=0. && c.attached<=.25 && c.belief>=0. && c.belief<=1.
                && c.bounds>=0. && c.max_age>0. && c.max_age<=.1
                && c.trim_hz_foot>=0. && c.trim_hz_foot<=fs*.5
                && (!c.attached || w.foot_rate) && (!c.belief || c.attached),
                "estimated attachment and correction");
    }

    // Physical acceleration averaged over a single *mechanical* substep.
    // Apply range limiting, exact first-order response with held input,
    // sample at the requested phase and enqueue the quantized reading.
    void clock(double end,double h,double specific,bool lost) {
        peak=max(peak,abs(specific));
        double raw=w.foot_gain*specific+w.foot_bias;
        clip|=abs(raw)>limit;
        double input=clamp(raw,-limit,limit);
        double next;
        while((next=(acquired+w.foot_phase)/w.foot_rate)<=end+1.e-14) {
            double t=clamp(next-(end-h),0.,h);
            double a=state+(-std::expm1(-gain*t))*(input-state);
            const double eta=noise.unit();
            jitter=acquired ? w.foot_rho*jitter+white*eta : eta;
            ++acquired;
            if(!lost) {
                double code=std::nearbyint((a+w.foot_noise*jitter)/lsb);
                require(in-out<int(cap),"motion conversion queue");
                q[in++%cap]={next+w.foot_us*1.e-6,clamp(code,-32768.,32767.)*lsb};
            }
        }
        state+=decay*(input-state);
    }

    double observe(double now,double measured,double support) {
        peak=0.;
        clip=false;
        if(!w.foot_rate) {
            recovered=measured-support;
            return recovered;
        }
        while(out<in && q[out%cap].arrival<=now+1.e-14) {
            const auto d=q[out++%cap];
            value=d.value;
            stamp=d.arrival;
            rail=abs(value)>=.96*limit;
        }
        ready=out && now-stamp<=c.max_age+1.e-14 && !rail;
        // Raw reconstruction remains separate from its use for control.
        // If stale, fall back to the base reference. The invalid flag
        // must be retained even when that reference looks plausible.
        double base=measured-support;
        double delta=c.attached*value-support;
        recovered=ready ? base-delta : base;
        double demand=c.belief*delta;
        if(c.bounds) demand=clamp(demand,-c.bounds,c.bounds);
        correction=ready ? correction+roll*(demand-correction) : 0.;
        return base-correction;
    }
};
} // namespace touch
