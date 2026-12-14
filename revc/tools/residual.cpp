// Synthetic winding discharge with the rotor restrained or back-driven.
// Bridge commands remain off. "closed" is a separate ideal cable short
// model used to check the differential equation, not a controller mode.
#include "../plant/motor.hpp"
#include <string>
#include <iostream>
#include <iomanip>
using namespace drive;

void discharge(const std::string& id){
    Motor a;
    auto& p=a.p;
    double cap,initial,budget,angle,V,rate;
    unsigned closed,refine;
    if(!(std::cin>>p.R>>p.L>>p.Kt>>p.gear>>cap>>V>>initial>>budget>>angle>>rate>>closed>>refine))
        throw std::logic_error("missing condition");
    p.mode=Spec::DYNO;
    p.switch_R=0.;p.shunt_R=0.;p.wire_R=0.;
    p.pole_C=closed?0.:cap;
    p.diode_V=2.5;
    p.check();
    a.joint.w=rate;a.joint.q=angle/p.gear/p.poles;
    a.i=quadrature(std::cos(angle),std::sin(angle));
    for(auto& v:a.i)v*=initial;
    double stored=a.field()+a.kinetic(),tau_L=p.L/p.R;
    double constant=tau_L*std::log(initial/budget);
    double interval=closed ? .001*tau_L : tau*std::sqrt(p.L*cap)/48.;
    interval/=refine;
    unsigned steps=std::ceil(2.75*constant/interval);
    double dt=2.75*constant/steps;
    double latest=0.,at_limit=0.,at_twice=0.,end=0.,worst=0.;
    for(unsigned j=0;j<steps;j++) {
        a.step(closed ? 7 : 0,V,0.,dt);
        double t=(j+1)*dt;
        double current=maxabs(a.i);
        if(current>budget) latest=t;
        if(t>=constant)at_limit=std::max(at_limit,current);
        if(t>=2*constant)at_twice=std::max(at_twice,current);
        if(t>=2.65*constant)end=std::max(end,current);
        if(closed && rate==0.) {
            worst=std::max(worst,std::abs(current-initial*std::exp(-t/tau_L)));
        }
    }
    std::cout<<id<<" "<<steps<<" "<<dt<<" "<<constant<<" "<<latest<<" "<<at_limit<<" "
             <<at_twice<<" "<<end<<" "<<worst<<" "<<a.balance(stored)<<" "<<stored<<"\n";
}

int main() {
    std::cout<<std::setprecision(13);
    std::string name;
    while(std::cin>>name){discharge(name);std::cout.flush();}
}
