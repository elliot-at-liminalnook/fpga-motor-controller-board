#pragma once
#include "base.hpp"
#include "control.hpp"
#include "pad.hpp"
#include "switch.hpp"
#include "tendon.hpp"

namespace touch {
// For a constant voltage over h, i(t)=i(0)+delta*(1-exp(-Rt/L)).
// The last two factors give mean and mean square of that multiplier.
struct Relax {
    double end, mid, mean, square;
    explicit Relax(double z) :
        end(-std::expm1(-z)), mid(-std::expm1(-.5*z)), mean(1.-end/z),
        square(1.-end*(1.+.5*end)/z) {
        require(z>1.e-6 && z<50., "current time resolution");
        if(z<.002) {
            mean = z*(.5+z*(-1./6.+z*(1./24.-z/120.)));
            square = z*z*(1./3.+z*(-.25+z*(7./60.-z/24.)));
        }
    }
};

struct Plant {
    const World& w;
    Map shape, potential;
    const double ratio, mass, h, resistance, drop;
    const bool ideal;
    const Relax rc;
    Pad pad;
    Joint joint;
    double x,v;
    Vector i;
    Switched edges;
    double heat=0., dc=0., work=0., loss=0.;
    double baseline=0., actual=0., q=0., magnetic=0., accel=0., largest=0.;

    Plant(const World& world, const Loop& c, Map cog, Map integral)
        : w(world), shape(cog), potential(integral), ratio(w.ratio/w.radius),
          mass(w.load_mass+w.inertia*ratio*ratio),
          h(dt/(c.samples*w.refine)), resistance(w.r+w.feed),
          drop(w.dead*c.carrier*fs), ideal(c.drive==0.), rc(h*resistance/w.l),
          pad(w,h), joint(w,h,mass), x(w.x0),v(w.v0),i(Vector::axis(electrical(w.theta+ratio*x))*w.i0), edges(w,c,i) {}

    double angle() const {return w.theta+ratio*x;}
    double electrical(double rotor) const {return w.poles*rotor+w.commutation;}
    double energy(double surface) const {
        double delta=(w.face_mass ? joint.rim.point() : joint.y)-surface;
        double mechanical=joint.split ? .5*w.inertia*sq(ratio*v)+joint.energy(x) : .5*mass*sq(v)+joint.energy(x);
        return mechanical + w.magnet*potential.physical(angle())
             + pad.energy(delta)
             + (ideal ? 0. : .75*w.l*i.norm2())
             + (edges.active ? edges.motor.caps.field(edges.motor.p.pole_C) : 0.);
    }

    // The phase voltage error here is an averaged dead-time sensitivity
    // model. Near a current reversal it must be compared with switched legs.
    Vector error(double bus) const {
        if(!drop) return {};
        auto p=i.phases();
        for(auto& amp:p) amp=bus*drop*clamp(amp/w.corner,-1.,1.);
        return Vector::neutral(p[0],p[1],p[2]);
    }

    void advance(Vector raw, double bus, double desired, double surface,
                 double load, CurrentSense& adc, int part, int index) {
        double mid = x+.5*h*v;
        double rotor = w.theta+ratio*mid;
        double angle = electrical(rotor);
        double multiplier = 1.+w.ripple*std::cos(6*angle+w.phase);
        double k = w.kt*ratio*multiplier;
        Vector axis = Vector::axis(angle);
        magnetic = w.magnet*shape.physical(rotor)*ratio;
        Vector err = error(bus);
        Vector u = raw-err;
        Vector start = u*(1./resistance)-i;
        double flux_force = ideal ? k*desired : k*axis.dot(i+start*rc.mean);
        double bemf = ideal ? 0. : k*k*rc.mean/(1.5*resistance);
        if(edges.active) {
            double predicted=v+.5*h*accel;
            q=edges.segment(bus,adc,part,index,h,index*h,ratio*predicted,
                            electrical(w.theta+ratio*x),w.kt*multiplier);
            flux_force=k*q;
            bemf=0.;
            i=edges.winding();
            largest=edges.largest;
        }
        double touch=joint.split ? joint.y+.5*h*joint.u : mid;
        double elastic=w.face_mass ? 0. : pad.press(touch-surface,loss);
        double rate, final_speed;
        if(joint.active) {
            auto motion=joint.advance(x,v,magnetic+flux_force,bemf,load,elastic,actual,loss,work,pad,surface);
            rate=motion.mean;
            final_speed=motion.end;
        } else {
            double motor = magnetic+flux_force-load;
            double m = 2.*mass/h;
            rate = (m*v+motor-elastic)/(m+w.viscous+bemf+elastic*w.dissipation);
            actual = elastic*(1.+w.dissipation*rate);
            if(actual<0.) {
                rate=(m*v+motor)/(m+w.viscous+bemf);
                actual=0.;
            }
            final_speed=2.*rate-v;
        }

        double step=h*rate;
        if(edges.active) {
            const auto& energy=edges.motor.e;
            dc=energy.dc;
            loss+=energy.electric_losses()-energy.winding+energy.floating;
            heat+=energy.winding;
            edges.charge+=energy.charge;
            edges.diode+=energy.diode;
            edges.motor.e={};
            edges.motor.e.dc=dc;
        } else if(ideal) {
            i=axis*desired;
            q=desired;
            dc+=k*desired*step;
            adc.clock(i,i,part);
        } else {
            // Back EMF and motor work share the same instantaneous speed
            // and torque constant, including the selected load ripple.
            Vector delta=start-axis*(k*rate/(1.5*resistance));
            Vector average=i+delta*rc.mean;
            double integral=1.5*h*(i.norm2()+2.*rc.mean*i.dot(delta)+rc.square*delta.norm2());
            heat+=w.r*integral;
            loss+=w.feed*integral+1.5*h*err.dot(average);
            dc+=1.5*h*raw.dot(average);
            q=average.dot(axis);
            Vector sample=i+delta*rc.mid;
            i=i+delta*rc.end;
            adc.clock(sample,i,part);
        }
        for(double phase:i.phases()) largest=max(largest,abs(phase));
        x+=step;
        if(joint.active) accel=(final_speed-v)/h;
        else {
            loss+=(w.viscous*rate+(actual-elastic))*step;
            work+=load*step;
            accel=2.*(rate-v)/h;
            joint.y=x;
            joint.u=final_speed;
            joint.acceleration=accel;
            joint.transfer=actual+load;
            joint.stick=double(!v && !final_speed);
        }
        v=final_speed;
    }
};
} // namespace touch
