#pragma once
#include "relax.hpp"

namespace touch {
// Absolute position z of a moving coil. Its suspension and magnetic
// force act against housing S. An elastic rod links z to a point D
// set by a summing lever. No ideal commanded force enters the plant.
//
// k   S       D-S (g is a signed displacement ratio)
// 1   base    g*y               fixed case
// 2   base    g*(y-x)           fixed differential
// 3   y       no rod            inertia only
// 4   base    g*(face-foot)     fixed differential across pad
// 5   x       g*(y-x)           motor-mounted case
// 6   foot    g*(face-foot)     tip-mounted case
// 7   base    g*(y-x)+r*(face-foot)   sum of both elastic travels
// Housing and estimated lever masses belong in the respective bodies.
struct Voice {
    struct Point {
        double x,y,foot,cap;
        double dot(double a,double b,double d,double f) const {
            return x*a+y*b+foot*d+cap*f;
        }
    };
    const World& w;
    const int type;
    const double h;
    const Relax rc;
    Point S{},D{},force{};
    double x=0.,gap=0.,v=0.,i=0.,u=0.,heat=0.,input=0.;
    double mean=0.,rate=0.,slide=0.,rod=0.,stroke=0.,peak=0.,load=0.;
    double t=0.,s=0.,c=0.,d=0.;
    Voice(const World& world,double dt0)
     :w(world),type(int(clamp(w.voice,0.,7.))),h(dt0),
      rc(type ? h*w.voice_ohm/w.voice_H : 1.) {
        require(whole(w.voice,0,7) && (type==7 ? w.voice_pad>0. && w.voice_pad<=2. : !w.voice_pad),"secondary placement");
        if(!type) {
            require(!(w.voice_ratio || w.voice_kg || w.voice_ohm || w.voice_H ||
                     w.voice_BL || w.voice_k || w.voice_b || w.rod_k || w.rod_b ||
                     w.voice_gain!=1.),"secondary disabled");
            return;
        }
        require(w.series && w.beam_k && w.face_mass && !w.under_mass && !w.common_mass
                && w.x0==0. && !w.v0 && !w.extension && !w.relative,
                "secondary needs a separate resting drive, beam and cap");
        require(w.voice_ohm>0. && w.voice_H>0. && w.voice_BL>0. && w.voice_kg>0. &&
                w.voice_b>=0. && w.voice_k>=0. && w.rod_b>=0. &&
                w.voice_gain>0. && w.voice_gain<4.,"secondary constants");
        const double g=w.voice_ratio;
        if(type==3) {
            require(!g && !w.rod_k && !w.rod_b && w.voice_k,"reaction support");
            S.y=1.;
        } else {
            require(g>0. && g<10. && w.rod_k>0.,"secondary lever");
            if(type==5) S.x=1.;
            if(type==6) S.foot=1.;
            D=S;
            if(type==4 || type==6) {
                D.cap+=g;
                D.foot-=g;
            } else {
                D.y+=g;
                if(type!=1) D.x-=g;
                D.cap=w.voice_pad;
                D.foot=-w.voice_pad;
            }
        }
        s=w.voice_b+.5*h*w.voice_k+sq(w.voice_BL)*rc.mean/w.voice_ohm;
        d=w.rod_b+.5*h*w.rod_k;
    }

    double energy() const {
        return .5*(w.voice_kg*sq(v)+w.voice_k*sq(x)+w.rod_k*sq(gap)+w.voice_H*sq(i));
    }
    void prepare() {
        t=w.voice_BL*(i+rc.mean*(u/w.voice_ohm-i))-w.voice_k*x;
        c=w.rod_k*gap;
    }

    void predict(double a,double b,double q,double f) {
        // Back EMF uses the motion relative to S. Solve implicitly for
        // average armature velocity, then return BOTH possible reactions.
        double vs=S.dot(a,b,q,f), vd=D.dot(a,b,q,f);
        double k=2.*w.voice_kg/h;
        mean=(k*v+t+s*vs-c+d*vd)/(k+s+d);
        rate=mean-vs;
        slide=mean-vd;
        double magnet=t-s*rate;
        rod=c+d*slide;
        force={rod*D.x-magnet*S.x,rod*D.y-magnet*S.y,
               rod*D.foot-magnet*S.foot,rod*D.cap-magnet*S.cap};
    }
    void commit(double& lost) {
        double di=(u-w.voice_BL*rate)/w.voice_ohm-i;
        input+=h*u*(i+di*rc.mean);
        heat+=h*w.voice_ohm*(sq(i)+2.*rc.mean*i*di+rc.square*sq(di));
        i+=rc.end*di;
        x+=h*rate;
        gap+=h*slide;
        v=2.*mean-v;
        lost+=h*(w.voice_b*sq(rate)+w.rod_b*sq(slide));
        stroke=max(stroke,abs(x));
        peak=max(peak,abs(i));
        load=max(load,abs(rod));
    }
};
} // namespace touch
