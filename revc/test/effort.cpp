#include "../plant/effort.hpp"
#include <iostream>
using namespace effort;

int main(){
    unsigned checks=0,signs=0,windows=0;
    auto close=[&](double x,double y,double bound) {
        need(std::abs(x-y)<=bound,"independent torque balance");++checks;
    };
    for(double eta:{.7,.8,.9,1.}) {
        for(int k=-128;k<=128;++k) {
            double target=k/128.;
            auto bound=torque_guard::authority(target,eta,1.);
            for(double corrupt:{-4.,-1.,-.5,0.,.5,1.,4.}) {
                double motor=bound.clamp(corrupt);
                need(std::abs(motor)<=1. && eta*std::abs(motor)<=std::abs(target)+1e-13 &&
                     std::abs(motor)+1e-13>=eta*std::abs(target) &&
                     motor*target>=0.,"effort clamp");
                ++signs;
            }
        }
    }
    for(unsigned length:{1u,2u,9u,18u,36u,72u}) {
        torque_guard::Monitor observations;
        // A cubic position has a linear acceleration. The triangular
        // quadrature and centered second difference must then agree.
        const double J=.02;
        for(unsigned k=0;k<1000;++k) {
            double time=k/7200.;
            double q=.012+.2*time+3.*time*time+5.*time*time*time;
            double a=6.+30.*time;
            observations.append({q,1.7,1.7+J*a},length,J,1.,0.,1.e-8,0.,0.,0.);
        }
        need(!observations.flag,"spurious acceleration residual");
        close(observations.peak,0.,1.e-8);
        for(unsigned k=0;k<2*length+3;++k)
            observations.append({0.,-1.,1.},length,J,1.,0.,.01,0.,0.,0.);
        need(observations.flag,"incompatible measurements");
        for(unsigned k=0;k<2*length+3;++k)
            observations.append({0.,1.,1.},length,J,1.,0.,.01,0.,0.,0.);
        need(observations.flag,"observer latch");
        ++windows;
    }
    // This range of acceleration reverses motion in a quantized encoder.
    for(int bits:{12,16}) {
        torque_guard::Monitor observations;
        double pitch=tau/((1u<<bits)*8.);
        for(unsigned k=0;k<700;++k) {
            double t=k/7200.;
            double x=.005+.4*t-8.*t*t;
            observations.append({std::round(x/pitch)*pitch,.32,0.},18,.02,1.,
                               pitch,1.e-8,0.,0.,0.);
        }
        need(!observations.flag,"unaccounted position quantum");
        ++windows;
    }
    // A known effort on a locked load settles to itself. For a moving
    // distal body the stand and the coupling must each carry that effort.
    for(double wall:{0.,25.,100.,250.}) {
        Stand body;Setting s;
        s.fixture=wall;s.efficiency=1.;body.setup(s);
        for(int k=0;k<80000;++k)body.step(2.5,0.,.00001);
        close(body.link(),2.5,1.e-6);
        close(body.reaction(),2.5,1.e-6);
        close(body.body.rotor.q-body.body.output.q,2.5/body.body.link.K,1.e-9);
        close(body.body.output.q,wall ? 2.5/body.spring : 0.,1.e-9);
        close(body.mech_error,0.,2.e-7);
    }
    Drive c;Setting s;s.method=2;s.guard=7;
    c.setup(s);
    // Nonzero stale data after a stop must not generate a new command.
    for(int k=0;k<200;++k) {
        double target=k<50 ? .3 : k<100 ? -.2 : k<150 ? 0.:.3;
        double u=c.clock(k,target,0.,0.,-7.,3.,k==155,0.);
        if(k<2 || (k>=102 && k<152) || k>=155)close(u,0.,0.);
        else if(k<52 || k>=152)close(u,.3/.9,1.e-8);
        else close(u,-.2*.9,1.e-8);
    }
    std::cout<<"{\"checks\":"<<checks<<",\"limits\":"<<signs<<",\"windows\":"<<windows<<"}\n";
}
