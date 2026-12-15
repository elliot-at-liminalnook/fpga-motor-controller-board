#include "../plant/search.hpp"
#include <iostream>
#include <sstream>
#include <cassert>

static void check(bool v) {
    if(!v)throw std::logic_error("search profile");
}
int main() {
    unsigned runs=0;
    for(int frames:{4240,6800})for(int ramp:{200,400,800})for(double step:{.08,.04}) {
        std::istringstream is(std::to_string(frames)+" "+std::to_string(ramp));
        Approach a;
        a.configure(is);
        double peak=step/(frames-ramp)/a.tick;
        double integrated=0.,previous=0.;
        for(int j=0;j<=frames;++j) {
            auto k=a.motion(j,step);
            auto p=a.motion(frames-j,step);
            integrated+=.5*a.tick*(previous+k.w);
            previous=k.w;
            check(k.w>=0. && k.w<=peak+1.e-9 && std::abs(k.q+p.q-step)<1.e-12);
            check(std::abs(k.w-p.w)<1.e-12 && std::abs(k.a+p.a)<1.e-12);
            check(k.q>=0. && k.q<=step && std::abs(integrated-k.q)<5.e-8);
        }
        check(std::abs(integrated-step)<1.e-12);
        ++runs;
    }
    std::cout<<runs<<" integrated references\n";
}
