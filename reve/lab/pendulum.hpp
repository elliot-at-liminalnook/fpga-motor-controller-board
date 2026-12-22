#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <stdexcept>
#include "../controller/balance.h"

namespace pendulum {
constexpr double g=9.80665,dt=.0005,tau=std::numbers::pi*2;
struct Body {
    double M,h,I,m,r,J,point,rolling,friction,viscous,grip;
    double all() const {return M+2.*(m+J/(r*r));}
    double pitch() const {return I+M*h*h;}
};

struct State {
    double x,theta,v,w;
    double relative(const Body& b) const {return v/b.r-w;}
    double shaft(const Body& b) const {return x/b.r-theta;}
    State go(State change,double step) const {
        return {x+change.x*step,theta+change.theta*step,v+change.v*step,w+change.w*step};
    }
    double energy(const Body& b) const {
        return .5*(b.all()*v*v+b.pitch()*w*w)+b.M*b.h*(g*std::cos(theta)+v*w*std::cos(theta));
    }
};

struct Slope {
    State derivative;
    double work,external,dissipation,tire,normal,effort;
};

inline Slope system(const Body &b,const State &s,double motor,double push) {
    double rel=s.relative(b),cs=std::cos(s.theta),sn=std::sin(s.theta);
    double bearing=2.*(b.viscous*rel+b.friction*std::tanh(rel/.10));
    double resistance=b.rolling*(b.M+2.*b.m)*g*std::tanh(s.v/.008);
    double effort=motor-bearing;
    double a=b.all(),c=b.pitch(),q=b.M*b.h;
    double couple=q*cs,det=a*c-couple*couple;
    double forward=push+effort/b.r-resistance+q*sn*s.w*s.w;
    double tilt=push*b.point*cs-effort+q*g*sn;
    double acc=(forward*c-tilt*couple)/det;
    double angular=(tilt*a-forward*couple)/det;
    double traction=(effort-2.*b.J*acc/b.r)/b.r;
    double load=(b.M+2.*b.m)*g-q*(cs*s.w*s.w+sn*angular);
    return {{s.v,s.w,acc,angular},motor*rel,push*(s.v+b.point*cs*s.w),
            resistance*s.v+bearing*rel,traction,load,effort};
}

struct Result {
    double work=0.,push=0.,heat=0.,peak=0.,normal=1.e6,mismatch=0.;
    void add(Slope y,double width) {
        work+=y.work*width;
        push+=y.external*width;
        heat+=y.dissipation*width;
        peak=std::max(peak,std::abs(y.tire)/std::max(y.normal,.01));
        normal=std::min(normal,y.normal);
    }
};

inline State step(const Body &b,State s,double motor,double push,double h,Result& metrics) {
    auto k1=system(b,s,motor,push);
    auto k2=system(b,s.go(k1.derivative,h*.5),motor,push);
    auto k3=system(b,s.go(k2.derivative,h*.5),motor,push);
    auto k4=system(b,s.go(k3.derivative,h),motor,push);
    State y=s;
    for(auto *z:{&k1,&k2,&k3,&k4}){
        double w=(z==&k1 || z==&k4) ? h/6.:h/3.;
        y=y.go(z->derivative,w);
        metrics.add(*z,w);
    }
    return y;
}
}
