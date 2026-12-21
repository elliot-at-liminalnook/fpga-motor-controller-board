#pragma once
// Imposed-speed winding in fixed two-axis coordinates. Each constant pole
// interval has one decaying term and one rotating term. Integrate the work
// analytically. Never use the digital pulse or current reconstruction formula.
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstdint>
#include <numbers>
#include <stdexcept>
namespace switched {
using C=std::complex<double>;
using Phases=std::array<double,3>;
constexpr double rt=.86602540378443864676372;
constexpr C j(0.,1.);
constexpr C weights[3]={{1.,0.},{-.5,-rt},{-.5,rt}};
inline C rot(double a) { return C(std::cos(a),std::sin(a)); }
inline double realprod(C x,C y) {
    return x.real()*y.real()-x.imag()*y.imag();
}
inline double dot(C x,C y) {
    return x.real()*y.real()+x.imag()*y.imag();
}
inline C space(const Phases &v) {
    return {(2*v[0]-v[1]-v[2])/3,(v[1]-v[2])*(2*rt/3)};
}
inline Phases phase(C v) {
    return {v.real(),-.5*v.real()+rt*v.imag(),-.5*v.real()-rt*v.imag()};
}
inline double top(C v) {
    return std::max(std::abs(v.real()),.5*std::abs(v.real())+rt*std::abs(v.imag()));
}
inline void need(bool ok,const char *what) {
    if(!ok) throw std::logic_error(what);
}

struct Motor {
    double R,L,K,pairs;
};
struct Work {
    C amp_s={};
    double duration=0.,sum_i2_s=0., electrical_J=0., shaft_J=0., copper_J=0., field_J=0.;
    double peak_A=0.; // peak at switching boundaries, not a short circuit limit
    double balance() const {return electrical_J-shaft_J-copper_J-field_J;}
    void add(const Work &other) {
        amp_s+=other.amp_s;
        duration+=other.duration;
        sum_i2_s+=other.sum_i2_s;
        electrical_J+=other.electrical_J;
        shaft_J+=other.shaft_J;
        copper_J+=other.copper_J;
        field_J+=other.field_J;
        peak_A=std::max(peak_A,other.peak_A);
    }
};

// b is the response to the magnet voltage at time zero, e the rotor basis.
struct Interval {
    C a,b,c,e,voltage;
    double w,r;
    C value(double t) const {return a+b*rot(w*t)+c*std::exp(-r*t);}
    C integrate(double t,const Motor &p,Work &out) const {
        const double decay=std::exp(-r*t);
        const C shift=rot(w*t);
        const C signal=b*shift;
        const C result=a+signal+c*decay;
        // Integrals of exp(-jw t), exp(-r t), exp((-r-jw)t).
        const C g=std::abs(w*t)<1.e-4 ?
            C(t*(1-w*w*t*t/6),-.5*w*t*t*(1-w*w*t*t/12)):
            C(shift.imag()/w,(shift.real()-1)/w);
        const double h=-std::expm1(-r*t)/r;
        const C k=C(r,-w)*C(r*h+decay*(1-shift.real()),decay*shift.imag())/(r*r+w*w);
        const C fixed=a*t+b*std::conj(g)+c*h;
        const C rotating=std::conj(e)*(a*g+b*t+c*k);
        const double mean2=(std::norm(a)+std::norm(b))*t+
            std::norm(c)*.5*(1+decay)*h+2*(dot(a,b*std::conj(g)+c*h)+dot(b,c*k));
        out.amp_s+=rotating;
        out.duration+=t;
        out.sum_i2_s+=1.5*mean2;
        out.electrical_J+=1.5*dot(voltage,fixed);
        out.shaft_J+=p.K*(w/p.pairs)*rotating.real();
        out.copper_J+=1.5*p.R*mean2;
        out.field_J+=.75*p.L*(std::norm(result)-std::norm(a+b+c));
        out.peak_A=std::max({out.peak_A,top(a+b+c),top(result)});
        return result;
    }
};
struct Winding {
    Motor p;
    double r,w;
    C back,axis,current;
    Winding(Motor param,double mechanical,double initial=0.,C state={}):
            p(param), r(p.R/p.L), w(p.pairs*mechanical),
            back(-p.K*mechanical*(2./3)/C(p.R,p.L*w)),axis(rot(initial)),current(state) {
        need(p.R>0. && p.L>0. && p.pairs>=1. && p.K>0., "machine parameters");
    }
    Interval make(const Phases &poles) const {
        C v=space(poles), a=v/p.R, b=back*axis;
        return {a,b,current-a-b,axis,v,w,r};
    }
    void advance(const Interval &q,double t,Work &out) {
        current=q.integrate(t,p,out);
        axis*=rot(w*t);
    }
};
} // namespace switched
