#include "../plant/flex_arm.hpp"
#include <iostream>
#include <sstream>
#include <iomanip>

namespace {
void close(double x,double y,double tol) {
    if(!std::isfinite(x+y) || std::abs(x-y)>tol)
        throw std::logic_error("flexible mass, heat or dynamics reference");
}

flex::Arm setup(double k,double gap=0.,double braking=0.) {
    flex::Arm a;
    // Choose independently calculable inertia values for the loose rig.
    // 2:1 elbow main, 4:1 backup, initial coupling 0.0525 kg m².
    a.body={.45+.05+.02,.0525+.01/2.+.004/4.,.06+.01+.004,
            9.,2.,.25,.2};
    std::ostringstream s;
    s<<std::setprecision(17)<<"0 0 ";
    for(auto leg:std::array<limb::Pair,4>{{{.05,12.},{.01,2.},{.02,10.},{.004,4.}}})
        s<<leg.h<<" "<<leg.e<<" "<<k<<" "<<gap<<" 0 "<<braking<<" 0 1e-10 ";
    std::istringstream f(s.str());
    a.configure(f,.00005);
    return a;
}
void matrix() {
    // Compare each independent row of the unreduced six-equation system
    // to accelerations returned by the reduced solver. No friction here.
    constexpr double dt=1.e-6;
    for(int n=-250;n<=250;++n) {
        auto a=setup(1000.);
        double e=n*.01,h=n*.002;
        a.q={h,e};a.w={.2,-.6};
        a.path[0].q=h+.002;
        a.path[1].q=e-.004;
        a.path[2].q=h-.001;
        a.path[3].q=e+.002;
        double s=2.*.25/9.80665;
        double d=s*(1.-std::cos(e));
        double bh=7.*std::cos(h)+2.*std::cos(h+e)-s*std::sin(e)*(-.6)*(.4-.6);
        double be=2.*std::cos(h+e)+s*std::sin(e)*.04;
        a.move({4.,-2.},{1.,1.},{},dt,false);
        double x=(a.w.h-.2)/dt,y=(a.w.e+.6)/dt;
        double lh=a.path[0].w/dt,le=a.path[1].w/dt;
        double rh=a.path[2].w/dt,re=a.path[3].w/dt;
        close((.45-2*d)*x+(.0525-d)*y+.005*le+.001*re+bh,1.,1.e-8);
        close((.0525-d)*x+.06*y+be,-2.,1.e-8);
        close(.05*lh,2.,1.e-8);
        close(.01*le+.005*x,2.,1.e-8);
        close(.02*rh,1.,1.e-8);
        close(.004*re+.001*x,-2.,1.e-8);
    }
}
void forced() {
    auto a=setup(1000.);
    // One quarter of a sine wave driven by a step with the joint locked.
    const double omega=std::sqrt(1000./.05);
    constexpr int n=200000;
    const double dt=std::acos(-1.)/(2.*omega*n);
    for(int j=0;j<n;++j)a.move({3.,0.},{1.,1.},{},dt,true);
    close(a.path[0].q,.003,1.e-9);
    close(a.path[0].w,.003*omega,5.e-6);
    close(a.mismatch(),0.,2.e-7);
}
void stopping() {
    auto a=setup(1000.,.1,5.);
    a.path[0].w=2.;
    a.energy=a.stored();
    constexpr double dt=2.e-7;
    for(int j=0;j<120000;++j)a.move({},{1.,1.},{},dt,true);
    close(a.path[0].w,0.,1.e-10);
    close(a.path[0].q,.02,3.e-7);
    close(a.path[0].slip,.1,2.e-6);
    close(a.mismatch(),0.,2.e-6);
    a.path[0].q=.12;
    a.broken_mask=1;
    a.disconnect();
    close(a.removed,.2,1.e-9);
    a.disconnect();
    close(a.removed,.2,1.e-9);
    close(a.path[0].spring(0.,0.,dt),0.,1.e-9);
}
}

int main() {
    matrix();
    forced();
    stopping();
    std::cout<<"501 matrix states, spring step, braking work and separated shaft\n";
}
