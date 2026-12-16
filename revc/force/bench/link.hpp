#pragma once
#include "coordinate.hpp"

namespace touch {
// Downward force on a pad is positive along the shear sensor when sign=+1.
// A contact exerts equal and opposite impulses on the object and pad.
// The local adjustment sees only a delivered shear reading.
struct Link {
    const Tactile& t;
    const World& w;
    const double sign;
    double load=0., reading=0., stroke=0., stored=0.;
    Link(const Tactile& tactile,const World& data,double direction)
        : t(tactile), w(data), sign(direction) {
        require(!t.bind || (w.beam_k && abs(sign)==1. && (t.bind!=2. || w.along0>0.)),
            "coupled sensing needs a section and direction");
    }
    void drive(Frame& p) const {
        require(!p.tangent && !p.tangent_inc && !p.side_read && !p.offset_inc,
            "free object provides shear");
        p.tangent=sign*load;
        p.side_read=sign*reading;
    }
    double move(const Axis& a,const Trace& result) {
        if(t.bind!=2.) return 0.;
        const auto& s=a.p.joint.section;
        double x=s.x,q=s.q;
        // Complementary energy = .5 C(q) F² + h(q) F + H(q).
        // Differentiate with respect to q for tangential displacement.
        double slope=(w.compliance2+x*(w.compliance3+x*w.compliance4)
                         +2.*q*w.compliance5)/w.beam_k;
        double free=w.stroke0+x*w.stroke1+2.*q*(w.stroke2+x*w.stroke3);
        double b=w.along0+x*(w.along1+x*w.along2),c=w.along3+x*w.along4;
        double z0=q*(b+q*(c+q*w.along5));
        double H=q*q*(.5*b+q*(c/3.+q*w.along5/4.));
        double F=s.k*(result.carrier-result.foot-s.free);
        double displacement=z0+F*(.5*slope*F+free);
        stored=q*displacement-H;
        double dz=sign*displacement-stroke;
        stroke+=dz;
        return dz;
    }
};
} // namespace touch
