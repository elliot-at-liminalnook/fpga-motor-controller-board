#include "../plant/friction.hpp"
#include <iostream>

static void demand(bool v) {
    if(!v)throw std::runtime_error("gear correction");
}
int main() {
    using friction::scale;
    int n=0;
    for(double eta:{.7,.8,.9,.95,1.}) {
        for(double sign:{-1.,1.}) {
            for(double q:{.01,1.,17.28,34.56}) {
                double last=eta;
                for(int i=-200;i<=200;i++) {
                    const double motion=sign*i*.01;
                    const double scale_i=scale(sign*q,motion,eta);
                    demand(eta-1.e-12<=scale_i && scale_i<=1./eta+1.e-12);
                    demand(scale_i+1.e-12>=last);
                    if(!i) demand(scale_i==1.);
                    demand(std::abs(scale_i-scale(-sign*q,-motion,eta))<1.e-12);
                    // Ideal joint torque on the rotor side less steady
                    // dry resistance must balance the requested load.
                    const double ideal=sign*q*scale_i;
                    const double loss=servo::mesh_loss(ideal,sign*q,eta);
                    if(std::abs(i)>=100)
                        demand(std::abs(ideal-std::copysign(loss,motion)-sign*q)<1.e-10);
                    else demand(std::abs(ideal-sign*q)<=loss+1.e-10);
                    last=scale_i;
                    ++n;
                }
            }
        }
    }
    for(double sign:{-1.,1.}) {
        servo::Controller c;
        servo::Target ref{0.,0.,0.,sign*17.28};
        demand(std::abs(friction::update(c,0,ref,0.,.9)-sign*30.)<1.e-9);
        demand(std::abs(friction::update(c,0,ref,.001,.9)-sign*27.)<1.e-9);
        ref.load=sign*1.e4;
        demand(friction::update(c,0,ref,.001,.9)==sign*60. && c.saturated);
    }
    int errors=0;
    for(double eta:{0.,1.01,-.8}) {
        try { scale(10.,0.,eta); } catch(const std::invalid_argument&) { ++errors; }
    }
    demand(errors==3);
    std::cout<<"{\"checked\":"<<n<<",\"rejected\":"<<errors<<"}\n";
}
