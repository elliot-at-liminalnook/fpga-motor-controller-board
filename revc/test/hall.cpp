#include "../plant/hall.hpp"
#include <iostream>
using namespace hall;
int count=0;
double worst=0.;
void check(double actual,double expected,double eps=2.e-11) {
    count++;
    double diff=std::abs(actual-expected);
    if(!(diff<=eps)) throw std::logic_error("response mismatch");
    worst=std::max(worst,diff);
}
int main() {
    // Unit step through two buffered low-pass filters. Evaluate at
    // arbitrary intermediate times, including exactly equal poles.
    for(double b:{0.,50.,100.,250.,500.,1000.}) {
        constexpr double a=500.;
        Sample s;
        s.i=1.;
        double t=0.;
        for(int k=0;k<300;k++) {
            double dt=k%7==0?13.2:11.1;
            t+=dt;
            s.add(Response(a,b,dt),1.);
            double y=1.-std::exp(-t/a);
            if(b==a) y-=t/a*std::exp(-t/a);
            else if(b) y=1.-(a*std::exp(-t/a)-b*std::exp(-t/b))/(a-b);
            check(s.y,y);
        }
    }
    // A linear ramp through equal filters settles two time constants behind.
    Sample ramp;
    for(int k=1;k<=400;k++) {
        double t=25.*k;
        ramp.add(Response(100.,100.,25.),.003*t);
        check(ramp.y,.003*(t-200.+(200.+t)*std::exp(-t/100.)));
    }
    for(double b:{0.,100.,250.}) {
        Pulse p;
        // Two overlapping square pulses each last 75 ns.
        for(int k=0;k<125;k++) {
            const double t=10.*(k+1);
            p.step(10.,b,75.,k>=2 && k<6,3.);
            auto unit=[&](double elapsed) {
                return elapsed<0?0.:b>0?1.-std::exp(-elapsed/b):1.;
            };
            check(p.y,unit(t-23.)+unit(t-63.)-unit(t-98.)-unit(t-138.));
        }
        check(double(p.count),2.);
    }
    Contact contact;
    // Credit no partial interval at a crossing. Re-arm after a dip.
    for(int j=0;j<16;j++) {
        bool hit=contact.sustained(j==4?0.:66.,65.,10.,55.);
        check(hit,j>=11);
    }
    Config config{500,100,1.,100,.002,.015,.532,.8,55,60,65};
    config.validate();
    check(config.early(-62.,1.),(62.*1.015+.532+1.)/.998);
    check(config.late(-69.,1.),69.*.985-.532-1.-.8);
    check(config.late(69.,1.),config.late(-69.,1.));
    std::cout<<"{\"checks\":"<<count<<",\"max_error\":"<<worst<<"}\n";
}
