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
    double factor=0.,quartic=0.,preload=0.,trial=0.,drag=0.,skid=0.;
    Voice(const World& world,double dt0)
     :w(world),type(int(clamp(w.voice,0.,7.))),h(dt0),
      rc(type ? h*w.voice_ohm/w.voice_H : 1.) {
        require(whole(w.voice,0,7) && (type==7 ? w.voice_pad>0. && w.voice_pad<=2. : !w.voice_pad),"secondary placement");
        require(w.voice_fade>=0. && w.voice_cubic>=0. && w.voice_span>=0. &&
                abs(w.voice_shift)<=1. && (!w.voice_shift || w.voice_fade) &&
                (!(w.voice_fade || w.voice_cubic) || w.voice_span) &&
                w.voice_slip>=0. && w.voice_stick>=0. &&
                bool(w.voice_slip)==bool(w.voice_stick) &&
                (type || !(w.voice_span || w.voice_slip)),"armature model");
        require(w.voice_period>=0. && bool(w.voice_inl)==bool(w.voice_period) &&
                (!w.voice_inl || (type && tau*abs(w.voice_inl)<=w.voice_period)),
                "non-monotone secondary");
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
        factor=w.voice_BL;
        if(w.voice_cubic) quartic=.25*w.voice_k*w.voice_cubic/sq(w.voice_span);
        impedance();
        d=w.rod_b+.5*h*w.rod_k;
    }

    double applied(double nominal,double fault) const {
        double err=w.voice_inl ? w.voice_inl*std::sin(tau*nominal/w.voice_period) : 0.;
        return (nominal+err)*w.voice_gain+fault;
    }

    void impedance() {
        s=w.voice_b+.5*h*w.voice_k+sq(factor)*rc.mean/w.voice_ohm;
    }

    double energy() const {
        return .5*(w.voice_kg*sq(v)+w.voice_k*sq(x)+w.rod_k*sq(gap)+w.voice_H*sq(i))
            +quartic*sq(sq(x))+(w.voice_stick ? .5*sq(preload)/w.voice_stick : 0.);
    }
    void prepare() {
        // Hold the same coupling for induced voltage and force over
        // one substep. Normalize to the measured zero-position factor.
        if(w.voice_fade) {
            double q=x/w.voice_span;
            factor=w.voice_BL*(1.+w.voice_fade*sq(w.voice_shift))/
                         (1.+w.voice_fade*sq(q-w.voice_shift));
            impedance();
        }
        t=factor*(i+rc.mean*(u/w.voice_ohm-i))-w.voice_k*x;
        c=w.rod_k*gap;
    }

    // Average the restoring force along one displacement. Return its
    // slope for the scalar implicit solve. Keep the trial state separate
    // until the transmission accepts this step.
    double resistance(double dx) {
        const double y=x+dx;
        double slope=quartic*(sq(x+y)+2.*sq(y));
        drag=quartic*(x+y)*(sq(x)+sq(y));
        if(w.voice_stick) {
            double df=w.voice_stick*dx, want=preload+df;
            trial=clamp(want,-w.voice_slip,w.voice_slip);
            double part=(trial==want || !df) ? 1. : clamp((trial-preload)/df,0.,1.);
            skid=w.voice_slip*abs(dx)*(1.-part);
            drag+=trial+.5*(preload-trial)*part;
            slope+=.5*w.voice_stick*sq(part);
        }
        return slope;
    }

    void predict(double a,double b,double q,double f) {
        // Back EMF uses the motion relative to S. Solve implicitly for
        // average armature velocity, then return BOTH possible reactions.
        double vs=S.dot(a,b,q,f), vd=D.dot(a,b,q,f);
        double k=2.*w.voice_kg/h;
        mean=(k*v+t+s*vs-c+d*vd)/(k+s+d);
        rate=mean-vs;
        if(quartic || w.voice_stick) {
            double scale=k+s+d, free=rate;
            for(int j=0;;++j) {
                require(j<16,"coil resistance convergence");
                double slope=resistance(h*rate);
                double err=scale*(rate-free)+drag;
                if(abs(err)<1.e-13) break;
                rate-=err/(scale+h*slope);
            }
            mean=vs+rate;
        }
        slide=mean-vd;
        double magnet=t-s*rate-drag;
        rod=c+d*slide;
        force={rod*D.x-magnet*S.x,rod*D.y-magnet*S.y,
               rod*D.foot-magnet*S.foot,rod*D.cap-magnet*S.cap};
    }
    void commit(double& lost) {
        double di=(u-factor*rate)/w.voice_ohm-i;
        input+=h*u*(i+di*rc.mean);
        heat+=h*w.voice_ohm*(sq(i)+2.*rc.mean*i*di+rc.square*sq(di));
        i+=rc.end*di;
        x+=h*rate;
        gap+=h*slide;
        v=2.*mean-v;
        preload=trial;
        lost+=skid;
        lost+=h*(w.voice_b*sq(rate)+w.rod_b*sq(slide));
        stroke=max(stroke,abs(x));
        peak=max(peak,abs(i));
        load=max(load,abs(rod));
    }
};
} // namespace touch
