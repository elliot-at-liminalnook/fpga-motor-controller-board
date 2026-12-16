#pragma once
#include "face.hpp"

namespace touch {
// An optional tipping disk. The generalized coordinate is angle times
// the inner membrane radius. Its force is moment divided by that radius.
// A positive tilt reduces the coordinate of a point on the right.
struct Rim {
    const World& w;
    const Face& face;
    const double lever, mass, extra;
    double displacement=0., rate=0., power=0., restoring=0., moment=0., peak=0., excursion=0.;
    std::array<double,8> ring{}, x{}, gap{}, factor{};
    Rim(const World& w,const Face& f):w(w),face(f),
        lever(w.rim_lever/w.rim_inner),mass(w.rim_inertia/sq(w.rim_inner)),
        extra(.5*(w.rim_first-1.)*w.face_spring) {
        require(w.rim_inner>0. && w.rim>=0. && w.rim_first>=1. && abs(w.rim_scale)<1.,
            "pad sector geometry");
        if(!w.rim) {
            require(!(w.rim_inertia || w.rim_lever || w.rim_slope || w.rim_pair ||
                      w.rim_phase || w.rim_scale || w.rim_first!=1.),"pad tilt disabled");
            return;
        }
        require(w.beam_k && w.face_mass && w.face_web && w.face_stiff &&
                !w.face_ramp && !w.face_curve && !w.skin && mass>0.
                && abs(lever)<=1. && w.rim>w.rim_inner,"pad tilt model");
        for(int i=0;i<8;++i) {
            double theta=i*tau/8.;
            // The film is continuous. Rotate only the eight posts.
            ring[i]=std::cos(theta);
            double a=std::cos(theta+w.rim_phase);
            x[i]=a*w.rim/w.rim_inner;
            gap[i]=w.face_knee+w.rim_slope*a+w.rim_pair*(2.*a*a-1.);
            factor[i]=1.+a*w.rim_scale;
            require(gap[i]>0.,"unloaded support");
        }
    }

    double point() const {return face.z-lever*displacement;}
    double energy(double z) const {
        double v=0.;
        for(int i=0;i<8;++i) {
            double a=z+ring[i]*displacement;
            double b=z+x[i]*displacement-gap[i];
            v+=.5*w.face_spring*sq(a)+face.web_energy(a)
                +.5*w.face_stiff*factor[i]*sq(max(0.,b));
        }
        return v/8.+.5*(sq(rate)*mass+extra*sq(displacement)+w.face_mass*sq(face.speed));
    }

    // Integrate the same spring laws across the whole substep. The
    // opposite reactions on the body and the plate conserve momentum.
    double response(double z,double speed,double tilt_speed) {
        double force=0., torque=0., dissipation=0., top=0.;
        double h=face.h, L=w.face_span;
        for(int i=0;i<8;++i) {
            double r=ring[i], a=z+r*displacement;
            double v=speed+r*tilt_speed, b=a+h*v;
            double l=std::sqrt(sq(L)+sq(a)),m=std::sqrt(sq(L)+sq(b));
            double f=.5*w.face_spring*(a+b)+w.face_dash*v+
                w.face_web*sq(L)*(Face::extension(a,l,L)+Face::extension(b,m,L))*(a+b)/(l+m);
            dissipation+=w.face_dash*sq(v);
            double y=x[i], c=z+y*displacement-gap[i];
            double local=speed+y*tilt_speed;
            double p=factor[i]*face.backing(c,c+h*local,h*local);
            double viscous=p*max(-1.,w.face_visc*local);
            dissipation+=viscous*local;
            double post=p+viscous;
            top=max(top,post);
            force+=f+post;
            torque+=r*f+y*post;
        }
        power=dissipation/8.;
        restoring=torque/8.+extra*(displacement+.5*h*tilt_speed);
        trial=top/8.;
        return force/8.;
    }
    double trial=0.;
    void commit(double z,double speed) {
        moment+=restoring*w.rim_inner;
        peak=max(peak,trial);
        displacement+=face.h*speed;
        rate=2.*speed-rate;
        excursion=max(excursion,abs(z)+abs(displacement));
    }
};
} // namespace touch
