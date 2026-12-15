#include "../m4/phase_veto.hpp"
#include "../m4/frame_jump.h"
#include <iostream>
#include <stdexcept>

static void check(bool ok){if(!ok)throw std::runtime_error("guard check");}
using A=std::array<double,3>;

int main() {
    // The three phases cross in both directions at different threshold
    // magnitudes. A handoff to another phase must restart the dwell.
    constexpr double us=1.e-6;
    for(int k=0;k<3;k++)for(int sign:{-1,1}) {
        PhaseVeto v;
        v.configure(10.,20.,.45*us);
        A a{};
        a[k]=sign>0?10.:-20.;
        auto run=[&](A i,double t,bool old=false){
            return v.observe({},i,t*us,.1*us,old);
        };
        A b=a;
        std::swap(b[k],b[(k+1)%3]);
        check(!run(a,0.) && !run(a,.4) && !run(b,.5) && !run(a,.6) && !run(a,1.));
        check(run(a,1.05));
        check(v.phase==sign*(k+1) && v.level==a[k] && !v.fallback);
        check(std::abs(v.at-v.since-.45*us)<1.e-15 && run({},1.1));
    }
    PhaseVeto a;
    check(!a.observe({},{100.,0.,0.},us,us,false));
    check(a.observe({},{},2.*us,us,true) && a.fallback && a.phase==0);
    PhaseVeto b;
    b.configure(10.,20.,.45*us);
    check(!b.observe({},{-19.,9.,9.},us,us,false));
    check(!b.observe({},{-19.,9.,9.},2.*us,us,false));
    check(b.observe({},{-21.,0.,0.},3.*us,us,true) && b.fallback);
    unsigned p[4]{};
    check(!frame_jump(p,0,35000,1));
    for(unsigned n=1;n<=7;n++)for(unsigned base:{0u,1u,65100u,65535u})
        for(int dir:{-1,1}) {
            p[(n+3u)&3u]=base;
            p[(n+2u)&3u]=(base-dir*112u)&65535u;
            for(int i:{112,336,448,449,8192,8193,32767}) {
                unsigned word=(base+dir*i)&65535u;
                check(frame_jump(p,n,word,0)==(i>8192));
                check(frame_jump(p,n,word,1)==(n>1 ? i>448:i>8192));
            }
        }
    std::cout<<"6 signed dwells, original veto, angle boundaries and wrap\n";
}
