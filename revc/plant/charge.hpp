#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <stdexcept>
namespace drive {
// Constant equivalent output capacitance of a pair of transistors for
// one operating voltage. Currents entering the motor are positive.
// Midpoint winding current M solves Z*M = u_mean + d - neutral.
// A free pole slews by -M*dt/C until it reaches a diode clamp. For
// constant M the integral of the pole voltage is exact, including a
// partial final ramp. The rate of change of M is resolved by substeps.
struct ChargeLeg {
    double d,Z,start,bus,drop,C_dt;
    int state; // -1 low transistor, 0 both off, +1 high transistor
    struct Point {
        double M,slope,end,rail,mean;
        bool high;
    };
    Point evaluate(double neutral) const {
        double f=d-neutral;
        if (state!=0) {
            double v=state>0 ? bus : 0.;
            double i=(f+v)/Z;
            return {i,1./Z,v,i+(v-start)*C_dt,v,state>0};
        }
        double z=Z+.5/C_dt;
        double m=(f+start)/z;
        double last=start-m/C_dt;
        if (last>=-drop && last<=bus+drop)
            return {m,1./z,last,0.,.5*(start+last),false};
        // Once clamped, mean = limit + K/M. Select the root continuous
        // with the free ramp. Use the conjugate near cancellation.
        bool high=last>bus+drop;
        double v=high ? bus+drop : -drop;
        double a=f+v, delta=start-v;
        double k=.5*delta*delta*C_dt;
        double discriminant=std::sqrt(a*a+4.*Z*k);
        double b=high?-discriminant:discriminant;
        if (k==0.) m=a/Z;
        else if (a*b<0.) m=2*k/(b-a);
        else m=(a+b)/(2.*Z);
        double dv=k==0 ? 0. : k/m;
        return {m,1./(Z+(k==0?0.:dv/m)),v,m-delta*C_dt,v+dv,high};
    }
};
struct ChargeNetwork {
    std::array<double,3> v{};
    double previous=0.;
    unsigned iterations=0;
    double field(double C) const { return .5*C*(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]); }
    double solve(const ChargeLeg (&legs)[3],ChargeLeg::Point (&point)[3]) {
        double lo=1.e100,hi=-1.e100;
        for (const auto& l:legs) {
            lo=std::min(lo,l.d-l.drop);
            hi=std::max(hi,l.d+l.bus+l.drop);
        }
        double n=std::clamp(previous,lo,hi);
        for(int it=0;it<60;it++) {
            double sum=0., slope=0.;
            for(int k=0;k<3;k++) {
                point[k]=legs[k].evaluate(n);
                sum+=point[k].M;
                slope+=point[k].slope;
            }
            if (std::abs(sum)<=3e-13 || hi-lo<1e-12 || n+sum/slope==n) {
                previous=n; iterations=std::max(iterations,unsigned(it+1));
                return n;
            }
            if (sum>0.) lo=n; else hi=n;
            double candidate=n+sum/slope;
            n=(candidate>lo && candidate<hi) ? candidate : .5*(lo+hi);
        }
        throw std::logic_error("capacitive neutral did not converge");
    }
};
} // namespace drive
