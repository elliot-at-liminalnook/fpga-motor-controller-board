#include "../plant/link.hpp"
#include <iostream>
#include <iomanip>
#include <string>
using namespace suspension;

int main() {
    std::cout<<std::setprecision(15);
    std::string id;
    while(std::cin>>id) {
        Device d;
        double step,seconds,initial,brake,delay,ramp;
        bool placed_at_joint,engaged;
        int trace_us;
        if(!(std::cin>>step>>seconds>>d.Jr>>d.Jo>>d.gravity>>d.balance>>initial
                    >>d.link.K>>d.link.C>>d.link.gap>>d.link.broken>>d.variable
                    >>placed_at_joint>>engaged>>brake>>delay>>ramp>>trace_us)) return 2;
        if(!(step>0. && seconds>0. && brake>=0. && delay>=0. && ramp>=0.)) return 3;
        d.stationary(0.,initial,engaged);
        double E0=d.stored(),extreme=0.,time_peak=0.,peak_speed=0.,err=0.;
        double crossed=-1.,at10=0.,at20=0.,at50=0.;
        int every=std::max(1,int(std::round(trace_us*1.e-6/step)));
        int count=int(std::round(seconds/step));
        for(int k=0;k<=count;++k) {
            double t=k*step;
            auto friction=[&](double now) {
                if(now<delay) return 0.;
                return !ramp ? brake : brake*std::min(1.,(now-delay)/ramp);
            };
            if(trace_us && k%every==0) {
                std::cout<<"T "<<id<<" "<<t<<" "<<d.output.q<<" "<<d.output.w<<" "
                    <<d.rotor.q<<" "<<d.rotor.w<<" "<<d.link.coupling(d.rotor,d.output)<<" "
                    <<friction(t)<<" "<<d.resistance<<" "<<d.transmission<<"\n";
            }
            if(k==count) break;
            double cap=friction(t+.5*step);
            d.advance(step,0.,0.,placed_at_joint?0.:cap,placed_at_joint?cap:0.);
            if(std::abs(d.output.q)>std::abs(extreme)) {
                extreme=d.output.q;
                time_peak=t+step;
            }
            if(std::abs(d.output.q)>std::acos(-1.)/180. && crossed<0.) crossed=t+step;
            peak_speed=std::max(peak_speed,std::abs(d.rotor.w));
            err=std::max(err,std::abs(d.error(E0)));
            if(k+1==std::lround(.010/step)) at10=d.output.q;
            if(k+1==std::lround(.020/step)) at20=d.output.q;
            if(k+1==std::lround(.050/step)) at50=d.output.q;
            if(!std::isfinite(d.output.q+d.output.w+d.rotor.q+d.rotor.w+d.error(E0))) return 4;
        }
        std::cout<<"R "<<id<<" "<<extreme<<" "<<time_peak<<" "<<d.output.q<<" "
                 <<d.output.w<<" "<<d.rotor.w<<" "<<peak_speed<<" "<<d.peak_link<<" "
                 <<d.resistance<<" "<<d.transmission<<" "<<E0<<" "<<d.stored()<<" "
                 <<d.error(E0)<<" "<<err<<" "<<crossed<<" "<<at10<<" "<<at20<<" "<<at50<<"\n";
    }
    return 0;
}
