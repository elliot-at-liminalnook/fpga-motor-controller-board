// Fast, unpowered replay from the arm's actual pre-cut shaft states.
// The integrated test provides the comparison for the missing electrical pulse.
#include "flex_arm.hpp"
#include <iostream>
#include <iomanip>
#include <string>

namespace {
double distance(limb::Geometry g,limb::Pair reference,limb::Pair q) {
    double dx=g.l1*(std::cos(q.h)-std::cos(reference.h))+
              g.l2*(std::cos(q.h+q.e)-std::cos(reference.h+reference.e));
    return std::hypot(dx,g.height(q)-g.height(reference));
}

void one(std::string scenario) {
    flex::Arm a;
    auto& g=a.body;
    int step=0,horizon=0;
    double at=0.;
    std::cin>>at>>step>>horizon;
    std::cin>>g.hh>>g.he>>g.ee>>g.gh>>g.ge>>g.l1>>g.l2;
    g.check();
    a.configure(std::cin,.00005);
    std::cin>>a.q.h>>a.w.h>>a.q.e>>a.w.e;
    for(auto& p:a.path)std::cin>>p.q>>p.w;
    if(!std::cin || a.cut!=0 || step<1 || step>16 || 20%step || horizon<1 ||
       horizon>300 || horizon*1000%step)
        throw std::invalid_argument("cut geometry or time base");
    a.energy=a.stored();
    double peak=0.,first=0.,low=0.,high=0.,maxh=0.,maxe=0.;
    double error=0.,tail=0.,heat=0.;
    auto start=a.q;
    const int frames=horizon*1000/step;
    for(int j=0;j<frames;++j) {
        a.move({},{1.,1.},{},step*1.e-6,false);
        // Score at 20 us or finer and always include the final instant.
        if(((j+1)*step)%20 && j+1<frames)continue;
        double x=distance(g,start,a.q);
        if(x>peak) {
            peak=x;
            first=a.time;
        }
        double z=g.height(a.q)-g.height(start);
        low=std::min(low,z);
        high=std::max(high,z);
        maxh=std::max(maxh,std::abs(a.q.h-start.h));
        maxe=std::max(maxe,std::abs(a.q.e-start.e));
        error=std::max(error,std::abs(a.mismatch()));
        if((frames-j)*step<=5000)tail=std::max(tail,std::hypot(a.w.h,a.w.e));
    }
    for(auto& p:a.path)heat+=p.slip;
    if(!std::isfinite(heat+peak+maxh+maxe+error+tail+a.energy+a.stored()))
        throw std::runtime_error("non-finite trajectory");
    constexpr double deg=180./3.14159265358979323846;
    std::cout<<scenario<<" "<<at<<" "<<step<<" "<<horizon<<" "<<peak*1000.
        <<" "<<first*1000.<<" "<<-low*1000.<<" "<<high*1000.
        <<" "<<maxh*deg<<" "<<maxe*deg<<" "<<heat<<" "<<tail<<" "<<error
        <<" "<<a.energy<<" "<<a.removed;
    for(const auto& p:a.path)
        std::cout<<" "<<p.max_force<<" "<<p.max_speed*p.ratio*deg/6.<<" "<<p.slip;
    std::cout<<"\n";
}
}

int main() {
    std::string scenario;
    std::cout<<std::setprecision(15);
    while(std::cin>>scenario)one(scenario);
    return !std::cin.eof();
}
