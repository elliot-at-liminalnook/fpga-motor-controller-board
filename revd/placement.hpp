// Separate numerical counterfactual. No force or landing time from the
// object simulator is available to the release supervisor.
#pragma once
#include <algorithm>
#include <cmath>
namespace landing {
struct Policy {
    double friction,ramp,soft,settle,clearance;
};
thread_local Policy policy{};
struct Window {
    int start=-1;
    double level=0.;
    void command(int i,bool requested,double dt,double& value,double& withdraw) {
        if(!requested) {level=value;return;}
        if(start<0)start=i;
        double t=(i-start)*dt;
        if(t<policy.ramp+policy.settle) {
            double s=policy.ramp>0.?std::min(1.,t/policy.ramp):1.;
            value=level+(policy.soft-level)*s*s*s*(10.-15.*s+6.*s*s);
            withdraw=0.;
        }
    }
};
struct Interval {
    double x=0.,u=0.,loss=0.;
};
// Exact solution of mass * acceleration + b * velocity = force - friction.
// Use a static support impulse when at rest and inside the cone.
inline Interval ground(double dt,double m,double b,double old,double force,double bound) {
    Interval r{0.,old,0.};
    for(int k=0;k<2 && dt>0.;++k) {
        if(r.u==0. && std::abs(force)<=bound)break;
        double sign=r.u!=0.?std::copysign(1.,r.u):std::copysign(1.,force);
        double a=(force-sign*bound)/m,rate=b/m;
        bool reversal=r.u*a<0.;
        double zero=reversal?(rate>0.?std::log1p(-rate*r.u/a)/rate:-r.u/a):dt+1.;
        double t=std::min(zero,dt);
        double z=t*rate;
        double phi=z<1.e-6?1.-z/2.+z*z/6.:-std::expm1(-z)/z;
        double psi=z<1.e-4?.5-z/6.+z*z/24.:(1.-phi)/z;
        double slope=a-rate*r.u;
        r.x+=t*(r.u+slope*t*psi);
        r.u=zero<=dt?0.:r.u+slope*t*phi;
        dt-=t;
    }
    r.loss=force*r.x-.5*m*(r.u-old)*(r.u+old);
    return r;
}
}
extern "C" int d_policy(const double* p) {
    landing::policy={p[0],p[1],p[2],p[3],p[4]};
    return 0;
}
extern "C" void d_ground(int n,const double* p,double* out) {
    for(int i=0;i<n;++i) {
        auto r=landing::ground(p[0],p[1],p[2],p[3],p[4],p[5]);
        out[0]=r.x;out[1]=r.u;out[2]=r.loss;
        p+=6;out+=3;
    }
}
