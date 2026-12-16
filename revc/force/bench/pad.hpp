#pragma once
#include "base.hpp"
#include "coating.hpp"

// Quasi-linear viscoelasticity. Each branch relaxes toward the current
// elastic force. Retain the pad's recessed free surface after separation.
namespace touch {
struct Pad {
    const World& w;
    const layer::Coating coating;
    const std::array<double,3> weights, times;
    std::array<double,3> z{}, a{}, b{};
    const bool memory;
    Pad(const World& world, double h) :
        w(world), coating(w), weights{w.g1,w.g2,w.g3}, times{w.t1,w.t2,w.t3},
        memory(w.g1+w.g2+w.g3>0.) {
        require(w.g1>=0. && w.g2>=0. && w.g3>=0. && w.g1+w.g2+w.g3<1.,
                "non-passive relaxation");
        require(w.skin>=0. && w.skin_turn>0. && w.skin_firm>=0. &&
             (w.skin ? (!memory && w.power==1. && !w.contact_law) : !w.skin_firm),
             "skin needs a linear target");
        for(int j=0;j<3;++j) {
            require(times[j]>=1.e-5, "pad time resolution");
            a[j]=-std::expm1(-h/times[j]);
            b[j]=a[j]*times[j]/h;
        }
    }
    double force(double x) const {
        if(x<=0.) return 0.;
        if(w.contact_law) return coating.response(x);
        if(w.skin) {
            double b=w.pad+w.skin_firm,p=w.skin_turn;
            // x = b*f + skin*f/(f+p). Choose the positive root
            // without subtracting two nearly equal floating values.
            double l=b*p+w.skin-x;
            double r=std::sqrt(l*l+4.*b*p*x);
            return l>=0. ? 2.*p*x/(r+l) : (r-l)/(2.*b);
        }
        double d=x/w.pad;
        if(w.power==1.) return d;
        if(w.power==.4) return d*d*std::sqrt(d);
        return std::pow(d,1./w.power);
    }
    double depth(double f) const {
        if(w.skin && f>0.) return f*(w.pad+w.skin_firm+w.skin/(w.skin_turn+f));
        return f>0. ? w.pad*std::pow(f,w.power) : 0.;
    }
    double free_load() const {return w.g1*z[0]+w.g2*z[1]+w.g3*z[2];}
    double energy(double x) const {
        if(w.contact_law) return coating.response(x,true);
        if(w.skin) {
            double f=force(x), p=w.skin_turn;
            return .5*(w.pad+w.skin_firm)*f*f+w.skin*p*(std::log1p(f/p)-f/(f+p));
        }
        double ratio=w.power/(1.+w.power);
        if(!memory) return x*force(x)*w.power/(1.+w.power);
        // Convex spring energy relative to the unloaded strain of each
        // relaxation branch. Its derivative in compression is pad force.
        double back=free_load();
        double d=max(x,depth(back));
        double stored=d*(force(d)*ratio-back);
        for(int j=0;j<3;++j) if(weights[j])
            stored+=weights[j]*z[j]*depth(z[j])*(1.-ratio);
        return stored;
    }
    double press(double x, double& loss) {
        double f=force(x);
        if(!memory) return f;
        // At fixed indentation integrate each mode exactly over the step.
        // If the force would pull, find the recessed surface giving zero
        // mean pressure and let that surface recover under no applied load.
        double scale=1., back=0.;
        for(int j=0;j<3;++j) {
            scale-=weights[j]*(1.-b[j]);
            back+=weights[j]*b[j]*z[j];
        }
        double reaction=scale*f-back;
        if(reaction<=0.) {
            f=back/scale;
            x=depth(f);
            reaction=0.;
        }
        for(int j=0;j<3;++j) if(weights[j]) {
            double delta=a[j]*(f-z[j]);
            // Dissipation is the integral of (x - inverse_spring(z)) dz.
            // This midpoint estimate is nonnegative for a monotone spring.
            double dissipated=weights[j]*(x-depth(z[j]+.5*delta))*delta;
            require(dissipated>=-1.e-14,"active pad");
            loss+=dissipated;
            z[j]+=delta;
        }
        return reaction;
    }
};
} // namespace touch
