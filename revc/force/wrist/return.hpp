#pragma once
#include "direction.hpp"

namespace stylus {
// Start at the calibrated centre with the guide released from a fixture.
// The mandating logic knows an estimated restoring force at centre.
// It does not get to observe the actual preload, grip or spring rate.
struct Return : Servo {
    double trim=0.,shunt=0.;
    void prepare(std::istream& in) {
        Servo::prepare(in);
        if(!(in>>trim>>shunt) || std::abs(trim)>.95 || shunt<0. || shunt>80. ||
           plan.conditional!=0.)throw std::invalid_argument("return plan");
    }
    double compute(const Reading& r,double target,int j) {
        double old=command;
        Servo::compute(r,target,j);
        const auto& c=plan;
        command=cap((effort+trim)/c.force_constant,c.ceiling);
        double lead=c.anticipate*c.lag*(command-old)/frame;
        return cap(c.resistance*command+c.shunt_gain*(command-r.amps)+lead,c.bus);
    }
};
} // namespace stylus
