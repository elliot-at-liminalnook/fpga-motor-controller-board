// Earlier plant as a separate reference. All times in seconds.
// Match a sharp rising edge, linear constant pole charge, fixed rotor and
// common resistance through switched and free intervals. No control code.
#include "../../revc/plant/motor.hpp"
#include <iostream>
#include <iomanip>
using namespace drive;
int main() {
    std::ios_base::sync_with_stdio(false);
    std::cout<<std::setprecision(16);
    double R,L,V,rise,off,gap,cap,clamp;
    int n;
    unsigned mask;
    while(std::cin>>R>>L>>V>>rise>>off>>gap>>cap>>clamp>>mask>>n) {
        Motor m{};
        m.p.R=R; m.p.L=L;
        m.p.switch_R=m.p.wire_R=m.p.shunt_R=0.;
        m.p.mode=Spec::CLAMP;
        m.p.pole_C=cap;
        m.p.diode_V=clamp;
        m.p.check();
        if(!(n>0 && n<8193 && mask>0 && mask<7 && rise>=0 && off>rise && gap>=0))return 2;
        auto dwell=[&](unsigned state,double duration,double dt){
            if(duration==0.)return;
            int steps=std::max(1,int(std::ceil(duration/dt)));
            if(steps>500000)return std::abort();
            for(int j=0;j<steps;++j)m.step(state,V,0.,duration/steps);
        };
        double increment=.00025*L/R;
        dwell(7u,rise,increment);
        dwell((7^mask)|(mask<<3),off-rise,increment);
        dwell(7^mask,gap,.08e-9);
        double now=off+gap;
        for(int k=0;k<n;++k) {
            double t;
            if(!(std::cin>>t && t>now))return 3;
            dwell(7u,t-now,increment);
            std::cout<<m.i[0]<<' '<<m.i[1]<<' '<<m.i[2]<<' ';
            now=t;
        }
        std::cout<<m.kcl<<' '<<m.balance()<<'\n';
    }
    return std::cin.eof()?0:1;
}
