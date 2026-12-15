#include "../plant/inline.hpp"
#include <iostream>
using namespace inline_shunt;
int main() {
    unsigned checked=0;
    double worst=0.;
    auto close=[&](double error,double tolerance) {
        ++checked;
        if(!(std::abs(error)<tolerance))throw std::logic_error("analog check");
        worst=std::max(worst,std::abs(error));
    };
    constexpr double amplifier=150.e-9;
    for(double R:{.0003,.0005,.001,.003})for(double L:{0.,100.e-12,.5e-9,2.9e-9}) {
        for(double pole:{0.,L/R,amplifier,.8*L/R,1.2*L/R}) {
            Receiver a,b;
            a.setup(L,R,pole,amplifier);b=a;
            double old=0.;
            for(double next:{30.,-30.,0.,-5.,15.}) {
                for(double dt:{13.e-9,250.e-9,3.5e-6}) {
                    a.step(old,next,dt);
                    for(int k=0;k<50;++k)
                        b.step(old+(next-old)*k/50.,old+(next-old)*(k+1)/50.,dt/50.);
                    close(a.y-b.y,2.e-8);
                    if(pole)close(a.x-b.x,2.e-8);
                    if(pole==L/R)close(a.x-next,2.e-8);
                    old=next;
                }
            }
            // Repeat from zero with known derivatives. For exact matching
            // the measured input is just the ramp, followed by one pole.
            if(pole==L/R || pole==0.) {
                constexpr double dt=1.e-6,slope=1.e6;
                a.setup(L,R,pole,amplifier);
                a.step(0.,1.,dt);
                double initial=(pole ? 0.:L/R)*slope;
                double expected=initial*(1.-std::exp(-dt/amplifier))+
                                slope*(dt-amplifier*(1.-std::exp(-dt/amplifier)));
                close(a.y-expected,1.e-10);
            }
        }
    }
    for(int mode:{1,2}) {
        Monitor a;
        a.model.setup(0.,.0005,0.,amplifier);
        a.prepare(mode,1.e-6,3.e-6);
        a.advance(0.,.5e-6,1.,48.,48.,true);
        close(a.sample(.5e-6),1.e-12);
        a.advance(.5e-6,.5e-6,2.,48.,48.,true);
        if(mode==1)close(a.sample(1.e-6)-(2.-.3*(1.-std::exp(-1.e-6/amplifier))),1.e-9);
        else close(a.sample(1.e-6),1.e-12);
        a.advance(1.e-6,2.e-6,3.,0.,48.,true);
        a.advance(3.e-6,.5e-6,4.,48.,48.,true);
        if(a.close!=2 || a.edges!=3 || a.suppressed!=1 || a.present!=2 || a.inside!=1)
            throw std::logic_error("missed hold");
    }
    std::cout<<"{\"comparisons\":"<<checked<<",\"max_A\":"<<worst<<"}\n";
}
