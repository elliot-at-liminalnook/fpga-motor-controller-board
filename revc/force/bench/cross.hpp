#pragma once
#include "base.hpp"

namespace touch {
// Quasi-static mechanical port driven by imposed or contact shear.
// The normal DOF remains dynamic. Account for changes of stored
// energy when contact location or tangential loading changes.
struct Section {
    const World& w;
    double k, free=0., work=0., x=0., q=0.;
    explicit Section(const World& data):w(data),k(w.beam_k) {}

    double energy(double displacement) const {
        return .5*k*sq(displacement-free);
    }
    void set(double at,double force,double displacement,bool account) {
        require(((!at && !force) || w.beam_k) && abs(at)<=4. && abs(force)<=12.,
                "lateral port outside study");
        if(at==x && force==q) return;
        double before=energy(displacement);
        q=force; x=at;
        double ratio=1.+x*(w.compliance0+x*w.compliance1)+q*
            (w.compliance2+x*(w.compliance3+x*w.compliance4)+q*w.compliance5);
        require(ratio>.5 && ratio<1.5,"unstable instrument flexibility");
        k=w.beam_k/ratio;
        free=q*((w.stroke0+x*w.stroke1)+q*(w.stroke2+x*w.stroke3));
        if(account) work+=before-energy(displacement);
    }
    double error(double normal) const {
        double a=x*normal;
        return a*(w.lateral0+normal*w.lateral2+a*w.lateral4)
              +q*(w.lateral1+normal*w.lateral3+a*w.lateral5+q*w.lateral6);
    }
};

inline double side_correction(const Loop& c,double reading,double measured) {
    return measured*(c.side_fit0+c.side_fit1*reading+c.side_fit2*measured);
}
} // namespace touch
