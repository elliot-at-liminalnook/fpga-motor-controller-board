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
        if(w.face_stiff) {
            double l=max(0.,a-w.face_knee), r=max(0.,b-w.face_knee);
            if(l || r) {
                double fraction=(l && r) ? 1. : (r-l)/d;
                pressure+=w.face_stiff*.5*(l+r)*fraction;
            }
        }
        return pressure;
    }
    double energy(double y) const {
        double d=y-z;
        return .5*(w.face_mass*sq(speed)+w.face_spring*sq(d)
                   +w.face_stiff*sq(max(0.,d-w.face_knee))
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
