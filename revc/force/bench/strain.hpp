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
    double turn=0., creep=0., thermal=0., shape=0., medium=0.;
    explicit BridgeMaterial(const World& world,double step) : w(world),
        active(w.gauge_curve || w.gauge_turn || w.gauge_fast || w.gauge_slow ||
               w.gauge_zT || w.gauge_zT2 || w.gauge_gT),
        up1(-std::expm1(-step/w.gauge_t1)),down1(-std::expm1(-step/(w.gauge_t1*w.gauge_return))),
        up2(-std::expm1(-step/w.gauge_t2)),down2(-std::expm1(-step/(w.gauge_t2*w.gauge_return))) {
        require(whole(w.gauge_path,0,2),"gauge reversal law");
    }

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
            if(w.gauge_path==1.) {
                // Independent parallel dry elements with return-point
                // memory. Small closed loops preserve large-scale state.
                wide=clamp(wide+change/radius,-1.,1.);
                medium=clamp(medium+change/(.45*radius),-1.,1.);
            } else if(w.gauge_path==2.) {
                // Integrate ds/df=(1-s^2)/r towards saturation, unit
                // slope towards zero on unloading. Piecewise exact.
                double s=sign*wide, dx=abs(change)/radius;
                if(s<0.) {
                    double linear=min(-s,dx);
                    s+=linear; dx-=linear;
                }
                double shift=std::tanh(dx);
                wide=sign*(s+shift)/(1.+s*shift);
            } else wide+=-std::expm1(-abs(change)/radius)*(sign-wide);
            narrow=clamp(narrow+change/(.19*radius),-1.,1.);
            double state=w.gauge_path==1. ? .62*wide+.38*medium : wide;
            turn=.5*w.gauge_turn*(state+w.gauge_minor*(narrow-state));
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
    double old=0., smoother=0., filtered=0.;
    const double path;
    std::array<double,4> stop{},memory{};
    std::array<double,count> features{};
    const std::array<double,count> weight;
    static constexpr double widths[]={.007,.035,.125,.36};
    const std::array<double,4> rate;
    explicit ForceFit(const Loop& law) : c(law), path(law.cal_path ? -std::expm1(-tau*dt*law.cal_path) : 0.),
        weight{c.cal_a0,c.cal_a1,c.cal_a2,c.cal_a3,c.cal_b0,c.cal_b1,c.cal_b2,
               c.cal_d0,c.cal_d1,c.cal_d2,c.cal_d3,c.cal_r0,c.cal_r1,c.cal_r2,c.cal_r3},
        rate{-std::expm1(-dt/.025),-std::expm1(-dt/.16),
             -std::expm1(-dt/.80),-std::expm1(-dt/5.)} {
        require(law.cal_path>=0. && law.cal_path<=6000.,"path filter");
    }

    double observe(double indication,double thermometer,bool valid) {
        if(!c.cal_span) return indication;
        if(!valid) return 0.;
        double affine=(indication-c.cal_offset)*c.cal_gain;
        double v=clamp(affine/c.cal_span,-1.4,1.4);
        double t=clamp(thermometer*.1,-2.,3.);
        features[0]=1.; features[1]=v; features[2]=v*v; features[3]=v*v*v;
        features[4]=t; features[5]=t*t; features[6]=t*v;
        const double before=filtered;
        if(path) {
            smoother+=path*(v-smoother);
            filtered+=path*(smoother-filtered);
        }
        for(unsigned i=0;i<4;++i) {
            if(path && i>=2) {
                // Smooth reversal estimate. A small repeated input can
                // erase a previous turn even without a new extremum.
                // The two scales and integration rule are independent
                // of the material model and its hidden history.
                const double increment=(filtered-before)/(i==2 ? .035 : .135);
                stop[i]=(stop[i]+increment)/(1.+abs(increment));
            } else stop[i]=clamp(stop[i]+(v-old)/widths[i],-1.,1.);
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
