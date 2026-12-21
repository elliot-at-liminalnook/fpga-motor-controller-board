#pragma once
// Independent trajectory in the rotating frame. This solver also permits
// unequal inductances, asymmetric resistance and axis saturation. It does not
// call the closed-form interval solver or the controller.
#include "switched.hpp"

namespace field {
using switched::C;
using switched::Phases;
using switched::need;
using switched::dot;
using switched::j;
using switched::rot;

struct Axis {
    double L=0.,floor=1.,knee=1.;
    struct State {double flux,slope,energy;};
    State at(double i) const {
        if(floor==1.)return {L*i,L,.5*L*i*i};
        double ratio=i/knee;
        double root=std::sqrt(1.+ratio*ratio);
        double s=1./root;
        // Energy is integral i*d(flux). Preserve the small-current limit.
        return {L*i*(floor+(1.-floor)*s),
                L*(floor+(1.-floor)*s*s*s),
                L*i*i*(.5*floor+(1.-floor)*s/(1.+root))};
    }
    void check() const {
        need(L>=5.e-8 && L<=.5 && floor>=.1 && floor<=1. && knee>0.,"axis");
    }
};
// The work ledger uses actual phase voltages before the series path.
// All resistance, including an assumed active switch, is in R. Capacitive
// charging current at the bridge itself is not part of the motor current.
struct Flow {
    double source=0.,heat=0.,shaft=0.,energy=0.,torque=0.;
    C integral{};
    Phases drop{};
    double balance() const {return source-heat-shaft-energy;}
};
struct Coil {
    Axis q,u;
    double pairs,K;                // K in N m per peak q ampere
    Phases R;                       // one resistance per leg
    C unit{1.,0.};                  // q axis in the stationary Clarke frame
    C i{};                          // current in the instantaneous rotor frame
    Flow totals{};
    double high_A=0.,high_Nm=0.;
    double electrical_distance=0.;
    void validate() const {
        q.check();u.check();
        need(pairs>=1. && pairs<=400. && K>=0. && K<100.,"machine");
        for(double r:R)need(r>0. && r<=100.,"phase resistance");
        need(std::abs(std::norm(unit)-1.)<1.e-5,"angle");
    }
    Phases phase() const {return switched::phase(i*unit);}
    double field(C current) const {
        return 1.5*(q.at(current.real()).energy+u.at(current.imag()).energy);
    }
    struct Slope {
        C di;
        double volts,loss,torque;
        Phases resistive;
    };
    Slope gradient(C rotor,C state,const Phases &v,double speed) const {
        auto amp=switched::phase(rotor*state);
        double input=0.,heat=0.;
        Phases loss,difference;
        for(int k=0;k<3;++k) {
            input+=amp[k]*v[k];
            loss[k]=amp[k]*R[k]; heat+=loss[k]*amp[k];
            difference[k]=v[k]-loss[k];
        }
        auto longitudinal=q.at(state.real()),transverse=u.at(state.imag());
        // Positive q is along back voltage. The u axis equals -d.
        // d(lambda_stationary)/dt = rotation*(d(lambda)/dt + j*w*lambda).
        C flux(longitudinal.flux,transverse.flux-K/(1.5*pairs));
        double Nm=1.5*pairs*dot(j*flux,state);
        C dflux=switched::space(difference)*std::conj(rotor)-j*flux*(pairs*speed);
        C rate(dflux.real()/longitudinal.slope,dflux.imag()/transverse.slope);
        return {rate,input,heat,Nm,loss};
    }
    void step(double dt,const Phases &v,double speed=0.) {
        // Simpson-weighted work and RMS copper used for an independent
        // energy check. This step assumes constant voltage and shaft speed.
        double h=dt*.5;
        C turn=speed!=0.?rot(h*speed*pairs):C(1.,0.);
        C mid=unit*turn, end=mid*turn;
        auto a=gradient(unit,i,v,speed);
        C i2=i+h*a.di;
        auto b=gradient(mid,i2,v,speed);
        C i3=i+h*b.di;
        auto c=gradient(mid,i3,v,speed);
        C i4=i+dt*c.di;
        auto d=gradient(end,i4,v,speed);
        auto weight=[dt](double w,double x,double y,double z){
            return dt/6.*(w+2.*x+2.*y+z);
        };
        double nm=weight(a.torque,b.torque,c.torque,d.torque);
        totals.torque+=nm;
        totals.shaft+=nm*speed;
        totals.heat+=weight(a.loss,b.loss,c.loss,d.loss);
        totals.source+=weight(a.volts,b.volts,c.volts,d.volts);
        totals.integral+=dt/6.*(i+2.*(i2+i3)+i4);
        for(int k=0;k<3;++k)totals.drop[k]+=weight(a.resistive[k],b.resistive[k],
                                                     c.resistive[k],d.resistive[k]);
        high_Nm=std::max({high_Nm,std::abs(a.torque),std::abs(b.torque),
                         std::abs(c.torque),std::abs(d.torque)});
        double initial=field(i);
        i+=dt/6.*(a.di+2.*(b.di+c.di)+d.di);
        totals.energy+=field(i)-initial;
        unit=end;
        electrical_distance+=speed*pairs*dt;
        high_A=std::max({high_A,switched::top(mid*i2),switched::top(mid*i3),
                         switched::top(end*i)});
    }
};

// Exact cascade for a piecewise-linear current input. Offset, ADC sampling,
// nonlinear error and bandwidth limitations following the cascade are separate.
struct Filter {
    double lead=0.,first=0.,second=0.;
    Phases x{},y{};
    void check() const {
        need(lead>=0. && first>0. && second>0. && std::abs(first-second)>1.e-12,
             "shunt filter poles");
    }
    void step(const Phases &begin,const Phases &end,double dt) {
        double a=-std::expm1(-dt/first), b=-std::expm1(-dt/second);
        const double mix=first/(first-second)*(b-a);
        for(int k=0;k<3;++k) {
            double slope=(end[k]-begin[k])/dt;
            double at=begin[k]+(lead-first)*slope;
            // Solving tau*x' + x = i(t) + lead*i'(t) leaves one exponential.
            double delta=x[k]-at;
            double other=at-second*slope;
            y[k]+=end[k]-begin[k]+(other-y[k])*b+delta*mix;
            x[k]+=end[k]-begin[k]-delta*a;
        }
    }
};
}
