#pragma once
// Two freely falling masses. The rotor couples them through a lossless
// rack. Solve unilateral ground contact with a potential difference.
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace land {
struct Rig {
    double mass,foot,rotor,ratio,reach,ground,compression,drag,
       clearance,speed,body_load,load_ms,load_end,substeps;
    double transform() const {return ratio/reach;}
    double reflected() const {return rotor*transform()*transform();}
};
struct Pair {
    double body,foot,up,down; // heights and velocities are positive down
    double displacement() const {return body-foot;}
    double speed() const {return up-down;}
};
constexpr double g=9.80665;
inline double positive(double a){return std::max(0.,a);}
inline double sqr(double v){return v*v;}
struct Physical {
    Rig r;
    Pair x;
    double work=0.,external=0.,ground_loss=0.,drag_loss=0.,balance=0.,reaction=0.,force=0.;
    double initial;
    unsigned stepped=0;
    double energy() const {
        return .5*(r.mass*sqr(x.up)+r.foot*sqr(x.down)+r.reflected()*sqr(x.speed())+
                    r.ground*sqr(positive(x.foot)))-g*(r.mass*x.body+r.foot*x.foot);
    }
    explicit Physical(Rig p):r(p),x{-p.clearance,-p.clearance,p.speed,p.speed},initial(energy()){
        if(!(r.mass>0. && r.foot>0. && r.rotor>0. && r.ratio>=1. && r.reach>.01 &&
           r.ground>0. && r.compression>=0. && r.drag>=0. && r.clearance>=0. &&
           r.substeps>=1. && r.substeps<=16. && std::floor(r.substeps)==r.substeps))
            throw std::runtime_error("mechanism");
    }
    double support(double a,double b,double h) const {
        if(a<=0. && b<=0.)return 0.;
        double spring=(a>=0. && b>=0.)?.5*r.ground*(a+b):
               .5*r.ground*(sqr(positive(b))-sqr(positive(a)))/(b-a);
        return spring+r.compression*positive(b-positive(a))/h;
    }
    void next(double torque,double load,double h){
        // Solve for the two midpoint velocities with a single unknown
        // normal force. No foot friction in the direction of motion.
        double m=r.mass,f=r.foot;
        double j=r.reflected(),b=j+.5*h*r.drag;
        double det=m*f+(m+f)*b;
        double push=torque*r.transform();
        double body_rhs=m*x.up+j*x.speed()+.5*h*(m*g+load-push);
        double foot_rhs=f*x.down-j*x.speed()+.5*h*(f*g+push);
        double vy=((f+b)*body_rhs+b*foot_rhs)/det;
        double vz=(b*body_rhs+(m+b)*foot_rhs)/det;
        double a=x.foot,zfree=a+h*vz;
        double factor=.5*h*h*(m+b)/det;
        double z=zfree;
        if(a>0.) {
            double damper=zfree>a+factor*r.ground*a?r.compression/h:0.;
            z=(zfree-factor*a*(.5*r.ground-damper))/(1.+factor*(.5*r.ground+damper));
        }
        if((a>0. && z<0.) || (a<=0. && zfree>0.)){
            double hi=zfree,lo=zfree-factor*support(a,zfree,h);
            for(int it=0;it<45;it++){
                double t=.5*(hi+lo);
                if(t+factor*support(a,t,h)>zfree)hi=t;
                else lo=t;
            }
            z=.5*(hi+lo);
        }
        force=support(a,z,h);
        if(!(force>=0. && std::abs(z+factor*force-zfree)<1.e-12))
           throw std::runtime_error("contact solve");
        vy-=.5*h*b/det*force;
        vz-=.5*h*(m+b)/det*force;
        reaction=m*g+load-2.*m*(vy-x.up)/h;
        x.body+=h*vy;
        x.foot+=h*vz;
        x.up=2.*vy-x.up;x.down=2.*vz-x.down;
        work-=h*push*(vy-vz);
        external+=h*load*vy;
        drag_loss+=h*r.drag*sqr(vy-vz);
        ground_loss+=r.compression*positive(z-positive(a))*vz;
        balance=energy()-initial-work-external+drag_loss+ground_loss;
        if(!std::isfinite(balance) || std::abs(balance)>1.e-7)
            throw std::runtime_error("mechanical power");
        stepped++;
    }
};
}
