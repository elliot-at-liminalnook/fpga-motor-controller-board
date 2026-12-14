#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>

// Two masses, both expressed at the joint. x=rotor angle divided by gear.
// q=output angle. Sign convention: link torque positive when q leads x.
// Optional gravity and opposing spring moment share a cosine profile.
namespace suspension {
struct Body {
    double q=0.,w=0.;
};
struct Motion {
    Body state;
    double travel;
};
inline Motion slip(Body start,double J,double applied,double limit,double dt) {
    // Exact flow for a constant drive and dry friction. Resolve zero speed
    // without numerical creep, including reversal within the current step.
    double distance=0., path=0.;
    if(start.w!=0.) {
        double a=(applied-std::copysign(limit,start.w))/J;
        if(start.w*(start.w+a*dt)>0.) {
            distance=(start.w+.5*a*dt)*dt;
            return {{start.q+distance,start.w+a*dt},std::abs(distance)};
        }
        double t=-start.w/a;
        distance=.5*t*start.w;
        path=std::abs(distance);
        dt=std::max(0.,dt-t);
    }
    double a=(applied-std::clamp(applied,-limit,limit))/J;
    double x=.5*a*dt*dt;
    return {{start.q+distance+x,a*dt},path+std::abs(x)};
}
struct Link {
    double K=4000.,C=2.,gap=0.; // Nm/rad, Nm s/rad, total lost motion rad
    bool broken=false;
    double stretch(double relative) const {
        if(broken) return 0.;
        return relative-std::clamp(relative,-gap*.5,gap*.5);
    }
    double coupling(Body rotor,Body output) const {
        if(broken) return 0.;
        double extension=stretch(output.q-rotor.q);
        double net=K*extension+C*(output.w-rotor.w);
        if(!gap) return net;
        // Tooth contact in compression only. Zero transmission inside play.
        return extension*net>0.?net:0.;
    }
    double energy(Body rotor,Body output) const {
        double x=stretch(output.q-rotor.q);
        return .5*K*x*x;
    }
};
struct Device {
    Body rotor{},output{};
    Link link{};
    double Jr=.02, Jo=.18, gravity=17.28, balance=0.;
    bool variable=true;
    double external=0., drive=0., resistance=0., transmission=0., peak_link=0.;
    double residual(double position) const {
        return (gravity-balance)*(variable?std::cos(position):1.);
    }
    void stationary(double position,double speed,bool engaged=true) {
        if(!(Jr>0. && Jo>0. && link.K>0. && link.C>=0. && link.gap>=0.))
            throw std::invalid_argument("mechanical parameters");
        double load=residual(position);
        double angle=0.;
        if(engaged && load!=0. && !link.broken) angle=std::copysign(link.gap*.5,load)+load/link.K;
        output={position,speed};
        rotor={position-angle,speed};
    }
    double stored() const {
        return .5*(Jr*rotor.w*rotor.w+Jo*output.w*output.w)
            +link.energy(rotor,output)-(gravity-balance)*(variable?std::sin(output.q):output.q);
    }
    double error(double initial) const {
        return stored()-initial+resistance+transmission-drive-external;
    }
    void advance(double dt,double command,double disturbance,double rotor_brake,double output_brake) {
        // Midpoint predictor, then resolve friction on each body independently.
        auto m=rotor,o=output;
        double initial_link=link.coupling(m,o);
        auto half_m=slip(m,Jr,command+initial_link,rotor_brake,dt*.5).state;
        auto half_o=slip(o,Jo,residual(o.q)+disturbance-initial_link,output_brake,dt*.5).state;
        double force=link.coupling(half_m,half_o);
        double relative=half_o.w-half_m.w;
        double extra=(force-link.K*link.stretch(half_o.q-half_m.q))*relative;
        auto mm=slip(m,Jr,command+force,rotor_brake,dt);
        auto oo=slip(o,Jo,residual(half_o.q)+disturbance-force,output_brake,dt);
        peak_link=std::max(peak_link,std::abs(force));
        drive+=command*(mm.state.q-m.q);
        external+=disturbance*(oo.state.q-o.q);
        resistance+=rotor_brake*mm.travel+output_brake*oo.travel;
        transmission+=extra*dt;
        output=oo.state;
        rotor=mm.state;
    }
};
} // namespace suspension
