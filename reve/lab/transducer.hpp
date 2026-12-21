#pragma once
#include "switched.hpp"

namespace switched {
// The voltage over a real shunt is proportional to I + (Ls/Rs)*dI/dt.
// Optional input filter and amplifier each contribute one low-pass pole.
// Use the same independent closed form for the sensor at every sample.
// A held output is a separate nonlinearity. Reject repeated poles here.
struct Analog {
    double lead=0., filter=0., amplifier=0.;
    double hold=0., rearm=3.e-6;
    double even_A=0., odd_A=0., settle=150.e-9;
};
struct Receiver {
    Analog p;
    double first=0., second=0.;
    double hold_value=0.,hold_until=-1.,ignore=-1.;
    double kick=0.;
    C xf,xa;
    double yf,ya,mix;
    unsigned held=0,read=0;
    void prepare(Analog spec,double r,double w) {
        p=spec;
        need(p.lead>=0 && p.filter>=0 && p.amplifier>=0 && p.hold>=0 && p.rearm>=0 &&
             p.settle>0 && std::abs(1-p.filter*r)>1.e-6 &&
             std::abs(1-p.amplifier*r)>1.e-6 &&
             (p.filter==0 || std::abs(p.filter-p.amplifier)>1.e-6*p.filter) &&
             (p.lead==0 || p.filter>0 || p.amplifier>0),"sensor poles");
        xf=C(1.,p.lead*w)/C(1.,p.filter*w);
        xa=xf/C(1.,p.amplifier*w);
        yf=(1.-p.lead*r)/(1.-p.filter*r);
        ya=yf/(1.-p.amplifier*r);
        mix=p.filter>0?p.filter/(p.filter-p.amplifier):0.;
    }
    void edge(double clock,bool rise) {
        if(p.hold>0 && clock>=ignore-1.e-14) {
            hold_value=second;
            hold_until=clock+p.hold;
            ignore=clock+p.rearm;
        }
        kick+=p.even_A+(rise?p.odd_A:-p.odd_A);
    }
};
struct Segment {
    double a,c1,c2,d,h;
    C b1,b2;
    bool transient;
    Segment(const Receiver &v,const Interval &x,int k) {
        a=realprod(x.a,weights[k]);
        C b=x.b*weights[k];
        double c=realprod(x.c,weights[k]);
        b1=v.xf*b; b2=v.xa*b; c1=c*v.yf; c2=c*v.ya;
        d=v.p.filter>0 ? v.first-(a+b1.real()+c1):0.;
        h=v.p.amplifier>0 ? v.second-(a+b2.real()+c2+v.mix*d):0.;
        transient=(v.kick!=0.);
    }
    struct Point {double first,second,kick;};
    Point at(const Receiver &v,double t,C turn,double decay) const {
        double u=v.p.filter>0?d*std::exp(-t/v.p.filter):0.;
        double z=v.p.amplifier>0?h*std::exp(-t/v.p.amplifier):0.;
        return {a+realprod(b1,turn)+c1*decay+u,
                a+realprod(b2,turn)+c2*decay+v.mix*u+z,
                transient?v.kick*std::exp(-t/v.p.settle):0.};
    }
    double observe(Receiver &v,double absolute,double t,C turn,double decay) const {
        auto y=at(v,t,turn,decay);
        ++v.read;
        if(absolute+1.e-14<v.hold_until) {
            ++v.held;
            return v.hold_value;
        }
        return y.second+y.kick;
    }
    void advance(Receiver &v,double t,C turn,double decay) const {
        auto y=at(v,t,turn,decay);
        v.first=y.first;
        v.second=y.second;
        v.kick=y.kick;
    }
};

struct Converter {
    double full=1.,white=0.,curve=0.;
    Phases bias{},gain{};
    int rail=2048;
    std::uint64_t state=0;
    double random() {
        // Fixed SplitMix64 sequence for an independently seeded experiment.
        std::uint64_t x=(state+=0x9e3779b97f4a7c15ULL);
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return double((x^(x>>31))>>11)*0x1p-53;
    }
    double noise() {
        // Four uniforms, centered, unit standard deviation. Does not model tails.
        return 1.7320508075688772*(random()+random()+random()+random()-2.);
    }
    int code(double v,int k) {
        double analog=(v*(1+gain[k])+bias[k])*rail/full;
        if(curve) analog+=curve*std::sin(.034*analog+k);
        if(white) analog+=white*noise();
        return int(std::floor(std::clamp(analog+.5,double(-rail),double(rail-1))));
    }
};
} // namespace switched
