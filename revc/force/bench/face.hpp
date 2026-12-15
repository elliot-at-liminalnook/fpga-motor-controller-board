#pragma once
#include "pad.hpp"

namespace touch {
// The cover does not replace the object mechanics. Its inertia, stored
// energy and damping are independent of the object and finger carrier.
struct Face {
    const World& w;
    const double h;
    double z, speed, transfer=0., dissipated=0.;
    Face(const World& w,double h): w(w),h(h),z(w.x0-w.extension),speed(w.v0-w.relative) {}

    // Discrete derivative of the two elastic energies. Avoid
    // subtracting adjacent potentials near zero travel.
    static double extension(double shift,double length,double span) {
        return sq(shift)/(length+span);
    }
    double web_energy(double x) const {
        if(!w.face_web) return 0.;
        double l=w.face_span;
        double u=extension(x,std::sqrt(sq(l)+sq(x)),l);
        return w.face_web*sq(l*u);
    }
    // An optional parallel support has a uniform distribution of
    // closing distances. Integrate the linear springs in the engaged
    // portion. A zero width retains the original single spring.
    static double difference(double a,double b,double d) {
        double u=max(0.,a), v=max(0.,b);
        if(!u && !v) return 0.;
        double duty=(u && v) ? 1. : (v-u)/d;
        return duty*(sq(u)+u*v+sq(v));
    }
    // A graded backing has contact area proportional to the cube of
    // travel up to full contact. Mean spring force within one step is
    // the integral of the fourth power up to the last closing height
    // and of a straight line after it. Either velocity sign can cross
    // both boundaries. The polynomial form also handles rest.
    static double fourth(double a,double b,double r) {
        if(a<=0. && b<=0.) return 0.;
        if(a>=r && b>=r) return .5*(a+b)-.75*r;
        double lo=min(a,b), hi=max(a,b);
        double u=max(0.,lo), v=min(r,hi);
        // Compute both fractions from the same represented endpoints.
        // Near full engagement the spring force is already large. A
        // tiny mismatch in subinterval widths can spoil convergence.
        double share=lo>=0. && hi<=r ? 1. : (v-u)/(hi-lo);
        double x=u/r,y=v/r;
        double partial=(sq(sq(x))+sq(x)*sq(y)+sq(sq(y)))+x*y*(sq(x)+sq(y));
        double result=.05*r*share*partial;
        if(hi>r) result+=(hi-r)/(hi-lo)*(.5*hi-.25*r);
        return result;
    }
    double backing(double a,double b,double d) const {
        double r=w.face_ramp;
        if(w.face_grade) return w.face_stiff*fourth(a,b,r);
        if(!r) {
            double l=max(0.,a), h=max(0.,b);
            if(!l && !h) return 0.;
            double fraction=(l && h) ? 1. : (h-l)/d;
            return w.face_stiff*.5*(l+h)*fraction;
        }
        return w.face_stiff/(6.*r)*(difference(a,b,d)-difference(a-r,b-r,d));
    }
    double stored(double shift) const {
        double u=max(0.,shift-w.face_knee);
        if(!w.face_ramp) return .5*w.face_stiff*sq(u);
        if(w.face_grade) {
            double r=w.face_ramp;
            double v=min(u,r);
            double tail=max(0.,u-r);
            return w.face_stiff*(.05*sq(v)*sq(v/r)*(v/r)+tail*(.25*r+.5*tail));
        }
        double v=max(0.,u-w.face_ramp);
        return w.face_stiff/(6.*w.face_ramp)*(u*sq(u)-v*sq(v));
    }
    double viscous(double shift,double relative) const {
        if(!w.face_visc) return 0.;
        double a=shift-w.face_knee, d=h*relative;
        return max(-1.,w.face_visc*relative)*backing(a,a+d,d);
    }
    double tension(double shift,double relative) const {
        const double a=shift, d=h*relative, b=a+d;
        double mean=.5*(a+b);
        double square=(a*a+a*b+b*b)/3.;
        double pressure=w.face_spring*mean+w.face_dash*relative;
        // An asymmetric second spring engages only on compression.
        // The curvature describes a symmetric bonded layer.
        if(w.face_curve) {
            double x=(a*b>=0. ? std::copysign(square,mean) :
                       (abs(b)*b*b-abs(a)*a*a)/(3.*d));
            pressure+=.5*w.face_curve*x;
        }
        if(w.face_web) {
            // The spokes lengthen from L to sqrt(L^2+x^2). A linear
            // pre-tension term is in face_spring. This difference
            // quotient integrates the remaining stored energy exactly.
            double l=w.face_span;
            double r=std::sqrt(sq(l)+sq(a)), t=std::sqrt(sq(l)+sq(b));
            double da=extension(a,r,l), db=extension(b,t,l);
            pressure+=w.face_web*sq(l)*(da+db)*(a+b)/(r+t);
        }
        if(w.face_stiff) {
            double extra=backing(a-w.face_knee,b-w.face_knee,d);
            pressure+=extra*max(0.,1.+w.face_visc*relative);
        }
        return pressure;
    }
    double energy(double y) const {
        double d=y-z;
        if(!w.face_web && !w.face_ramp)
            return .5*(w.face_mass*sq(speed)+w.face_spring*sq(d)
                       +w.face_stiff*sq(max(0.,d-w.face_knee))
                       +w.face_curve/3.*abs(d)*sq(d));
        return web_energy(d)+stored(d)+.5*(w.face_mass*sq(speed)+w.face_spring*sq(d)
                   +w.face_curve/3.*abs(d)*sq(d));
    }

    // Read-only midpoint of the viscoelastic law, including separation.
    // Never advance relaxation history during the velocity iteration.
    double reaction(const Pad& pad,double d) const {
        if(!pad.memory) return pad.force(d);
        double scale=1.,back=0.;
        for(int j=0;j<3;++j) {
            scale-=pad.weights[j]*(1.-pad.b[j]);
            back+=pad.weights[j]*pad.b[j]*pad.z[j];
        }
        return max(0.,scale*pad.force(d)-back);
    }
};
} // namespace touch
