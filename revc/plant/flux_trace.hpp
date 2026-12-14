#pragma once
#include <iostream>
#include <cmath>
#include <algorithm>
#include <string>

// Observe the first motor through full revolutions and optionally send
// terminal voltages and imposed speed to an independent magnetic model.
struct FluxTrace {
    int every=0,n=0,windows=0;
    double alpha=0.,beta=0.,speed=0.,current=0.,q=0.,d=0.,squares=0.,ripple=0.;
    double min_L=1.,maximum=0.,min_i=0.,max_i=0.,energy=0.,heat=0.,shaft=0.;
    void tick(const std::string& name,const bench::Lab& x,int k,int period,int cycles,int span) {
        const auto& m=x.motor[0];
        const auto& b=x.mean[0];
        if(every && k<1800*240) {
            alpha+=b.alpha;beta+=b.beta;speed+=m.omega();current+=b.torque;
            if(++n==every) {
                std::cout<<"V "<<name<<" "<<every<<" "<<alpha/n<<" "<<beta/n<<" "
                     <<speed/n<<" "<<m.i[0]<<" "<<(m.i[1]-m.i[2])/drive::root3
                     <<" "<<current/n<<" "<<m.theta()<<"\n";
                n=0;alpha=beta=speed=current=0.;
            }
        }
        double L=m.flux.radial(m.flux.radius(m.i),m.p.L);
        min_L=std::min(min_L,L);
        maximum=std::max(maximum,m.flux.radius(m.i));
        const int frames=span==94 ? 376 : 374;
        if(period==cycles-frames-1 && k%1800==1799) {
            energy=m.e.dc;heat=m.e.winding;shaft=m.e.shaft;
        }
        if(period<cycles-frames) return;
        if(!(k%1800)) {min_i=1.e10;max_i=-1.e10;}
        q+=b.q;d+=b.d;squares+=b.squares;
        min_i=std::min(min_i,b.lo);max_i=std::max(max_i,b.hi);
        if(k%1800==1799) {
            ripple+=max_i-min_i;
            ++windows;
        }
    }
    void finish(const std::string& name,const bench::Lab& x) const {
        const auto& m=x.motor[0];const auto& e=m.e;
        double count=windows*1800.,seconds=count*bench::tick_s;
        double err=e.dc-e.electric_losses()-e.shaft-m.field()-e.floating;
        std::cout<<"M "<<name<<" "<<windows<<" "<<q/count<<" "<<d/count<<" "
                 <<squares/count<<" "<<ripple/windows<<" "<<maximum<<" "<<min_L*1.e6
                 <<" "<<(e.dc-energy)/seconds<<" "<<(e.winding-heat)/seconds
                 <<" "<<(e.shaft-shaft)/seconds<<" "<<err<<" "<<m.flux.worst
                 <<" "<<m.flux.residual<<"\n";
    }
};
