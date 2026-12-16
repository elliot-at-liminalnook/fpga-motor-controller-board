#pragma once
#include "base.hpp"

namespace touch {
// A physical scenario, separate from the inverse fit below. Slow effects
// see the mechanical input before filtering by the bridge converter.
struct BridgeMaterial {
    const World& w;
    const bool active;
    const double up1,down1,up2,down2;
    double last=0., wide=0., narrow=0., short_term=0., long_term=0.;
    double turn=0., creep=0., thermal=0., shape=0.;
    explicit BridgeMaterial(const World& world,double step) : w(world),
        active(w.gauge_curve || w.gauge_turn || w.gauge_fast || w.gauge_slow ||
               w.gauge_zT || w.gauge_zT2 || w.gauge_gT),
        up1(-std::expm1(-step/w.gauge_t1)),down1(-std::expm1(-step/(w.gauge_t1*w.gauge_return))),
        up2(-std::expm1(-step/w.gauge_t2)),down2(-std::expm1(-step/(w.gauge_t2*w.gauge_return))) {}

    double sense(double load,double temp) {
        if(!active) return load;
        // The admissible range is enforced by the overload flag. Keep
        // stress scenarios beyond it numerically bounded.
        double f=clamp(load/w.range_N,-1.5,1.5);
        double change=f-last;
        last=f;
        if(w.gauge_turn && change!=0.) {
            // One stop and one gradual transition per unit. Monotone
            // travel of a specified length reduces the remaining
            // distance to that branch by 1/e.
            double sign=std::copysign(1.,change);
            double radius=w.gauge_radius;
            wide+=-std::expm1(-abs(change)/radius)*(sign-wide);
            narrow=clamp(narrow+change/(.19*radius),-1.,1.);
            turn=.5*w.gauge_turn*(wide+w.gauge_minor*(narrow-wide));
        }
        short_term+=(abs(f)>=abs(short_term) ? up1 : down1)*(f-short_term);
        long_term+=(abs(f)>=abs(long_term) ? up2 : down2)*(f-long_term);
        creep=w.gauge_fast*short_term+w.gauge_slow*long_term;
        double factor=1.-abs(w.gauge_shape)+w.gauge_shape*(2.*abs(f)-1.);
        shape=4.*w.gauge_curve*f*(1.-abs(f))*factor;
        thermal=temp*(w.gauge_zT+temp*w.gauge_zT2+w.gauge_gT*load);
        return load+turn+creep+shape+thermal;
    }
};

// Controller-only inverse. Normalize a nominal two-point estimate,
// then use fixed features. No true temperature, force, reversal state,
// time constant or creep direction is visible to this object.
struct ForceFit {
    const Loop& c;
    static constexpr unsigned count=15;
    double old=0.;
    std::array<double,4> stop{},memory{};
    std::array<double,count> features{};
    const std::array<double,count> weight;
    static constexpr double widths[]={.007,.035,.125,.36};
    const std::array<double,4> rate;
    explicit ForceFit(const Loop& law) : c(law),
        weight{c.cal_a0,c.cal_a1,c.cal_a2,c.cal_a3,c.cal_b0,c.cal_b1,c.cal_b2,
               c.cal_d0,c.cal_d1,c.cal_d2,c.cal_d3,c.cal_r0,c.cal_r1,c.cal_r2,c.cal_r3},
        rate{-std::expm1(-dt/.025),-std::expm1(-dt/.16),
             -std::expm1(-dt/.80),-std::expm1(-dt/5.)} {}

    double observe(double indication,double thermometer,bool valid) {
        if(!c.cal_span) return indication;
        if(!valid) return 0.;
        double affine=(indication-c.cal_offset)*c.cal_gain;
        double v=clamp(affine/c.cal_span,-1.4,1.4);
        double t=clamp(thermometer*.1,-2.,3.);
        features[0]=1.; features[1]=v; features[2]=v*v; features[3]=v*v*v;
        features[4]=t; features[5]=t*t; features[6]=t*v;
        for(unsigned i=0;i<4;++i) {
            stop[i]=clamp(stop[i]+(v-old)/widths[i],-1.,1.);
            memory[i]+=rate[i]*(v-memory[i]);
            features[7+i]=stop[i];
            features[11+i]=memory[i];
        }
        old=v;
        double out=affine;
        for(unsigned i=0;i<count;++i) out+=weight[i]*features[i];
        return out-c.cal_tare;
    }
};
} // namespace touch
