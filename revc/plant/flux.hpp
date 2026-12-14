#pragma once
#include "charge.hpp"
#include <cmath>
#include <algorithm>
#include <array>
#include <stdexcept>

// Isotropic stator saturation with an independent constant magnet flux.
// r is amplitude-invariant current. The incremental radial inductance
// decreases from L0 to floor*L0. The transverse inductance is flux/r.
namespace drive {
struct Flux {
    double floor=1.,knee=45.;
    unsigned worst=0;
    double residual=0.;
    using Vec=std::array<double,3>;
    void set(double fraction,double amps) {
        if(!(fraction>0. && fraction<=1. && amps>0.))
            throw std::logic_error("non-passive saturation parameters");
        floor=fraction;knee=amps;
    }
    static double radius(const Vec& i) {
        return std::sqrt((2./3.)*(i[0]*i[0]+i[1]*i[1]+i[2]*i[2]));
    }
    double radial(double r,double L) const {
        double z=r/knee;
        return L*(floor+(1.-floor)/(1.+z*z));
    }
    double secant(double r,double L) const {
        double z=r/knee;
        return z<1.e-10?L:L*(floor+(1.-floor)*std::atan(z)/z);
    }
    double stored(const Vec& i,double L) const {
        double r=radius(i),z=r/knee;
        return .75*L*(floor*r*r+(1.-floor)*knee*knee*std::log1p(z*z));
    }
    // Solve for one scalar: the secant at the end of the interval.
    // For each trial L1, use the existing isolated-neutral solver with
    // flux change L1*(2*M-i0) - Lold*i0. Implicit differentiation of
    // sum(M)=0 gives the neutral adjustment for the Newton step.
    double solve(ChargeNetwork& caps,ChargeLeg (&legs)[3],ChargeLeg::Point (&point)[3],
                 const Vec& initial,double dt,double L) {
        if(floor==1.) return caps.solve(legs,point);
        const double start=secant(radius(initial),L);
        Vec r{},offset{};
        for(int k=0;k<3;k++) {
            r[k]=legs[k].Z-2*L/dt;
            offset[k]=legs[k].d-2*L/dt*initial[k];
        }
        double high=L,low=floor*L,trial=start;
        for(unsigned loop=1;loop<=50;loop++) {
            for(int k=0;k<3;k++) {
                legs[k].d=(trial+start)/dt*initial[k]+offset[k];
                legs[k].Z=2*trial/dt+r[k];
            }
            double neutral=caps.solve(legs,point);
            Vec next;
            double weighted=0.,total=0.;
            for(int k=0;k<3;k++) {
                next[k]=2*point[k].M-initial[k];
                weighted+=next[k]*point[k].slope;
                total+=point[k].slope;
            }
            double magnitude=radius(next);
            double sec=secant(magnitude,L);
            double error=trial-sec;
            if(std::abs(error)<=4.e-15*L) {
                worst=std::max(worst,loop);
                residual=std::max(residual,std::abs(error)*magnitude);
                return neutral;
            }
            if(error>0.) high=trial; else low=trial;
            double moment=0.;
            for(int k=0;k<3;k++) {
                double relative=next[k]-weighted/total;
                moment+=relative*relative*point[k].slope;
            }
            double derivative=1.;
            if(magnitude>1.e-10)
                derivative+=4.*(radial(magnitude,L)-sec)*moment/(3.*dt*magnitude*magnitude);
            double proposal=trial-error/derivative;
            trial=proposal>=low && proposal<=high ? proposal : .5*(low+high);
        }
        throw std::logic_error("saturating magnetic circuit did not converge");
    }
};
} // namespace drive
