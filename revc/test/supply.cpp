#include "../plant/supply.hpp"
#include <cstdio>
#include <cmath>
#include <cstdlib>
using namespace supply;
#define CHECK(x) do {if(!(x)) {std::fprintf(stderr,"rail line %d %s\n",__LINE__,#x); std::exit(1);}} while(0)

double oscillation(int count) {
    // Two capacitors joined by one lossless inductor. The weighted
    // average voltage stays constant. Their difference is sinusoidal.
    Rail x;
    x.prepare();
    x.open();
    x.Rb=0.;
    x.voltage+=6.;
    double E=x.energy();
    double w=std::sqrt((1./x.C+1./x.bulk)/x.Lb);
    double dt=6.283185307179586/(w*count);
    double err=0.;
    for(int k=1;k<=2*count;k++) {
        x.advance(0.,dt);
        CHECK(std::abs(x.error(E))<2e-11);
        err=std::max(err,std::abs(x.voltage-x.stored-6.*std::cos(w*k*dt)));
    }
    return err;
}

int main() {
    double a=oscillation(128),b=oscillation(256),c=oscillation(512);
    CHECK(c<.005 && c<.26*b && b<.26*a);
    Rail x;
    x.prepare();
    double E=x.energy(),err=0.,dt=1./36e6;
    for(int j=0;j<30000;j++) {
        x.advance(10.,dt);
        err=std::max(err,std::abs(x.error(E)));
    }
    CHECK(std::abs(x.voltage-(x.source-x.R*10.))<.0001 && std::abs(x.feed-10.)<.001);
    double line=.5*x.L*x.feed*x.feed;
    x.open();
    x.open();
    CHECK(x.feed==0 && std::abs(x.interruption-line)<1.e-18);
    double Q=x.C*x.voltage+x.bulk*x.stored;
    for(int j=0;j<4000;j++) {
        x.advance(-10.,dt);
        err=std::max(err,std::abs(x.error(E)));
    }
    CHECK(std::abs(x.C*x.voltage+x.bulk*x.stored-Q-40000.*dt)<1.e-12);
    x.g=.25;
    for(int j=0;j<8000;j++) {
        x.advance(0.,dt);
        err=std::max(err,std::abs(x.error(E)));
    }
    CHECK(x.sink>0. && err<1e-10);
    Guard g;
    for(int k=0;k<360;k++) g.advance(45.,k*dt,dt);
    CHECK(g.latch && g.burning && g.pulses==1);
    for(int k=360;k<720;k++) g.advance(30.,k*dt,dt);
    CHECK(g.latch && !g.burning && g.pulses==1);
    std::printf("{\"ring_error_V\":[%.6g,%.6g,%.6g],\"energy_error_J\":%.6g,"
                "\"interruption_J\":%.6g,\"sink_J\":%.6g}\n",a,b,c,err,line,x.sink);
}
