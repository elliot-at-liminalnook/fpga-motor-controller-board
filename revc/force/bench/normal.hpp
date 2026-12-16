#pragma once
#include "pickup.hpp"

namespace touch {
// Projection into two assumed local surface normals. For equal closing
// commands B the predicted sum of normal forces is
// B*(c_a+c_b) + Z_a*s_a + Z_b*s_b. Z are measured vertical reactions.
// Differential bias enters only through the difference of the cosines.
struct Normals {
    const Routine& c;
    double gain,s_a,s_b,denom;
    double value=0.;
    bool fresh=false;
    explicit Normals(const Routine& rule):c(rule) {
        require(whole(c.normal_goal,0.,1.) && abs(c.guess_a)<.32 && abs(c.guess_b)<.32 &&
                c.norm_tau>=dt && c.norm_bound>=0. && c.norm_age>=dt &&
                whole(c.norm_first,0.,2000000.),
                "directional force adjustment");
        gain=-std::expm1(-dt/c.norm_tau);
        s_a=std::sin(c.guess_a);
        s_b=std::sin(c.guess_b);
        denom=std::cos(c.guess_a)+std::cos(c.guess_b);
    }
    double apply(double want,double l,double r,int age,int frame) {
        if(!c.normal_goal || frame<c.norm_first) return 0.;
        fresh=age>=0 && age*dt<=c.norm_age;
        double ask=fresh ? (2.*want-l*s_a-r*s_b)/denom-want : 0.;
        double room=c.norm_bound*clamp((want-.05)/.15,0.,1.);
        double low=-min(.08*want,room);
        double high=min({c.limit-want,.08*want,room});
        value+=gain*(clamp(ask,low,high)-value);
        value=clamp(value,low,high);
        return value;
    }
};
} // namespace touch
