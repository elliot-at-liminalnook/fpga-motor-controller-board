#include "../plant/bridge.hpp"
#include <cmath>
#include <cstdio>
#include <cstdlib>

using namespace bench;
#define CHECK(condition) do{if(!(condition)){std::fprintf(stderr,"bridge line %d failed %s\n",__LINE__,#condition);std::exit(1);}}while(0)
struct Trial {
    Bridge bridge;
    double phase[6]={30,-15,-15,15,15,-30};
    double mv[6]{};
    double dt;
    unsigned g=0;
    Trial(int n=1):dt(ns_per_tick/n){}
    unsigned apply(unsigned raw,bool allow=true,bool block=false,bool wake=true) {
        return g=bridge.step(raw,allow,block,wake,phase,dt);
    }
    void span(double ns,unsigned raw,bool a=true,bool b=false,bool w=true) {
        for(int j=0;j<ns/dt;j++) apply(raw,a,b,w);
    }
    double delay(unsigned raw,unsigned expected,bool a=true,bool b=false,bool w=true) {
        for(int j=0;j<5000/dt;j++)
            if (apply(raw,a,b,w)==expected) {
                CHECK(bridge.moves.count==1);
                return j*dt+bridge.moves.edges[0].at;
            }
        std::exit(7);
    }
};
double gate_on(int n) {
    Trial t(n);
    double on=t.delay(8,8);
    double rc=-1000*std::log(1.-t.bridge.opt.rise);
    double a=rc+t.bridge.opt.driver_ns+sites[0][1].on[1];
    CHECK(std::abs(on-a)<1.e-7);
    double off=t.delay(0,0);
    CHECK(std::abs(off-t.bridge.opt.driver_ns-sites[0][1].off[1])<1.e-7);
    return on;
}
int main(){
    unsigned tested=0;
    for(unsigned i=0;i<12;i++) {
        unsigned bit=1u<<i;
        Trial t; t.span(660.,bit); CHECK(!t.g);
        t.span(5000.,0);
        t.span(3000.,bit); CHECK(t.g==bit);
        unsigned other=bit|(i%6>=3?bit>>3:bit<<3);
        t.span(3000.,other); CHECK(t.g==0);
        t.span(3000.,bit); CHECK(t.g==bit);
        for(int trip=0;trip<3;trip++) {
            auto c=t;
            c.span(700,bit,trip!=0,trip==1,trip!=2);
            CHECK(!c.g); ++tested;
        }
    }
    Trial sensor;
    sensor.bridge.opt.sense=Options::HOT;
    for(int j=0;j<40;j++) sensor.bridge.read(sensor.phase,sensor.mv,sensor.dt);
    CHECK(std::abs(sensor.mv[0]+30*sites[0][0].hot_uOhm*.001)<1.e-10);
    CHECK(std::abs(sensor.mv[5]-30*sites[5][1].hot_uOhm*.001)<1.e-10);
    sensor.phase[0]=60.; sensor.phase[5]=-60.;
    for(int j=0;j<40;j++) CHECK(sensor.bridge.read(sensor.phase,sensor.mv,sensor.dt)==3);
    sensor.bridge.opt.corner=0;
    unsigned k=0;
    while(sensor.bridge.read(sensor.phase,sensor.mv,sensor.dt)==3 && ++k<100){}
    CHECK(!sensor.bridge.legs[0].ok && !sensor.bridge.legs[5].ok);
    CHECK(k==11);
    sensor.bridge.opt.corner=2;
    CHECK(sensor.bridge.read(sensor.phase,sensor.mv,sensor.dt)==3);
    double a=gate_on(1),b=gate_on(2),c=gate_on(4),d=gate_on(32);
    CHECK(std::abs(d-a)<1.e-7);
    std::printf("{\"turn_on_ns\":[%.7g,%.7g,%.7g,%.7g],\"independent_inhibits\":%u,"
                "\"rejected_short_pulses\":12,\"comparator_ns\":%.7g,"
                "\"earliest_trips_at_60_A\":true,\"nominal_trips_at_60_A\":false}\n",
                a,b,c,d,tested,(k+1)*sensor.dt);
}
